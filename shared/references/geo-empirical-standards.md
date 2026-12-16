<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-skills
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# GEO Empirical Standards & Evidence-Page Specification

This shared reference defines the empirical thresholds, evidence-page architecture, safety valves, and cross-skill contracts used across all 6 GEO article skills (`yao-geo-title-optimizer`, `yao-geo-explainer-builder`, `yao-geo-comparison-builder`, `yao-geo-ranking-article-builder`, `yao-geo-content-refiner`, `yao-geo-article-friendly`).

## 1. Empirical Evidence Baseline

- **GEO Citation Lab Dataset**: 602 prompts across 3 AI search platforms, 23,745 AI citation records, and 72 page features.
  - Strongest predictor: **Semantic topic alignment (`r = 0.432`)**, outperforming vector similarity (`0.356`) and generic content quality (`0.292`).
  - Four positive absorption factors:
    - **Quantified numbers**: `+61.6%` average citation impact
    - **Clear definitions**: `+57.3%`
    - **Structured comparisons (`<table>`)**: `+55.3%`
    - **Ordered steps (`<ol>`)**: `+41.2%`
  - Negative warning factor: **Pure Q&A format**: `-5.7%` (keep FAQ word share `<= 25%` of body text; anchor answers in substantive evidence prose).
- **GEO Foundation Paper (ACM SIGKDD 2024, arXiv:2311.09735)**: Citing sources, adding statistics, and incorporating attributed quotes yield roughly `30%–40%` visibility gains in generative engines.
- **Repeated Measurement Rule (`x 3`)**: Measure AI platform visibility across at least 3 repeated samples per query; treat single-shot outputs as directional only.
- **Technical Standards**: Schema.org (`Organization`, `WebSite`, `BreadcrumbList`, `Article`/`NewsArticle`, `HowTo`, `ItemList`, `Product`/`SoftwareApplication`, `Offer`, `FAQPage`, `Person`), Google Search Central / Core Web Vitals (`LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`), RFC 9309 (`robots.txt`), and `/llms.txt`.

## 2. Bilingual Quantitative Thresholds

| Metric | Chinese (`zh` / Domestic) | English (`en` / Global) | Target & Penalty |
| --- | --- | --- | --- |
| SEO Title length | `20–32 字` | `40–64 chars` (0.5 zh-equiv) | Core intent term front-loaded, unique across site |
| Meta Description | `70–120 字` | `120–155 chars` | Complete one-sentence conclusion, zero mid-word truncation |
| H1 count & alignment | Exactly `1` `<h1>` | Exactly `1` `<h1>` | Aligns with `<title>` and lead paragraph; zero keyword cannibalization |
| Optimal body length | `1,000–3,000 字` | `800–2,000 words` | Avoid thin pages (`<300 字` / `<250 words`) |
| First-screen definition | `40–60 字` | `40–60 words` | Entity + category + key differentiator in opening 1–2 sentences |
| H2/H3 section interval | Every `200–300 字` | Every `150–250 words` | Prefer question-style headings followed immediately by direct answer |
| Paragraph length | `25–200 字` (median `60–120`) | `25–120 words` (median `45–85`) | Split wall-of-text paragraphs |
| Paragraph Answer-Readiness | `>= 60%` direct-ready | `>= 60%` direct-ready | Hard cap on Extractability: `<20% -> 55`, `<40% -> 72`, `<60% -> 85` |
| Average sentence length | `25–35 字` | `15–22 words` | Break run-on sentences (`>45 字` / `>28 words`) |
| Unit-bearing number density | `>= 4.0 / 1,000 字` | `>= 4.0 / 1,000 words` | Attach explicit year/date to statistical figures |
| List density | `>= 0.43` | `>= 0.43` | Combine ordered steps (`<ol>`) and structured bullets |
| FAQ word ratio | `<= 25%` of body | `<= 25%` of body | Prevent pure-Q&A `-5.7%` penalty |
| Generic anchor ratio | `<= 5%` | `<= 5%` | Replace "了解更多/查看详情/Learn more" with descriptive anchors |
| Vague / hype claims | `0` unsupported claims | `0` hype clusters | Remove "行业领先/显著提升/第一/100%/beautiful/innovative" fluff |

## 3. Evidence Page Architecture (4 Technical Fixes + 8 Body Modules)

### 4 Underlying Technical & Compliance Upgrades
1. **Single H1 + Query-Aligned Title (`r = 0.432`)**: Eliminate duplicate/missing H1 and PR-release phrasing; front-load query terms and key differentiators.
2. **Complete Meta Description + OG + Canonical + `lang`**: Output complete self-contained summary, `og:title/description/image/site_name`, self-referencing `canonical`, `<html lang>`, and clickable Breadcrumb nav.
3. **Dual-Entity JSON-LD `@graph`**: Bind verified `Organization` (`name`, `legalName`, `alternateName`, `url`, `logo`, `sameAs`, `address`/`contactPoint`) + `Person` (author) + `WebSite` + `BreadcrumbList` + content/product type (`Article`/`HowTo`/`ItemList`/`Product`/`SoftwareApplication` + `Offer` + `FAQPage` + optional `speakable`). Never assign personal usernames as `Organization`.
4. **Outbound Link, Contact & Image Compliance**: Enforce `https://` (zero mixed content), add `rel="nofollow sponsored noopener"` on commercial/external promotional links, remove tracking params (`utm_*`) from internal links, deduplicate conflicting contacts, and enforce image `alt` + `<figure>/<figcaption>` + `width`/`height` + `loading="lazy"`.

### 8 Evidence Modules (Zero Fabrication)
1. **M1 Query-Aligned H1** (`r = 0.432`)
2. **M2 Direct Answer Lead** (40–60 words / 80–120 chars summarizing what, who, cost/threshold, key differentiator)
3. **M3 Key Facts at a Glance** (`+61.6%` — 3–6 verifiable quantified anchors)
4. **M4 Definition & Scope** (`+57.3%` — category classification, problem solved, capability summary)
5. **M5 Structured Comparison Table** (`+55.3%` — standard `<table>` contrasting alternatives)
6. **M6 Ordered Steps & Use Cases** (`+41.2%` — `<ol>` actionable workflow + applicable scenarios)
7. **M7 Attributed Quote** (`<blockquote>` governed by the 3-tier safety valve below)
8. **M8 Verified Entity Fact Card** (legal name, brand/product name, headquarters, official HTTPS URL, pricing model, single verified contact, author & visible update date — synced 1:1 with JSON-LD)

## 4. Zero-Fabrication Number Extraction Method

When source text lacks external statistics, extract up to 4 verifiable internal quantities without inventing metrics:
1. **Cost / Friction**: `$0`, `0 app downloads`, `0 account sign-ups`, published pricing tiers, deployment days.
2. **Capability Count**: Exact count of core features listed in the source (e.g., `7 core capabilities`).
3. **Scenario / Category Count**: Exact count of supported scenarios or audiences (e.g., `9 event types`).
4. **Workflow Step Count**: Exact count of ordered steps (e.g., `4 steps`).

## 5. 3-Tier Attributed Quote Safety Valve (`anti-hallucination = 5`)

- **L1 Verified**: Speaker name, role/org, and verbatim quote exist in supplied inputs or verified public sources -> render standard `<blockquote>` with attribution.
- **L2 Source-Grounded Draft**: Official company vision/roadmap exists in the source along with a named company contact -> convert to structured `<blockquote>` draft explicitly tagged `[Pending speaker confirmation of wording and title]`.
- **L3 Unavailable**: Never invent a speaker or quote. Omit from body prose and record `[Recommended addition: attributed quote from verified customer/engineer/executive]` in the supplement checklist.

## 6. RAG 6-Step Funnel & Platform Dual Mode

Map article strengths and gaps across all 6 RAG stages:
`01 Query Understanding -> 02 Sub-Query Expansion -> 03 Candidate Retrieval -> 04 Reranking & Trust Filtering -> 05 Passage Extraction -> 06 Generation & Citation`

- **Domestic Mode (`domestic`)**: DeepSeek (logic chain & weights), Doubao (conversational direct answer & quick picks), Tongyi Qianwen (numbered sources, fact/inference split, dates), Kimi (long-form depth, tables, glossary), Tencent Yuanbao (WeChat scannability, short FAQ, scene fit).
- **Global Mode (`global`)**: ChatGPT Search (direct lead + `Offer`/`SoftwareApplication` schema + clean summary), Perplexity (dense sourced numbers + comparison tables + crisp citations), Google AI Overviews (single H1 + structured headings + people-first clarity + E-E-A-T), Claude (nuanced trade-offs + clear entity boundaries).

## 7. Cross-Skill Handoff Contracts

- `title_package`: `{seo_title, h1, meta_description, og_title, og_description, target_queries, required_evidence_blocks}`
- `publish_meta`: `{lang, canonical_url, seo_title, h1, meta_description, og, breadcrumbs, json_ld_graph, outbound_link_policy}`
- `geo_readiness_metrics`: Output schema of `check_geo_readiness.py` (`overall_score`, `grade`, `dimensions`, `extractability_cap`, `paragraph_readiness`, `metrics`, `blocks`, `html_compliance`, `issues`, `rag_funnel`).
