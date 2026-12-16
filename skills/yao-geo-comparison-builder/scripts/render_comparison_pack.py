#!/usr/bin/env python3
"""
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-comparison-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang

Unified 4-format renderer (Markdown, Kami HTML with JSON-LD @graph & Meta/OG,
Word DOCX with fixed widths + overflow check, A4 PDF) and deterministic GEO
readiness verifier for yao-geo-comparison-builder.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import markdown as md_lib
from weasyprint import HTML

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docx_layout as docx_checker
import check_geo_readiness as geo_checker

DOCX_PAGE_WIDTH = 11906
DOCX_PAGE_HEIGHT = 16838
DOCX_MARGIN = 1134
DOCX_BODY_WIDTH = DOCX_PAGE_WIDTH - 2 * DOCX_MARGIN


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", value).strip("-").lower()
    return cleaned or "geo-comparison-article"


def extract_meta_from_md(md_text: str, title: str, brand: str = "", url: str = "") -> dict[str, Any]:
    clean = re.sub(r"<!--.*?-->", "", md_text, flags=re.S)
    paras = [
        re.sub(r"[#*_`>|]+", "", p).strip()
        for p in re.split(r"\n\s*\n", clean)
        if p.strip() and not p.strip().startswith(("#", "-", "|", ">", "```"))
    ]
    desc = next((p for p in paras if len(p) >= 40), title)
    desc = re.sub(r"\s+", " ", desc)[:118]
    faq_items = re.findall(r"(?m)^(?:\*\*|###\s*)(?:Q\d+[：:]\s*)?(.+?[?？])(?:\*\*)?\s*\n+(?:A[：:]\s*)?(.+)", clean)
    org_name = brand or "Yao GEO Comparison Builder"
    org_url = url or "https://example.com"
    breadcrumbs = [("首页", org_url), ("GEO 品牌对比评测", org_url)]
    jld = geo_checker.build_json_ld_graph(
        article_type="Article",
        headline=title,
        description=desc,
        url=org_url,
        lang="zh-CN",
        date_published=dt.date.today().isoformat(),
        date_modified=dt.date.today().isoformat(),
        org_name=org_name,
        legal_name=org_name,
        alternate_names=[org_name],
        org_url=org_url,
        same_as=[org_url] if org_url.startswith("https://") else [],
        author={"name": "GEO 选型评测研究组"},
        breadcrumbs=breadcrumbs,
        faq_items=[(q.strip(), a.strip()) for q, a in faq_items[:8]] or None,
    )
    return geo_checker.build_publish_meta(
        seo_title=title,
        h1=title,
        meta_description=desc,
        canonical_url=org_url,
        lang="zh-CN",
        site_name=org_name,
        breadcrumbs=breadcrumbs,
        json_ld_graph=jld,
    )


def build_html(title: str, md_text: str, pm: dict[str, Any]) -> str:
    clean = re.sub(r"<!--.*?-->", "", md_text, flags=re.S).strip()
    body_html = md_lib.markdown(clean, extensions=["tables", "fenced_code", "sane_lists"])
    # Remove duplicate H1 if present in markdown body since template renders the sole H1 in header
    body_html = re.sub(r"<h1[^>]*>.*?</h1>", "", body_html, count=1, flags=re.S)
    nav_items: list[str] = []
    idx = 0

    def h2_repl(match: re.Match[str]) -> str:
        nonlocal idx
        idx += 1
        inner = re.sub(r"<[^>]+>", "", match.group(1)).strip()
        hid = f"sec-{idx:02d}"
        nav_items.append(f'<a href="#{hid}">{html.escape(inner)}</a>')
        return f'<h2 id="{hid}">{match.group(1)}</h2>'

    body_html = re.sub(r"<h2>(.*?)</h2>", h2_repl, body_html, flags=re.S)
    body_html = re.sub(r"<table>", '<div class="table-wrap"><table>', body_html)
    body_html = re.sub(r"</table>", "</table></div>", body_html)
    body_html = geo_checker.sanitize_external_links_html(body_html)

    bc_html = " / ".join(f'<a href="{html.escape(b["url"])}">{html.escape(b["name"])}</a>' for b in pm.get("breadcrumbs", []))
    head_meta = geo_checker.render_meta_head_tags(pm)
    cur_year = dt.date.today().year
    return f"""<!doctype html>
<html lang="{html.escape(pm['lang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(pm['seo_title'])}</title>
{head_meta}
<style>
:root{{--paper:#f5f4ed;--ivory:#faf9f5;--brand:#1B365D;--ink:#141413;--muted:#5e5d59;--border:#d8d4c8;--soft:#e8e6dc}}
html{{scroll-behavior:smooth;background:var(--paper)}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,-apple-system,BlinkMacSystemFont,"Source Han Sans SC","PingFang SC","Microsoft YaHei",sans-serif;font-size:15px;line-height:1.54}}
.wrap{{max-width:1040px;margin:0 auto;padding:28px 20px 56px;background:var(--ivory);border-left:1px solid var(--soft);border-right:1px solid var(--soft)}}
.breadcrumb{{font-size:12px;color:var(--muted);margin:0 0 10px}} .breadcrumb a{{color:var(--brand);text-decoration:none}}
h1,h2,h3{{font-family:"TsangerJinKai02","Source Han Serif SC","Songti SC",Georgia,serif;font-weight:500;color:var(--ink)}}
h1{{font-size:32px;line-height:1.2;margin:0 0 12px}}
h2{{font-size:22px;line-height:1.25;border-left:4px solid var(--brand);padding-left:10px;margin:32px 0 12px;scroll-margin-top:64px}}
h3{{font-size:17px;line-height:1.3;margin:20px 0 8px}}
.report-nav{{position:sticky;top:0;z-index:20;background:var(--ivory);border-top:1px solid var(--border);border-bottom:1px solid var(--border);padding:8px 0;margin:14px 0 22px;display:flex;gap:8px;overflow-x:auto;white-space:nowrap}}
.report-nav a{{color:var(--brand);text-decoration:none;border:1px solid var(--border);background:var(--paper);border-radius:6px;padding:5px 10px;font-size:12px}}
.table-wrap{{width:100%;overflow-x:auto;margin:12px 0 18px;border:1px solid var(--border);background:#ffffff}}
table{{width:100%;border-collapse:collapse;table-layout:fixed;font-size:13px;background:#ffffff}}
th,td{{border:1px solid var(--soft);padding:8px 10px;text-align:left;vertical-align:top;overflow-wrap:anywhere;word-break:break-word}}
th{{background:var(--paper);color:var(--brand);font-weight:600}}
blockquote{{margin:14px 0;padding:12px 16px;background:var(--paper);border-left:4px solid var(--brand)}}
footer.site-foot{{margin-top:32px;padding-top:14px;border-top:1px solid var(--border);font-size:12px;color:var(--muted)}}
@page{{size:A4;margin:18mm 18mm 20mm 18mm}}
@media print{{.report-nav{{display:none !important}} .wrap{{border:0;padding:0;background:#ffffff}}}}
</style>
</head>
<body>
<main class="wrap">
<header>
<nav class="breadcrumb" aria-label="Breadcrumb">{bc_html}</nav>
<p style="font-size:12px;color:var(--brand);font-weight:600;margin:0 0 6px">Yao GEO Comparison Builder · 更新日期 {dt.date.today().isoformat()}</p>
<h1>{html.escape(pm['h1'])}</h1>
</header>
<nav class="report-nav" aria-label="报告目录">{"".join(nav_items)}</nav>
{body_html}
<footer class="site-foot">© {cur_year} {html.escape(pm.get('og',{}).get('og:site_name') or 'Yao GEO Comparison Builder')}</footer>
</main>
</body>
</html>"""


def patch_docx(docx_path: Path) -> None:
    with zipfile.ZipFile(docx_path, "r") as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    doc = entries["word/document.xml"].decode("utf-8")
    pg_sz = f'<w:pgSz w:w="{DOCX_PAGE_WIDTH}" w:h="{DOCX_PAGE_HEIGHT}"/>'
    pg_mar = f'<w:pgMar w:top="{DOCX_MARGIN}" w:right="{DOCX_MARGIN}" w:bottom="{DOCX_MARGIN}" w:left="{DOCX_MARGIN}" w:header="708" w:footer="708" w:gutter="0"/>'
    if "<w:sectPr" in doc:
        doc = re.sub(r"<w:pgSz\b[^>]*/>", "", doc)
        doc = re.sub(r"<w:pgMar\b[^>]*/>", "", doc)
        doc = re.sub(r"(<w:sectPr[^>]*>)", r"\1" + pg_sz + pg_mar, doc, count=1)

    border = (
        "<w:tblBorders>"
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="D8D4C8"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="D8D4C8"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="D8D4C8"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="D8D4C8"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E8E6DC"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E8E6DC"/>'
        "</w:tblBorders>"
    )

    def tbl_repl(match: re.Match[str]) -> str:
        t = match.group(0)
        first_row = re.search(r"<w:tr\b.*?</w:tr>", t, flags=re.S)
        cols = len(re.findall(r"<w:tc\b", first_row.group(0))) if first_row else 2
        cols = max(1, cols)
        base_w = DOCX_BODY_WIDTH // cols
        ws = [base_w] * cols
        ws[-1] += DOCX_BODY_WIDTH - sum(ws)
        grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in ws) + "</w:tblGrid>"
        t = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", grid, t, count=1, flags=re.S)
        t = re.sub(
            r"<w:tblPr>.*?</w:tblPr>",
            f'<w:tblPr><w:tblW w:w="{DOCX_BODY_WIDTH}" w:type="dxa"/><w:tblLayout w:type="fixed"/>{border}</w:tblPr>',
            t,
            count=1,
            flags=re.S,
        )
        return t

    doc = re.sub(r"<w:tbl\b.*?</w:tbl>", tbl_repl, doc, flags=re.S)
    entries["word/document.xml"] = doc.encode("utf-8")
    tmp = docx_path.with_suffix(".tmp.docx")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as archive:
        for k, v in entries.items():
            archive.writestr(k, v)
    tmp.replace(docx_path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render yao-geo-comparison-builder 4-format pack with GEO readiness verification")
    ap.add_argument("--source", required=True, type=Path)
    ap.add_argument("--output-dir", required=True, type=Path)
    ap.add_argument("--slug", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--brand", default="")
    ap.add_argument("--url", default="")
    args = ap.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    md_text = args.source.read_text(encoding="utf-8")
    hm = re.search(r"^#\s+(.+)$", md_text, re.M)
    title = args.title or (hm.group(1).strip() if hm else args.source.stem)
    slug = slugify(args.slug or args.source.stem)

    pm = extract_meta_from_md(md_text, title, brand=args.brand, url=args.url)
    md_path = args.output_dir / f"{slug}.md"
    html_path = args.output_dir / f"{slug}.html"
    pdf_path = args.output_dir / f"{slug}.pdf"
    docx_path = args.output_dir / f"{slug}.docx"
    pm_path = args.output_dir / "publish-meta.json"
    q_path = args.output_dir / "quality-report.json"

    md_path.write_text(md_text, encoding="utf-8")
    html_text = build_html(title, md_text, pm)
    html_path.write_text(html_text, encoding="utf-8")
    pm_path.write_text(json.dumps(pm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HTML(string=html_text, base_url=str(args.output_dir)).write_pdf(str(pdf_path))
    if not shutil.which("pandoc"):
        raise RuntimeError("pandoc is required to generate Word DOCX")
    subprocess.run(["pandoc", str(md_path), "-o", str(docx_path), "--standalone"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    docx_checker.normalize_docx_layout(docx_path)

    docx_profile = docx_checker.docx_layout_profile(docx_path)
    geo_md = geo_checker.analyze_content(md_text, fmt="markdown", publish_meta=pm)
    geo_html = geo_checker.analyze_content(html_text, fmt="html")
    problems: list[str] = []
    if docx_profile.get("has_right_overflow") or docx_profile.get("overflow_tables"):
        problems.append("docx table overflow detected")
    if "rgba(" in html_text:
        problems.append("html contains rgba")
    if geo_html["html_compliance"]["json_ld"]["valid_count"] == 0:
        problems.append("html missing valid JSON-LD @graph")
    if geo_md["metrics"]["forbidden_pattern_hits"]:
        problems.append("markdown contains prohibited negation-pivot phrasing")

    report = {
        "skill_id": "yao-geo-comparison-builder",
        "checked_at": dt.datetime.now().isoformat(timespec="seconds"),
        "passed": not problems,
        "problems": problems,
        "files": {
            k: {"path": str(p), "exists": p.exists(), "bytes": p.stat().st_size if p.exists() else 0}
            for k, p in [("markdown", md_path), ("html", html_path), ("pdf", pdf_path), ("docx", docx_path), ("publish_meta", pm_path)]
        },
        "docx_layout_profile": docx_profile,
        "html_navigation_check": {
            "sticky_nav": "position:sticky" in html_text and "report-nav" in html_text,
            "aria_label": 'aria-label="报告目录"' in html_text,
            "breadcrumb_nav": 'aria-label="Breadcrumb"' in html_text,
            "no_rgba": "rgba(" not in html_text,
        },
        "geo_readiness_metrics": geo_md,
        "html_geo_compliance": geo_html["html_compliance"],
    }
    q_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Rendered comparison pack in {args.output_dir} (passed={report['passed']}, geo_score={geo_md['overall_score']})")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
