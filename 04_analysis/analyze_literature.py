#!/usr/bin/env python3
"""Quantitative analysis and reporting for the phosphogypsum literature database.

The script reads the validated CSV database and produces:
- 04_analysis/analysis-results.json
- 04_analysis/evidence-map.csv
- 04_analysis/figures/*.svg
- data/analysis-results.json and data/analysis-data.js
- data/records.json and data/records.js
- 05_reports/analysis-report.md

No external Python packages are required.
"""

from __future__ import annotations

import csv
import html
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
SCREENING_PATH = ROOT / "02_screening" / "screening.csv"
OBSERVATIONS_PATH = ROOT / "03_data" / "observations.csv"
ANALYSIS_DIR = ROOT / "04_analysis"
FIGURES_DIR = ANALYSIS_DIR / "figures"
REPORTS_DIR = ROOT / "05_reports"
DATA_DIR = ROOT / "data"

ROUTE_LABELS = {
    "building_materials": "建筑石膏与建材",
    "cementitious_materials": "水泥与胶凝材料",
    "road_and_geotechnical": "道路与岩土工程",
    "mine_backfill": "矿山充填",
    "pretreatment_and_processing": "预处理与热处理",
    "elemental_and_bio_recovery": "元素与生物回收",
    "environmental_materials": "环境功能材料",
    "polymer_composites": "聚合物复合材料",
    "cross_route_reviews": "跨路线综述与综合评价",
}

STUDY_TYPE_LABELS = {
    "lab": "实验室研究",
    "review": "综述/文献分析",
    "modeling": "模型/综合评价",
    "lca": "生命周期评价",
}

EVIDENCE_LABELS = {
    "performance": "性能或技术结果",
    "environmental": "环境影响相关",
    "economic": "经济性相关",
    "pretreatment": "预处理或改性",
    "standards": "标准或测试方法",
    "numeric_metric": "明确数值指标",
    "scale_reported": "中试/工业规模",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def parse_dimensions(notes: str) -> list[str]:
    match = re.search(r"EvidenceDimensions=([^;]+)", notes)
    if not match:
        return []
    return [item.strip() for item in match.group(1).split(",") if item.strip()]


def pct(numerator: int, denominator: int) -> float:
    return round((100.0 * numerator / denominator), 1) if denominator else 0.0


def linear_trend(years: list[int], values: list[int]) -> dict[str, float]:
    x_mean = mean(years)
    y_mean = mean(values)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(years, values))
    denominator_x = sum((x - x_mean) ** 2 for x in years)
    denominator_y = sum((y - y_mean) ** 2 for y in values)
    slope = numerator / denominator_x if denominator_x else 0.0
    pearson_r = (
        numerator / ((denominator_x * denominator_y) ** 0.5)
        if denominator_x and denominator_y
        else 0.0
    )
    return {
        "slope_per_year": round(slope, 3),
        "pearson_r": round(pearson_r, 3),
        "intercept": round(y_mean - slope * x_mean, 3),
    }


def svg_bar_chart(
    path: Path,
    title: str,
    subtitle: str,
    items: list[tuple[str, float]],
    color: str,
    value_suffix: str = "",
) -> None:
    width = 960
    row_height = 42
    top = 112
    left = 300
    right = 90
    height = max(360, top + len(items) * row_height + 68)
    chart_width = width - left - right
    max_value = max((value for _, value in items), default=1) or 1
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
        "<style>",
        "text { font-family: 'Segoe UI','Microsoft YaHei',sans-serif; fill: #17201c; }",
        ".title { font-size: 24px; font-weight: 700; }",
        ".subtitle { font-size: 13px; fill: #69716c; }",
        ".label { font-size: 13px; font-weight: 600; }",
        ".value { font-size: 12px; font-weight: 700; fill: #34433c; }",
        ".track { fill: #e8ebe5; }",
        f".bar {{ fill: {color}; }}",
        "</style>",
        f'<rect width="{width}" height="{height}" rx="18" fill="#fbfaf6"/>',
        f'<text class="title" x="34" y="44">{html.escape(title)}</text>',
        f'<text class="subtitle" x="34" y="68">{html.escape(subtitle)}</text>',
    ]
    for index, (label, value) in enumerate(items):
        y = top + index * row_height
        bar_width = chart_width * (value / max_value)
        lines.extend(
            [
                f'<text class="label" x="34" y="{y + 21}">{html.escape(str(label))}</text>',
                f'<rect class="track" x="{left}" y="{y + 5}" width="{chart_width}" height="22" rx="11"/>',
                f'<rect class="bar" x="{left}" y="{y + 5}" width="{max(2, bar_width):.1f}" height="22" rx="11"/>',
                f'<text class="value" x="{left + chart_width + 12}" y="{y + 21}">{value:g}{html.escape(value_suffix)}</text>',
            ]
        )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def svg_year_bars(
    path: Path,
    yearly: list[dict[str, int]],
) -> None:
    width = 960
    height = 430
    left = 64
    right = 34
    top = 96
    bottom = 62
    plot_height = height - top - bottom
    plot_width = width - left - right
    max_value = max((row["included"] for row in yearly), default=1) or 1
    gap = 10
    bar_width = (plot_width - gap * (len(yearly) - 1)) / max(1, len(yearly))
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
        "<style>",
        "text { font-family: 'Segoe UI','Microsoft YaHei',sans-serif; fill: #17201c; }",
        ".title { font-size: 24px; font-weight: 700; }",
        ".subtitle { font-size: 13px; fill: #69716c; }",
        ".axis { font-size: 11px; fill: #69716c; }",
        ".count { font-size: 12px; font-weight: 700; }",
        ".bar { fill: #1f7a68; }",
        "</style>",
        f'<rect width="{width}" height="{height}" rx="18" fill="#fbfaf6"/>',
        f'<text class="title" x="34" y="44">纳入文献的年度分布</text>',
        f'<text class="subtitle" x="34" y="68">PubMed 检索前 100 条中纳入的 65 篇磷石膏资源化文献（2015–2026）</text>',
    ]
    for tick in range(0, max_value + 1, max(1, (max_value + 4) // 5)):
        y = top + plot_height - (tick / max_value) * plot_height
        lines.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" stroke="#e1e5df"/>'
        )
        lines.append(f'<text class="axis" x="{left - 10}" y="{y + 4:.1f}" text-anchor="end">{tick}</text>')
    for index, row in enumerate(yearly):
        x = left + index * (bar_width + gap)
        bar_height = (row["included"] / max_value) * plot_height
        y = top + plot_height - bar_height
        lines.append(
            f'<rect class="bar" x="{x:.1f}" y="{y:.1f}" width="{bar_width:.1f}" height="{bar_height:.1f}" rx="6"/>'
        )
        lines.append(
            f'<text class="count" x="{x + bar_width / 2:.1f}" y="{y - 7:.1f}" text-anchor="middle">{row["included"]}</text>'
        )
        lines.append(
            f'<text class="axis" x="{x + bar_width / 2:.1f}" y="{height - 31}" text-anchor="middle">{row["year"]}</text>'
        )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_js(path: Path, variable: str, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"window.{variable} = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )


def main() -> None:
    for directory in [ANALYSIS_DIR, FIGURES_DIR, REPORTS_DIR, DATA_DIR]:
        directory.mkdir(parents=True, exist_ok=True)

    screening = read_csv(SCREENING_PATH)
    observations = read_csv(OBSERVATIONS_PATH)
    screening_by_id = {row["record_id"]: row for row in screening}

    enriched: list[dict[str, object]] = []
    for row in observations:
        dimensions = parse_dimensions(row["notes"])
        record = {
            "record_id": row["record_id"],
            "observation_id": row["observation_id"],
            "citation_key": row["citation_key"],
            "title": row["title"],
            "year": int(row["year"]),
            "journal": screening_by_id[row["record_id"]]["venue"],
            "authors": screening_by_id[row["record_id"]]["authors"],
            "doi": screening_by_id[row["record_id"]]["doi"],
            "pmid": re.search(r"PMID=(\d+)", row["notes"]).group(1),
            "study_type": row["study_type"],
            "scale": row["scale"],
            "route": row["utilization_route"],
            "route_label": ROUTE_LABELS[row["utilization_route"]],
            "pretreatment": row["pretreatment"],
            "metric_name": row["metric_name"],
            "metric_value": row["metric_value"],
            "metric_unit": row["metric_unit"],
            "economic_metric": row["economic_metric"],
            "environmental_metric": row["environmental_metric"],
            "standard": row["standard"],
            "dimensions": dimensions,
            "finding": row["finding"],
            "evidence_quote": row["evidence_quote"],
            "limitation": row["limitation"],
            "quality_flag": row["quality_flag"],
            "extraction_status": row["extraction_status"],
        }
        record["performance"] = "performance" in dimensions or row["metric_name"] != "NR"
        record["environmental"] = "environmental" in dimensions
        record["economic"] = "economic" in dimensions
        record["pretreatment_evidence"] = (
            "pretreatment" in dimensions or row["pretreatment"] != "NR"
        )
        record["scale_reported"] = row["scale"] in {"pilot", "industrial"}
        record["standards_reported"] = row["standard"] != "NR"
        record["numeric_metric"] = row["metric_value"] != "NR"
        enriched.append(record)

    included_count = len(enriched)
    excluded_count = len(screening) - included_count
    non_review_count = sum(1 for row in enriched if row["study_type"] != "review")

    route_groups: dict[str, list[dict[str, object]]] = defaultdict(list)
    for record in enriched:
        route_groups[str(record["route"])].append(record)

    route_summary = []
    for route, rows in sorted(
        route_groups.items(), key=lambda item: (-len(item[1]), ROUTE_LABELS[item[0]])
    ):
        route_summary.append(
            {
                "route": route,
                "label": ROUTE_LABELS[route],
                "count": len(rows),
                "share": pct(len(rows), included_count),
                "reviews": sum(1 for r in rows if r["study_type"] == "review"),
                "performance": sum(1 for r in rows if r["performance"]),
                "environmental": sum(1 for r in rows if r["environmental"]),
                "economic": sum(1 for r in rows if r["economic"]),
                "pretreatment": sum(1 for r in rows if r["pretreatment_evidence"]),
                "scale_reported": sum(1 for r in rows if r["scale_reported"]),
                "record_ids": [str(r["record_id"]) for r in rows],
            }
        )

    min_year = min(int(row["year"]) for row in enriched)
    max_year = max(int(row["year"]) for row in enriched)
    years = list(range(min_year, max_year + 1))
    yearly = []
    for year in years:
        rows = [row for row in enriched if row["year"] == year]
        yearly.append(
            {
                "year": year,
                "included": len(rows),
                "research": sum(1 for r in rows if r["study_type"] != "review"),
                "reviews": sum(1 for r in rows if r["study_type"] == "review"),
                "performance": sum(1 for r in rows if r["performance"]),
                "environmental": sum(1 for r in rows if r["environmental"]),
                "economic": sum(1 for r in rows if r["economic"]),
            }
        )
    trend = linear_trend(years, [row["included"] for row in yearly])

    study_type_counts = Counter(str(row["study_type"]) for row in enriched)
    study_types = [
        {
            "key": key,
            "label": STUDY_TYPE_LABELS.get(key, key),
            "count": count,
            "share": pct(count, included_count),
        }
        for key, count in sorted(study_type_counts.items(), key=lambda item: (-item[1], item[0]))
    ]

    coverage_specs = [
        ("performance", "性能或技术结果", included_count, sum(1 for r in enriched if r["performance"])),
        (
            "environmental",
            "环境影响相关",
            included_count,
            sum(1 for r in enriched if r["environmental"]),
        ),
        ("economic", "经济性相关", included_count, sum(1 for r in enriched if r["economic"])),
        (
            "pretreatment",
            "预处理或改性",
            included_count,
            sum(1 for r in enriched if r["pretreatment_evidence"]),
        ),
        (
            "standards",
            "标准或测试方法",
            included_count,
            sum(1 for r in enriched if r["standards_reported"]),
        ),
        (
            "numeric_metric",
            "明确数值指标",
            included_count,
            sum(1 for r in enriched if r["numeric_metric"]),
        ),
        (
            "scale_reported",
            "中试/工业规模（非综述）",
            non_review_count,
            sum(1 for r in enriched if r["scale_reported"]),
        ),
    ]
    evidence_coverage = [
        {
            "key": key,
            "label": label,
            "count": count,
            "denominator": denominator,
            "percent": pct(count, denominator),
        }
        for key, label, denominator, count in coverage_specs
    ]
    coverage_by_key = {item["key"]: item for item in evidence_coverage}

    journal_counts = Counter(str(row["journal"]) for row in enriched)
    top_journals = [
        {"journal": journal, "count": count}
        for journal, count in journal_counts.most_common(10)
    ]

    exclusion_reasons = Counter(
        row["exclusion_reason"] for row in screening if row["screening_status"] == "exclude"
    )
    exclusion_summary = [
        {"reason": reason, "count": count}
        for reason, count in exclusion_reasons.most_common()
    ]

    review_count = study_type_counts.get("review", 0)
    top_route = route_summary[0]
    top_research_route = next(
        route for route in route_summary if route["route"] != "cross_route_reviews"
    )
    env_cov = coverage_by_key["environmental"]
    econ_cov = coverage_by_key["economic"]
    perf_cov = coverage_by_key["performance"]
    scale_cov = coverage_by_key["scale_reported"]
    metric_cov = coverage_by_key["numeric_metric"]
    standards_cov = coverage_by_key["standards"]

    conclusions = [
        {
            "id": "C1",
            "title": "应用路线多元，道路、胶凝、充填与建材构成非综述研究主体",
            "statement": (
                f"纳入的 {included_count} 篇文献中，跨路线综述与综合评价最多"
                f"（{top_route['count']} 篇，{top_route['share']:.1f}%）；"
                f"非综述研究中最集中的路线是{top_research_route['label']}"
                f"（{top_research_route['count']} 篇），其次为水泥与胶凝材料、"
                "建筑石膏与建材、矿山充填。"
            ),
            "evidence": f"{top_route['route']}; {top_research_route['route']}",
            "limit": "路线计数反映文献关注度，不代表技术性能或工程可行性排序。",
        },
        {
            "id": "C2",
            "title": "摘要中性能与环境相关表述较多，但经济性覆盖明显较低",
            "statement": (
                f"摘要中涉及性能或技术结果的记录为 {perf_cov['count']}/{perf_cov['denominator']}"
                f"（{perf_cov['percent']:.1f}%）；环境影响相关记录为 "
                f"{env_cov['count']}/{env_cov['denominator']}（{env_cov['percent']:.1f}%），"
                f"经济性记录为 {econ_cov['count']}/{econ_cov['denominator']}"
                f"（{econ_cov['percent']:.1f}%）。"
            ),
            "evidence": "evidence_coverage: performance, environmental, economic",
            "limit": "环境相关词可能来自浸出、能耗、排放或风险表述，不等同于规范生命周期评价；该比例仅是摘要提及率。",
        },
        {
            "id": "C3",
            "title": "规模放大证据在摘要中明显不足",
            "statement": (
                f"在 {non_review_count} 条非综述记录中，仅 {scale_cov['count']} 条在摘要中"
                f"明确给出中试或工业规模（{scale_cov['percent']:.1f}%），"
                f"其余规模信息未在摘要中报告或无法确认。"
            ),
            "evidence": "scale_reported",
            "limit": "全文可能报告规模信息；该结论仅描述摘要层面的可识别证据。",
        },
        {
            "id": "C4",
            "title": "定量结果可提取但可比性不足，不能直接合并排序",
            "statement": (
                f"仅 {metric_cov['count']}/{metric_cov['denominator']} 条摘要有可明确绑定的定量结果；"
                f"标准或测试方法在摘要中明确出现于 {standards_cov['count']}/{standards_cov['denominator']} 条记录。"
                "由于原料、配方、龄期、方法和基准不一致，本分析未进行跨研究均值合并或路线排名。"
            ),
            "evidence": "numeric_metric; standards; observations.csv evidence_quote",
            "limit": "所有记录为 C 级摘要证据且处于 draft 状态，需要全文核验后才能进入严格定量综合。",
        },
        {
            "id": "C5",
            "title": "年发文量呈描述性上升，但样本仅覆盖前 100 条相关记录",
            "statement": (
                f"{min_year}–{max_year} 年纳入文献数量与年份的线性斜率为 "
                f"{trend['slope_per_year']:.2f} 篇/年，Pearson r = {trend['pearson_r']:.2f}。"
                "该结果仅描述当前抽样数据库的年度分布。"
            ),
            "evidence": "yearly",
            "limit": "检索仅取 PubMed 相关性前 100 条，不等于全部 582 条匹配文献或全球文献计量全貌。",
        },
    ]

    gaps = [
        "中试、工业示范与长期运行数据在摘要中报告不足。",
        "经济性信息覆盖较低；环境相关表述虽多，但规范生命周期评价的功能单位、边界和年份仍需全文核验。",
        "原料来源、杂质组成、预处理、配方、龄期、测试标准和样品量字段存在大量 NR。",
        "摘要中的定量结果条件差异大，无法直接合并为单一技术路线排序。",
        "需补充全文核验、多数据库检索和更完整的文献计量指标（如引文、作者、国家）。",
    ]

    web_records = []
    for record in enriched:
        doi = str(record["doi"])
        pmid = str(record["pmid"])
        web_records.append(
            {
                "record_id": record["record_id"],
                "citation_key": record["citation_key"],
                "title": record["title"],
                "authors": record["authors"],
                "year": record["year"],
                "journal": record["journal"],
                "pmid": pmid,
                "doi": doi,
                "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "doi_url": f"https://doi.org/{doi}" if doi and doi != "NR" else "",
                "route": record["route"],
                "route_label": record["route_label"],
                "study_type": record["study_type"],
                "study_type_label": STUDY_TYPE_LABELS.get(str(record["study_type"]), str(record["study_type"])),
                "scale": record["scale"],
                "pretreatment": record["pretreatment"],
                "metric_name": record["metric_name"],
                "metric_value": record["metric_value"],
                "metric_unit": record["metric_unit"],
                "dimensions": record["dimensions"],
                "finding": record["finding"],
                "evidence_quote": record["evidence_quote"],
                "limitation": record["limitation"],
                "quality_flag": record["quality_flag"],
                "extraction_status": record["extraction_status"],
            }
        )

    analysis = {
        "meta": {
            "title": "磷石膏资源化文献证据图谱",
            "subtitle": "基于 PubMed 真实文献元数据与摘要的 AI4S 工作流项目",
            "source": "NCBI PubMed E-utilities",
            "retrieved_records": len(screening),
            "total_matching_records": 582,
            "included": included_count,
            "excluded": excluded_count,
            "review_count": review_count,
            "non_review_count": non_review_count,
            "date_range": f"{min_year}-{max_year}",
            "qualification": "Abstract-level evidence; quality C; extraction status draft; full text not independently verified.",
        },
        "yearly": yearly,
        "trend": trend,
        "routes": route_summary,
        "study_types": study_types,
        "evidence_coverage": evidence_coverage,
        "top_journals": top_journals,
        "exclusion_reasons": exclusion_summary,
        "conclusions": conclusions,
        "gaps": gaps,
        "limitations": [
            "仅检索并筛选 PubMed 相关性前 100 条记录，而非全部 582 条匹配文献。",
            "所有观测均来自摘要，未逐篇核验全文方法、图表和补充材料。",
            "路线与证据维度采用人工题录筛选和规则化文本识别，存在分类不确定性。",
            "定量值只在原句明确时人工录入，未做单位归一化和跨研究合并。",
            "未采集引文数、作者国家、基金和完整全文变量。",
            "研究结论为文献证据图谱结论，不构成材料性能或工程可行性的因果判断。",
        ],
    }

    write_json(ANALYSIS_DIR / "analysis-results.json", analysis)
    write_json(DATA_DIR / "analysis-results.json", analysis)
    write_js(DATA_DIR / "analysis-data.js", "ANALYSIS_DATA", analysis)
    write_json(DATA_DIR / "records.json", web_records)
    write_js(DATA_DIR / "records.js", "LITERATURE_RECORDS", web_records)

    with (ANALYSIS_DIR / "evidence-map.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as handle:
        fieldnames = [
            "route",
            "label",
            "count",
            "share_percent",
            "reviews",
            "performance",
            "environmental",
            "economic",
            "pretreatment",
            "scale_reported",
            "record_ids",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for item in route_summary:
            writer.writerow(
                {
                    "route": item["route"],
                    "label": item["label"],
                    "count": item["count"],
                    "share_percent": item["share"],
                    "reviews": item["reviews"],
                    "performance": item["performance"],
                    "environmental": item["environmental"],
                    "economic": item["economic"],
                    "pretreatment": item["pretreatment"],
                    "scale_reported": item["scale_reported"],
                    "record_ids": ";".join(item["record_ids"]),
                }
            )

    svg_year_bars(FIGURES_DIR / "publication-trend.svg", yearly)
    svg_bar_chart(
        FIGURES_DIR / "route-distribution.svg",
        "利用路线分布",
        f"纳入的 {included_count} 篇磷石膏资源化文献；按主要路线分类",
        [(item["label"], item["count"]) for item in route_summary],
        "#1f7a68",
    )
    svg_bar_chart(
        FIGURES_DIR / "evidence-coverage.svg",
        "摘要层面的证据覆盖",
        "性能、环境、经济、预处理、标准与规模信息的提及率",
        [(item["label"], item["percent"]) for item in evidence_coverage],
        "#d9813f",
        "%",
    )

    report_lines = [
        "# 磷石膏资源化文献证据图谱分析报告",
        "",
        "## 1. 研究需求与数据来源",
        "",
        "本研究关注 2015–2026 年磷石膏资源化研究的路线分布、研究类型、证据覆盖和研究空白。数据来自 NCBI PubMed E-utilities 官方 API，检索日期为 2026-12-18。",
        "",
        "- 检索式：`phosphogypsum AND (utilization OR recycling OR cement OR construction OR building OR road OR backfill OR gypsum OR soil)`",
        "- 数据库匹配总数：582 条",
        "- 按相关性取前 100 条进行结构化筛选",
        "- 原始 XML 与检索参数保存在 `01_sources/`",
        "",
        "## 2. 筛选结果",
        "",
        f"- 结构化筛选：{len(screening)} 条",
        f"- 纳入：{included_count} 条",
        f"- 排除：{excluded_count} 条",
        f"- 纳入文献中综述/文献分析：{review_count} 条（{pct(review_count, included_count):.1f}%）",
        f"- 纳入文献中非综述记录：{non_review_count} 条",
        "",
        "### 排除原因",
        "",
        "| 原因 | 数量 |",
        "|---|---:|",
    ]
    for item in exclusion_summary:
        report_lines.append(f"| {item['reason']} | {item['count']} |")

    report_lines.extend(
        [
            "",
            "## 3. 路线分布",
            "",
            "| 利用路线 | 文献数 | 占比 | 综述数 | 性能 | 环境 | 经济 | 预处理 | 中试/工业 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for item in route_summary:
        report_lines.append(
            f"| {item['label']} | {item['count']} | {item['share']:.1f}% | "
            f"{item['reviews']} | {item['performance']} | {item['environmental']} | "
            f"{item['economic']} | {item['pretreatment']} | {item['scale_reported']} |"
        )

    report_lines.extend(
        [
            "",
            "## 4. 年度分布",
            "",
            "| 年份 | 纳入文献 | 非综述 | 综述 |",
            "|---:|---:|---:|---:|",
        ]
    )
    for item in yearly:
        report_lines.append(
            f"| {item['year']} | {item['included']} | {item['research']} | {item['reviews']} |"
        )
    report_lines.extend(
        [
            "",
            f"年度线性趋势：斜率 {trend['slope_per_year']:.2f} 篇/年，Pearson r = {trend['pearson_r']:.2f}。",
            "",
            "## 5. 摘要层面的证据覆盖",
            "",
            "| 证据维度 | 数量 | 分母 | 比例 |",
            "|---|---:|---:|---:|",
        ]
    )
    for item in evidence_coverage:
        report_lines.append(
            f"| {item['label']} | {item['count']} | {item['denominator']} | {item['percent']:.1f}% |"
        )

    report_lines.extend(["", "## 6. 研究结论", ""])
    for item in conclusions:
        report_lines.extend(
            [
                f"### {item['id']} {item['title']}",
                "",
                item["statement"],
                "",
                f"- 证据：{item['evidence']}",
                f"- 限制：{item['limit']}",
                "",
            ]
        )

    report_lines.extend(["## 7. 研究空白", ""])
    for gap in gaps:
        report_lines.append(f"- {gap}")

    report_lines.extend(["", "## 8. 方法局限", ""])
    for limitation in analysis["limitations"]:
        report_lines.append(f"- {limitation}")

    report_lines.extend(
        [
            "",
            "## 9. 复现",
            "",
            "```powershell",
            "python 04_analysis/build_database.py",
            "powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/validate-literature-database.ps1 -ProjectPath .",
            "powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/summarize-literature-database.ps1 -ProjectPath .",
            "python 04_analysis/analyze_literature.py",
            "```",
            "",
            "技能调用、数据来源与质量边界详见 `05_reports/workflow-invocation-log.md`。",
        ]
    )

    (REPORTS_DIR / "analysis-report.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )

    print(
        f"Analyzed {included_count} records, {len(route_summary)} routes, "
        f"{len(evidence_coverage)} evidence dimensions."
    )


if __name__ == "__main__":
    main()
