<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-explainer-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# 研究基础（实证基准 v2.0）

本 skill 采用 `GEO-EXPLAIN-SYS v2.0` 框架，融合 GEOLab 实证量化因子、KDD 2024 GEO 研究与结构化工程标准。

## 论文、实证与标准映射

| 研究或标准 | 关键结论 | 对科普内容的硬性约束 |
| --- | --- | --- |
| **GEO Citation Lab（602 Prompt / 23,745 引用 / 72 维特征）** | 语义对题度 **`r = 0.432`** 为最强预测因子；含数字 **`+61.6%`**、含定义 **`+57.3%`**、含对比 **`+55.3%`**、含步骤 **`+41.2%`**；纯问答格式 **`-5.7%`**。 | 标题与首段强对题；正文配齐 Key Facts 数字卡、定义段、选型对比表与 `<ol>` 步骤；FAQ 字数占比 `<= 25%`；段落作答就绪率 `>= 60%`。 |
| **GEO: Generative Engine Optimization（KDD 2024, arXiv:2311.09735）** | 引用来源、统计数据与权威引语带来约 `30%–40%` 生成式可见度提升。 | 关键论断绑定来源账本、带年份统计数据与符合 L1/L2/L3 安全阀的具名引语。 |
| **RAG（arXiv:2005.11401） & WebGPT（arXiv:2112.09332）** | 事实质量取决于可检索、可定位的一手证据与清晰归因。 | 来源账本逐条记录定位、日期与用途；按 RAG 六步漏斗核对可抽取断点。 |
| **Lost in the Middle（arXiv:2307.03172）** | 长上下文模型优先利用开头与结尾信息。 | 首段放 80–120 字独立直答与 Key Facts，每 200–300 字用问句 H2 锚定实体，结尾放实体事实卡与来源账本。 |
| **Chain-of-Thought（arXiv:2201.11903） & Compositionality Gap（arXiv:2210.03350）** | 显式分步与多跳子问题拆解显著降低复杂问题推理缺口。 | How-to 与选型路径必须拆成编号步骤、条件分支与检查清单。 |
| **STORM（arXiv:2402.14207）** | 多视角大纲规划提升长文系统完整性。 | 先完成读者场景、意图矩阵与缺口扫描，再生成流畅可发布正文并将过程材料后置。 |
| **Schema.org（Article / HowTo / FAQPage / Organization / Person / BreadcrumbList）** | 机器可读实体与结构化数据直接提升可理解度。 | 渲染器自动输出合法 JSON-LD `@graph` 与 `publish-meta.json`，并在正文尾部配统一实体事实卡。 |
| **Google Search Central / Core Web Vitals / WCAG 2.2** | 优质页面体验、清晰语义与可访问导航是搜索与 AI 抓取基础。 | 单 H1、完整 Meta/OG/Canonical、描述性锚文本（泛化 `<= 5%`）、图片 `alt`+`figcaption`+`loading="lazy"`、外链 `nofollow sponsored`、固定可访问目录。 |
| **重复测量原则（`× 3`）** | AI 平台问答存在采样波动，单次结果只作参考。 | 效果监测计划采用每问句至少 `× 3` 重复采样记录可见度与署名稳定性。 |
