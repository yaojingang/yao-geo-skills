---
name: yao-geo-content-refiner
description: 当用户需要把已有官网页、公关稿、白皮书、长 SEO 文或产品页深度重构为“AI 可引用证据页”，完成 4 项底层技术与合规改造（单 H1、完整 Meta、JSON-LD @graph、外链/图文合规）、8 大证据块重构、原子事实卡、RAG 六步漏斗诊断、模拟 AI 问答与并排对比交互 HTML + Word/PDF/Markdown 四格式包时使用；支持中文国内（DeepSeek/豆包/千问/Kimi/元宝）与英文出海（ChatGPT/Perplexity/Google AIO/Claude）双模式；轻量单文件 Markdown 快改请转用 yao-geo-article-friendly。
---

<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-content-refiner
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Yao GEO Content Refiner

## 定位与边界

面向官网核心页、公关宣传稿、白皮书和既有 SEO 长文的**深度 GEO 证据页重构**工作流。

- **适用**：需要系统体检、4 项底层技术与合规修复、8 大证据块重构、原子事实卡、真实数据核验计划、JSON-LD `@graph` 代码交付、RAG 六步漏斗分析及并排对比 HTML + Word + PDF + Markdown 四格式包。
- **路由分流**：仅需保留原文框架做轻量单文件 Markdown 快改与评分说明，转用 `yao-geo-article-friendly`；从零写新文转用 `explainer`/`comparison`/`ranking`；纯标题优化转用 `yao-geo-title-optimizer`。
- **禁止**：编造数据/引语/案例/排名承诺；未授权读取登录后台、付费库或隐私数据。

## 必读参考

- `references/content-refinement-method.md`：4 项底层改造 + 8 大证据块 + 原稿零虚构数字提炼 + 具名引语三级安全阀 + RAG 六步漏斗。
- `references/research-backed-framework.md`：GEOLab（23,745 引用）实证权重、KDD 2024、`× 3` 复测原则与双语定量阈值。
- `references/quality-gates.md`：段落作答就绪率硬封顶、HTML/JSON-LD/外链/锚文本/图文合规与四格式排版门禁。
- `references/data-access-and-verification.md`、`references/evidence-and-fact-rules.md`、`references/platform-adaptation.md`、`references/artifact-layout.md`。

## 执行流程

1. **界定输入与模式**：确认原文（文本/Markdown/HTML/URL）、目标品牌与法律主体、目标问题、目标市场（`domestic` 国内 5 平台 / `global` 出海平台 / `bilingual`）、可用来源与禁止扩写范围。
2. **运行原文确定性体检**：调用 `scripts/audit_article_geo.py` 扫描原稿，输出四维得分、段落作答就绪率、H1/H2 间隔、平均句长、带单位数字密度、模糊词、HTML/JSON-LD/外链/图片缺陷与 RAG 六步断点。
3. **建立真实数据与原子事实台账**：按公开网页/用户提供/授权接口/不可访问分层，拆分原子事实卡（主体、属性、数值、时间、来源、边界、核验状态）；缺外部数据时用“零虚构数字二次提炼法”从原文提取成本/能力数/场景数/步数。
4. **执行 4 项底层技术与合规改造**：
   - 修复双 H1/缺 H1，重写唯一对题 H1（`r = 0.432`）与 `20–32 字`（英文 `40–64 chars`）SEO Title；
   - 重写完整不截断 Meta Description（`70–120 字` / `120–155 chars`）及 OG、Canonical、`<html lang>`、面包屑；
   - 修正实体错标（严禁个人账号充当 `Organization`），生成合法 JSON-LD `@graph`（`Organization`+`WebSite`+`BreadcrumbList`+`Person`+`Article`/`NewsArticle`+`Product`/`SoftwareApplication`/`Offer`+`FAQPage`）；
   - 升级外链为 `https://`，商业/推广外链附加 `rel="nofollow sponsored noopener"`，泛化锚文本 `<= 5%`，补齐图片 `alt` 与 `<figure>/<figcaption>`，合并去重冲突联系方式。
5. **重构正文 8 大证据块**：`M1` 对题标题 → `M2` 首段 40–60 字定义直答 → `M3` Key Facts 数字卡（`+61.6%`）→ `M4` 定义与背景（`+57.3%`）→ `M5` 结构化对比表（`+55.3%`）→ `M6` `<ol>` 步骤与场景（`+41.2%`）→ `M7` 具名引语（严格执行 L1/L2/L3 防幻觉安全阀）→ `M8` 企业事实卡（与 JSON-LD 一一对应）；控制 FAQ 字数 `<= 25%`（防范 `-5.7%`）。
6. **RAG 漏斗与模拟 AI 验证**：逐级对照 RAG 六步漏斗展示原稿断点与改写打通点，附 3 组典型用户问句的改写前后模拟 AI 引用对比与 `× 3` 重复测量追踪计划。
7. **渲染四格式与自动复检**：运行 `scripts/render_content_refiner_bundle.py` 生成 Markdown、Kami 暖纸交互并排对比 HTML（支持并排/仅看证据页/代码与效果切换、8 模块高亮、批注开关、JSON-LD 对照）、Word、PDF、`publish-meta.json` 与 `quality-report.json`，并运行 `audit_article_geo.py --before ... --after ...` 验证跃升达标。

## 输出契约

- 四格式交付：`*.md`、`*.html`（Kami 交互并排对比 + sticky 导航 + 合法 JSON-LD `@graph`）、`*.docx`（固定列宽防溢出）、`*.pdf`（A4 打印安全）。
- 机器交接文件：`publish-meta.json`（标准发布元数据与 JSON-LD）与 `quality-report.json`（含 `geo_readiness_metrics` 确定性指标、Before/After Delta、DOCX 与 HTML 门禁结果）。
