# 磷石膏资源化文献证据图谱分析报告

## 1. 研究需求与数据来源

本研究关注 2015–2026 年磷石膏资源化研究的路线分布、研究类型、证据覆盖和研究空白。数据来自 NCBI PubMed E-utilities 官方 API，检索日期为 2026-12-18。

- 检索式：`phosphogypsum AND (utilization OR recycling OR cement OR construction OR building OR road OR backfill OR gypsum OR soil)`
- 数据库匹配总数：582 条
- 按相关性取前 100 条进行结构化筛选
- 原始 XML 与检索参数保存在 `01_sources/`

## 2. 筛选结果

- 结构化筛选：100 条
- 纳入：65 条
- 排除：35 条
- 纳入文献中综述/文献分析：17 条（26.2%）
- 纳入文献中非综述记录：48 条

### 排除原因

| 原因 | 数量 |
|---|---:|
| Environmental, leaching, health, or risk assessment without a directly evaluated resource-recovery product | 20 |
| Agricultural, soil-amendment, or revegetation application outside the built-material/resource-product scope | 12 |
| Title/abstract does not directly evaluate a phosphogypsum resource-utilization route | 2 |
| Published outside the 2015-2026 inclusion window | 1 |

## 3. 路线分布

| 利用路线 | 文献数 | 占比 | 综述数 | 性能 | 环境 | 经济 | 预处理 | 中试/工业 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 跨路线综述与综合评价 | 13 | 20.0% | 9 | 10 | 13 | 8 | 4 | 1 |
| 道路与岩土工程 | 11 | 16.9% | 1 | 10 | 7 | 3 | 3 | 0 |
| 水泥与胶凝材料 | 10 | 15.4% | 1 | 10 | 5 | 3 | 2 | 0 |
| 建筑石膏与建材 | 8 | 12.3% | 1 | 6 | 6 | 1 | 1 | 0 |
| 矿山充填 | 8 | 12.3% | 0 | 8 | 8 | 3 | 3 | 0 |
| 预处理与热处理 | 7 | 10.8% | 3 | 6 | 5 | 1 | 4 | 0 |
| 元素与生物回收 | 4 | 6.2% | 2 | 4 | 3 | 0 | 4 | 0 |
| 环境功能材料 | 3 | 4.6% | 0 | 3 | 3 | 1 | 2 | 0 |
| 聚合物复合材料 | 1 | 1.5% | 0 | 1 | 1 | 0 | 1 | 0 |

## 4. 年度分布

| 年份 | 纳入文献 | 非综述 | 综述 |
|---:|---:|---:|---:|
| 2017 | 3 | 3 | 0 |
| 2018 | 0 | 0 | 0 |
| 2019 | 0 | 0 | 0 |
| 2020 | 1 | 1 | 0 |
| 2021 | 1 | 0 | 1 |
| 2022 | 14 | 9 | 5 |
| 2023 | 14 | 12 | 2 |
| 2024 | 13 | 8 | 5 |
| 2025 | 11 | 11 | 0 |
| 2026 | 8 | 4 | 4 |

年度线性趋势：斜率 1.45 篇/年，Pearson r = 0.72。

## 5. 摘要层面的证据覆盖

| 证据维度 | 数量 | 分母 | 比例 |
|---|---:|---:|---:|
| 性能或技术结果 | 58 | 65 | 89.2% |
| 环境影响相关 | 51 | 65 | 78.5% |
| 经济性相关 | 20 | 65 | 30.8% |
| 预处理或改性 | 24 | 65 | 36.9% |
| 标准或测试方法 | 4 | 65 | 6.2% |
| 明确数值指标 | 16 | 65 | 24.6% |
| 中试/工业规模（非综述） | 1 | 48 | 2.1% |

## 6. 研究结论

### C1 应用路线多元，道路、胶凝、充填与建材构成非综述研究主体

纳入的 65 篇文献中，跨路线综述与综合评价最多（13 篇，20.0%）；非综述研究中最集中的路线是道路与岩土工程（11 篇），其次为水泥与胶凝材料、建筑石膏与建材、矿山充填。

- 证据：cross_route_reviews; road_and_geotechnical
- 限制：路线计数反映文献关注度，不代表技术性能或工程可行性排序。

### C2 摘要中性能与环境相关表述较多，但经济性覆盖明显较低

摘要中涉及性能或技术结果的记录为 58/65（89.2%）；环境影响相关记录为 51/65（78.5%），经济性记录为 20/65（30.8%）。

- 证据：evidence_coverage: performance, environmental, economic
- 限制：环境相关词可能来自浸出、能耗、排放或风险表述，不等同于规范生命周期评价；该比例仅是摘要提及率。

### C3 规模放大证据在摘要中明显不足

在 48 条非综述记录中，仅 1 条在摘要中明确给出中试或工业规模（2.1%），其余规模信息未在摘要中报告或无法确认。

- 证据：scale_reported
- 限制：全文可能报告规模信息；该结论仅描述摘要层面的可识别证据。

### C4 定量结果可提取但可比性不足，不能直接合并排序

仅 16/65 条摘要有可明确绑定的定量结果；标准或测试方法在摘要中明确出现于 4/65 条记录。由于原料、配方、龄期、方法和基准不一致，本分析未进行跨研究均值合并或路线排名。

- 证据：numeric_metric; standards; observations.csv evidence_quote
- 限制：所有记录为 C 级摘要证据且处于 draft 状态，需要全文核验后才能进入严格定量综合。

### C5 年发文量呈描述性上升，但样本仅覆盖前 100 条相关记录

2017–2026 年纳入文献数量与年份的线性斜率为 1.45 篇/年，Pearson r = 0.72。该结果仅描述当前抽样数据库的年度分布。

- 证据：yearly
- 限制：检索仅取 PubMed 相关性前 100 条，不等于全部 582 条匹配文献或全球文献计量全貌。

## 7. 研究空白

- 中试、工业示范与长期运行数据在摘要中报告不足。
- 经济性信息覆盖较低；环境相关表述虽多，但规范生命周期评价的功能单位、边界和年份仍需全文核验。
- 原料来源、杂质组成、预处理、配方、龄期、测试标准和样品量字段存在大量 NR。
- 摘要中的定量结果条件差异大，无法直接合并为单一技术路线排序。
- 需补充全文核验、多数据库检索和更完整的文献计量指标（如引文、作者、国家）。

## 8. 方法局限

- 仅检索并筛选 PubMed 相关性前 100 条记录，而非全部 582 条匹配文献。
- 所有观测均来自摘要，未逐篇核验全文方法、图表和补充材料。
- 路线与证据维度采用人工题录筛选和规则化文本识别，存在分类不确定性。
- 定量值只在原句明确时人工录入，未做单位归一化和跨研究合并。
- 未采集引文数、作者国家、基金和完整全文变量。
- 研究结论为文献证据图谱结论，不构成材料性能或工程可行性的因果判断。

## 9. 复现

```powershell
python 04_analysis/build_database.py
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/validate-literature-database.ps1 -ProjectPath .
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/summarize-literature-database.ps1 -ProjectPath .
python 04_analysis/analyze_literature.py
```

技能调用、数据来源与质量边界详见 `05_reports/workflow-invocation-log.md`。
