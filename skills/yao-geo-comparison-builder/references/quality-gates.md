<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-comparison-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# GEO 品牌对比内容质量门（v2.0）

- **内容主体前置**：`内容主体` 必须位于 `补充说明与研究依据` 之前，读者不看附录即可获得完整选型判断。
- **公平同口径与零虚构**：同表同口径、保留竞品真实优势；禁止未经核验的市场份额、客户数、价格承诺、模糊绝对词、假引语与“不是……而是……”否定转向句式。
- **GEOLab 定量可抽取门禁（由 `scripts/check_geo_readiness.py` 校验）**：
  - 唯一 H1、Title `20–32 字`（英文 `40–64 chars`）、Meta Description `70–120 字`（英文 `120–155 chars`）完整无截断；
  - H2 间隔 `200–300 字`（英文 `150–250 words`）、段落作答就绪率 `>= 60%`、平均句长 `25–35 字`、统计数字标明年份、包含对比表与 `<ol>` 步骤、FAQ 占比 `<= 25%`；
  - 包含多方实体事实对照卡，全页品牌拼写一致。
- **技术与外链合规**：HTML 必须包含合法 JSON-LD `@graph`、完整 Meta/OG/Canonical、`<html lang>`、可点击面包屑、动态版权年份及竞品/外部链接 `rel="nofollow sponsored noopener"`，泛化锚文本 `<= 5%`，输出 `publish-meta.json`。
- **四格式与版式门禁**：必须交付 Word、PDF、HTML、Markdown 四格式及 `quality-report.json`（含 `geo_readiness_metrics`、`docx_layout_profile`、`html_navigation_check`）；HTML 遵循 Kami 暖纸规范（无 `rgba()`、固定目录 `aria-label`），Word 表格总宽不溢出页面可用宽度，超 4 列拆成窄表。
