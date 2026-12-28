# -*- coding: utf-8 -*-
"""集成前基线：单智能体、无知识库检索。

流程：一次解析简历文本 -> 直接按岗位说明中的技能关键词、年限、学历做规则打分 -> 输出结果。
不解析岗位要求的硬性/加分结构，不读取知识库评分标准，输出不带证据引用。
"""
import re

from .common import (
    DEGREE_RANK,
    normalize_date,
    skills_in_text,
    normalize_degree,
    split_skills,
    validate_output,
)


class BaselineAgent:
    name = "single-no-rag"

    def _parse(self, text):
        lines = [l.rstrip() for l in text.strip().splitlines()]
        f = {}

        # 姓名：优先“姓名：”，否则取首行第一个字段
        m = re.search(r"姓名[：:]\s*([^\s，,|｜]+)", text)
        if m:
            f["name"] = m.group(1)
        else:
            f["name"] = lines[0].split("|")[0].split("｜")[0].strip()

        # 学历：优先“学历：”，否则全文找学历关键词
        m = re.search(r"学历[：:]\s*([^\s，,|｜（(]+)", text)
        if m:
            f["degree"] = m.group(1)
        else:
            m = re.search(r"博士|硕士|研究生|本科|大专|专科", text)
            f["degree"] = m.group(0) if m else ""

        # 毕业院校
        m = re.search(r"(?:毕业院校|学校)[：:]\s*([^\s，,|｜]+)", text)
        if m:
            f["school"] = m.group(1)
        else:
            m = re.search(r"[\u4e00-\u9fa5]{2,14}(?:大学|学院)", text)
            f["school"] = m.group(0) if m else ""

        # 专业
        m = re.search(r"专业[：:]\s*([^\s，,|｜]+)", text)
        f["major"] = m.group(1) if m else ""

        # 毕业时间：在含“毕业”或“教育背景”的行里取第一个日期
        f["grad_date"] = ""
        for line in lines:
            if "毕业" in line or "教育背景" in line:
                d = normalize_date(line)
                if d:
                    f["grad_date"] = d
                    break

        # 工作年限
        m = re.search(r"(\d+)\s*年(?:工作)?经验", text) or re.search(r"工作经验[：:]\s*(\d+)\s*年", text)
        f["years"] = int(m.group(1)) if m else None

        # 技能：只取“技能：”后同一行内容
        m = re.search(r"技能(?:特长)?[：:][ \t]*([^\n]*)", text)
        f["skills"] = split_skills(m.group(1)) if m else []

        # 期望城市
        m = re.search(r"(?:期望(?:工作)?(?:城市|地点|地)|期望城市)[：:]\s*([^\s，,。]+)", text)
        f["city"] = m.group(1) if m else ""
        return f

    def _repair(self, text, fields, errs):
        """带错误信息重试一次：对枚举、缺失字段做规则修正。"""
        lines = [l.rstrip() for l in text.strip().splitlines()]
        f = dict(fields)
        joined = "；".join(errs)
        if "degree" in joined:
            f["degree"] = normalize_degree(f.get("degree", "")) or f.get("degree", "")
        if "skills" in joined:
            # 技能为分段列表时，向后收集以“-”或“•”开头的条目
            skills, collecting = [], False
            for line in lines:
                if re.search(r"技能(?:特长)?[：:]", line):
                    collecting = True
                    tail = re.split(r"技能(?:特长)?[：:]", line, maxsplit=1)[1].strip()
                    if tail:
                        skills.extend(split_skills(tail))
                    continue
                if collecting:
                    s = line.strip()
                    if s.startswith(("-", "•", "*", "·")):
                        tok = s.lstrip("-•*· ").strip()
                        if tok:
                            skills.append(tok)
                    elif s:
                        break
            f["skills"] = skills
        if "major" in joined and not f.get("major"):
            # 从含“教育背景”或“大学”的行里按空白切分，排除日期、院校、学历词后取专业
            for line in lines:
                if "教育背景" in line or ("大学" in line and "毕业院校" not in line):
                    for tok in re.split(r"\s{2,}|\s+", line):
                        tok = re.sub(r"^[^\s：:]*[：:]", "", tok).strip()
                        if not tok or re.search(r"\d", tok) or tok.endswith(("大学", "学院")):
                            continue
                        if normalize_degree(tok):
                            continue
                        f["major"] = tok
                        break
                    if f.get("major"):
                        break
        return f

    def _score(self, fields, jd):
        jd_text = jd["text"]
        jd_skills = skills_in_text(jd_text)
        cand = set(fields.get("skills") or [])
        cov = len(cand & set(jd_skills)) / len(jd_skills) if jd_skills else 0.0
        years = fields.get("years") or 0
        years_term = min(years / 10.0, 1.0)
        m = re.search(r"([\u4e00-\u9fa5]{2})及以上", jd_text)
        min_deg = normalize_degree(m.group(1)) if m else None
        deg_term = 1.0 if (min_deg and DEGREE_RANK.get(fields.get("degree"), -1) >= DEGREE_RANK[min_deg]) else 0.5
        return round(100.0 * (0.60 * cov + 0.25 * years_term + 0.15 * deg_term), 2)

    def run(self, resume_text, jd):
        fields = self._parse(resume_text)
        score = self._score(fields, jd)
        out = {
            "fields": {k: fields.get(k) for k in ["name", "degree", "major", "school", "grad_date", "years", "skills", "city"]},
            "score": score,
            "rationale": "按岗位说明中的技能关键词覆盖率、工作年限、学历三项加权计算，未区分硬性要求与加分项，无引用。",
            "citations": [],
        }
        errs = validate_output(out)
        first_pass = not errs
        retries = 0
        first_fields = dict(fields)
        if errs:
            retries = 1
            fields = self._repair(resume_text, fields, errs)
            score = self._score(fields, jd)
            out = {
                "fields": {k: fields.get(k) for k in ["name", "degree", "major", "school", "grad_date", "years", "skills", "city"]},
                "score": score,
                "rationale": "按岗位说明中的技能关键词覆盖率、工作年限、学历三项加权计算，未区分硬性要求与加分项，无引用。",
                "citations": [],
            }
            errs = validate_output(out)
        return {
            "output": out,
            "meta": {
                "first_pass_valid": first_pass,
                "retries": retries,
                "final_valid": not errs,
                "errors": errs,
                "retrieved_chars": 0,
                "first_pass_fields": first_fields,
            },
        }
