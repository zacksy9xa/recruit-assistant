# -*- coding: utf-8 -*-
"""集成后方案：多智能体协作 + 岗位知识库检索增强（RAG）。

五类子智能体：
  1. 岗位画像智能体 job_profile_agent：解析岗位硬性/加分要求，并从知识库检索评分标准与权重；
  2. 简历解析智能体 resume_parser_agent：分区块解析并归一化学历、日期、年限、技能；
  3. 人岗匹配智能体 matcher_agent：逐条评分，每条评分附简历原文与知识库条目引用；
  4. 面试提问智能体 interview_agent：针对短板维度生成面试题并标注依据；
  5. 综合评价智能体 evaluator_agent：汇总加权得分、生成带引用的评价结论。

主控 orchestrator 负责调用顺序与结构化校验，校验不通过时带错误信息重试（最多 2 次）。
所有检索均为本地词法检索（字符二元组 BM25），不调用在线大模型接口。
"""
import re
from time import perf_counter

from .common import (
    BM25,
    DEGREE_RANK,
    SKILL_LEXICON,
    count_valid_citations,
    skills_in_text,
    normalize_date,
    normalize_degree,
    split_skills,
    validate_enhanced,
)

DEFAULT_WEIGHTS = {"must": 0.55, "nice": 0.20, "exp": 0.15, "edu": 0.10}
CRITERION_META = {
    "must": ("硬性技能", "硬性技能 评分标准 权重"),
    "nice": ("加分技能", "加分技能 评分标准 权重"),
    "exp": ("工作经验", "工作经验 评分标准 权重"),
    "edu": ("学历门槛", "学历 评分标准 权重"),
}


def _skills_in_order(text):
    return skills_in_text(text)


class JobProfileAgent:
    name = "job_profile_agent"

    def run(self, jd, retriever):
        text = jd["text"]
        m = re.search(r"岗位名称[：:]\s*(.+)", text)
        title = jd.get("title") or (m.group(1).strip() if m else "未命名岗位")
        m = re.search(r"([\u4e00-\u9fa5]{2})及以上", text)
        parsed_degree = normalize_degree(m.group(1)) if m else None
        m = re.search(r"(\d+)\s*年以上", text)
        parsed_years = int(m.group(1)) if m else 0

        parsed_must, parsed_nice = [], []
        for line in text.splitlines():
            s = line.strip()
            if not re.match(r"^\d+[.、]", s):
                continue
            skills = _skills_in_order(s)
            if not skills:
                continue
            if "优先" in s or "加分" in s:
                parsed_nice.extend(skills)
            else:
                parsed_must.extend(skills)

        # 优先使用岗位画像中已确认（可由人工在表单微调）的字段，缺省时回退到规则解析
        min_degree = jd.get("min_degree") or parsed_degree
        min_years = jd["min_years"] if isinstance(jd.get("min_years"), int) else parsed_years
        if isinstance(jd.get("must"), list):
            must = list(jd["must"])
        else:
            must = parsed_must
        if isinstance(jd.get("nice"), list):
            nice = list(jd["nice"])
        else:
            nice = parsed_nice
        # 知识库检索：整体检索岗位相关评分标准片段
        hits = retriever.search(text, top_k=4, filter_fn=lambda d: d["job_id"] in (jd["id"], None))
        return {
            "title": title,
            "min_degree": min_degree,
            "min_years": min_years,
            "must": must,
            "nice": nice,
            "retrieved": [{"id": d["id"], "score": round(sc, 4)} for sc, d in hits],
        }


class ResumeParserAgent:
    name = "resume_parser_agent"

    def run(self, text):
        lines = [l.rstrip() for l in text.strip().splitlines()]
        raw = {}
        snip = {}

        # 顶部“姓名 | 学历 | 年限 | 期望城市”式表头
        first = lines[0].strip()
        if "|" in first or "｜" in first:
            segs = [s.strip() for s in re.split(r"[|｜]", first)]
            raw["name"] = segs[0]
            snip["name"] = first
            for seg in segs[1:]:
                d = normalize_degree(seg)
                if d and "degree" not in raw:
                    raw["degree"] = d
                    snip["degree"] = first
                m = re.search(r"(\d+)\s*年(?:工作)?经验", seg)
                if m and "years" not in raw:
                    raw["years"] = int(m.group(1))
                    snip["years"] = first
                m = re.search(r"期望(?:工作)?(?:城市|地点|地)[：:]\s*(\S+)", seg)
                if m and "city" not in raw:
                    raw["city"] = m.group(1)
                    snip["city"] = first

        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if not line:
                i += 1
                continue
            m = re.match(r"姓名[：:]\s*(.+)", line)
            if m:
                raw["name"] = m.group(1).strip()
                snip["name"] = lines[i]
            m = re.match(r"学历[：:]\s*(.+)", line)
            if m:
                d = normalize_degree(m.group(1))
                if d:
                    raw["degree"] = d
                    snip["degree"] = lines[i]
            m = re.match(r"(?:毕业院校|学校)[：:]\s*([^\s，,]+)", line)
            if m:
                raw["school"] = m.group(1)
                snip["school"] = lines[i]
            m = re.match(r"专业[：:]\s*([^\s，,]+)", line)
            if m:
                raw["major"] = m.group(1)
                snip["major"] = lines[i]
            m = re.match(r"毕业时间[：:]\s*(.+)", line)
            if m:
                d = normalize_date(m.group(1))
                if d:
                    raw["grad_date"] = d
                    snip["grad_date"] = lines[i]

            # 同一行多个“标签：值”的情况（如“毕业院校：X  专业：Y  毕业时间：Z”）
            for mm in re.finditer(r"(毕业院校|学校|专业|毕业时间|学历)[：:]\s*([^\s，,]+)", line):
                key, val = mm.group(1), mm.group(2)
                if key in ("毕业院校", "学校"):
                    raw.setdefault("school", val)
                    snip.setdefault("school", lines[i])
                elif key == "专业":
                    raw.setdefault("major", val)
                    snip.setdefault("major", lines[i])
                elif key == "毕业时间":
                    d = normalize_date(val)
                    if d:
                        raw.setdefault("grad_date", d)
                        snip.setdefault("grad_date", lines[i])
                elif key == "学历":
                    d = normalize_degree(val)
                    if d:
                        raw.setdefault("degree", d)
                        snip.setdefault("degree", lines[i])
            m = re.match(r"(?:工作经验|工作年限)[：:]\s*(\d+)\s*年", line)
            if m:
                raw["years"] = int(m.group(1))
                snip["years"] = lines[i]

            # “教育背景：2016.09-2020.06  四川大学  软件工程  本科”式一行写法
            if "教育背景" in line:
                d = normalize_date(line)
                if d:
                    raw.setdefault("grad_date", d)
                    snip.setdefault("grad_date", lines[i])
                tokens = [t for t in re.split(r"\s+", re.sub(r"^.*[：:]", "", line)) if t]
                for tok in tokens:
                    if re.search(r"\d", tok):
                        continue
                    if tok.endswith(("大学", "学院")):
                        raw.setdefault("school", tok)
                        snip.setdefault("school", lines[i])
                    elif normalize_degree(tok):
                        raw.setdefault("degree", normalize_degree(tok))
                        snip.setdefault("degree", lines[i])
                    else:
                        raw.setdefault("major", tok)
                        snip.setdefault("major", lines[i])

            # “工作经历：……（4年工作经验）”
            if "工作经历" in line:
                m = re.search(r"(\d+)\s*年(?:工作)?经验", line)
                if m:
                    raw["years"] = int(m.group(1))
                    snip["years"] = lines[i]

            m = re.match(r"期望(?:工作)?(?:城市|地点|地)[：:]\s*([^\s，,。]+)", line)
            if m:
                raw["city"] = m.group(1)
                snip["city"] = lines[i]

            m = re.match(r"技能(?:特长)?[：:][ \t]*(.*)", line)
            if m:
                tail = m.group(1).strip()
                if tail:
                    raw["skills"] = split_skills(tail)
                    snip["skills"] = lines[i]
                else:
                    collected = []
                    j = i + 1
                    while j < len(lines):
                        s = lines[j].strip()
                        if not s:
                            break
                        if s.startswith(("-", "•", "*", "·")):
                            collected.append(lines[j])
                            j += 1
                        else:
                            break
                    if collected:
                        skills = []
                        for c in collected:
                            for tok in split_skills(re.sub(r"^[-•*·]\s*", "", c.strip())):
                                if tok and tok not in skills:
                                    skills.append(tok)
                        raw["skills"] = skills
                        snip["skills"] = "\n".join(collected)
                    i = j - 1
            i += 1

        # 未带“姓名：”标签时，取首个不含冒号的短行作为姓名（如只有姓名单独一行的简历）
        if not raw.get("name"):
            for line in lines:
                s = line.strip()
                if s and "：" not in s and ":" not in s and len(s) <= 8 and not s.startswith(("-", "•", "*", "·")):
                    raw["name"] = s
                    snip["name"] = line
                    break

        fields = {k: raw.get(k) for k in ["name", "degree", "major", "school", "grad_date", "years", "skills", "city"]}
        return {"fields": fields, "snippets": snip}


class MatcherAgent:
    name = "matcher_agent"

    def run(self, profile, parsed, jd, retriever):
        f = parsed["fields"]
        snip = parsed["snippets"]
        cand = set(f.get("skills") or [])
        items = []
        weights = {}

        def rubric(key):
            name, query = CRITERION_META[key]
            hits = retriever.search(f"{profile['title']} {query}", top_k=1, filter_fn=lambda d: d["job_id"] == jd["id"])
            if not hits:
                hits = retriever.search(query, top_k=1, filter_fn=lambda d: d["job_id"] == jd["id"])
            doc = hits[0][1] if hits else None
            w = DEFAULT_WEIGHTS[key]
            if doc:
                m = re.search(r"权重为\s*([0-9.]+)", doc["text"])
                if m:
                    w = float(m.group(1))
            return name, w, doc

        # 1) 硬性技能
        name, w, doc = rubric("must")
        weights["must"] = w
        must = profile["must"]
        matched = [s for s in must if s in cand]
        missing = [s for s in must if s not in cand]
        must_score = 100.0 * len(matched) / len(must) if must else 0.0
        cits = [{"source": "resume", "quote": snip["skills"]}]
        if doc:
            cits.append({"source": "kb", "id": doc["id"]})
        items.append({
            "criterion": name,
            "weight": w,
            "score": round(must_score, 2),
            "rationale": f"硬性技能要求 {len(must)} 项，命中 {len(matched)} 项，缺 {'、'.join(missing) if missing else '无'}。",
            "citations": cits,
        })

        # 2) 加分技能
        name, w, doc = rubric("nice")
        weights["nice"] = w
        nice = profile["nice"]
        nmatch = [s for s in nice if s in cand]
        if nice:
            nice_score = 100.0 * len(nmatch) / len(nice)
            nice_rationale = f"加分技能 {len(nice)} 项，命中 {len(nmatch)} 项（{'、'.join(nmatch) if nmatch else '无'}）。"
        else:
            # 岗位未设置加分技能时该项不扣分
            nice_score = 100.0
            nice_rationale = "本岗位未设置加分技能，本项按 100 分计。"
        cits = [{"source": "resume", "quote": snip["skills"]}]
        if doc:
            cits.append({"source": "kb", "id": doc["id"]})
        items.append({
            "criterion": name,
            "weight": w,
            "score": round(nice_score, 2),
            "rationale": nice_rationale,
            "citations": cits,
        })

        # 3) 工作经验：按知识库规则 min(年限/(最低年限+3),1)
        name, w, doc = rubric("exp")
        weights["exp"] = w
        denom = (profile["min_years"] or 0) + 3
        exp_score = 100.0 * min((f.get("years") or 0) / denom, 1.0) if denom else 0.0
        cits = [{"source": "resume", "quote": snip["years"]}]
        if doc:
            cits.append({"source": "kb", "id": doc["id"]})
        items.append({
            "criterion": name,
            "weight": w,
            "score": round(exp_score, 2),
            "rationale": f"工作年限 {f.get('years')} 年，岗位最低要求 {profile['min_years']} 年，按知识库经验曲线计分。",
            "citations": cits,
        })

        # 4) 学历门槛
        name, w, doc = rubric("edu")
        weights["edu"] = w
        ok = DEGREE_RANK.get(f.get("degree"), -1) >= DEGREE_RANK.get(profile["min_degree"], 0)
        edu_score = 100.0 if ok else 40.0
        cits = [{"source": "resume", "quote": snip["degree"]}]
        if doc:
            cits.append({"source": "kb", "id": doc["id"]})
        items.append({
            "criterion": name,
            "weight": w,
            "score": round(edu_score, 2),
            "rationale": f"学历 {f.get('degree')}，岗位要求 {profile['min_degree']} 及以上，{'达到' if ok else '未达到'}门槛。",
            "citations": cits,
        })
        return {"items": items, "weights": weights}


class InterviewAgent:
    name = "interview_agent"

    def run(self, profile, parsed, match_items, jd):
        f = parsed["fields"]
        cand = set(f.get("skills") or [])
        snip = parsed["snippets"]
        # 按“权重 × 失分”排序找出最值得追问的维度
        ranked = sorted(match_items, key=lambda it: -(it["weight"] * (100 - it["score"])))
        questions = []
        for it in ranked:
            if len(questions) >= 2:
                break
            crit = it["criterion"]
            kb = next((c for c in it["citations"] if c["source"] == "kb"), None)
            resume_cit = next((c for c in it["citations"] if c["source"] == "resume"), None)
            if crit == "硬性技能":
                miss = [s for s in profile["must"] if s not in cand]
                if not miss:
                    continue
                q = (f"简历技能栏未体现岗位硬性要求的 {'、'.join(miss)}，请说明你在相关技术上的实际使用场景与解决的问题。"
                     f"（依据：岗位硬性技能评分标准 {kb['id'] if kb else '-'}）")
            elif crit == "加分技能":
                miss = [s for s in profile["nice"] if s not in cand]
                if not miss:
                    continue
                q = (f"岗位加分项中的 {'、'.join(miss)} 你是否有接触？请举例说明应用方式。（依据：岗位加分项评分标准 {kb['id'] if kb else '-'}）")
            elif crit == "工作经验":
                q = (f"你目前工作年限为 {f.get('years')} 年，请介绍一个你独立负责的完整项目以及承担的核心职责。"
                     f"（依据：经验评分标准 {kb['id'] if kb else '-'}）")
            else:
                q = (f"你的学历为 {f.get('degree')}，请结合课程或项目经历说明与本岗位相关的知识基础。"
                     f"（依据：学历评分标准 {kb['id'] if kb else '-'}）")
            cits = []
            if kb:
                cits.append(kb)
            if resume_cit:
                cits.append(resume_cit)
            questions.append({"question": q, "citations": cits})
        return questions


class EvaluatorAgent:
    name = "evaluator_agent"

    def run(self, parsed, match_items, questions, weights):
        f = parsed["fields"]
        total = sum(it["weight"] * it["score"] for it in match_items) / sum(weights.values())
        total = round(total, 2)
        parts = [f"{it['criterion']} {it['score']:.0f} 分（权重 {it['weight']:.2f}）" for it in match_items]
        summary = f"综合得分 {total:.2f} 分；分项：" + "；".join(parts) + f"。候选人 {f.get('name')}，期望城市 {f.get('city')}。"
        # 引用去重汇总
        seen, cits = set(), []
        for it in match_items:
            for c in it["citations"]:
                key = (c["source"], c.get("quote"), c.get("id"))
                if key not in seen:
                    seen.add(key)
                    cits.append(c)
        for q in questions:
            for c in q["citations"]:
                key = (c["source"], c.get("quote"), c.get("id"))
                if key not in seen:
                    seen.add(key)
                    cits.append(c)
        return {
            "fields": f,
            "score": total,
            "match_items": match_items,
            "interview_questions": questions,
            "summary": summary,
            "citations": cits,
        }


class MultiAgentPipeline:
    name = "multi-agent-rag"

    def __init__(self, kb_docs):
        self.kb_docs = kb_docs
        self.kb_ids = {d["id"] for d in kb_docs}
        self.retriever = BM25(kb_docs)
        self.profile_agent = JobProfileAgent()
        self.parser_agent = ResumeParserAgent()
        self.matcher_agent = MatcherAgent()
        self.interview_agent = InterviewAgent()
        self.evaluator_agent = EvaluatorAgent()

    def _run_once(self, resume_text, jd):
        profile = self.profile_agent.run(jd, self.retriever)
        parsed = self.parser_agent.run(resume_text)
        match = self.matcher_agent.run(profile, parsed, jd, self.retriever)
        questions = self.interview_agent.run(profile, parsed, match["items"], jd)
        out = self.evaluator_agent.run(parsed, match["items"], questions, match["weights"])
        # 记录本次检索到的知识库片段（去重）
        kb_used = []
        for c in out["citations"]:
            if c["source"] == "kb" and c["id"] not in kb_used:
                kb_used.append(c["id"])
        out["_retrieval"] = {
            "profile_hits": profile["retrieved"],
            "kb_used": kb_used,
        }
        return out

    def run(self, resume_text, jd):
        attempts = 0
        out = self._run_once(resume_text, jd)
        errs = validate_enhanced(out, resume_text, self.kb_ids)
        first_pass = not errs
        while errs and attempts < 2:
            attempts += 1
            out = self._run_once(resume_text, jd)
            errs = validate_enhanced(out, resume_text, self.kb_ids)
        valid, total = count_valid_citations(out, resume_text, self.kb_ids)
        meta = {
            "first_pass_valid": first_pass,
            "retries": attempts,
            "final_valid": not errs,
            "errors": errs,
            "citations_valid": valid,
            "citations_total": total,
            "kb_used": out.get("_retrieval", {}).get("kb_used", []),
            "profile_hits": out.get("_retrieval", {}).get("profile_hits", []),
            "first_pass_fields": out["fields"],
        }
        return {"output": out, "meta": meta}
