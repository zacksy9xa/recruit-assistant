# -*- coding: utf-8 -*-
"""智能招聘辅助系统 · 可交互 Web 服务（Python 标准库，无第三方依赖）。

启动：
    python3 server.py [端口，默认 8765]
然后打开 http://localhost:8765/

功能：
  - 岗位管理：粘贴 JD 自动抽取岗位画像（可人工微调），自动生成 4 条评分标准写入岗位知识库
  - 简历库：粘贴或上传简历（.txt/.md/.docx），自动解析 8 个字段
  - 智能匹配：对选定岗位运行“多智能体 + 岗位知识库 RAG”流水线，输出带证据的评分与面试题
  - 人工复核：修改分项得分（须填写理由）并记录修改前后分值，形成可追溯的修改记录
  - 知识库：BM25 检索岗位评分标准与通用知识
  - 运行日志：记录每个智能体、工具调用、校验与人工复核操作
  - 评审报告：导出 Markdown 评审报告
"""
import base64
import io
import json
import os
import re
import sqlite3
import sys
import threading
import time
import traceback
import uuid
import zipfile
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from time import perf_counter
from urllib.parse import parse_qs, unquote, urlparse

FROZEN = bool(getattr(sys, "frozen", False))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# 打包为桌面应用（PyInstaller）后：前端与种子数据在只读资源目录，
# 可写数据库放到当前用户的 Application Support 下；源码运行时仍用项目内 data/。
RESOURCE_DIR = getattr(sys, "_MEIPASS", BASE_DIR) if FROZEN else BASE_DIR
if FROZEN and not os.environ.get("RECRUIT_DATA_DIR"):
    DATA_DIR = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "PinCe")
else:
    DATA_DIR = os.environ.get("RECRUIT_DATA_DIR") or os.path.join(BASE_DIR, "data")
SEED_DIR = os.path.join(RESOURCE_DIR, "data")
WEB_DIR = os.path.join(RESOURCE_DIR, "web")
DB_PATH = os.path.join(DATA_DIR, "app.db")
HOST = os.environ.get("RECRUIT_HOST", "127.0.0.1")
PORT = int(os.environ.get("RECRUIT_PORT", "8765"))

from pipeline.common import (  # noqa: E402
    BM25,
    FIELDS,
    count_valid_citations,
    normalize_degree,
    normalize_date,
    skills_in_text,
)
from pipeline.job_profile import build_rubric_docs, extract_job_profile  # noqa: E402
from pipeline.multi_agent import MultiAgentPipeline, ResumeParserAgent  # noqa: E402

DEGREE_OPTIONS = ["专科", "本科", "硕士", "博士"]
DB_LOCK = threading.RLock()
T0 = time.time()


class ApiError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# --------------------------------------------------------------------------
# 数据库初始化与种子数据
# --------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    city TEXT DEFAULT '',
    text TEXT NOT NULL,
    min_degree TEXT DEFAULT '本科',
    min_years INTEGER DEFAULT 0,
    must TEXT DEFAULT '[]',
    nice TEXT DEFAULT '[]',
    created_at TEXT,
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS resumes (
    id TEXT PRIMARY KEY,
    name TEXT,
    text TEXT NOT NULL,
    fields TEXT DEFAULT '{}',
    status TEXT DEFAULT '已解析',
    created_at TEXT,
    updated_at TEXT
);
CREATE TABLE IF NOT EXISTS kb_docs (
    id TEXT PRIMARY KEY,
    job_id TEXT,
    title TEXT,
    text TEXT
);
CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT NOT NULL,
    resume_id TEXT NOT NULL,
    score REAL DEFAULT 0,
    output TEXT DEFAULT '{}',
    meta TEXT DEFAULT '{}',
    manual INTEGER DEFAULT 0,
    review_note TEXT DEFAULT '',
    created_at TEXT,
    updated_at TEXT,
    UNIQUE(job_id, resume_id)
);
CREATE TABLE IF NOT EXISTS score_edits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    evaluation_id INTEGER NOT NULL,
    item_index INTEGER,
    criterion TEXT,
    old_score REAL,
    new_score REAL,
    old_total REAL,
    new_total REAL,
    reason TEXT,
    operator TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT,
    actor TEXT,
    action TEXT,
    detail TEXT,
    duration_ms REAL,
    status TEXT DEFAULT 'ok'
);
"""


def add_log(conn, actor, action, detail, duration_ms=None, status="ok", ts=None):
    conn.execute(
        "INSERT INTO logs (ts, actor, action, detail, duration_ms, status) VALUES (?,?,?,?,?,?)",
        (ts or now_str(), actor, action, detail, None if duration_ms is None else round(float(duration_ms), 3), status),
    )


def load_kb_docs(conn, job_id=None):
    if job_id is None:
        rows = conn.execute("SELECT id, job_id, title, text FROM kb_docs ORDER BY (job_id IS NOT NULL), id").fetchall()
    else:
        rows = conn.execute(
            "SELECT id, job_id, title, text FROM kb_docs WHERE job_id IS NULL OR job_id = ? ORDER BY (job_id IS NULL), id",
            (job_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def parse_resume_text(text, fallback_name=None):
    parser = ResumeParserAgent()
    parsed = parser.run(text)
    fields = parsed["fields"]
    if not fields.get("name") and fallback_name:
        fields["name"] = fallback_name
    return fields, parsed["snippets"]


def missing_field_labels(fields):
    labels = {
        "name": "姓名", "degree": "学历", "major": "专业", "school": "毕业院校",
        "grad_date": "毕业时间", "years": "工作年限", "skills": "技能", "city": "期望城市",
    }
    miss = []
    for k in FIELDS:
        v = fields.get(k)
        if v in (None, "", []) or (k == "years" and v is None):
            miss.append(labels[k])
    return miss


def seed_database(conn):
    ts = now_str()
    jds = json.load(open(os.path.join(SEED_DIR, "jds.json"), encoding="utf-8"))
    resumes = json.load(open(os.path.join(SEED_DIR, "resumes.json"), encoding="utf-8"))
    kb = json.load(open(os.path.join(SEED_DIR, "kb.json"), encoding="utf-8"))

    for j in jds:
        conn.execute(
            "INSERT INTO jobs (id, title, city, text, min_degree, min_years, must, nice, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                j["id"], j["title"], j.get("city", ""), j["text"], j.get("min_degree", "本科"),
                int(j.get("min_years", 0)), json.dumps(j.get("must", []), ensure_ascii=False),
                json.dumps(j.get("nice", []), ensure_ascii=False), ts, ts,
            ),
        )
    for d in kb:
        conn.execute(
            "INSERT OR REPLACE INTO kb_docs (id, job_id, title, text) VALUES (?,?,?,?)",
            (d["id"], d.get("job_id"), d["title"], d["text"]),
        )
    for i, r in enumerate(resumes):
        fields, _ = parse_resume_text(r["text"])
        miss = missing_field_labels(fields)
        status = "已解析" if not miss else "待补全"
        t = f"2026-12-15 09:{i:02d}:00"
        conn.execute(
            "INSERT INTO resumes (id, name, text, fields, status, created_at, updated_at) VALUES (?,?,?,?,?,?,?)",
            (r["id"], fields.get("name") or r["id"], r["text"], json.dumps(fields, ensure_ascii=False), status, t, t),
        )
    add_log(conn, "系统", "初始化数据", f"载入 {len(jds)} 个示例岗位、{len(resumes)} 份简历、{len(kb)} 条知识库条目", ts=ts)

    # 预跑三条岗位流水线，让工作台与排行立即可用（不记录逐智能体日志，避免刷屏）
    jobs = [dict(r) for r in conn.execute("SELECT * FROM jobs").fetchall()]
    res_rows = [dict(r) for r in conn.execute("SELECT * FROM resumes").fetchall()]
    for job in jobs:
        t0 = perf_counter()
        scores = []
        for r in res_rows:
            eid, score = run_evaluation(conn, job, r, log_steps=False)
            scores.append((score, r["name"] or r["id"]))
        dt = (perf_counter() - t0) * 1000
        avg = sum(s for s, _ in scores) / max(1, len(scores))
        top_score, top_name = max(scores)
        add_log(
            conn, "主控 orchestrator", "批量匹配",
            f"岗位「{job['title']}」完成 {len(res_rows)} 份简历评测：平均分 {avg:.1f}，最高分 {top_score:.1f}（{top_name}）",
            duration_ms=dt,
        )
    conn.commit()


def init_database():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = get_db()
    try:
        conn.executescript(SCHEMA)
        conn.execute("PRAGMA journal_mode = WAL")
        if conn.execute("SELECT COUNT(*) AS c FROM jobs").fetchone()["c"] == 0:
            seed_database(conn)
        else:
            conn.commit()
    finally:
        conn.close()


# --------------------------------------------------------------------------
# 流水线执行与追踪
# --------------------------------------------------------------------------
def _build_pipeline(kb_docs, trace):
    pipe = MultiAgentPipeline(kb_docs)

    def wrap(agent, label, describe):
        orig = agent.run

        def wrapped(*args, **kwargs):
            t0 = perf_counter()
            try:
                res = orig(*args, **kwargs)
            except Exception as exc:  # noqa: BLE001
                trace.append({"actor": label, "action": "执行失败", "detail": str(exc), "duration_ms": (perf_counter() - t0) * 1000, "status": "error"})
                raise
            dt = (perf_counter() - t0) * 1000
            trace.append({"actor": label, "action": "完成推理", "detail": describe(res), "duration_ms": dt, "status": "ok"})
            return res

        agent.run = wrapped

    wrap(pipe.profile_agent, "岗位画像智能体",
         lambda p: f"硬性技能 {len(p['must'])} 项、加分技能 {len(p['nice'])} 项；检索岗位知识库 {len(p.get('retrieved', []))} 条")
    wrap(pipe.parser_agent, "简历解析智能体",
         lambda p: f"解析 {sum(1 for v in p['fields'].values() if v)}/8 个字段，识别技能 {len(p['fields'].get('skills') or [])} 项")
    wrap(pipe.matcher_agent, "人岗匹配智能体",
         lambda m: "逐项评分：" + "、".join(f"{it['criterion']} {it['score']:.0f} 分" for it in m["items"]))
    wrap(pipe.interview_agent, "面试提问智能体",
         lambda qs: f"按“权重 × 失分”生成 {len(qs)} 道追问，均附证据引用")
    wrap(pipe.evaluator_agent, "综合评价智能体",
         lambda o: f"加权总分 {o['score']:.2f} 分，汇总引用 {len(o['citations'])} 条")
    return pipe


def rebuild_summary(out):
    f = out.get("fields", {})
    parts = [f"{it['criterion']} {it['score']:.0f} 分（权重 {it['weight']:.2f}）" for it in out["match_items"]]
    prefix = "综合得分"
    total = out.get("score", 0)
    return f"{prefix} {total:.2f} 分；分项：" + "；".join(parts) + f"。候选人 {f.get('name')}，期望城市 {f.get('city')}。"


def run_evaluation(conn, job, resume, log_steps=True):
    """对一份简历 × 一个岗位运行多智能体 + 岗位知识库 RAG 流水线，结果落库。"""
    job = dict(job)
    resume = dict(resume)
    job["must"] = json.loads(job.get("must") or "[]")
    job["nice"] = json.loads(job.get("nice") or "[]")

    kb_docs = load_kb_docs(conn, job["id"])
    trace = []
    pipe = _build_pipeline(kb_docs, trace)
    t0 = perf_counter()
    result = pipe.run(resume["text"], job)
    out, meta = result["output"], result["meta"]
    total_ms = (perf_counter() - t0) * 1000
    # 保证每条评分项保留系统原始分，便于人工改分后对照
    for it in out["match_items"]:
        it.setdefault("system_score", it["score"])

    ts = now_str()
    with DB_LOCK:
        existing = conn.execute("SELECT id FROM evaluations WHERE job_id = ? AND resume_id = ?", (job["id"], resume["id"])).fetchone()
        if existing:
            eid = existing["id"]
            conn.execute("DELETE FROM score_edits WHERE evaluation_id = ?", (eid,))
            conn.execute(
                "UPDATE evaluations SET score = ?, output = ?, meta = ?, manual = 0, review_note = '', updated_at = ? WHERE id = ?",
                (out["score"], json.dumps(out, ensure_ascii=False), json.dumps(meta, ensure_ascii=False), ts, eid),
            )
        else:
            cur = conn.execute(
                "INSERT INTO evaluations (job_id, resume_id, score, output, meta, created_at, updated_at) VALUES (?,?,?,?,?,?,?)",
                (job["id"], resume["id"], out["score"], json.dumps(out, ensure_ascii=False), json.dumps(meta, ensure_ascii=False), ts, ts),
            )
            eid = cur.lastrowid

        if log_steps:
            skill_cnt = len(out["fields"].get("skills") or [])
            kb_used = meta.get("kb_used", [])
            rows = []
            rows.append(trace[0])
            rows.append({"actor": "工具 · search_knowledge", "action": "岗位知识库检索",
                         "detail": f"BM25 检索命中 {len(kb_used)} 条：" + ("、".join(kb_used) if kb_used else "无")})
            rows.append(trace[1])
            rows.append({"actor": "工具 · parse_resume", "action": "简历字段解析",
                         "detail": f"{resume['id']} → 8 个字段，识别技能 {skill_cnt} 项"})
            rows += trace[2:5]
            rows.append({
                "actor": "主控 orchestrator", "action": "结构化校验与重试",
                "detail": (f"首次校验{'通过' if meta['first_pass_valid'] else '未通过'}，重试 {meta['retries']} 次，"
                           f"最终{'通过' if meta['final_valid'] else '未通过'}；引用 {meta['citations_valid']}/{meta['citations_total']} 条可核验"),
                "duration_ms": None, "status": "ok" if meta["final_valid"] else "error",
            })
            rows.append({"actor": "工具 · save_result", "action": "保存评价结果",
                         "detail": f"evaluation #{eid} 写入业务库（总分 {out['score']:.2f}）"})
            for r in rows:
                add_log(conn, r["actor"], r["action"], r["detail"], r.get("duration_ms"), r.get("status", "ok"), ts)
            add_log(conn, "工具 · write_log", "写入运行日志", f"本次评测写入 {len(rows)} 条智能体/工具日志", ts=ts)
            conn.commit()
    return eid, out["score"]


# --------------------------------------------------------------------------
# 序列化与查询辅助
# --------------------------------------------------------------------------
def get_job_or_404(conn, job_id):
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if not row:
        raise ApiError("岗位不存在", 404)
    return dict(row)


def job_public(row, conn=None):
    j = dict(row)
    j["must"] = json.loads(j.get("must") or "[]")
    j["nice"] = json.loads(j.get("nice") or "[]")
    if conn is not None:
        st = conn.execute(
            "SELECT COUNT(*) AS n, COALESCE(AVG(score), 0) AS avg_score, COALESCE(MAX(score), 0) AS top_score FROM evaluations WHERE job_id = ?",
            (j["id"],),
        ).fetchone()
        j["eval_count"] = st["n"]
        j["avg_score"] = round(st["avg_score"], 1) if st["n"] else None
        j["top_score"] = round(st["top_score"], 1) if st["n"] else None
        top = conn.execute(
            "SELECT e.score, r.name FROM evaluations e JOIN resumes r ON r.id = e.resume_id WHERE e.job_id = ? ORDER BY e.score DESC, r.id ASC LIMIT 1",
            (j["id"],),
        ).fetchone()
        j["top_name"] = top["name"] if top else None
    return j


def resume_public(row, conn=None):
    r = dict(row)
    r["fields"] = json.loads(r.get("fields") or "{}")
    if conn is not None:
        r["eval_count"] = conn.execute("SELECT COUNT(*) AS n FROM evaluations WHERE resume_id = ?", (r["id"],)).fetchone()["n"]
    return r


def log_public(row):
    return dict(row)


def evaluation_detail(conn, eid):
    row = conn.execute("SELECT * FROM evaluations WHERE id = ?", (eid,)).fetchone()
    if not row:
        raise ApiError("评价记录不存在", 404)
    ev = dict(row)
    out = json.loads(ev["output"] or "{}")
    meta = json.loads(ev["meta"] or "{}")
    job_row = conn.execute("SELECT * FROM jobs WHERE id = ?", (ev["job_id"],)).fetchone()
    res_row = conn.execute("SELECT * FROM resumes WHERE id = ?", (ev["resume_id"],)).fetchone()
    edits = [dict(e) for e in conn.execute("SELECT * FROM score_edits WHERE evaluation_id = ? ORDER BY id ASC", (eid,)).fetchall()]
    kb_map = {}
    for c in out.get("citations", []):
        if c.get("source") == "kb" and c.get("id"):
            d = conn.execute("SELECT id, job_id, title, text FROM kb_docs WHERE id = ?", (c["id"],)).fetchone()
            if d:
                kb_map[d["id"]] = dict(d)
    for it in out.get("match_items", []):
        for c in it.get("citations", []):
            if c.get("source") == "kb" and c.get("id") and c["id"] not in kb_map:
                d = conn.execute("SELECT id, job_id, title, text FROM kb_docs WHERE id = ?", (c["id"],)).fetchone()
                if d:
                    kb_map[d["id"]] = dict(d)
    return {
        "evaluation": {
            "id": ev["id"], "job_id": ev["job_id"], "resume_id": ev["resume_id"], "score": ev["score"],
            "manual": bool(ev["manual"]), "review_note": ev.get("review_note") or "",
            "created_at": ev["created_at"], "updated_at": ev["updated_at"],
            "output": out, "meta": meta,
        },
        "job": job_public(job_row, conn) if job_row else None,
        "resume": {"id": res_row["id"], "name": res_row["name"], "text": res_row["text"], "fields": json.loads(res_row["fields"] or "{}")} if res_row else None,
        "edits": edits,
        "kb_map": kb_map,
    }


def ranking_for_job(conn, job_id):
    job_row = get_job_or_404(conn, job_id)
    rows = conn.execute(
        "SELECT e.*, r.name, r.fields AS rfields FROM evaluations e JOIN resumes r ON r.id = e.resume_id WHERE e.job_id = ?",
        (job_id,),
    ).fetchall()
    items = []
    valid = total = first_pass = 0
    for r in rows:
        out = json.loads(r["output"] or "{}")
        meta = json.loads(r["meta"] or "{}")
        f = json.loads(r["rfields"] or "{}")
        valid += int(meta.get("citations_valid", 0))
        total += int(meta.get("citations_total", 0))
        first_pass += int(bool(meta.get("first_pass_valid")))
        items.append({
            "id": r["id"], "resume_id": r["resume_id"], "name": f.get("name") or r["name"] or r["resume_id"],
            "degree": f.get("degree"), "school": f.get("school"), "years": f.get("years"), "city": f.get("city"),
            "score": r["score"], "manual": bool(r["manual"]), "updated_at": r["updated_at"],
            "items": [{"criterion": it["criterion"], "score": it["score"], "weight": it["weight"]} for it in out.get("match_items", [])],
            "citations_valid": meta.get("citations_valid", 0), "citations_total": meta.get("citations_total", 0),
            "first_pass_valid": bool(meta.get("first_pass_valid")), "retries": meta.get("retries", 0),
        })
    items.sort(key=lambda x: (-x["score"], x["resume_id"]))
    for i, it in enumerate(items, start=1):
        it["rank"] = i
    scores = [x["score"] for x in items]
    stats = {
        "count": len(items),
        "avg_score": round(sum(scores) / len(scores), 2) if scores else None,
        "top_score": round(max(scores), 2) if scores else None,
        "citation_rate": round(valid / total, 4) if total else None,
        "citation_valid": valid, "citation_total": total,
        "first_pass_rate": round(first_pass / len(items), 4) if items else None,
    }
    return {"job": job_public(job_row, conn), "rows": items, "stats": stats}


def export_markdown(conn, eid):
    detail = evaluation_detail(conn, eid)
    ev, job, res, out, meta, edits, kb_map = (
        detail["evaluation"], detail["job"], detail["resume"], detail["evaluation"]["output"],
        detail["evaluation"]["meta"], detail["edits"], detail["kb_map"],
    )
    f = out.get("fields", {})
    lines = []
    lines.append(f"# 候选人评价报告 · {f.get('name', '')}")
    lines.append("")
    lines.append(f"- 应聘岗位：{job['title'] if job else '-'}（{job.get('city', '')}）")
    lines.append(f"- 简历编号：{res['id'] if res else '-'}")
    lines.append(f"- 综合评价得分：**{ev['score']:.2f} / 100**" + ("（含人工复核调整）" if ev["manual"] else ""))
    lines.append(f"- 评价时间：{ev['updated_at']}")
    lines.append(f"- 证据引用：{meta.get('citations_valid', 0)}/{meta.get('citations_total', 0)} 条可核验；首次校验{'通过' if meta.get('first_pass_valid') else '未通过'}，重试 {meta.get('retries', 0)} 次")
    lines.append("")
    lines.append("## 一、候选人信息")
    lines.append("")
    lines.append("| 字段 | 内容 |")
    lines.append("|---|---|")
    label_map = [("name", "姓名"), ("degree", "学历"), ("school", "毕业院校"), ("major", "专业"),
                 ("grad_date", "毕业时间"), ("years", "工作年限（年）"), ("city", "期望城市"),
                 ("skills", "技能")]
    for k, lb in label_map:
        v = f.get(k)
        if isinstance(v, list):
            v = "、".join(v)
        lines.append(f"| {lb} | {v if v not in (None, '') else '-'} |")
    lines.append("")
    lines.append("## 二、评价综述")
    lines.append("")
    lines.append(out.get("summary", ""))
    lines.append("")
    lines.append("## 三、分项评分与证据")
    lines.append("")
    lines.append("| 评分维度 | 权重 | 系统分 | 当前分 | 评分理由 |")
    lines.append("|---|---|---|---|---|")
    for it in out.get("match_items", []):
        lines.append(f"| {it['criterion']} | {it['weight']:.2f} | {it.get('system_score', it['score']):.0f} | {it['score']:.0f} | {it['rationale']} |")
    lines.append("")
    for idx, it in enumerate(out.get("match_items", []), start=1):
        lines.append(f"### {idx}. {it['criterion']}（{it['score']:.0f} 分，权重 {it['weight']:.2f}）")
        lines.append("")
        lines.append(it["rationale"])
        lines.append("")
        for c in it.get("citations", []):
            if c["source"] == "resume":
                quote = str(c.get("quote", "")).replace("\n", " / ")
                lines.append(f"- 简历原文：“{quote}”")
            else:
                doc = kb_map.get(c.get("id"), {})
                lines.append(f"- 知识库 `{c.get('id')}`《{doc.get('title', '')}》：{doc.get('text', '')}")
        lines.append("")
    lines.append("## 四、面试追问题")
    lines.append("")
    if out.get("interview_questions"):
        for i, q in enumerate(out["interview_questions"], start=1):
            lines.append(f"{i}. {q['question']}")
            for c in q.get("citations", []):
                if c["source"] == "kb":
                    doc = kb_map.get(c.get("id"), {})
                    lines.append(f"   - 依据：知识库 `{c.get('id')}`《{doc.get('title', '')}》")
                else:
                    lines.append(f"   - 依据：简历原文“{str(c.get('quote', '')).replace(chr(10), ' / ')}”")
    else:
        lines.append("（无）")
    lines.append("")
    lines.append("## 五、人工复核记录")
    lines.append("")
    note = ev.get("review_note") or ""
    lines.append(f"- 复核意见：{note if note else '（未填写）'}")
    if edits:
        lines.append("")
        lines.append("| 时间 | 评分项 | 原分 | 新分 | 总分变化 | 修改理由 | 操作人 |")
        lines.append("|---|---|---|---|---|---|---|")
        for e in edits:
            lines.append(f"| {e['created_at']} | {e['criterion']} | {e['old_score']:.0f} | {e['new_score']:.0f} | {e['old_total']:.2f} → {e['new_total']:.2f} | {e['reason']} | {e['operator']} |")
    else:
        lines.append("- 评分修改记录：无")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("说明：本报告由智能招聘辅助系统本地离线引擎（多智能体 + BM25 岗位知识库检索）生成，未调用在线大模型；每条评分均可追溯至简历原文与知识库条目，人工复核修改均留有记录。")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# 业务操作
# --------------------------------------------------------------------------
def create_job(conn, payload):
    text = (payload.get("text") or "").strip()
    if len(text) < 10:
        raise ApiError("请粘贴完整的岗位说明（至少 10 个字）")
    auto = extract_job_profile(text, payload.get("title"))
    title = (payload.get("title") or auto["title"]).strip() or auto["title"]
    if len(title) > 40:
        title = title[:40]
    city = (payload.get("city") if payload.get("city") is not None else auto["city"]).strip()
    min_degree = payload.get("min_degree") or auto["min_degree"]
    if min_degree not in DEGREE_OPTIONS:
        min_degree = auto["min_degree"]
    try:
        min_years = int(payload.get("min_years", auto["min_years"]) if payload.get("min_years") is not None else auto["min_years"])
    except (TypeError, ValueError):
        raise ApiError("最低工作年限须为整数")
    if not (0 <= min_years <= 30):
        raise ApiError("最低工作年限应在 0～30 之间")
    must = payload.get("must") if isinstance(payload.get("must"), list) else auto["must"]
    nice = payload.get("nice") if isinstance(payload.get("nice"), list) else auto["nice"]
    must = [str(s).strip() for s in must if str(s).strip()]
    nice = [str(s).strip() for s in nice if str(s).strip() and str(s).strip() not in must]
    if not must:
        raise ApiError("硬性技能至少填写 1 项（可先点击“智能解析画像”）")

    job_id = "job-" + uuid.uuid4().hex[:6]
    ts = now_str()
    profile = {"title": title, "city": city, "min_degree": min_degree, "min_years": min_years, "must": must, "nice": nice}
    with DB_LOCK:
        conn.execute(
            "INSERT INTO jobs (id, title, city, text, min_degree, min_years, must, nice, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (job_id, title, city, text, min_degree, min_years, json.dumps(must, ensure_ascii=False), json.dumps(nice, ensure_ascii=False), ts, ts),
        )
        for d in build_rubric_docs(job_id, profile):
            conn.execute("INSERT OR REPLACE INTO kb_docs (id, job_id, title, text) VALUES (?,?,?,?)",
                         (d["id"], d["job_id"], d["title"], d["text"]))
        add_log(conn, "系统", "新建岗位",
                f"岗位「{title}」已创建（硬性技能 {len(must)} 项、加分技能 {len(nice)} 项），并生成 4 条岗位评分标准写入知识库")
        conn.commit()
        job = get_job_or_404(conn, job_id)
        return {"job": job_public(job, conn), "kb_docs": build_rubric_docs(job_id, profile)}


def update_job(conn, job_id, payload):
    row = get_job_or_404(conn, job_id)
    old = job_public(row, conn)
    text = (payload.get("text") or old["text"]).strip()
    if len(text) < 10:
        raise ApiError("岗位说明至少 10 个字")
    auto = extract_job_profile(text)
    title = (payload.get("title") if payload.get("title") is not None else old["title"]).strip()[:40] or auto["title"]
    city = (payload.get("city") if payload.get("city") is not None else old["city"]).strip()
    min_degree = payload.get("min_degree") or old["min_degree"]
    if min_degree not in DEGREE_OPTIONS:
        raise ApiError("学历门槛不合法")
    try:
        min_years = int(payload.get("min_years", old["min_years"]))
    except (TypeError, ValueError):
        raise ApiError("最低工作年限须为整数")
    must = payload.get("must") if isinstance(payload.get("must"), list) else old["must"]
    nice = payload.get("nice") if isinstance(payload.get("nice"), list) else old["nice"]
    must = [str(s).strip() for s in must if str(s).strip()]
    nice = [str(s).strip() for s in nice if str(s).strip() and str(s).strip() not in must]
    if not must:
        raise ApiError("硬性技能至少填写 1 项")
    ts = now_str()
    profile = {"title": title, "city": city, "min_degree": min_degree, "min_years": min_years, "must": must, "nice": nice}
    with DB_LOCK:
        ev_count = conn.execute("SELECT COUNT(*) AS n FROM evaluations WHERE job_id = ?", (job_id,)).fetchone()["n"]
        conn.execute(
            "UPDATE jobs SET title=?, city=?, text=?, min_degree=?, min_years=?, must=?, nice=?, updated_at=? WHERE id=?",
            (title, city, text, min_degree, min_years, json.dumps(must, ensure_ascii=False), json.dumps(nice, ensure_ascii=False), ts, job_id),
        )
        conn.execute("DELETE FROM score_edits WHERE evaluation_id IN (SELECT id FROM evaluations WHERE job_id = ?)", (job_id,))
        conn.execute("DELETE FROM evaluations WHERE job_id = ?", (job_id,))
        conn.execute("DELETE FROM kb_docs WHERE job_id = ?", (job_id,))
        for d in build_rubric_docs(job_id, profile):
            conn.execute("INSERT OR REPLACE INTO kb_docs (id, job_id, title, text) VALUES (?,?,?,?)",
                         (d["id"], d["job_id"], d["title"], d["text"]))
        add_log(conn, "系统", "更新岗位",
                f"岗位「{title}」画像已更新，重新生成 4 条评分标准" + (f"；原有 {ev_count} 条评测结果已清空，需重新匹配" if ev_count else ""))
        conn.commit()
        job = get_job_or_404(conn, job_id)
        return {"job": job_public(job, conn), "cleared_evaluations": ev_count}


def delete_job(conn, job_id):
    row = get_job_or_404(conn, job_id)
    title = row["title"]
    with DB_LOCK:
        n = conn.execute("SELECT COUNT(*) AS n FROM evaluations WHERE job_id = ?", (job_id,)).fetchone()["n"]
        conn.execute("DELETE FROM score_edits WHERE evaluation_id IN (SELECT id FROM evaluations WHERE job_id = ?)", (job_id,))
        conn.execute("DELETE FROM evaluations WHERE job_id = ?", (job_id,))
        conn.execute("DELETE FROM kb_docs WHERE job_id = ?", (job_id,))
        conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        add_log(conn, "系统", "删除岗位", f"岗位「{title}」及其 {n} 条评测结果、4 条岗位评分标准已删除")
        conn.commit()


def create_resume(conn, text, fallback_name=None):
    text = (text or "").strip()
    if len(text) < 15:
        raise ApiError("简历文本过短（至少 15 个字），请粘贴完整简历")
    fields, _ = parse_resume_text(text, fallback_name)
    miss = missing_field_labels(fields)
    status = "已解析" if not miss else "待补全"
    rid = "r-" + uuid.uuid4().hex[:6]
    ts = now_str()
    with DB_LOCK:
        conn.execute(
            "INSERT INTO resumes (id, name, text, fields, status, created_at, updated_at) VALUES (?,?,?,?,?,?,?)",
            (rid, fields.get("name") or fallback_name or "未命名候选人", text, json.dumps(fields, ensure_ascii=False), status, ts, ts),
        )
        miss_txt = ("未识别字段：" + "、".join(miss)) if miss else "8 个字段全部识别"
        add_log(conn, "工具 · parse_resume", "新增并解析简历",
                f"{rid}（{fields.get('name') or fallback_name or '未命名'}）：{miss_txt}，技能 {len(fields.get('skills') or [])} 项")
        conn.commit()
        row = conn.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
        return {"resume": resume_public(row, conn), "warnings": [f"未识别字段：{'、'.join(miss)}"] if miss else []}


def update_resume(conn, rid, payload):
    row = conn.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
    if not row:
        raise ApiError("简历不存在", 404)
    text = (payload.get("text") or row["text"]).strip()
    if len(text) < 15:
        raise ApiError("简历文本过短（至少 15 个字）")
    fields, _ = parse_resume_text(text)
    miss = missing_field_labels(fields)
    status = "已解析" if not miss else "待补全"
    ts = now_str()
    with DB_LOCK:
        n = conn.execute("SELECT COUNT(*) AS n FROM evaluations WHERE resume_id = ?", (rid,)).fetchone()["n"]
        conn.execute("DELETE FROM score_edits WHERE evaluation_id IN (SELECT id FROM evaluations WHERE resume_id = ?)", (rid,))
        conn.execute("DELETE FROM evaluations WHERE resume_id = ?", (rid,))
        conn.execute(
            "UPDATE resumes SET name=?, text=?, fields=?, status=?, updated_at=? WHERE id=?",
            (fields.get("name") or row["name"] or "未命名候选人", text, json.dumps(fields, ensure_ascii=False), status, ts, rid),
        )
        add_log(conn, "工具 · parse_resume", "更新并重新解析简历",
                f"{rid}（{fields.get('name') or row['name']}）：" + ("未识别字段：" + "、".join(miss) if miss else "8 个字段全部识别")
                + (f"；原有 {n} 条评测结果已清空" if n else ""))
        conn.commit()
        out = conn.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
        return {"resume": resume_public(out, conn), "warnings": [f"未识别字段：{'、'.join(miss)}"] if miss else [], "cleared_evaluations": n}


def delete_resume(conn, rid):
    row = conn.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
    if not row:
        raise ApiError("简历不存在", 404)
    with DB_LOCK:
        n = conn.execute("SELECT COUNT(*) AS n FROM evaluations WHERE resume_id = ?", (rid,)).fetchone()["n"]
        conn.execute("DELETE FROM score_edits WHERE evaluation_id IN (SELECT id FROM evaluations WHERE resume_id = ?)", (rid,))
        conn.execute("DELETE FROM evaluations WHERE resume_id = ?", (rid,))
        conn.execute("DELETE FROM resumes WHERE id = ?", (rid,))
        add_log(conn, "系统", "删除简历", f"简历 {rid}（{row['name']}）及其 {n} 条评测结果已删除")
        conn.commit()


def _docx_text(raw_bytes):
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw_bytes))
        xml = zf.read("word/document.xml").decode("utf-8", errors="ignore")
    except Exception:
        raise ApiError("无法解析该 .docx 文件，请确认文件未损坏")
    xml = re.sub(r"<w:tab[^>]*/>", "\t", xml)
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
    parts = re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml)
    # 按段落重组：直接在去标签文本上还原换行
    plain = re.sub(r"<[^>]+>", "", xml)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in plain.splitlines()]
    text = "\n".join(ln for ln in lines if ln)
    if not text and parts:
        text = "\n".join(parts)
    if not text.strip():
        raise ApiError("该 Word 文档中没有可读取的文字内容")
    return text


def import_resume_file(conn, payload):
    filename = (payload.get("filename") or "").strip()
    b64 = payload.get("content_base64") or ""
    if not b64:
        raise ApiError("缺少文件内容")
    try:
        raw = base64.b64decode(b64)
    except Exception:
        raise ApiError("文件内容编码错误")
    if len(raw) > 2 * 1024 * 1024:
        raise ApiError("文件过大（上限 2 MB）")
    lower = filename.lower()
    if lower.endswith(".docx"):
        text = _docx_text(raw)
    elif lower.endswith((".txt", ".md", ".markdown")):
        text = None
        for enc in ("utf-8-sig", "utf-8", "gb18030"):
            try:
                text = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            raise ApiError("文本编码无法识别，请另存为 UTF-8 后再上传")
    else:
        raise ApiError("仅支持 .txt、.md、.docx 文件；PDF 请复制文字后粘贴")
    return create_resume(conn, text)


# --------------------------------------------------------------------------
# HTTP 处理
# --------------------------------------------------------------------------
MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".ico": "image/x-icon",
    ".json": "application/json; charset=utf-8",
}


class Handler(BaseHTTPRequestHandler):
    server_version = "RecruitAssistant/1.2"

    # ---- 基础响应 ----
    def _send_json(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_bytes(self, data, ctype, status=200, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0:
            return {}
        if length > 8 * 1024 * 1024:
            raise ApiError("请求体过大", 413)
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            raise ApiError("请求体不是合法的 JSON")
        if not isinstance(data, dict):
            raise ApiError("请求体应为 JSON 对象")
        return data

    def log_message(self, fmt, *args):  # 静默访问日志，仅错误输出
        if args and str(args[0]).startswith(("4", "5")):
            sys.stderr.write("[%s] %s\n" % (now_str(), fmt % args))

    # ---- 路由 ----
    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_PATCH(self):
        self._dispatch("PATCH")

    def do_DELETE(self):
        self._dispatch("DELETE")

    def _dispatch(self, method):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api" or path.startswith("/api/"):
                self._handle_api(method, path, parse_qs(parsed.query))
            elif method == "GET":
                self._serve_static(path)
            else:
                raise ApiError("不支持的请求", 405)
        except ApiError as exc:
            self._send_json({"error": exc.message}, exc.status)
        except BrokenPipeError:
            pass
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            try:
                self._send_json({"error": f"服务器内部错误：{exc}"}, 500)
            except Exception:
                pass

    def _serve_static(self, path):
        rel = unquote(path.lstrip("/")) or "index.html"
        if rel.startswith("static/"):
            rel = rel[len("static/"):]
        full = os.path.normpath(os.path.join(WEB_DIR, rel))
        if not (full == WEB_DIR or full.startswith(WEB_DIR + os.sep)) or not os.path.isfile(full):
            # 前端为单页应用，未知非资源路径回退到 index.html
            if "." not in os.path.basename(rel):
                full = os.path.join(WEB_DIR, "index.html")
            else:
                self._send_json({"error": "Not Found"}, 404)
                return
        with open(full, "rb") as fh:
            data = fh.read()
        ext = os.path.splitext(full)[1].lower()
        self._send_bytes(data, MIME.get(ext, "application/octet-stream"), extra_headers={"Cache-Control": "no-cache"})

    def _handle_api(self, method, path, query):
        conn = get_db()
        try:
            parts = [p for p in path.split("/") if p]
            # /api/...
            assert parts[0] == "api"
            sub = parts[1:]

            if method == "GET" and sub == ["health"]:
                return self._send_json({"status": "ok", "engine": "offline-multi-agent-bm25", "uptime_s": round(time.time() - T0, 1)})

            if method == "GET" and sub == ["dashboard"]:
                return self._send_json(self.api_dashboard(conn))

            if sub == ["jobs"] and method == "GET":
                rows = conn.execute("SELECT * FROM jobs ORDER BY created_at ASC, id ASC").fetchall()
                return self._send_json({"jobs": [job_public(r, conn) for r in rows]})
            if sub == ["jobs"] and method == "POST":
                return self._send_json(create_job(conn, self._read_json()), 201)
            if sub == ["jobs", "extract"] and method == "POST":
                payload = self._read_json()
                return self._send_json({"profile": extract_job_profile(payload.get("text") or "")})
            if len(sub) == 2 and sub[0] == "jobs":
                if method == "GET":
                    job = job_public(get_job_or_404(conn, sub[1]), conn)
                    docs = [dict(d) for d in conn.execute("SELECT id, job_id, title, text FROM kb_docs WHERE job_id = ? ORDER BY id", (sub[1],)).fetchall()]
                    return self._send_json({"job": job, "kb_docs": docs})
                if method == "PUT":
                    return self._send_json(update_job(conn, sub[1], self._read_json()))
                if method == "DELETE":
                    delete_job(conn, sub[1])
                    return self._send_json({"ok": True})

            if sub == ["resumes"] and method == "GET":
                rows = conn.execute(
                    "SELECT * FROM resumes ORDER BY CASE WHEN id LIKE 'c%' THEN 1 ELSE 0 END, id ASC"
                ).fetchall()
                q = (query.get("q") or [""])[0].strip().lower()
                items = []
                for r in rows:
                    item = resume_public(r, conn)
                    if q:
                        hay = json.dumps(item["fields"], ensure_ascii=False).lower() + " " + (item["name"] or "").lower()
                        if q not in hay:
                            continue
                    items.append(item)
                return self._send_json({"resumes": items})
            if sub == ["resumes"] and method == "POST":
                payload = self._read_json()
                return self._send_json(create_resume(conn, payload.get("text") or "", payload.get("name")), 201)
            if sub == ["resumes", "import"] and method == "POST":
                return self._send_json(import_resume_file(conn, self._read_json()), 201)
            if len(sub) == 2 and sub[0] == "resumes":
                rid = sub[1]
                if method == "GET":
                    row = conn.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
                    if not row:
                        raise ApiError("简历不存在", 404)
                    return self._send_json({"resume": resume_public(row, conn)})
                if method == "PUT":
                    return self._send_json(update_resume(conn, rid, self._read_json()))
                if method == "DELETE":
                    delete_resume(conn, rid)
                    return self._send_json({"ok": True})

            if sub == ["match"] and method == "POST":
                payload = self._read_json()
                job_id = payload.get("job_id")
                if not job_id:
                    raise ApiError("请选择岗位")
                job = get_job_or_404(conn, job_id)
                resume_ids = payload.get("resume_ids")
                if resume_ids:
                    rows = []
                    for rid in resume_ids:
                        r = conn.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
                        if r:
                            rows.append(dict(r))
                    if not rows:
                        raise ApiError("所选简历不存在")
                else:
                    rows = [dict(r) for r in conn.execute("SELECT * FROM resumes ORDER BY id").fetchall()]
                if not rows:
                    raise ApiError("简历库为空，请先添加简历")
                t0 = perf_counter()
                for r in rows:
                    run_evaluation(conn, job, r, log_steps=True)
                dt = (perf_counter() - t0) * 1000
                add_log(conn, "主控 orchestrator", "批量匹配",
                        f"岗位「{job['title']}」完成 {len(rows)} 份简历评测（含逐智能体日志）", duration_ms=dt)
                conn.commit()
                data = ranking_for_job(conn, job_id)
                data["ran"] = len(rows)
                data["elapsed_ms"] = round(dt, 2)
                return self._send_json(data)

            if sub == ["ranking"] and method == "GET":
                job_id = (query.get("job_id") or [""])[0]
                if not job_id:
                    raise ApiError("缺少 job_id")
                return self._send_json(ranking_for_job(conn, job_id))

            if sub == ["evaluations"] and method == "GET":
                job_id = (query.get("job_id") or [None])[0]
                if job_id:
                    return self._send_json(ranking_for_job(conn, job_id))
                rows = conn.execute("SELECT id FROM evaluations ORDER BY updated_at DESC, id DESC").fetchall()
                return self._send_json({"ids": [r["id"] for r in rows]})
            if len(sub) >= 2 and sub[0] == "evaluations":
                eid = int(sub[1]) if sub[1].isdigit() else None
                if eid is None:
                    raise ApiError("评价编号不合法")
                if len(sub) == 2:
                    if method == "GET":
                        return self._send_json(evaluation_detail(conn, eid))
                    if method == "PATCH":
                        payload = self._read_json()
                        if "review_note" not in payload:
                            raise ApiError("缺少复核意见字段")
                        note = str(payload.get("review_note") or "").strip()[:1000]
                        row = conn.execute("SELECT * FROM evaluations WHERE id = ?", (eid,)).fetchone()
                        if not row:
                            raise ApiError("评价记录不存在", 404)
                        with DB_LOCK:
                            conn.execute("UPDATE evaluations SET review_note = ?, updated_at = ? WHERE id = ?", (note, now_str(), eid))
                            add_log(conn, "人工复核", "填写复核意见",
                                    f"评价 #{eid}（{row['resume_id']}）：" + (note[:60] + ("…" if len(note) > 60 else "") if note else "清空复核意见"))
                            conn.commit()
                        return self._send_json(evaluation_detail(conn, eid))
                if len(sub) == 3 and sub[2] == "export" and method == "GET":
                    fmt = (query.get("format") or ["md"])[0]
                    if fmt != "md":
                        raise ApiError("仅支持导出 Markdown")
                    md = export_markdown(conn, eid)
                    data = md.encode("utf-8")
                    name = f"evaluation-{eid}.md"
                    return self._send_bytes(data, "text/markdown; charset=utf-8", extra_headers={
                        "Content-Disposition": f"attachment; filename=\"{name}\"",
                        "Cache-Control": "no-store",
                    })
                if len(sub) == 4 and sub[2] == "items" and method == "PATCH":
                    return self._send_json(self.patch_score(conn, eid, sub[3], self._read_json()))

            if sub == ["kb"] and method == "GET":
                q = (query.get("q") or [""])[0].strip()
                job_id = (query.get("job_id") or [""])[0] or None
                docs = load_kb_docs(conn, job_id)
                job_names = {r["id"]: r["title"] for r in conn.execute("SELECT id, title FROM jobs").fetchall()}
                if q:
                    retriever = BM25(docs)
                    hits = retriever.search(q, top_k=12)
                    out = []
                    for score, d in hits:
                        item = dict(d)
                        item["kind"] = "通用知识" if not d["job_id"] else "岗位评分标准"
                        item["job_title"] = job_names.get(d["job_id"]) if d["job_id"] else None
                        item["score"] = round(score, 3)
                        out.append(item)
                else:
                    out = []
                    for d in docs:
                        item = dict(d)
                        item["kind"] = "通用知识" if not d["job_id"] else "岗位评分标准"
                        item["job_title"] = job_names.get(d["job_id"]) if d["job_id"] else None
                        item["score"] = None
                        out.append(item)
                return self._send_json({"docs": out, "total": len(out), "query": q, "available": len(docs)})

            if sub == ["logs"] and method == "GET":
                limit = min(300, max(1, int((query.get("limit") or ["120"])[0])))
                group = (query.get("group") or [""])[0]
                where, args = "", []
                if group == "agent":
                    where = "WHERE actor LIKE '%智能体' OR actor LIKE '主控%'"
                elif group == "tool":
                    where = "WHERE actor LIKE '工具%'"
                elif group == "human":
                    where = "WHERE actor = '人工复核'"
                elif group == "system":
                    where = "WHERE actor = '系统'"
                total = conn.execute(f"SELECT COUNT(*) AS n FROM logs {where}").fetchone()["n"]
                rows = conn.execute(f"SELECT * FROM logs {where} ORDER BY id DESC LIMIT ?", (*args, limit)).fetchall()
                return self._send_json({"logs": [log_public(r) for r in rows], "total": total})

            raise ApiError("接口不存在", 404)
        finally:
            conn.close()

    def api_dashboard(self, conn):
        jobs = [job_public(r, conn) for r in conn.execute("SELECT * FROM jobs ORDER BY created_at ASC, id ASC").fetchall()]
        resumes_n = conn.execute("SELECT COUNT(*) AS n FROM resumes").fetchone()["n"]
        evals = conn.execute("SELECT score, meta, manual FROM evaluations").fetchall()
        n = len(evals)
        valid = total = first_pass = 0
        for e in evals:
            m = json.loads(e["meta"] or "{}")
            valid += int(m.get("citations_valid", 0))
            total += int(m.get("citations_total", 0))
            first_pass += int(bool(m.get("first_pass_valid")))
        edits_n = conn.execute("SELECT COUNT(*) AS n FROM score_edits").fetchone()["n"]
        complete_edits = conn.execute(
            "SELECT COUNT(*) AS n FROM score_edits WHERE reason IS NOT NULL AND TRIM(reason) != '' AND operator IS NOT NULL AND TRIM(operator) != '' AND created_at IS NOT NULL"
        ).fetchone()["n"]
        recent = conn.execute(
            "SELECT e.id, e.job_id, e.resume_id, e.score, e.manual, e.updated_at, j.title AS job_title, r.name AS name "
            "FROM evaluations e LEFT JOIN jobs j ON j.id = e.job_id LEFT JOIN resumes r ON r.id = e.resume_id "
            "ORDER BY e.updated_at DESC, e.id DESC LIMIT 6"
        ).fetchall()
        logs = conn.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 7").fetchall()
        return {
            "stats": {
                "jobs": len(jobs),
                "resumes": resumes_n,
                "evaluations": n,
                "avg_score": round(sum(e["score"] for e in evals) / n, 1) if n else None,
                "manual_evals": sum(1 for e in evals if e["manual"]),
                "citation_rate": round(valid / total, 4) if total else None,
                "citation_valid": valid, "citation_total": total,
                "first_pass_rate": round(first_pass / n, 4) if n else None,
                "first_pass_valid": first_pass,
                "kb_docs": conn.execute("SELECT COUNT(*) AS n FROM kb_docs").fetchone()["n"],
                "score_edits": edits_n,
                "edit_completeness": round(complete_edits / edits_n, 4) if edits_n else 1.0,
            },
            "jobs": jobs,
            "recent": [dict(r) for r in recent],
            "logs": [dict(r) for r in logs],
            "engine": {"mode": "离线引擎", "retrieval": "BM25 字符二元组检索", "agents": 5, "llm": "未接入在线大模型"},
        }

    def patch_score(self, conn, eid, idx_str, payload):
        try:
            idx = int(idx_str)
        except ValueError:
            raise ApiError("分项编号不合法")
        try:
            new_score = float(payload.get("score"))
        except (TypeError, ValueError):
            raise ApiError("新分数须为 0～100 的数字")
        if not (0 <= new_score <= 100):
            raise ApiError("新分数应在 0～100 之间")
        new_score = round(new_score, 2)
        reason = str(payload.get("reason") or "").strip()
        operator = str(payload.get("operator") or "").strip() or "招聘专员"
        if len(reason) < 2:
            raise ApiError("请填写修改理由（至少 2 个字），以便形成完整的修改记录")
        if len(reason) > 200:
            raise ApiError("修改理由过长（最多 200 字）")

        with DB_LOCK:
            row = conn.execute("SELECT * FROM evaluations WHERE id = ?", (eid,)).fetchone()
            if not row:
                raise ApiError("评价记录不存在", 404)
            out = json.loads(row["output"])
            items = out.get("match_items", [])
            if not (0 <= idx < len(items)):
                raise ApiError("评分项不存在", 404)
            item = items[idx]
            old_score = float(item["score"])
            old_total = float(out["score"])
            if abs(new_score - old_score) < 0.005:
                raise ApiError("新分数与当前分数相同，未产生修改")
            item.setdefault("system_score", item["score"])
            item["score"] = new_score
            item["manual_adjusted"] = True
            weights = {it["criterion"]: it["weight"] for it in items}
            wsum = sum(weights.values()) or 1.0
            new_total = round(sum(it["weight"] * it["score"] for it in items) / wsum, 2)
            out["score"] = new_total
            out["summary"] = rebuild_summary(out)
            ts = now_str()
            conn.execute(
                "UPDATE evaluations SET score = ?, output = ?, manual = 1, updated_at = ? WHERE id = ?",
                (new_total, json.dumps(out, ensure_ascii=False), ts, eid),
            )
            conn.execute(
                "INSERT INTO score_edits (evaluation_id, item_index, criterion, old_score, new_score, old_total, new_total, reason, operator, created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                (eid, idx, item["criterion"], old_score, new_score, old_total, new_total, reason, operator, ts),
            )
            add_log(
                conn, "人工复核", "修改评分",
                f"评价 #{eid}（{row['resume_id']}）{item['criterion']}：{old_score:.0f} → {new_score:.0f} 分，总分 {old_total:.2f} → {new_total:.2f}；理由：{reason}",
            )
            conn.commit()
            detail = evaluation_detail(conn, eid)
            detail["edit_id"] = conn.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
            return detail


def main():
    init_database()
    port = PORT
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    server = ThreadingHTTPServer((HOST, port), Handler)
    server.daemon_threads = True
    print(f"智能招聘辅助系统已启动：http://localhost:{port}/  （数据库：{DB_PATH}）")
    print("按 Ctrl+C 停止服务")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
