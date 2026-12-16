<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-title-optimizer
Created by: 姚金刚
Date: 2026-05-16
X: https://x.com/yaojingang
-->

# yao-geo-title-optimizer

`yao-geo-title-optimizer` generates GEO title systems for Chinese content production. It is designed for article, FAQ, comparison, brand validation, and topic-hub titles that need to be understood, classified, retrieved, and cited by domestic AI platforms.

The skill outputs Markdown, HTML, Word DOCX, and PDF reports. Word output uses a dedicated fixed-width layout with DOCX table-width inspection to prevent right-side overflow.

The renderer consumes a render-ready `report_input.json`. A raw keyword brief should first be converted into title candidates, scoring, compliance checks, article-structure mapping, and self-review records. The generated quality report now records both DOCX table-width checks and PDF parse/page checks.

The current report standard requires a deeper analysis layer: authoritative reference framework, analysis dimensions, entity-intent matrix, title pattern library, coverage gaps, and publication checklist. HTML reports include sticky section navigation for long-form review.

The skill now includes a public evidence collection helper, `scripts/collect_yao_geo_title_evidence.py`, for lightweight URL snapshots. Reports must distinguish fetched public evidence, user-supplied private evidence, platform answer exports, and unavailable data.

## 2026-12-16 v2.0 实证标准升级

- **成熟度**：`stable`
- **核心升级摘要**：基于 GEOLab 实证权重（语义对题度 r=0.432 占 30%）生成中英双语 GEO 标题库与头部元数据套件（SEO Title 20-32 字 + 唯一 H1 + 完整 Meta Description + OG + JSON-LD），支持公关标题重构、防关键词蚕食、8 大证据块映射与 title-packages.json 交接。
- **实证与技术底座**：已对齐 GEO Citation Lab（`r = 0.432`、数字 `+61.6%`、定义 `+57.3%`、对比 `+55.3%`、步骤 `+41.2%`、纯问答 `-5.7%`）、段落作答就绪率确定性校验、具名引语三级防幻觉安全阀、合法 JSON-LD `@graph`、外链合规与中英双语口径。
