# 固废资源化文献数据库数据字典

## 表 1：文献筛选台账

文件：`02_screening/screening.csv`

一行代表一条独立文献记录。

| 字段 | 必填 | 说明 |
|---|---|---|
| `record_id` | 是 | 项目内唯一文献编号，建议使用 `SW0001` 格式 |
| `citation_key` | 是 | 引用键，例如 `Author2026` |
| `title` | 是 | 原始题名 |
| `authors` | 是 | 作者；可使用 `First et al.` |
| `year` | 是 | 出版年 |
| `venue` | 否 | 期刊、会议、报告或学位论文来源 |
| `doi` | 否 | 不包含 `https://doi.org/` 前缀也可以，但全库必须统一 |
| `language` | 否 | 原文语言 |
| `source_file` | 是 | `01_sources/` 下的文件名或相对路径 |
| `screening_status` | 是 | `pending`、`include`、`exclude`、`maybe` |
| `exclusion_reason` | 条件必填 | 排除时必填，写具体原因 |
| `priority` | 否 | `high`、`medium`、`low` |
| `notes` | 否 | 筛选备注 |

## 表 2：结构化观测数据库

文件：`03_data/observations.csv`

一行代表一个可以独立解释或比较的观测。同一文献可以有多个观测。

### 标识与来源

| 字段 | 必填 | 说明 |
|---|---|---|
| `record_id` | 是 | 对应筛选台账中的文献编号 |
| `observation_id` | 是 | 全库唯一观测编号，建议使用 `SW0001-O001` |
| `citation_key` | 是 | 引用键 |
| `title` | 是 | 文献题名 |
| `year` | 是 | 出版年 |
| `source_file` | 是 | 原始来源文件 |
| `source_locator` | 是 | 页码、章节、表号或图号 |
| `evidence_quote` | 是 | 支持该观测的原文片段，不翻译或改写 |

### 材料与路线

| 字段 | 必填 | 说明 |
|---|---|---|
| `waste_type` | 是 | 固废类型，例如 `phosphogypsum` |
| `waste_source` | 否 | 产地、工艺或副产来源；未知写 `NR` |
| `country_region` | 否 | 国家或地区 |
| `utilization_route` | 是 | 资源化路线，例如 `cement_retarder`、`building_gypsum`、`road_base`、`mine_backfill` |
| `product` | 否 | 最终产品或材料 |
| `pretreatment` | 否 | 水洗、煅烧、中和、浮选等 |
| `formulation` | 否 | 掺量、配比或其他组成条件 |

### 研究类型与规模

| 字段 | 建议取值 |
|---|---|
| `study_type` | `lab`、`pilot`、`industrial`、`field`、`lca`、`review`、`modeling`、`standards` |
| `scale` | 原文报告的规模；未知写 `NR` |
| `sample_size` | 样品数、批次数或工程案例数；未知写 `NR` |

不要把实验室小试、中试和工业应用放在同一个无分层的结论中。

### 性能指标

| 字段 | 说明 |
|---|---|
| `metric_name` | 原始指标名，例如 `28d_compressive_strength` |
| `metric_value` | 原文数值；范围、均值、标准差按原文结构保留 |
| `metric_unit` | 原始单位 |
| `normalized_metric_name` | 统一后的指标名称，无法统一时写 `NR` |
| `normalized_value` | 归一化数值；无法可靠换算时写 `NR` |
| `normalized_unit` | 归一化单位 |
| `measurement_basis` | 干基、湿基、产品质量或其他基准 |
| `test_method` | 试验和检测方法 |
| `standard` | 引用的国家、行业或国际标准 |

归一化不能丢失原始值。任何换算都必须在 `notes` 中注明公式或依据。

### 经济与环境信息

| 字段 | 说明 |
|---|---|
| `economic_metric` | 成本、收益、投资或运输距离等 |
| `economic_value` | 经济指标数值 |
| `economic_unit` | 经济单位及基准 |
| `environmental_metric` | 能耗、碳排放、污染排放或资源消耗等 |
| `environmental_value` | 环境指标数值 |
| `environmental_unit` | 环境单位及功能单位 |

不同功能单位或系统边界下的 LCA 结果不得直接平均。

### 证据与质量

| 字段 | 必填 | 说明 |
|---|---|---|
| `finding` | 是 | 对该观测的简短事实描述，不写超越数据的结论 |
| `limitation` | 否 | 作者报告的局限或数据库整理者识别的问题 |
| `quality_flag` | 是 | `A`、`B`、`C`，定义见下 |
| `extraction_status` | 是 | `draft`、`verified`、`disputed` |
| `notes` | 否 | 换算、冲突、歧义和其他说明 |

质量等级：

- `A`：全文可得，实验条件、方法、数值和原文证据完整。
- `B`：全文可得，但关键方法、样本量或单位信息部分缺失。
- `C`：仅有摘要、二手转述，或证据定位存在明显不确定性。

## 缺失值

- `NR`：文献未报告。
- `NA`：该字段不适用于此研究。
- `UNCLEAR`：文献可能有报告，但当前无法确认。

禁止用 `0` 表示未报告。
