---
name: yao-geo-ranking-article-builder
description: 当用户需要基于品牌 Brief、选题配置、关键词、竞品库和可信来源生成 GEO 榜单评测文章（best/top/alternatives/vs/persona/use-case），并输出“内容主体前置 + 补充说明后置”、榜单核心数字卡、采购验证步骤、具名引语安全阀、上榜品牌实体子卡、合法榜单级 JSON-LD @graph、publish-meta.json 与 Word/PDF/HTML/Markdown 四格式文章包时使用；支持中文国内（DeepSeek/豆包/千问/Kimi/元宝）与英文出海（ChatGPT/Perplexity/Google AIO/Claude）双模式；不用于全景诊断、单页审计、纯标题生成、旧文改造或无证据软文排行。
---

<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-ranking-article-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Yao GEO Ranking Article Builder

## 定位与边界

- **适用**：把品牌 Brief、选题配置、关键词、真实竞品库与公开可信来源转化为可追溯 GEO 榜单评测文章及四格式文章包；可直接承接 `yao-geo-title-optimizer` 的 `title-packages.json`。
- **数据边界**：可使用公开网页、官网定价/文档、行业报告、第三方评价与用户提供材料；禁止绕过登录/付费墙/反爬或编造竞品、奖项、价格、客户与引语。
- **不适用**：全景 GEO 诊断、单页技术审计、纯标题优化、旧文改造或无明确品牌/类目的排行。

## 执行流程（`GEO-RANK-SC v2.0`）

1. **输入与模式核验**：确认品牌、官网、类目、区域、市场模式（`domestic` 国内 5 平台 / `global` 出海 4 平台）、合规边界、竞品范围与核验日期；缺关键事实时停止。
2. **来源分层与可达审计**：区分公开可采集、用户提供、需登录/付费与不可访问四类；调用 `scripts/audit_sources.py` 验证 Markdown 内 URL 存活。
3. **评选方法与真实竞品筛选**：优先 5 个资料充分的真实同类竞品；设计 4–6 个行业通用维度 + 1–2 个有证据支撑的差异化维度，明确权重与未公开项降级规则。
4. **文章主体前置（两个一级模块：`内容主体` + `补充说明与参考来源`）**：
   - `内容主体` 配齐榜单版 8 大证据块：唯一对题 H1（`20–32 字` / 英文 `40–64 chars`，`r = 0.432`）→ 首段 40–60 字品类定义与一句话选型结论 → **榜单核心量化事实卡**（入围数、维度数、价格区间、核验年份，`+61.6%`）→ 评选方法 → 核心对比表（`+55.3%`）→ 榜单正文（每 `200–300 字` 设问句式 H2/H3，段落作答就绪率 `>= 60%`，平均句长 `25–35 字`，每个上榜品牌附标准化实体事实子卡）→ **`<ol>` 采购选型/试用验证 4 步法**（`+41.2%`）→ 具名引语（严格执行 L1/L2/L3 安全阀）→ 按场景怎么选 & 采购风险 → 精简 FAQ（占比 `<= 25%`，防范纯问答 `-5.7%`）。
   - `补充说明与参考来源` 承载核验摘要、真实数据获取与可用性、分析完整性地图、关键词地图、平台适配、RAG 六步漏斗检查、模拟 `best/top/vs` 问句 AI 抽取示意、`× 3` 复测计划、Sources 与自检记录。
5. **中立梯度控制与零禁用表达**：目标品牌成为 TOP1 必须有多源公开证据支撑；严禁模糊绝对词与“不是……而是……”等否定转向句式。
6. **四格式渲染与确定性复核**：运行 `scripts/render_ranking_article_pack.py` 生成 Markdown、Kami 风格 HTML（自动注入完整 Meta/OG/Canonical/面包屑/`Article+ItemList+FAQPage+BreadcrumbList+Organization+Person` JSON-LD `@graph` 与商业外链 `rel="nofollow sponsored noopener"`）、PDF、Word、`publish-meta.json` 与 `quality-report.json`。

## 必读参考

- `references/skill-method.md`、`references/research-foundation.md`、`references/quality-gates.md`、`references/evidence-and-ranking-rules.md`、`references/data-acquisition.md`、`references/artifact-layout.md`。
