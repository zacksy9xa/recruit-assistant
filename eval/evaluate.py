#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地对比评测：集成前（单智能体、无检索） vs 集成后（多智能体 + RAG）。

运行：  python3 eval/evaluate.py [--repeat 20]
输出：  eval/results.json  eval/results.md
"""
import argparse
import json
import os
import sys
from time import perf_counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pipeline.baseline import BaselineAgent  # noqa: E402
from pipeline.common import FIELDS, count_valid_citations  # noqa: E402
from pipeline.multi_agent import MultiAgentPipeline  # noqa: E402

DATA = os.path.join(ROOT, "data")
EVAL = os.path.join(ROOT, "eval")


def load_json(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def field_correct(field, pred, truth):
    if field == "skills":
        return set(pred or []) == set(truth)
    return pred == truth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=20, help="计时重复次数（取平均）")
    args = ap.parse_args()

    resumes = load_json("resumes.json")
    jds = load_json("jds.json")
    kb = load_json("kb.json")

    baseline = BaselineAgent()
    multi = MultiAgentPipeline(kb)
    pipelines = [("baseline", baseline), ("multi", multi)]

    runs = {"baseline": [], "multi": []}
    parse_stats = {"baseline": {"correct": 0, "total": 0}, "multi": {"correct": 0, "total": 0}}
    parse_first = {"baseline": {"correct": 0, "total": 0}, "multi": {"correct": 0, "total": 0}}
    field_detail = {p: {} for p in runs}

    for pname, pipe in pipelines:
        for r in resumes:
            truth = r["truth"]
            for jd in jds:
                res = pipe.run(r["text"], jd)
                out, meta = res["output"], res["meta"]
                runs[pname].append({
                    "resume": r["id"],
                    "jd": jd["id"],
                    "score": out["score"],
                    "first_pass_valid": meta["first_pass_valid"],
                    "retries": meta["retries"],
                    "final_valid": meta["final_valid"],
                    "errors": meta["errors"],
                    "valid": meta.get("citations_valid", 0),
                    "total": meta.get("citations_total", 0),
                    "kb_used": meta.get("kb_used", []),
                    "profile_hits": meta.get("profile_hits", []),
                    "first_pass_fields": meta.get("first_pass_fields"),
                    "output_chars": len(json.dumps(out, ensure_ascii=False)),
                    "resume_chars": len(r["text"]),
                    "retrieved_chars": sum(len(d["text"]) for d in kb if d["id"] in meta.get("kb_used", [])),
                })
                if jd["id"] == jds[0]["id"]:
                    ff = meta.get("first_pass_fields") or out["fields"]
                    for fld in FIELDS:
                        ok = field_correct(fld, out["fields"].get(fld), truth[fld])
                        ok1 = field_correct(fld, ff.get(fld), truth[fld])
                        parse_stats[pname]["total"] += 1
                        parse_stats[pname]["correct"] += int(ok)
                        parse_first[pname]["total"] += 1
                        parse_first[pname]["correct"] += int(ok1)
                        field_detail[pname].setdefault(fld, {"correct": 0, "total": 0})
                        field_detail[pname][fld]["total"] += 1
                        field_detail[pname][fld]["correct"] += int(ok)

    # 计时（含每份简历的完整处理）
    timing = {}
    for pname, pipe in pipelines:
        samples = []
        for _ in range(args.repeat):
            t0 = perf_counter()
            for r in resumes:
                for jd in jds:
                    pipe.run(r["text"], jd)
            elapsed_ms = (perf_counter() - t0) * 1000.0 / (len(resumes) * len(jds))
            samples.append(elapsed_ms)
        samples.sort()
        timing[pname] = {
            "mean_ms": round(sum(samples) / len(samples), 4),
            "median_ms": round(samples[len(samples) // 2], 4),
            "min_ms": round(samples[0], 4),
            "max_ms": round(samples[-1], 4),
            "repeat": args.repeat,
            "runs_per_repeat": len(resumes) * len(jds),
        }

    # 汇总指标
    metrics = {}
    for pname in runs:
        rs = runs[pname]
        n = len(rs)
        first_pass = sum(1 for x in rs if x["first_pass_valid"]) / n
        final_ok = sum(1 for x in rs if x["final_valid"]) / n
        retried = sum(1 for x in rs if x["retries"] > 0)
        total_cit = sum(x["total"] for x in rs)
        valid_cit = sum(x["valid"] for x in rs)
        cite_rate = (valid_cit / total_cit) if total_cit else 0.0
        # 人工排序一致性（前 5 名重合比例）
        cons = []
        rank_detail = []
        for jd in jds:
            scores = {}
            for r in resumes:
                match = [x for x in rs if x["resume"] == r["id"] and x["jd"] == jd["id"]][0]
                scores[r["id"]] = match["score"]
            ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
            sys_top5 = [rid for rid, _ in ranked[:5]]
            human = jd["human_top5"]
            overlap = len(set(sys_top5) & set(human)) / 5.0
            cons.append(overlap)
            rank_detail.append({
                "jd": jd["id"],
                "system_top5": sys_top5,
                "human_top5": human,
                "overlap": round(overlap, 2),
            })
        metrics[pname] = {
            "runs": n,
            "parse_accuracy": round(parse_stats[pname]["correct"] / parse_stats[pname]["total"], 4),
            "parse_accuracy_first_pass": round(parse_first[pname]["correct"] / parse_first[pname]["total"], 4),
            "parse_fields": parse_stats[pname],
            "parse_fields_first_pass": parse_first[pname],
            "first_pass_validation_rate": round(first_pass, 4),
            "final_validation_rate": round(final_ok, 4),
            "retried_runs": retried,
            "citation_rate": round(cite_rate, 4),
            "citations_valid": valid_cit,
            "citations_total": total_cit,
            "ranking_consistency_top5": round(sum(cons) / len(cons), 4),
            "avg_elapsed_ms": timing[pname]["mean_ms"],
            "median_elapsed_ms": timing[pname]["median_ms"],
            "avg_output_chars": round(sum(x["output_chars"] for x in rs) / n, 1),
            "avg_text_load_chars": round(sum(x["resume_chars"] + x["retrieved_chars"] + x["output_chars"] for x in rs) / n, 1),
            "avg_resume_chars": round(sum(x["resume_chars"] for x in rs) / n, 1),
            "avg_retrieved_chars": round(sum(x["retrieved_chars"] for x in rs) / n, 1),
            "ranking_detail": rank_detail,
        }

    result = {
        "dataset": {
            "resumes": len(resumes),
            "jds": len(jds),
            "kb_docs": len(kb),
            "pairs": len(resumes) * len(jds),
            "parse_field_checks": parse_stats["baseline"]["total"],
        },
        "metrics": metrics,
        "field_detail": field_detail,
        "field_detail_first_pass": parse_first,
        "timing": timing,
    }
    with open(os.path.join(EVAL, "results.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    b, m = metrics["baseline"], metrics["multi"]
    lines = [
        "# 对比评测结果（本地离线实现，未调用在线大模型）",
        "",
        f"- 样本：{len(resumes)} 份构造简历 × {len(jds)} 个改写 JD = {len(resumes) * len(jds)} 次运行；知识库 {len(kb)} 个片段",
        f"- 字段解析校验项：{len(resumes)} × 8 = {parse_stats['baseline']['total']} 项",
        f"- 计时：完整处理 {len(resumes) * len(jds)} 次为 1 轮，重复 {args.repeat} 轮取平均",
        "",
        "| 指标 | 集成前（单智能体，无检索） | 集成后（多智能体 + RAG） |",
        "|---|---|---|",
        f"| 简历字段解析准确率（最终交付） | {b['parse_accuracy'] * 100:.1f}% | {m['parse_accuracy'] * 100:.1f}% |",
        f"| 简历字段解析准确率（首次解析） | {b['parse_accuracy_first_pass'] * 100:.1f}% | {m['parse_accuracy_first_pass'] * 100:.1f}% |",
        f"| 与人工排序一致性（前 5 名） | {b['ranking_consistency_top5'] * 100:.1f}% | {m['ranking_consistency_top5'] * 100:.1f}% |",
        f"| 结论证据引用率 | {b['citation_rate'] * 100:.1f}%（{b['citations_valid']}/{b['citations_total']}） | {m['citation_rate'] * 100:.1f}%（{m['citations_valid']}/{m['citations_total']}） |",
        f"| 一次校验通过率 | {b['first_pass_validation_rate'] * 100:.1f}%（{b['runs'] - b['retried_runs']}/{b['runs']}） | {m['first_pass_validation_rate'] * 100:.1f}%（{m['runs'] - m['retried_runs']}/{m['runs']}） |",
        f"| 平均耗时（毫秒 / 份） | {b['avg_elapsed_ms']:.2f} | {m['avg_elapsed_ms']:.2f} |",
        f"| 单份平均处理文本量（字符） | {b['avg_text_load_chars']:.0f} | {m['avg_text_load_chars']:.0f} |",
        "",
        "## 各岗位前 5 名对比",
        "",
    ]
    for i, jd in enumerate(jds):
        rb = b["ranking_detail"][i]
        rm = m["ranking_detail"][i]
        lines += [
            f"### {jd['id']}（{jd['title']}）",
            f"- 人工标注前 5：{', '.join(rb['human_top5'])}",
            f"- 集成前前 5：{', '.join(rb['system_top5'])}（重合 {rb['overlap'] * 100:.0f}%）",
            f"- 集成后前 5：{', '.join(rm['system_top5'])}（重合 {rm['overlap'] * 100:.0f}%）",
            "",
        ]
    with open(os.path.join(EVAL, "results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    print("timing:", json.dumps(timing, ensure_ascii=False))
    # 字段级明细
    for pname in ("baseline", "multi"):
        print(pname, "field detail:", {k: f"{v['correct']}/{v['total']}" for k, v in field_detail[pname].items()})


if __name__ == "__main__":
    main()
