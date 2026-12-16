<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-article-friendly
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# GEO Article Transformation Method (Empirical v2.0)

This method lightly transforms an existing article into a GEO and AI-search-friendly draft while preserving the original thesis, facts, and voice.

## Depth & Market Modes

- `light`: optimize opening direct answer, heading cadence, and evidence labels while keeping prose close to original.
- `standard` (default): improve all empirical 100-point dimensions with conservative, source-bound structural enhancements.
- `deep`: stronger restructuring plus verified external evidence when explicitly requested (if full 4-format side-by-side HTML/Word/PDF report or full page JSON-LD overhaul is needed, hand off to `yao-geo-content-refiner`).
- Market mode: `domestic` (DeepSeek / 豆包 / 千问 / Kimi / 元宝, Chinese thresholds) or `global` (ChatGPT / Perplexity / Google AIO / Claude, English thresholds).

## 100-Point Empirical Scoring Model

Grounded in GEO Citation Lab (602 prompts / 23,745 citations: semantic alignment `r = 0.432`, numbers `+61.6%`, definitions `+57.3%`, comparisons `+55.3%`, steps `+41.2%`, pure Q&A `-5.7%`) and KDD 2024 GEO (`30%–40%` from citations, statistics, and quotes):

| Dimension | Weight | Empirical Basis & Checkpoints |
| --- | ---: | --- |
| 语义对题与首段直答 | 18 | `r = 0.432`：标题对题、首段 40–60 字定义+直答、覆盖核心用户问句 |
| 量化数字与数据口径 | 15 | `+61.6%`：带单位数字密度（>= 4/千字）、统计年份明确、Key Facts 速览（零虚构二次提炼） |
| 定义与段落可抽取度 | 15 | `+57.3%`：每 200–300 字 H2、段长 25–200 字、**段落作答就绪率 >= 60%**（`<20%` 本项封顶 8/15，`<40%` 封顶 11/15） |
| 结构化对比与步骤块 | 12 | `+55.3%` & `+41.2%`：适用场景具备对比表 `<table>` 与有序步骤 `<ol>`，列表密度 >= 0.43 |
| 具名引语与可信来源 | 15 | KDD 2024：来源可追溯 + 遵守 L1/L2/L3 具名引语安全阀（绝不编造） |
| 实体一致与权威信号 | 10 | 品牌/主体/产品拼写统一、作者/机构/官网与文末轻量实体卡、可选轻量 JSON-LD |
| 表达流畅与短句可读 | 10 | 平均句长 25–35 字（英文 15–22 words）、术语首次定义、清除空洞营销词 |
| 新鲜度与边界稳健 | 5 | 可见更新日期、明确适用边界与限制条件、合理关联邻近概念 |
| **风险扣分项** | **penalty** | 纯问答占比 `>25%`（`-5.7%` 风险）、模糊绝对词、编造数据/引语、HTML 缺陷（双 H1/截断 Meta/HTTP 链接/无 nofollow 外链/缺 alt） |

## Core Transformation Rules

### 1. Title & Publish Metadata (Keep Original + Offer Upgrade)
- Keep the original title for comparison; always provide `1–3` query-aligned title options (`20–32 字` zh / `40–64 chars` en), a non-truncated Meta Description (`70–120 字` zh / `120–155 chars` en), and a paste-ready lightweight JSON-LD (`Article` + `Organization` + optional `FAQPage`).

### 2. Zero-Fabrication Number Extraction & Evidence Labels
- Label provenance when helpful: `原文支持`, `外部已核验`, `建议补充`.
- When external stats are absent, extract verifiable internal numbers from the source (cost/friction, capability count, scenario count, step count) for `Key Facts`.
- Never invent studies, percentages, sample sizes, dates, or quotes; place gaps in `[建议补充来源/口径/引语：...]`.

### 3. 3-Tier Attributed Quote Safety Valve
- `L1`: Real attributed quote supplied or verified -> render `<blockquote>`.
- `L2`: Source contains official vision + named contact -> draft `<blockquote>` explicitly tagged `【待发言人确认署名与原话】`.
- `L3`: No speaker/quote -> omit from body and list in `需要用户补充或确认的内容`.

### 4. Micro-Structure & HTML Lightweight Checks
- Keep FAQ share `<= 25%` of body text; split paragraphs > 200 zh chars (120 en words) and long sentences > 45 zh chars (28 en words).
- When input is `.html`/`.htm`, run `scripts/check_article_friendly.py` to flag duplicate H1, truncated Meta, `http://` links, external links missing `rel="nofollow sponsored noopener"`, generic anchor ratio `> 5%`, and images missing `alt`/`figcaption`.
