# -*- coding: utf-8 -*-
"""公共工具：字段规范化、结构化校验、引用可追溯性检查、轻量 BM25 检索。"""
import math
import re
from collections import Counter

DEGREE_RANK = {"专科": 0, "本科": 1, "硕士": 2, "博士": 3}
DEGREE_ENUM = set(DEGREE_RANK)
FIELDS = ["name", "degree", "major", "school", "grad_date", "years", "skills", "city"]

_DEGREE_MAP = [
    ("博士研究生", "博士"), ("博士", "博士"),
    ("硕士研究生", "硕士"), ("硕士", "硕士"), ("研究生", "硕士"),
    ("统招本科", "本科"), ("全日制本科", "本科"), ("本科", "本科"),
    ("统招大专", "专科"), ("大专", "专科"), ("专科", "专科"),
]


def normalize_degree(raw):
    """把学历写法归一为 专科/本科/硕士/博士；无法识别返回 None。"""
    if not raw:
        return None
    raw = str(raw).strip().replace(" ", "")
    for key, val in _DEGREE_MAP:
        if key in raw:
            return val
    return None


def normalize_date(raw):
    """把 2021年6月 / 2021.06 / 2021/6 / 2021-06 / 2017.09-2021.06 归一为 YYYY-MM。"""
    if not raw:
        return None
    s = str(raw)
    ms = re.findall(r"(20\d{2})\s*[年./\-]\s*(\d{1,2})", s)
    if not ms:
        return None
    y, m = ms[-1]
    mi = int(m)
    if not (1 <= mi <= 12):
        return None
    return f"{int(y)}-{mi:02d}"


_SPLIT_RE = re.compile(r"[、,，/;；|]+")


def split_skills(raw):
    out = []
    for tok in _SPLIT_RE.split(raw or ""):
        tok = tok.strip().strip("。.·-•*").strip()
        if tok and tok not in out:
            out.append(tok)
    return out


class SchemaError(ValueError):
    pass


def validate_output(out):
    """结构化校验：字段完整性、学历枚举、毕业时间格式、年限与分数范围。

    若输出包含评分项（match_items），还要求每一项都附有非空引用列表。
    返回错误信息列表（空列表表示通过）。
    """
    errs = []
    if not isinstance(out, dict):
        return ["输出不是 JSON 对象"]
    fields = out.get("fields")
    if not isinstance(fields, dict):
        return ["缺少 fields 对象"]
    for k in FIELDS:
        if k not in fields:
            errs.append(f"缺少字段 {k}")
    if not isinstance(fields.get("name"), str) or not fields.get("name", "").strip():
        errs.append("name 必须为非空字符串")
    if fields.get("degree") not in DEGREE_ENUM:
        errs.append(f"degree 不在枚举内：{fields.get('degree')!r}")
    if not isinstance(fields.get("major"), str) or not fields.get("major", "").strip():
        errs.append("major 非空字符串校验失败")
    if not isinstance(fields.get("school"), str) or not fields.get("school", "").strip():
        errs.append("school 非空字符串校验失败")
    gd = fields.get("grad_date")
    if not isinstance(gd, str) or not re.fullmatch(r"20\d{2}-(0[1-9]|1[0-2])", gd or ""):
        errs.append(f"grad_date 格式应为 YYYY-MM：{gd!r}")
    yrs = fields.get("years")
    if not isinstance(yrs, int) or isinstance(yrs, bool) or not (0 <= yrs <= 50):
        errs.append(f"years 应为 0~50 的整数：{yrs!r}")
    sks = fields.get("skills")
    if not isinstance(sks, list) or not sks or not all(isinstance(x, str) and x.strip() for x in sks):
        errs.append("skills 应为非空字符串列表")
    if not isinstance(fields.get("city"), str) or not fields.get("city", "").strip():
        errs.append("city 非空字符串校验失败")
    score = out.get("score")
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not (0 <= score <= 100):
        errs.append(f"score 不在 0~100 范围：{score!r}")
    if "match_items" in out:
        items = out.get("match_items")
        if not isinstance(items, list) or not items:
            errs.append("match_items 应为非空列表")
        else:
            for i, it in enumerate(items):
                cits = it.get("citations")
                if not isinstance(cits, list) or not cits:
                    errs.append(f"match_items[{i}] 缺少 citations")
                    continue
                for c in cits:
                    if not isinstance(c, dict) or c.get("source") not in ("resume", "kb"):
                        errs.append(f"match_items[{i}] 引用结构非法")
    if "interview_questions" in out:
        for i, q in enumerate(out["interview_questions"]):
            if not isinstance(q.get("citations"), list) or not q.get("citations"):
                errs.append(f"interview_questions[{i}] 缺少 citations")
    return errs


def citation_traceable(cit, resume_text, kb_ids):
    """引用是否可核验：简历引用必须是原文子串；知识库引用必须存在对应条目。"""
    if not isinstance(cit, dict):
        return False
    if cit.get("source") == "resume":
        q = cit.get("quote") or ""
        return bool(q) and q in resume_text
    if cit.get("source") == "kb":
        return cit.get("id") in kb_ids
    return False


def validate_enhanced(out, resume_text, kb_ids):
    """在结构化校验基础上追加引用可核验性检查。"""
    errs = validate_output(out)
    if errs:
        return errs
    for i, it in enumerate(out.get("match_items", [])):
        for c in it.get("citations", []):
            if not citation_traceable(c, resume_text, kb_ids):
                errs.append(f"match_items[{i}] 引用不可核验：{c}")
    for i, q in enumerate(out.get("interview_questions", [])):
        for c in q.get("citations", []):
            if not citation_traceable(c, resume_text, kb_ids):
                errs.append(f"interview_questions[{i}] 引用不可核验：{c}")
    return errs


def count_valid_citations(out, resume_text, kb_ids):
    """返回（有效引用条数，引用总条数），用于统计结论证据引用率。"""
    total = valid = 0
    items = list(out.get("match_items", []))
    if "interview_questions" in out:
        items += list(out["interview_questions"])
    if not items and "citations" in out:
        items = [out]
    for it in items:
        for c in (it.get("citations") or []):
            total += 1
            if citation_traceable(c, resume_text, kb_ids):
                valid += 1
    return valid, total


def _tokenize(text):
    """字符二元组 + 英文/数字词项，适合中文短文本的轻量检索。"""
    text = (text or "").lower()
    toks = re.findall(r"[a-z0-9+#.]+", text)
    cjk = re.findall(r"[\u4e00-\u9fa5]+", text)
    for seg in cjk:
        for i in range(len(seg) - 1):
            toks.append(seg[i:i + 2])
    return toks


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.docs = docs
        self.toks = [_tokenize(d["text"] + " " + d["title"]) for d in docs]
        self.avg = sum(len(t) for t in self.toks) / max(1, len(self.toks))
        df = Counter()
        for t in self.toks:
            for w in set(t):
                df[w] += 1
        self.idf = {w: math.log(1 + (len(docs) - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def search(self, query, top_k=3, filter_fn=None):
        q = _tokenize(query)
        res = []
        for i, d in enumerate(self.docs):
            if filter_fn and not filter_fn(d):
                continue
            tf = Counter(self.toks[i])
            s = 0.0
            for w in q:
                if w not in tf:
                    continue
                f = tf[w]
                s += self.idf.get(w, 0.0) * (f * (self.k1 + 1)) / (f + self.k1 * (1 - self.b + self.b * len(self.toks[i]) / self.avg))
            if s > 0:
                res.append((s, d))
        res.sort(key=lambda x: (-x[0], x[1]["id"]))
        return res[:top_k]


# 领域技能词典（关键词匹配用，与数据构造脚本中的技能池一致）
SKILL_LEXICON = [
    "Java", "Spring Boot", "MySQL", "Redis", "Docker", "Kafka", "微服务", "MyBatis", "Linux", "Go",
    "JavaScript", "TypeScript", "React", "Vue", "HTML", "CSS", "Webpack", "Node.js", "小程序",
    "SQL", "Python", "Pandas", "数据分析", "Tableau", "机器学习", "Spark", "Excel", "Hive",
]


def skills_in_text(text):
    """按技能词典从文本中抽取技能名。英文技能按词边界匹配，避免 MySQL 误命中 SQL。"""
    hits = []
    for s in SKILL_LEXICON:
        if re.search(r"[A-Za-z0-9]", s):
            m = re.search(r"(?<![A-Za-z0-9])" + re.escape(s) + r"(?![A-Za-z0-9])", text)
            if m:
                hits.append((m.start(), s))
        else:
            pos = text.find(s)
            if pos >= 0:
                hits.append((pos, s))
    hits.sort()
    return [s for _, s in hits]
