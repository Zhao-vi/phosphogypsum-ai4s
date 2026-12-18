# 磷石膏资源化文献证据图谱

公开网站：<https://zhao-vi.github.io/phosphogypsum-ai4s/>

公开仓库：<https://github.com/Zhao-vi/phosphogypsum-ai4s>

这是一个面向真实科研需求的 AI4S 数据分析与可视化项目：先建立一个可复用的固废资源化文献数据库 Agent Skill，再调用该 Skill 对真实 PubMed 文献元数据和摘要进行筛选、结构化、校验、定量统计和可视化，最后生成可部署到 GitHub Pages 的研究报告网站。

## 核心结果

- PubMed 总匹配：582 条
- 结构化筛选：前 100 条
- 纳入文献：65 条
- 排除文献：35 条
- 纳入综述/文献分析：17 条
- 非综述记录：48 条
- 分析路线：9 类
- 明确摘要数值：16 条
- 数据质量：全部为 `C / draft`（摘要级、待全文核验）

## 项目结构

```text
01_sources/        PubMed 原始 XML 与检索参数
02_screening/      100 条文献筛选台账
03_data/           65 条结构化摘要观测
04_analysis/       构建、分析脚本，结果 JSON、CSV 和 SVG 图表
05_reports/        分析报告、数据库概览、SKILL 调用记录
06_logs/           校验报告与项目配置
skills/            自建 Agent Skill
data/              网页使用的数据文件
index.html         交互式 GitHub Pages 页面
```

## 自建 SKILL

```text
skills/solid-waste-literature-database/SKILL.md
```

该 Skill 规定输入数据、筛选标准、字段字典、证据引文、缺失值、质量等级、校验规则和结论边界，并提供初始化、校验和概览脚本。

## 复现

```powershell
python 04_analysis/build_database.py
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/validate-literature-database.ps1 -ProjectPath .
powershell -ExecutionPolicy Bypass -File skills/solid-waste-literature-database/scripts/summarize-literature-database.ps1 -ProjectPath .
python 04_analysis/analyze_literature.py
```

本地预览可直接打开 `index.html`，或启动任意静态文件服务器。

## 数据与解释边界

- 数据来自 NCBI PubMed E-utilities 官方 API，检索日期为 2026-12-18。
- 只筛选相关性前 100 条，不代表全部 582 条文献。
- 所有观测均来自摘要，没有虚构全文数据。
- 定量值只在摘要原句明确时人工录入，不跨实验条件合并。
- 研究结论是文献证据图谱结论，不构成技术路线优劣、机制或因果判断。
