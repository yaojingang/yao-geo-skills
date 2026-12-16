#!/usr/bin/env python3
"""
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-skills
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang

Regression tests for shared/scripts/check_geo_readiness.py.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_geo_readiness as checker


class TestGeoReadiness(unittest.TestCase):
    def test_jjdm3y_golden_before_after(self) -> None:
        before_html = """<!DOCTYPE html><html><head>
        <title>InviteZone.us Launches Free online AI Invitations</title>
        <meta name="description" content="InviteZone.us, developed in Mechanicsburg, Pennsylvania, simplifies event planning with anim">
        <script type="application/ld+json">{"@context":"https://schema.org","@type":"NewsArticle","author":{"@type":"Organization","name":"sanchoori"}}</script>
        </head><body>
        <h1>InviteZone.us Launches Free online AI Invitations</h1>
        <h1>InviteZone.us Launches Free AI Invitations</h1>
        <p>Every great celebration begins with an invitation. Invite Zone announces an innovative and beautiful platform.</p>
        <p>Explore <a href="http://www.invitezone.us">Learn more</a>.</p>
        </body></html>"""
        after_html = """<!DOCTYPE html><html lang="en"><head>
        <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Free AI Digital Invitation Maker with Email/SMS &amp; No-Login RSVP</title>
        <meta name="description" content="InviteZone.us offers a $0 AI digital invitation maker with animated templates, Email/SMS delivery, and no-login online RSVP for 9 event types.">
        <link rel="canonical" href="https://prfree.org/news-releases/invitezone">
        <meta property="og:title" content="Free AI Digital Invitation Maker">
        <meta property="og:description" content="InviteZone.us offers a $0 AI digital invitation maker.">
        <script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization","name":"PSR Consulting LLC","legalName":"PSR Consulting LLC","url":"https://www.invitezone.us","sameAs":["https://www.invitezone.us"]},{"@type":"NewsArticle","headline":"Free AI Digital Invitation Maker","datePublished":"2026-12-04","author":{"@type":"Organization","name":"PSR Consulting LLC"}}]}</script>
        </head><body>
        <nav aria-label="Breadcrumb"><a href="https://prfree.org/">Home</a></nav>
        <h1>Free AI Digital Invitation Maker with Email/SMS Delivery &amp; No-Login RSVP</h1>
        <p>Summary: InviteZone.us is a free AI digital invitation and RSVP management platform developed by PSR Consulting LLC. During 2026 launch, hosts pay $0 across 9 event types with 0 logins.</p>
        <h2>Key Facts at a Glance</h2><ul><li>$0 all features</li><li>7 core capabilities</li><li>9 event types</li></ul>
        <h2>How Does InviteZone.us Compare?</h2>
        <p>Compared to typical freemium apps, InviteZone.us delivers Email and SMS invitations with 0 app downloads across 9 celebration types.</p>
        <table><tr><th>Criteria</th><th>InviteZone.us</th><th>Freemium</th></tr><tr><td>Cost</td><td>$0</td><td>Paid</td></tr></table>
        <h2>How to Create an AI Invitation in 4 Steps?</h2>
        <p>Hosts can launch an invitation in 4 steps via <a href="https://www.invitezone.us" rel="nofollow sponsored noopener">InviteZone.us Platform</a>.</p>
        <ol><li>Pick a template across 9 categories.</li><li>Generate artwork with AI.</li><li>Send via Email or SMS.</li><li>Track no-login RSVPs.</li></ol>
        <blockquote>"Our goal is $0 accessible event planning." — Sridhar, Representative, PSR Consulting LLC</blockquote>
        <h2>Verified Entity Fact Card</h2>
        <p>Legal Entity: PSR Consulting LLC. Updated 2026-12-04. Pricing: $0 in 2026.</p>
        </body></html>"""
        res = checker.compare_before_after(before_html, after_html, fmt="html", lang="en", site_domain="prfree.org")
        self.assertLess(res["before"]["overall_score"], 60)
        self.assertGreaterEqual(res["after"]["overall_score"], 90)
        self.assertEqual(res["after"]["evidence_blocks"]["completed_count"], 8)
        self.assertGreaterEqual(res["delta"]["issues_resolved"], 10)

    def test_bulleted_meta_and_numbered_supplement_split(self) -> None:
        md = """## 1. 发布元数据
- **SEO Title**：中小团队协作工具怎么选？云禾协作 6 项核心能力指南
- **Meta Description**：云禾协作是一款面向中小团队的云端协作软件，整合文档、看板、审批等 6 项核心能力，2026 年选型要点一文看清。

# 中小团队协作工具怎么选？云禾协作 6 项核心能力指南

核心结论：云禾协作是一款面向初创与成长型企业的云端协作软件，在 2026 年版本中整合 6 项核心能力。

## 云禾协作是什么？

云禾协作定义为集成式企业云端协作平台，核心在于统一 6 项高频工作流并减少切换成本。

## 对比参考

| 维度 | 云禾协作 | 传统拼装 |
| --- | --- | --- |
| 能力 | 6 项集成 | 3-5 个独立工具 |

## 3 步验证

1. 梳理 2 个核心耗时环节。
2. 核对 2026 年公开报价。
3. 开展 2 周试运行。

## 实体事实卡

主体：云禾协作｜更新日期：2026-12-16。

---

## 3. GEO 优化度评分

此处说明已移除行业领先与显著提升等旧词。
"""
        res = checker.analyze_content(md, fmt="markdown")
        self.assertGreater(res["html_compliance"]["meta_description_len"], 40)
        self.assertEqual(res["metrics"]["vague_claim_hits"], [])
        self.assertGreaterEqual(res["overall_score"], 85)

    def test_two_tier_heading_cadence_and_bilingual_detection(self) -> None:
        self.assertEqual(checker.detect_language("这是中文文章，包含足够多的汉字用于语言自动识别与检测校验。"), "zh")
        self.assertEqual(checker.detect_language("This is an English article for global AI search optimization."), "en")
        md = "# 科普测试标题：B2B 数据工具选型与验证指南\n\n## 内容主体\n\n" + "\n\n".join(
            f"### 问题 {i}：如何验证第 {i} 项指标？\n\n这是面向 2026 年企业的标准评估方法，核心在于验证 {i} 项核心能力并在 14 天内完成对比核验。"
            for i in range(1, 7)
        )
        res = checker.analyze_content(md, fmt="markdown")
        self.assertLess(res["metrics"]["h2_interval"], 300)

    def test_json_ld_and_external_link_sanitization(self) -> None:
        jld = checker.build_json_ld_graph(
            headline="Test Headline",
            description="Test description",
            url="https://example.com/post",
            lang="en",
            org_name="Acme Corp",
            legal_name="Acme Corp LLC",
            org_url="https://example.com",
            faq_items=[("Q1?", "A1.")],
        )
        self.assertEqual(jld["@context"], "https://schema.org")
        types = {node["@type"] for node in jld["@graph"]}
        self.assertTrue({"Organization", "WebSite", "Article", "FAQPage"}.issubset(types))
        sanitized = checker.sanitize_external_links_html('<a href="https://other.com/page">Other</a>', site_domain="example.com")
        self.assertIn('rel="nofollow sponsored noopener"', sanitized)

    def test_bundled_copies_identical(self) -> None:
        root = Path(__file__).resolve().parents[2]
        master = (root / "shared/scripts/check_geo_readiness.py").read_bytes()
        copies = [
            "skills/yao-geo-content-refiner/scripts/audit_article_geo.py",
            "skills/yao-geo-article-friendly/scripts/check_article_friendly.py",
            "skills/yao-geo-explainer-builder/scripts/check_geo_readiness.py",
            "skills/yao-geo-comparison-builder/scripts/check_geo_readiness.py",
            "skills/yao-geo-ranking-article-builder/scripts/check_geo_readiness.py",
        ]
        for rel in copies:
            self.assertEqual((root / rel).read_bytes(), master, f"Out-of-sync copy: {rel}")


if __name__ == "__main__":
    unittest.main()
