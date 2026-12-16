<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-ranking-article-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# 质量门（v2.0）

## 1. 内容与 GEOLab 定量可抽取门禁（由 `scripts/check_geo_readiness.py` 校验）

- **文章主体前置**：一级模块先是 `内容主体`，再是 `补充说明与参考来源`；开头 30% 不连续堆砌生产过程表格。
- **元数据与对题性**：唯一 H1、Title `20–32 字`（英文 `40–64 chars`）、Meta Description `70–120 字`（英文 `120–155 chars`）完整无截断；首段 2 句内给出选型直答。
- **微结构与 8 大证据块**：每 `200–300 字` 设问句式 H2/H3，段落 `25–200 字`、**段落作答就绪率 `>= 60%`**、平均句长 `25–35 字`、统计数字标明年份、具备榜单核心数字卡 + 核心对比表 + `<ol>` 采购验证步骤 + 上榜品牌标准实体子卡 + 精简 FAQ（占比 `<= 25%`）。
- **具名引语安全阀**：L1 实名授权直接写入 `<blockquote>`，L2 原稿官方表态标待确认，L3 无来源正文省略并记入待补充清单，严禁伪造。

## 2. 证据中立与表达纪律

- 价格、功能、集成、融资、客户、案例、奖项、认证、评分与资质必须带来源编号与核验日期；目标品牌排 TOP1 必须有多源证据支撑。
- 不虚构竞品、不改竞品名称、不把不同类目硬排一榜；零模糊绝对词，零“不是……而是……”否定转向句式，不暴露后台工作流词。

## 3. 技术合规与四格式排版门禁

- 四格式报告（`.md`/`.html`/`.pdf`/`.docx`）真实存在、同源非空，并产出 `publish-meta.json` 与 `quality-report.json`（含 `geo_readiness_metrics`）。
- HTML 必须注入合法榜单级 JSON-LD `@graph`（`Article + ItemList + FAQPage + BreadcrumbList + Organization + Person`）、完整 Meta/OG/Canonical、可点击面包屑、动态版权年份与外链 `rel="nofollow sponsored noopener"`，泛化锚文本 `<= 5%`。
- HTML 保持白底、Kami 色板、无 `rgba()` 与 sticky 导航 `.report-nav`；Word 表格固定布局且零右溢出；PDF A4 无裁切。
