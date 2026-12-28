#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构造用于本地对比实验的模拟数据集（20 份简历、3 个岗位说明、岗位知识库）。

所有简历均为程序构造的虚拟数据，不包含真实个人信息。
运行：  python3 data/build_dataset.py
输出：  data/resumes.json  data/jds.json  data/kb.json
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

BACKEND = ["Java", "Spring Boot", "MySQL", "Redis", "Docker", "Kafka", "微服务", "MyBatis", "Linux", "Go"]
FRONTEND = ["JavaScript", "TypeScript", "React", "Vue", "HTML", "CSS", "Webpack", "Node.js", "小程序"]
DATA = ["SQL", "Python", "Pandas", "数据分析", "Tableau", "机器学习", "Spark", "Excel", "Hive"]

JDS = [
    {
        "id": "jd-backend",
        "title": "后端开发工程师（Java 方向）",
        "city": "成都",
        "min_degree": "本科",
        "min_years": 2,
        "must": ["Java", "Spring Boot", "MySQL", "Redis"],
        "nice": ["微服务", "Kafka", "Docker"],
        "text": (
            "岗位名称：后端开发工程师（Java 方向）\n"
            "工作地点：成都\n"
            "岗位职责：\n"
            "1. 负责核心业务系统的后端开发、接口设计与维护；\n"
            "2. 参与系统性能优化、线上问题排查与技术方案评审。\n"
            "任职要求：\n"
            "1. 本科及以上学历，计算机相关专业，2 年以上工作经验；\n"
            "2. 精通 Java、Spring Boot、MySQL、Redis；\n"
            "3. 熟悉微服务架构，有 Kafka、Docker 使用经验者优先。\n"
        ),
    },
    {
        "id": "jd-frontend",
        "title": "前端开发工程师（React 方向）",
        "city": "深圳",
        "min_degree": "本科",
        "min_years": 2,
        "must": ["JavaScript", "HTML", "CSS", "React"],
        "nice": ["TypeScript", "Vue", "Webpack"],
        "text": (
            "岗位名称：前端开发工程师（React 方向）\n"
            "工作地点：深圳\n"
            "岗位职责：\n"
            "1. 负责 Web 端与移动端 H5 页面的开发与性能优化；\n"
            "2. 参与前端组件库建设与工程化规范落地。\n"
            "任职要求：\n"
            "1. 本科及以上学历，2 年以上工作经验；\n"
            "2. 熟练掌握 JavaScript、HTML、CSS，熟悉 React 及其生态；\n"
            "3. 熟悉 TypeScript、Vue、Webpack 者优先。\n"
        ),
    },
    {
        "id": "jd-data",
        "title": "数据分析师",
        "city": "杭州",
        "min_degree": "本科",
        "min_years": 1,
        "must": ["SQL", "Python", "Excel", "数据分析"],
        "nice": ["Pandas", "Tableau", "机器学习", "Spark"],
        "text": (
            "岗位名称：数据分析师\n"
            "工作地点：杭州\n"
            "岗位职责：\n"
            "1. 负责业务数据的采集、清洗、分析与可视化报表输出；\n"
            "2. 围绕业务问题建立指标体系，输出分析结论与改进建议。\n"
            "任职要求：\n"
            "1. 本科及以上学历，1 年以上工作经验；\n"
            "2. 熟练使用 SQL、Python、Excel，具备数据分析与建模能力；\n"
            "3. 熟悉 Pandas、Tableau，了解机器学习、Spark 者优先。\n"
        ),
    },
]

# 20 份虚拟简历：姓名、方向、学历、年限、城市、院校、专业、毕业时间、技能、模板
CANDIDATES = [
    ("c01", "张伟", "backend", "本科", 3, "成都", "电子科技大学", "软件工程", "2021-06",
     ["Java", "Spring Boot", "MySQL", "Redis", "Docker"], "T1"),
    ("c02", "李娜", "frontend", "本科", 3, "深圳", "深圳大学", "计算机科学与技术", "2022-06",
     ["JavaScript", "React", "HTML", "CSS", "TypeScript"], "T2"),
    ("c03", "王强", "backend", "本科", 4, "成都", "四川大学", "软件工程", "2020-06",
     ["Java", "Spring Boot", "MySQL", "Kafka"], "T3"),
    ("c04", "刘洋", "data", "硕士", 2, "上海", "华中科技大学", "计算机技术", "2023-06",
     ["Python", "SQL", "Pandas", "数据分析", "Tableau"], "T4"),
    ("c05", "陈静", "frontend", "本科", 2, "深圳", "武汉理工大学", "软件工程", "2023-06",
     ["JavaScript", "React", "HTML", "CSS", "Webpack"], "T1"),
    ("c06", "杨帆", "backend", "硕士", 1, "成都", "西南交通大学", "计算机技术", "2024-06",
     ["Java", "Spring Boot", "MySQL", "Redis"], "T4"),
    ("c07", "赵敏", "data", "本科", 3, "杭州", "浙江工业大学", "统计学", "2022-06",
     ["SQL", "Python", "数据分析", "Excel", "Tableau"], "T2"),
    ("c08", "黄磊", "backend", "本科", 5, "深圳", "西安电子科技大学", "软件工程", "2020-06",
     ["Java", "Spring Boot", "MySQL", "Redis", "微服务", "Kafka", "Docker"], "T2"),
    ("c09", "周婷", "frontend", "本科", 4, "杭州", "杭州电子科技大学", "计算机科学与技术", "2021-06",
     ["JavaScript", "TypeScript", "React", "Vue", "HTML", "CSS", "Webpack"], "T3"),
    ("c10", "吴昊", "data", "硕士", 4, "杭州", "南京邮电大学", "数据科学与大数据技术", "2021-06",
     ["SQL", "Python", "Pandas", "数据分析", "机器学习", "Spark"], "T1"),
    ("c11", "徐欣", "backend", "专科", 6, "成都", "成都职业技术学院", "计算机应用技术", "2019-06",
     ["Java", "MySQL", "Redis", "Linux"], "T1"),
    ("c12", "孙浩", "data", "本科", 2, "上海", "云南大学", "信息管理与信息系统", "2023-06",
     ["SQL", "Python", "Excel", "数据分析"], "T4"),
    ("c13", "马丽", "frontend", "硕士", 2, "深圳", "北京科技大学", "计算机技术", "2023-06",
     ["JavaScript", "React", "Vue", "CSS", "HTML"], "T4"),
    ("c14", "朱涛", "backend", "本科", 2, "杭州", "郑州大学", "网络工程", "2023-06",
     ["Java", "Spring Boot", "MySQL", "Redis", "MyBatis"], "T1"),
    ("c15", "胡雪", "data", "本科", 1, "杭州", "重庆大学", "统计学", "2024-06",
     ["SQL", "Python", "Excel", "数据分析", "Pandas"], "T2"),
    ("c16", "郭鹏", "frontend", "本科", 5, "深圳", "电子科技大学", "软件工程", "2020-06",
     ["JavaScript", "TypeScript", "React", "Node.js", "Webpack", "CSS", "HTML"], "T1"),
    ("c17", "何琳", "data", "博士", 2, "上海", "四川大学", "统计学", "2023-06",
     ["Python", "SQL", "机器学习", "数据分析", "Spark"], "T4"),
    ("c18", "高翔", "backend", "本科", 1, "成都", "重庆邮电大学", "计算机科学与技术", "2024-06",
     ["Java", "MySQL", "Spring Boot"], "T2"),
    ("c19", "林悦", "frontend", "专科", 3, "深圳", "深圳职业技术大学", "计算机应用技术", "2022-06",
     ["JavaScript", "Vue", "HTML", "CSS"], "T3"),
    ("c20", "罗杰", "data", "本科", 0, "杭州", "杭州师范大学", "信息管理与信息系统", "2025-06",
     ["SQL", "Python", "Excel"], "T3"),
]


def year_month(ym):
    y, m = ym.split("-")
    return int(y), int(m)


def render_t1(c):
    cid, name, track, deg, years, city, school, major, grad, skills, _ = c
    y, m = year_month(grad)
    return (
        f"姓名：{name}\n"
        f"性别：男\n"
        f"电话：1380000{cid[1:]}\n"
        f"邮箱：{cid}@example.com\n"
        f"学历：{deg}\n"
        f"毕业院校：{school}\n"
        f"专业：{major}\n"
        f"毕业时间：{y}年{m}月\n"
        f"工作经验：{years}年\n"
        f"期望城市：{city}\n"
        f"技能：{'、'.join(skills)}\n"
    )


def render_t2(c):
    cid, name, track, deg, years, city, school, major, grad, skills, _ = c
    y, m = year_month(grad)
    deg_raw = "统招本科" if deg == "本科" else deg
    skills_block = "\n".join(f"- {s}" for s in skills)
    return (
        f"{name} | {deg_raw} | {years}年工作经验 | 期望城市：{city}\n"
        f"电话：1390000{cid[1:]}\n"
        f"求职意向：{'后端开发工程师' if track == 'backend' else '前端开发工程师' if track == 'frontend' else '数据分析师'}\n"
        f"毕业院校：{school}  专业：{major}  毕业时间：{y}.{m:02d}\n"
        f"技能：\n{skills_block}\n"
    )


def render_t3(c):
    cid, name, track, deg, years, city, school, major, grad, skills, _ = c
    y, m = year_month(grad)
    start_year = y - 4
    role = {"backend": "后端开发工程师", "frontend": "前端开发工程师", "data": "数据分析师"}[track]
    return (
        f"{name}\n"
        f"求职意向：{role}\n"
        f"电话：1370000{cid[1:]}\n"
        f"教育背景：{start_year}.09-{y}.{m:02d}  {school}  {major}  {deg}\n"
        f"工作经历：{y}.07-至今  某互联网公司  {role}（{years}年工作经验）\n"
        f"技能特长：{' / '.join(skills)}\n"
        f"期望工作城市：{city}\n"
    )


def render_t4(c):
    cid, name, track, deg, years, city, school, major, grad, skills, _ = c
    y, m = year_month(grad)
    deg_raw = {"硕士": "硕士研究生（统招）", "博士": "博士研究生（统招）", "本科": "本科"}[deg]
    return (
        f"姓名：{name}\n"
        f"学历：{deg_raw}\n"
        f"毕业院校：{school}\n"
        f"专业：{major}\n"
        f"毕业时间：{y}年{m}月\n"
        f"工作经验：{years}年\n"
        f"期望城市：{city}\n"
        f"技能：{'、'.join(skills)}\n"
    )


RENDER = {"T1": render_t1, "T2": render_t2, "T3": render_t3, "T4": render_t4}

DEG_RANK = {"专科": 0, "本科": 1, "硕士": 2, "博士": 3}


def human_label_score(truth, jd):
    """构造数据时按岗位要求人工标注的排序依据（与系统内检索到的评分权重不同）。

    人工排序更看重硬性要求与经验是否达到门槛，对加分项只给少量权重。
    """
    must_cov = len(set(jd["must"]) & set(truth["skills"])) / len(jd["must"])
    nice_cov = len(set(jd["nice"]) & set(truth["skills"])) / len(jd["nice"])
    years_term = 1.0 if truth["years"] >= jd["min_years"] else truth["years"] / (jd["min_years"] + 1.0)
    edu_term = 1.0 if DEG_RANK[truth["degree"]] >= DEG_RANK[jd["min_degree"]] else 0.2
    return 0.50 * must_cov + 0.15 * nice_cov + 0.20 * years_term + 0.15 * edu_term


def main():
    resumes = []
    for c in CANDIDATES:
        cid, name, track, deg, years, city, school, major, grad, skills, tpl = c
        resumes.append({
            "id": cid,
            "text": RENDER[tpl](c),
            "truth": {
                "name": name,
                "degree": deg,
                "major": major,
                "school": school,
                "grad_date": grad,
                "years": years,
                "skills": skills,
                "city": city,
            },
            "_template": tpl,
            "_track": track,
        })

    for jd in JDS:
        scored = []
        for r in resumes:
            s = human_label_score(r["truth"], jd)
            scored.append((round(s, 6), r["id"]))
        # 分数降序，同分按编号升序，取前 5 名作为人工标注结果
        scored.sort(key=lambda x: (-x[0], x[1]))
        jd["human_top5"] = [rid for _, rid in scored[:5]]
        jd["human_scores"] = {rid: round(s, 4) for s, rid in scored}

    # 知识库：每个岗位 4 个评分标准片段 + 通用能力模型 + 技能词表
    kb = []
    for jd in JDS:
        jid = jd["id"]
        kb.append({
            "id": f"kb-{jid}-must",
            "job_id": jid,
            "title": f"{jd['title']}·硬性技能评分标准",
            "text": (
                f"岗位：{jd['title']}。硬性技能要求：{'、'.join(jd['must'])}，共 {len(jd['must'])} 项。"
                f"评分规则：硬性技能覆盖率为命中项数除以 {len(jd['must'])}，满分为 100 分；"
                f"该维度在综合评分中的权重为 0.55，是决定推荐与否的首要依据。"
            ),
        })
        kb.append({
            "id": f"kb-{jid}-nice",
            "job_id": jid,
            "title": f"{jd['title']}·加分项评分标准",
            "text": (
                f"岗位：{jd['title']}。加分技能：{'、'.join(jd['nice'])}，共 {len(jd['nice'])} 项。"
                f"评分规则：加分技能覆盖率为命中项数除以 {len(jd['nice'])}，满分 100 分；"
                f"该维度权重为 0.20，用于在硬性技能相近的候选人之间区分优劣。"
            ),
        })
        kb.append({
            "id": f"kb-{jid}-exp",
            "job_id": jid,
            "title": f"{jd['title']}·工作经验评分标准",
            "text": (
                f"岗位：{jd['title']}。最低工作经验要求为 {jd['min_years']} 年。"
                f"评分规则：工作年限得分 = min(年限 / ({jd['min_years']} + 3), 1) × 100，"
                f"即年限越接近 {jd['min_years'] + 3} 年得分越高，超过后不再增加；该维度权重为 0.15。"
            ),
        })
        kb.append({
            "id": f"kb-{jid}-edu",
            "job_id": jid,
            "title": f"{jd['title']}·学历门槛评分标准",
            "text": (
                f"岗位：{jd['title']}。学历要求为{jd['min_degree']}及以上。"
                f"评分规则：达到或超过门槛记 100 分，低于门槛记 40 分；该维度权重为 0.10。"
            ),
        })
    kb.append({
        "id": "kb-competency",
        "job_id": None,
        "title": "通用能力模型",
        "text": (
            "通用能力模型：沟通表达、团队协作、学习能力、责任心、抗压能力五个维度。"
            "技术类岗位在综合评价中优先关注学习能力与团队协作；"
            "面试提问应围绕候选人短板维度与岗位硬性要求设计行为面试题。"
        ),
    })
    kb.append({
        "id": "kb-lexicon",
        "job_id": None,
        "title": "技能词表",
        "text": (
            "后端技能：" + "、".join(BACKEND) + "。"
            "前端技能：" + "、".join(FRONTEND) + "。"
            "数据技能：" + "、".join(DATA) + "。"
        ),
    })

    with open(os.path.join(HERE, "resumes.json"), "w", encoding="utf-8") as f:
        json.dump(resumes, f, ensure_ascii=False, indent=2)
    with open(os.path.join(HERE, "jds.json"), "w", encoding="utf-8") as f:
        json.dump(JDS, f, ensure_ascii=False, indent=2)
    with open(os.path.join(HERE, "kb.json"), "w", encoding="utf-8") as f:
        json.dump(kb, f, ensure_ascii=False, indent=2)
    print("resumes:", len(resumes), "jds:", len(JDS), "kb docs:", len(kb))
    for jd in JDS:
        print(jd["id"], "human_top5:", jd["human_top5"])


if __name__ == "__main__":
    main()
