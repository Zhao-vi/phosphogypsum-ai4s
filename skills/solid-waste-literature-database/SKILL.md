---
name: solid-waste-literature-database
description: Build a traceable literature database for solid-waste resource recovery research. Use when screening papers, extracting experimental or engineering observations into normalized structured records, mapping evidence across waste types and utilization routes, and reporting research gaps. Do not use to fabricate missing measurements, pool incomparable studies, or replace full-text verification.
metadata:
  short-description: Traceable literature evidence database for solid-waste reuse
---

# 固废资源化文献数据库

把固废资源化文献转化为可查询、可复核、可分析的证据数据库。默认适用于磷石膏、粉煤灰、矿渣、赤泥、煤矸石、尾矿、建筑垃圾和污泥等固体废物，但以项目设定的废物类型和利用路线为准。

## 核心目标

该技能服务于 AI for Science 研究流程：

```text
研究范围 → 文献筛选 → 全文证据提取 → 数据标准化
        → 证据图谱 → 差异与空白识别 → 有限度结论
```

它不只生成论文摘要。每条结构化观测都应能追溯到来源文件、原文引文和页码/章节。

## 不变量

- 先定义废物类型、利用路线、检索日期、纳入/排除标准和数据字段，再开始提取。
- 只提取文献明确报告的内容；未报告写 `NR`，不可从常识或相邻段落推断。
- 每个定量值必须附 `evidence_quote` 和 `source_locator`。
- 保留原始数值与原始单位；归一化值必须另列，并写清换算依据和基准。
- `record_id` 表示一篇文献，`observation_id` 表示一项可独立比较的观测。
- 实验室、中试、工业规模、LCA、综述和模型研究必须区分。
- 不同原料、产品、测试方法或评价边界不满足可比性时，不得直接合并统计。
- AI 提取结果先进入 `draft`，人工核对全文后才能改为 `verified`。
- 结论必须区分描述性证据、组间比较、模型推断和研究空白。

## 建立数据库

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\initialize-literature-database.ps1 `
  -ProjectPath D:\path\to\solid-waste-database `
  -ProjectName "磷石膏资源化文献数据库" `
  -WasteTypes "磷石膏","工业副产石膏"
```

项目结构：

```text
01_sources/       原始 PDF、DOCX、补充材料
02_screening/     文献筛选台账
03_data/          结构化观测数据库
04_analysis/      中间分析和统计结果
05_reports/       证据图谱、研究结论和报告
06_logs/          校验记录与提取日志
```

## 工作流

1. 阅读 [references/workflow.md](references/workflow.md)，先固定研究问题和筛选标准。
2. 按 [references/data-dictionary.md](references/data-dictionary.md) 建立受控词表和字段口径。
3. 使用 `02_screening/screening.csv` 完成题录筛选。
4. 阅读全文，将每个独立结果写入 `03_data/observations.csv`。
5. 对 PDF 使用可用的 PDF 阅读流程并记录页码；对 DOCX/XLSX 使用相应文档或表格流程。
6. 运行校验：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\validate-literature-database.ps1 `
  -ProjectPath D:\path\to\solid-waste-database
```

7. 生成数据库概览：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\summarize-literature-database.ps1 `
  -ProjectPath D:\path\to\solid-waste-database
```

8. 基于实际记录撰写证据图谱和研究结论，使用 [assets/evidence-report-template.md](assets/evidence-report-template.md)。

## 提取策略

- 先提取研究身份、废物来源、利用路线和规模，再提取性能指标。
- 配方、预处理、测试方法和标准属于解释性能的必要上下文，不能遗漏。
- 同一文献报告多个样品、龄期、掺量或指标时，分别创建观测行。
- 范围值、均值、标准差和样本量按原文记录，不擅自取中值。
- 作者结论与数据库综合结论分开存放。
- 证据冲突时保留冲突，不强行合并。

## 综合与结论

建立结论前必须：

1. 检查筛选状态、提取状态和质量等级；
2. 检查单位、基准、龄期、样品条件和测试方法是否可比；
3. 先做描述性统计和证据图谱；
4. 只有在指标定义、材料和实验条件可合理比较时才考虑定量合并；
5. 对异质性、缺失数据、发表偏倚风险和适用范围作明确说明。

技能可以识别证据集中的方向和研究空白，但不能自动把相关关系表述为因果关系，也不能用数据库总体均值代替具体工程条件。

## 交付检查

- 每条纳入文献是否至少有一条可追溯观测，或明确记录“仅背景使用”？
- 每个指标是否包含原始单位、方法和来源引文？
- 数值归一化是否可逆且有说明？
- 实验、中试和工业案例是否已分层？
- 综述性结论是否回查了原始研究？
- 统计合并是否满足可比性前提？
- 最终报告是否列出了不支持回答的问题？
