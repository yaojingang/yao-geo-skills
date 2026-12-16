---
name: yao-geo-title-optimizer
description: 当内容团队需要为文章、FAQ、对比页、榜单页或专题页生成 GEO 标题候选库、基于 GEOLab 实证权重（对题度 r=0.432）做评分与合规过滤、输出“SEO Title + 唯一 H1 + Meta Description + OG + JSON-LD headline”头部元数据套件，并完成“标题 → 8 大证据块文章结构”映射与四格式报告时使用；支持中文国内（DeepSeek/豆包/千问/Kimi/元宝）与英文出海（ChatGPT/Perplexity/Google AIO/Claude）双模式；不用于纯文字润色、全文改写或通用品牌口号。
---

<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-title-optimizer
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Yao GEO Title Optimizer

## 定位与边界

- **适用**：GEO 标题库生成、公关发布型标题重构、多维加权评分、合规与防关键词蚕食检测、头部元数据套件输出及“标题 → 8 大证据块结构”映射。
- **不适用**：全文改写（转 `yao-geo-content-refiner` 或 `yao-geo-article-friendly`）、整篇科普/对比/榜单正文生成（转对应 builder）、纯文案润色或品牌 Slogan 创作。

## 输入要求

- 核心词、目标问句集、品牌与竞品、目标文章类型、区域与市场模式（`domestic` 国内 / `global` 出海 / `bilingual`）、项目日期、是否允许年份/月份锚点。
- 品牌与行业资料、合规禁用词及可选真实数据输入（公开 URL 可运行 `scripts/collect_yao_geo_title_evidence.py` 生成证据快照）。

## 核心逻辑与实证权重

1. **解析实体、意图与 RAG Step 1/2 断点**：锁定主实体、用户核心问句、场景约束与子查询扩展方向。
2. **打破公关自嗨标题**：将“某公司发布某产品”式标题重构为“核心问句词/品类 + 关键差异点前置 + 品牌”结构（`r = 0.432` 最强预测因子）。
3. **双语长度与防蚕食规则**：
   - 中文 Title `20–32 字`，Meta Description `70–120 字` 完整结论（不截断）；
   - 英文 Title `40–64 chars`（按半字折算 `20–32`），Meta Description `120–155 chars` 完整结论；
   - 保证 `Title / 唯一 H1 / 首段` 主题一致，同站多页防标题重复与关键词蚕食。
4. **品牌隔离与合规拦截**：中立榜单、对比、评测、选购类标题禁止出现目标品牌或竞品名（除非明确要求品牌对比）；拦截无证据绝对词（最佳/第一/唯一/保证收录等）与禁用否定转向句式。
5. **GEOLab 实证加权评分**：`intent_match` 占 **30%**（对齐 `r = 0.432`）、`citation_potential` **18%**、`entity_clarity` **16%**、`differentiation` **16%**、`compliance` **12%**、`freshness` **8%**。
6. **映射 8 大证据块与 `× 3` 采样**：每条入选标题必须映射到正文配套证据块——首段 40–60 字定义句、Key Facts 数字卡（`+61.6%`）、定义背景（`+57.3%`）、对比表（`+55.3%`）、有序步骤（`+41.2%`）、具名引语、企业事实卡与克制 FAQ（占比 `<= 25%`，防范纯问答 `-5.7%`）；平台验证遵循 `× 3` 重复测量原则。

参考框架：[Systematic Reporting Framework](references/systematic-reporting-framework.md)。

## 平台双模式适配

- **国内模式（`domestic`）**：元宝/豆包偏自然中文问句与生活/业务场景；千问/Kimi 偏清晰维度、来源编号与长文结构；DeepSeek 偏因果判断链与权重框架。
- **出海模式（`global`）**：ChatGPT Search 偏直答结论+定价/规格前置；Perplexity 偏量化对比维度；Google AI Overviews 偏单 H1 清晰问句与 E-E-A-T。

## 渲染与交接契约

调用 `scripts/render_yao_geo_title_optimizer.py --input <report_input.json> --output-dir <dir>` 产出：
- 四格式报告：`.md`、`.html`（白底 + sticky 导航 + Meta/OG + JSON-LD `@graph`）、`.docx`（固定列宽防溢出）、`.pdf`（A4 打印安全）；
- 跨 Skill 交接包：`title-packages.json`（每条候选的 `seo_title` / `h1` / `meta_description` / `og` / `json_ld_headline` / `required_evidence_blocks`，可供 `explainer`/`comparison`/`ranking` 直接消费）；
- 自动质检报告：`quality-report.json`（包含字数区间、标题重复/蚕食相似度、公关标题警告、Meta 截断、合规词、禁用句式、DOCX 表格宽度与 PDF 页数验证）。
