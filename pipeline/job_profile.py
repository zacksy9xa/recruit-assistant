# -*- coding: utf-8 -*-
"""岗位画像抽取与岗位知识库评分标准生成。

用于交互式系统：用户粘贴任意岗位说明（JD）后，自动抽取岗位名称、城市、学历与年限门槛、
硬性技能与加分技能，并生成 4 条岗位专属评分标准写入知识库（格式与 data/kb.json 一致）。
"""
import re

from .common import DEGREE_RANK, normalize_degree, skills_in_text

DEGREE_WORDS = r"(博士|硕士|研究生|本科|大专|专科)"
CITY_WORDS = (
    "北京|上海|广州|深圳|杭州|成都|南京|武汉|西安|苏州|重庆|天津|长沙|郑州|厦门|青岛|"
    "大连|宁波|无锡|合肥|福州|济南|东莞|佛山|珠海|昆明|贵阳|南昌|太原|石家庄|沈阳|长春|哈尔滨"
)
_RUBRIC_WEIGHTS = {"must": 0.55, "nice": 0.20, "exp": 0.15, "edu": 0.10}


def _clean_token(tok, found):
    tok = tok.strip().strip("。.；;，,、：:（）()【】[] \"'“”")
    tok = re.sub(r"^(?:有|如|或|和|及|与|并|且|能够|能|可|对|使用|熟练掌握|熟练掌握使用)\s*", "", tok)
    if not tok or len(tok) < 2 or len(tok) > 18:
        return None
    if re.search(r"(年以上|学历|专业|经验|能力|优先|加分|岗位|负责|工作内容|相关专业|优先考虑)", tok):
        return None
    # 与技能词典已命中的词重复或互为子串时丢弃，避免“微服务架构”与“微服务”重复
    for s in found:
        if s.lower() == tok.lower() or s.lower() in tok.lower() or tok.lower() in s.lower():
            return None
    # 中英混排且带空格的长短语多为句子碎片
    if " " in tok and re.search(r"[\u4e00-\u9fa5]", tok):
        return None
    return tok


def extract_job_profile(text, fallback_title=None):
    """从任意 JD 文本抽取岗位画像（规则版，供表单预填与人工微调）。"""
    text = (text or "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    # 岗位名称
    title = None
    m = re.search(r"(?:岗位名称|职位名称|岗位|职位)[：:]\s*([^\n]+)", text)
    if m:
        title = m.group(1).strip().lstrip("#").strip()[:40]
    elif lines:
        first = re.sub(r"^[#*\-\s\d.、]+", "", lines[0]).strip()
        first = re.sub(r"^(?:招聘|诚聘|急聘|高薪招聘|岗位招聘)[：:\s]*", "", first).strip()
        if 1 < len(first) <= 28 and not re.search(r"(岗位职责|任职要求|工作内容|职位描述|职位职责)", first):
            title = first
    title = title or fallback_title or "未命名岗位"

    # 工作城市
    city = ""
    m = re.search(r"(?:工作地点|工作城市|办公地点|地点|城市)[：:]\s*([^\s，,；;|/]+)", text)
    if m:
        city = m.group(1)
    else:
        m = re.search(CITY_WORDS, text)
        if m:
            city = m.group(0)

    # 学历门槛
    min_degree = "本科"
    m = re.search(DEGREE_WORDS + r"(?:及以上|以上|或以上)", text)
    if not m:
        m = re.search(DEGREE_WORDS, text)
    if m:
        min_degree = normalize_degree(m.group(1)) or "本科"

    # 工作年限门槛
    min_years = 0
    m = re.search(r"(\d+)\s*年(?:以上|及以上)?(?:的)?(?:相关)?(?:工作)?经验", text)
    if not m:
        m = re.search(r"(?:工作经验|工作年限)[：:]\s*(\d+)\s*年", text)
    if m:
        min_years = min(int(m.group(1)), 30)

    # 技能：优先用词典命中；带“熟悉/掌握/精通/了解”的行再切分补充词典外技能
    must, nice = [], []

    def add(lst, s):
        if s and s not in lst:
            lst.append(s)

    for raw in re.split(r"[\n；;]", text):
        line = raw.strip()
        if not line:
            continue
        found = skills_in_text(line)
        extras = []
        for mm in re.finditer(r"(?:熟悉|掌握|精通|了解|具备|会使用|使用过)\s*([^，,。；;\n]+)", line):
            seg = re.sub(r"等.*$", "", mm.group(1))
            for tok in re.split(r"[、,，/]|\s+(?:和|及|与|以及)\s+", seg):
                tok = _clean_token(tok, found)
                if tok and tok not in extras and tok not in found:
                    extras.append(tok)
        allskills = []
        for s in found + extras:
            if s not in allskills:
                allskills.append(s)
        if not allskills:
            continue
        is_nice = ("优先" in line or "加分" in line or "为佳" in line or "更佳" in line)
        target = nice if is_nice else must
        for s in allskills:
            add(target, s)

    if not must and nice:
        must, nice = list(nice), []
    # 去除同时出现在两边的技能（硬性优先）
    nice = [s for s in nice if s not in must]

    return {
        "title": title,
        "city": city,
        "min_degree": min_degree if min_degree in DEGREE_RANK else "本科",
        "min_years": min_years,
        "must": must,
        "nice": nice,
    }


def build_rubric_docs(job_id, profile):
    """按岗位画像生成 4 条岗位知识库评分标准（字段与 data/kb.json 保持一致）。"""
    title = profile["title"]
    must = profile.get("must") or []
    nice = profile.get("nice") or []
    years = int(profile.get("min_years") or 0)
    degree = profile.get("min_degree") or "本科"
    must_text = "、".join(must) if must else "（未设置）"
    nice_text = "、".join(nice) if nice else "（未设置）"
    docs = [
        {
            "id": f"kb-{job_id}-must",
            "job_id": job_id,
            "title": f"{title}·硬性技能评分标准",
            "text": (
                f"岗位：{title}。硬性技能要求：{must_text}，共 {len(must)} 项。评分规则：硬性技能覆盖率为命中项数除以 "
                f"{max(1, len(must))}，满分为 100 分；该维度在综合评分中的权重为 {_RUBRIC_WEIGHTS['must']:.2f}，是决定推荐与否的首要依据。"
            ),
        },
        {
            "id": f"kb-{job_id}-nice",
            "job_id": job_id,
            "title": f"{title}·加分项评分标准",
            "text": (
                f"岗位：{title}。加分技能：{nice_text}，共 {len(nice)} 项。评分规则：加分技能覆盖率为命中项数除以 "
                f"{max(1, len(nice))}，满分 100 分；该维度权重为 {_RUBRIC_WEIGHTS['nice']:.2f}，用于在硬性技能相近的候选人之间区分优劣。"
            ),
        },
        {
            "id": f"kb-{job_id}-exp",
            "job_id": job_id,
            "title": f"{title}·工作经验评分标准",
            "text": (
                f"岗位：{title}。最低工作经验要求为 {years} 年。评分规则：工作年限得分 = min(年限 / ({years} + 3), 1) × 100，"
                f"即年限越接近 {years + 3} 年得分越高，超过后不再增加；该维度权重为 {_RUBRIC_WEIGHTS['exp']:.2f}。"
            ),
        },
        {
            "id": f"kb-{job_id}-edu",
            "job_id": job_id,
            "title": f"{title}·学历门槛评分标准",
            "text": (
                f"岗位：{title}。学历要求为{degree}及以上。评分规则：达到或超过门槛记 100 分，低于门槛记 40 分；"
                f"该维度权重为 {_RUBRIC_WEIGHTS['edu']:.2f}。"
            ),
        },
    ]
    return docs
