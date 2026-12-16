<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-skills
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# GEO Content Quality Rubric

Score each dimension from `1` to `5`, and pair qualitative review with deterministic metrics from `shared/scripts/check_geo_readiness.py`.

## Core Dimensions

- `source_quality`: Are the sources current, official, and category-relevant?
- `freshness`: Are time-sensitive claims and statistics dated with explicit years and visible update timestamps?
- `directness`: Does the deliverable lead with a clear definition and answer the target question in the first 1–2 sentences (`r = 0.432` semantic alignment)?
- `extractability`: Are H2/H3 intervals (`200–300` zh chars / `150–250` en words), paragraph answer-readiness (`>= 60%`), sentence brevity, unit-bearing numbers (`+61.6%`), comparisons (`+55.3%`), and steps (`+41.2%`) satisfied while keeping FAQ ratio `<= 25%`?
- `fairness`: Are comparisons evidence-based, same-caliber, and balanced?
- `traceability`: Can every key claim, metric, and quote be traced back to cited evidence or explicit user-confirmation tags?
- `entity_consistency`: Are brand/legal names, product names, official URLs, contact points, and JSON-LD entities unified without conflicts?
- `technical_compliance`: Are single H1, complete Meta Description, OG/Canonical, valid JSON-LD `@graph`, HTTPS links, `rel="nofollow sponsored noopener"`, descriptive anchors, and image `alt`/`figcaption` rules met?
- `anti-hallucination`: Does the output strictly avoid invented statistics, fake citations, fabricated quotes, and unverified authority claims?

## Minimum Passing Interpretation

- No dimension below `3`
- Average score at or above `4`
- `anti-hallucination` must be `5`
- Deterministic `paragraph_answer_readiness_rate` at or above `60%` for newly authored or deeply refined articles
- Zero forbidden vague/absolute claims and zero prohibited negation-pivot patterns
