# 自建 SKILL 调用与质量检查记录

## 1. 任务范围

- 科研需求：分析 2015–2026 年磷石膏资源化研究的路线分布、研究类型、证据覆盖与研究空白。
- 数据源：NCBI PubMed E-utilities 官方 API。
- 检索日期：2026-12-18。
- 原始记录：`01_sources/pubmed_phosphogypsum.xml`。
- 检索参数：`01_sources/source-manifest.json`。

## 2. 自建 SKILL

项目仓库内保存的 SKILL：

```text
skills/solid-waste-literature-database/SKILL.md
```

该技能定义：

- 文献筛选台账字段；
- 一条观测对应一个可独立解释结果的数据库结构；
- 原文引文、定位和来源文件要求；
- `NR`、`NA`、`UNCLEAR` 缺失值规则；
- `A/B/C` 证据质量等级；
- `draft / verified / disputed` 提取状态；
- 初始化、校验和概览脚本；
- 证据图谱与研究结论的适用边界。

## 3. 实际调用过程

### 步骤 1：初始化项目

运行项目内 SKILL 脚本：

```powershell
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/initialize-literature-database.ps1 `
  -ProjectPath D:\赵伟芬\github-12.7\solid-waste-ai4s-project `
  -ProjectName "Phosphogypsum Resource Recovery AI4S Project" `
  -WasteTypes "phosphogypsum"
```

生成 `02_screening/`、`03_data/`、`04_analysis/`、`05_reports/`、`06_logs/` 等项目目录。

### 步骤 2：下载真实文献原始数据

使用 PubMed E-utilities：

1. `esearch.fcgi` 检索 582 条匹配记录；
2. 按相关性取前 100 条；
3. `efetch.fcgi` 获取完整题录与摘要 XML。

没有生成或编造文献题录。

### 步骤 3：构建结构化数据库

运行：

```powershell
python 04_analysis/build_database.py
```

输出：

- `02_screening/screening.csv`：100 条题录；
- `03_data/observations.csv`：65 条纳入文献的摘要级观测。

所有记录均为摘要级提取，因此：

- `quality_flag = C`
- `extraction_status = draft`
- 每条记录保留 PubMed 摘要原句；
- 每条记录保留 PMID、DOI、来源 XML 和定位信息。

### 步骤 4：调用 SKILL 校验脚本

```powershell
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/validate-literature-database.ps1 -ProjectPath .
```

结果：

```json
{
  "status": "passed",
  "screening_records": 100,
  "observation_records": 65,
  "errors": [],
  "warnings": []
}
```

### 步骤 5：调用 SKILL 概览脚本

```powershell
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/summarize-literature-database.ps1 -ProjectPath .
```

输出：`05_reports/database-overview.md`。

### 步骤 6：人工核对定量抽取

自动正则初筛发现了“纯度、强度下降率、变异系数”等可能被误识别为回收率的风险。随后改为人工核对摘要原句，只保留 16 条定义明确的数值，并让每条数值绑定其原文支持句。

### 步骤 7：运行定量分析与可视化

```powershell
python 04_analysis/analyze_literature.py
```

生成：

- `04_analysis/analysis-results.json`
- `04_analysis/evidence-map.csv`
- `04_analysis/figures/*.svg`
- `data/analysis-results.json`
- `data/records.json`
- `05_reports/analysis-report.md`
- 交互式 `index.html` 图表与文献浏览器

## 4. 质量边界

- 检索仅覆盖 PubMed 相关性前 100 条，不等于全部 582 条匹配记录。
- 所有观测来自摘要，未逐篇核验全文。
- 路线与证据维度为人工题录筛选加规则化文本分类，存在分类不确定性。
- 所有记录处于 `draft` 状态，不用于严格跨研究定量合并。
- 结论属于文献证据图谱结论，不是材料性能或工程可行性的因果判断。
