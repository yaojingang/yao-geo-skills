<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-content-refiner
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# 质量门（v2.0）

## 1. 确定性 GEO 定量门禁（由 `scripts/audit_article_geo.py` 自动验证）

- **唯一 H1 与元信息**：`h1_count == 1`，Title 在目标区间（中文 `20–32 字` / 英文 `40–64 chars`），Meta Description 完整无截断（中文 `70–120 字` / 英文 `120–155 chars`）。
- **段落作答就绪率与硬封顶**：改造后文章目标 `direct_ready_rate_pct >= 60%`（`<20%` 内容可抽取封顶 55，`<40%` 封顶 72，`<60%` 封顶 85）。
- **结构与可抽取节律**：H2 间隔 `<= 350 字`（英文 `<= 280 words`），标题层级连续，包含对比表（`<table> >= 1`）、步骤或清晰列表（列表密度 `>= 0.43`）、带单位数字密度达标且统计数字标明年份，FAQ 占比 `<= 25%`。
- **8 大证据块完整度**：覆盖对题标题、首段直答、Key Facts 数字卡、定义背景、结构化对比表、步骤场景、企业事实卡，以及符合 L1/L2/L3 安全阀的具名引语处理。
- **合规与表达**：模糊绝对词 `0` 处，禁用否定转向句式 `0` 处；严禁伪造数据、案例或假引语。

## 2. 技术与 Schema 门禁

- HTML 必须包含合法 `<script type="application/ld+json">` `@graph`（含 `Organization`、`WebSite`、`BreadcrumbList`、`Article`/`NewsArticle`、`FAQPage` 等），且不存在个人账号误标 `Organization`。
- HTML 必须包含 `<html lang>`、`viewport`、`meta description`、`canonical`、`og:*`、可见发布/更新日期与动态版权年份。
- 商业/外部推广链接全量 `https://` 并附加 `rel="nofollow sponsored noopener"`，泛化锚文本 `<= 5%`，图片包含描述性 `alt` 与 `<figure>/<figcaption>` 规范。
- 输出 `publish-meta.json` 与 `quality-report.json`（含 `geo_readiness_metrics`）。

## 3. 交互与四格式排版门禁

- 四格式文件（`.md`、`.html`、`.docx`、`.pdf`）真实存在且非空，无本地绝对路径，无 `rgba()`（保持打印安全）。
- HTML 保留 Kami 暖纸编辑规范（`--brand:#1B365D`、`--ivory:#faf9f5`、serif 标题、sticky 导航栏），并支持并排对比/仅看证据页/代码与效果视图切换、8 模块联动高亮、诊断批注开关、JSON-LD 改写前后对照、RAG 六步漏斗与模拟 AI 回答对比。
- Word 必须检验所有表格 `tblGrid` 总宽小于页面可用宽度，超过 4 列自动转纵向事实卡，长 URL 强制软换行。
- 发现门禁未通过时，必须修复脚本或输入模型后重新生成四格式，禁止手工单改单个输出文件。
