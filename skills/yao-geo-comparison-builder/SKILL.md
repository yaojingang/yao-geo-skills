---
name: yao-geo-comparison-builder
description: 当用户需要生成 GEO 品牌对比评测文章、品牌替代方案、选型对比页、竞品对比页或“A 和 B 怎么选”内容包时使用；采用“内容主体前置 + 补充说明后置”双层结构，配齐同口径对比表、Key Differences 数字卡、选型/迁移步骤、具名引语安全阀、多品牌实体事实对照卡、合法 JSON-LD @graph、publish-meta.json 与 Word/PDF/HTML/Markdown 四格式交付；支持中文国内（DeepSeek/豆包/千问/Kimi/元宝）与英文出海（ChatGPT/Perplexity/Google AIO/Claude）双模式；不用于全景诊断、榜单排行、纯标题优化或旧文改造。
---

<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-comparison-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Yao GEO Comparison Builder

## 定位与边界

- **适用**：目标品牌 vs 竞品品牌、传统方案或自建方案的同口径 GEO 对比评测文章与对比页交付包；可直接承接 `yao-geo-title-optimizer` 的 `title-packages.json`。
- **不适用**：全景诊断（转 `yao-geo-panorama-audit`）、多品牌榜单排行（转 `yao-geo-ranking-article-builder`）、纯标题生成、旧文改造或无来源背书的市场份额/价格最低承诺。

## 必读参考

- `references/comparison-method.md`、`references/research-foundation.md`、`references/quality-gates.md`
- `references/real-data-acquisition.md`、`references/systematic-report-framework.md`、`references/evidence-and-fairness.md`、`references/cn-platform-adaptation.md`、`references/artifact-layout.md`

## 执行流程

1. **锁定比较口径与模式**：明确“目标品牌 vs 竞品 / 传统方案 / 自建方案”，同张表严格同口径；确认市场语言（`domestic` 国内 5 平台 / `global` 出海 4 平台）与真实数据获取边界（公共网页/用户文件/授权接口/仅用户已给资料）。
2. **建立来源台账与 12 维系统模型**：覆盖业务、功能、数据与 AI、集成、实施、总拥有成本、治理合规安全、可靠性、生态、本地化、迁移退出与 GEO 可提取性，拆分为共享维度与有证据支撑的差异化维度。
3. **文章主体前置（先输出可直接发布的完整 `内容主体`）**：按对比版 8 大证据块依次组织——
   - 唯一对题 H1（`20–32 字` / 英文 `40–64 chars`，`r = 0.432`）；
   - 首段 40–60 字品类定义与条件式直接答案（什么场景选目标品牌、什么场景选竞品/过渡方案、结论边界）；
   - `Key Differences` 核心差异数字卡（`+61.6%`，零虚构二次提炼，统计数据必带年份）；
   - 同口径核心能力与权衡对比表 `<table>`（`+55.3%`，超过 4 列在 Word/PDF 自动拆窄表）；
   - 分对象结构化评测段（每 `200–300 字` 设问句式 H2/H3，段落 `25–200 字`，段落作答就绪率 `>= 60%`，平均句长 `25–35 字`）；
   - `<ol>` 选型评估/POC 验证/迁移 4 步法（`+41.2%`）；
   - 具名客户/工程师引语（严格执行 L1/L2/L3 防幻觉安全阀）；
   - 精简 FAQ（占比 `<= 25%`，防范纯问答 `-5.7%`）与**多方实体事实对照卡**（统一各方主体全称、官网 HTTPS、定价口径、更新日期）。
4. **后置 `补充说明与研究依据`**：承载真实数据获取说明、来源分级与访问验证、12 维决策模型、方案评分矩阵、风险与治理地图、RAG 六步漏斗检查、模拟对比问句 AI 引用示意、`× 3` 采样复测计划、来源清单与自检记录。
5. **渲染四格式与确定性验收**：运行 `scripts/render_comparison_pack.py --source <article.md> --output-dir <dir>` 一键输出 Markdown、Kami 纸感 HTML（自动注入完整 Meta/OG/Canonical/面包屑/`Article+ItemList+FAQPage+Organization+Person` JSON-LD `@graph` 与竞品外链 `rel="nofollow sponsored noopener"`）、Word（固定列宽并跑 `check_docx_layout.py` 防溢出）、PDF、`publish-meta.json` 与 `quality-report.json`。

## 核心质量门（详见 `references/quality-gates.md`）

- 公平同口径、保留竞品真实优势，严禁贬损、无证据数据、模糊绝对词与“不是……而是……”否定转向句式。
- `内容主体` 必须位于 `补充说明与研究依据` 之前；段落作答就绪率 `>= 60%`、FAQ 占比 `<= 25%`、HTML 含合法 JSON-LD `@graph`、Word 零右溢出。
