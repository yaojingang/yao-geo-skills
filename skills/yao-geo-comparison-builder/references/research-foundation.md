<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-comparison-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# 研究基础：GEO-CITER-S v2.0 框架

本 skill 采用 `GEO-CITER-S v2.0`（Comparison scope、Information gain、Traceable evidence、Equitable comparison、Repair loop、Systematic completeness），并接入 GEOLab 实证量化基准与 Schema.org 结构化标准。

## 权威标准与实证研究映射

| 标准 / 研究 | 关键实证与原则 | 对对比评测内容的约束 |
| --- | --- | --- |
| **GEO Citation Lab（602 Prompt / 23,745 引用 / 72 维）** | 语义对题度 **`r = 0.432`**；含数字 **`+61.6%`**、含定义 **`+57.3%`**、含对比 **`+55.3%`**、含步骤 **`+41.2%`**；纯问答 **`-5.7%`**。 | 对比页前置定义与条件直答，配齐数字卡、同口径对比表与 `<ol>` 选型验证步骤；段落作答就绪率 `>= 60%`，FAQ 占比 `<= 25%`。 |
| **GEO（KDD 2024, arXiv:2311.09735）** | 引用来源、统计数据与权威引语带来 `30%–40%` 生成式可见度提升。 | 所有品牌差异化结论绑定来源 ID、年份数字与符合安全阀的具名证言。 |
| **RAG & Self-RAG（arXiv:2005.11401 / 2310.11511）** | 检索归因与自反思校验决定事实准确性。 | 建立来源访问验证台账，运行 `render_comparison_pack.py` 自动复检并执行 `× 3` 重复测量。 |
| **ISO/IEC 25010:2023 & NIST AI RMF 1.0** | 软件产品质量特性分层与 AI 风险治理闭环。 | 支撑 12 维选型模型与风险治理地图，输出可审计边界结论。 |
| **Schema.org & W3C WCAG 2.2** | 机器可读实体与可访问 Web 结构。 | 自动生成 `Article + ItemList + FAQPage + Organization + Person + BreadcrumbList` JSON-LD `@graph`、完整 Meta/OG/Canonical、商业外链 `nofollow sponsored` 与可访问 sticky 目录。 |
