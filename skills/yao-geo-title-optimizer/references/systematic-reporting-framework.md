<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-title-optimizer
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Systematic Reporting Framework (Empirical v2.0)

Use this reference to align GEO title generation, metadata packaging, and title-to-article mapping with empirical citation research.

## Empirical & Technical Baseline

- **GEO Citation Lab (602 Prompts / 23,745 Citations / 72 Features)**:
  - Semantic topic alignment (`r = 0.432`) is the strongest citation predictor (above vector similarity `0.356` and generic content quality `0.292`).
  - Title promises must map to high-absorption body blocks: numbers (`+61.6%`), definitions (`+57.3%`), comparisons (`+55.3%`), ordered steps (`+41.2%`), while keeping FAQ share `<= 25%` to avoid pure-Q&A drag (`-5.7%`).
- **KDD 2024 GEO & Repeated Measurement**: Citations, statistics, and attributed quotes lift generative visibility (`30%–40%`); verify AI visibility using `x 3` repeated runs per prompt.
- **Metadata & Cannibalization Standards**:
  - Title length: `20–32` Chinese chars (`40–64` English chars, counting ASCII as `0.5`).
  - Meta Description: `70–120` Chinese chars (`120–155` English chars), complete conclusion with zero mid-word truncation.
  - Single H1 (`count = 1`), Title/H1/Lead alignment, unique per page to prevent keyword cannibalization.
  - Structured data: output ready-to-use `Article`/`NewsArticle` JSON-LD `headline`, `description`, `Organization`, `BreadcrumbList`, and `FAQPage`.

## GEOLab Weighted Title Scoring Formula

Score each dimension `0–5`, then compute weighted 100-point score:
- `intent_match` (**30%**, anchored to `r = 0.432`)
- `citation_potential` (**18%**)
- `entity_clarity` (**16%**)
- `differentiation` (**16%**)
- `compliance` (**12%**)
- `freshness` (**8%**)

## PR-Release Title Refactor Pattern

Replace self-referential announcements (`Brand Launches Product`) with query-aligned structures:
- Pattern: `[User Query Category + Core Differentiator / Pricing / Frictionless Trait]: [Brand + Action / Scenario]`
- Verify RAG Step 1 (Query Understanding) and Step 2 (Sub-Query Expansion) coverage across pricing, comparison, workflow steps, and use cases.

## Required Analysis Modules

1. Real-data source audit (public / private / sampled / unavailable)
2. Platform sampling plan (`domestic` 5 platforms or `global` 4 platforms, `x 3` repeated sampling fields)
3. Authoritative reference frameworks
4. System analysis dimensions
5. Entity-intent matrix & anti-cannibalization page assignment
6. Title pattern library + PR-title refactor examples
7. Title-to-8-Evidence-Block structure map & `title-packages.json` handoff
8. Coverage gaps & publication checklist (Title/H1/Meta/OG/JSON-LD consistency)
