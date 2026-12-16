#!/usr/bin/env python3
"""
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-skills
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang

Deterministic GEO & SEO content readiness checker, Before/After comparator,
and Schema.org JSON-LD @graph builder. Zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html as html_lib
import json
import re
import statistics
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


ZH_VAGUE_TERMS = [
    "行业领先", "显著提升", "绝对领先", "唯一选择", "必须购买", "稳赚",
    "最安全", "100%保证", "保证收录", "必定推荐", "完美解决", "彻底颠覆",
    "史无前例", "全网最强", "行业第一", "唯一权威",
]

EN_PR_HYPE_TERMS = [
    "every great", "extensive collection", "world-class", "revolutionary",
    "game-changing", "best-in-class", "cutting-edge", "unparalleled",
    "seamless experience", "innovative", "beautiful", "creative", "affordable",
]

FORBIDDEN_PIVOT_PATTERNS = [
    re.compile(r"不是[^，。！？\n]{1,24}而是"),
    re.compile(r"并非[^，。！？\n]{1,24}而是"),
    re.compile(r"不只是[^，。！？\n]{1,24}而是"),
    re.compile(r"不仅[^，。！？\n]{1,24}而是"),
]

GENERIC_ANCHORS = {
    "了解更多", "查看详情", "点击这里", "点击查看", "详情", "这里", "更多",
    "learn more", "click here", "read more", "view more", "more", "here", "link",
}

ZH_DEF_RE = re.compile(
    r"(是指|定义为|是一种|是一款|是一套|属于|核心在于|主要用于|核心定位|更适合|适用于|专为.{1,20}设计|是[^，。！？\n]{1,24}(?:平台|系统|工具|方案|产品|软件|服务|框架|设备|指南|模式))"
)
EN_DEF_RE = re.compile(r"\b(is an?|are an?|refers to|defined as|designed for|consolidates|provides|offers a)\b", re.I)

UNIT_NUM_RE = re.compile(
    r"([$¥€£]\s*\d+(?:[.,]\d+)?\+?|\d+(?:[.,]\d+)?\s*(?:%|‰|倍|项|类|步|个|条|家|年|月|周|天|小时|分钟|秒|ms|s|字|词|元|万|亿|美元|USD|CNY|RMB|GB|MB|KB|TB|次|人|页|处|分|stars?|steps?|types?|capabilities|features|downloads?|logins?|sign-ups?|minutes?|hours?|days?|weeks?|months?|years?))",
    re.I,
)
YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b|20\d{2}\s*年")
COMP_CUE_RE = re.compile(r"(相比|相较|对比|优于|低于|高于|区别在于|差异在于|权衡|取代|替代|\bvs\.?\b|\bcompared to\b|\binstead of\b|\bwhereas\b|\bwhile\b|\bwithout requiring\b|\b0 app\b)", re.I)
STEP_OR_CONCL_RE = re.compile(r"(核心结论|一句话结论|直接答案|总结|适用场景|适用条件|建议选择|优先考虑|第[一二三四五六七八九十1-9]步|步骤\s*\d+|summary:|conclusion:|key takeaway|in \d+ steps|step \d+)", re.I)
QUESTION_HEADING_RE = re.compile(r"([?？]|^(什么|为什么|如何|怎么|怎样|哪些|是否|对比|评测|推荐|指南|what|how|why|which|when|compare|best|top)\b)", re.I)
ENTITY_CARD_RE = re.compile(r"(企业事实卡|实体事实卡|品牌事实卡|实体信息卡|实体与来源|entity fact card|verified entity|legal entity|工商主体|官方网址|official website)", re.I)
KEY_FACTS_RE = re.compile(r"(关键数字|核心数据|核心指标|数据速览|核心量化|key facts|at a glance|quick facts)", re.I)
FAQ_HEADING_RE = re.compile(r"(faq|常见问题|核心问答|高频问答|q&a)", re.I)
PR_TITLE_RE = re.compile(r"(launches|announces|unveils|发布新品|宣布推出|重磅发布)", re.I)
QUERY_TITLE_RE = re.compile(r"(免费|推荐|对比|评测|榜单|怎么选|如何|指南|教程|避坑|方案|价格|工具|平台|\bfree\b|\bbest\b|\btop\b|\bhow to\b|\bvs\.?\b|\bcomparison\b|\bguide\b|\bmaker\b|\brsvp\b|\btool\b|\bplatform\b)", re.I)


class _HTMLArticleParser(HTMLParser):
    """Lightweight stdlib HTML analyzer for GEO/SEO article auditing."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang: str = ""
        self.title: str = ""
        self.meta: dict[str, str] = {}
        self.og: dict[str, str] = {}
        self.canonical: str = ""
        self.viewport: str = ""
        self.json_ld_raw: list[str] = []
        self.headings: list[tuple[int, str]] = []
        self.paragraphs: list[dict[str, Any]] = []
        self.tables: int = 0
        self.ols: int = 0
        self.uls: int = 0
        self.blockquotes: list[str] = []
        self.links: list[dict[str, Any]] = []
        self.images: list[dict[str, Any]] = []
        self.has_breadcrumb_nav: bool = False
        self.all_text_chunks: list[str] = []

        self._in_head: bool = False
        self._skip_depth: int = 0
        self._in_title: bool = False
        self._in_jsonld: bool = False
        self._cur_jsonld: list[str] = []
        self._cur_heading_level: int = 0
        self._cur_heading_buf: list[str] = []
        self._in_p: bool = False
        self._cur_p_buf: list[str] = []
        self._in_bq: bool = False
        self._cur_bq_buf: list[str] = []
        self._in_a: bool = False
        self._cur_a: dict[str, Any] | None = None
        self._cur_a_buf: list[str] = []
        self._in_figure: bool = False
        self._figure_has_caption: bool = False
        self._figure_img_indices: list[int] = []
        self._last_heading_text: str = ""
        self._p_after_heading_count: int = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr = {k.lower(): (v or "") for k, v in attrs}

        if t == "head":
            self._in_head = True
        elif t == "body":
            self._in_head = False
        elif t == "html":
            self.lang = attr.get("lang", "").strip()
        elif t == "title":
            self._in_title = True
        elif t == "meta":
            name = attr.get("name", "").lower()
            prop = attr.get("property", "").lower()
            content = attr.get("content", "")
            if name:
                self.meta[name] = content
                if name == "viewport":
                    self.viewport = content
            if prop.startswith("og:"):
                self.og[prop] = content
        elif t == "link":
            rel = attr.get("rel", "").lower().split()
            if "canonical" in rel and attr.get("href"):
                self.canonical = attr["href"].strip()
        elif t == "script":
            if attr.get("type", "").lower() == "application/ld+json":
                self._in_jsonld = True
                self._cur_jsonld = []
            else:
                self._skip_depth += 1
        elif t in ("style", "svg", "noscript"):
            self._skip_depth += 1
        elif t == "nav":
            aria = attr.get("aria-label", "").lower()
            cls = attr.get("class", "").lower()
            if "breadcrumb" in aria or "面包屑" in aria or "breadcrumb" in cls:
                self.has_breadcrumb_nav = True

        if self._skip_depth > 0 or self._in_jsonld or self._in_head:
            return

        if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur_heading_level = int(t[1])
            self._cur_heading_buf = []
        elif t == "p":
            self._in_p = True
            self._cur_p_buf = []
        elif t == "table":
            self.tables += 1
        elif t == "ol":
            self.ols += 1
        elif t == "ul":
            self.uls += 1
        elif t == "blockquote":
            self._in_bq = True
            self._cur_bq_buf = []
        elif t == "a":
            self._in_a = True
            self._cur_a = {
                "href": attr.get("href", "").strip(),
                "rel": attr.get("rel", "").lower().split(),
                "text": "",
            }
            self._cur_a_buf = []
        elif t == "figure":
            self._in_figure = True
            self._figure_has_caption = False
            self._figure_img_indices = []
        elif t == "figcaption" and self._in_figure:
            self._figure_has_caption = True
        elif t == "img":
            idx = len(self.images)
            self.images.append({
                "src": attr.get("src", "").strip(),
                "alt": attr.get("alt", "").strip(),
                "has_dimensions": bool(attr.get("width") and attr.get("height")) or ("aspect-ratio" in attr.get("style", "")),
                "lazy": attr.get("loading", "").lower() == "lazy",
                "has_figcaption": False,
            })
            if self._in_figure:
                self._figure_img_indices.append(idx)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "head":
            self._in_head = False
            return

        if t == "title":
            self._in_title = False
        elif t == "script":
            if self._in_jsonld:
                self._in_jsonld = False
                raw = "".join(self._cur_jsonld).strip()
                if raw:
                    self.json_ld_raw.append(raw)
            elif self._skip_depth > 0:
                self._skip_depth -= 1
        elif t in ("style", "svg", "noscript"):
            if self._skip_depth > 0:
                self._skip_depth -= 1
        elif t in ("h1", "h2", "h3", "h4", "h5", "h6") and self._cur_heading_level:
            text = _norm_ws("".join(self._cur_heading_buf))
            if text:
                self.headings.append((self._cur_heading_level, text))
                self._last_heading_text = text
                self._p_after_heading_count = 0
            self._cur_heading_level = 0
        elif t == "p" and self._in_p:
            self._in_p = False
            text = _norm_ws("".join(self._cur_p_buf))
            if text:
                self._p_after_heading_count += 1
                self.paragraphs.append({
                    "text": text,
                    "heading": self._last_heading_text,
                    "first_after_heading": self._p_after_heading_count == 1,
                })
        elif t == "blockquote" and self._in_bq:
            self._in_bq = False
            text = _norm_ws("".join(self._cur_bq_buf))
            if text:
                self.blockquotes.append(text)
        elif t == "a" and self._in_a:
            self._in_a = False
            if self._cur_a is not None:
                self._cur_a["text"] = _norm_ws("".join(self._cur_a_buf))
                self.links.append(self._cur_a)
            self._cur_a = None
        elif t == "figure" and self._in_figure:
            if self._figure_has_caption:
                for idx in self._figure_img_indices:
                    self.images[idx]["has_figcaption"] = True
            self._in_figure = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
            return
        if self._in_jsonld:
            self._cur_jsonld.append(data)
            return
        if self._skip_depth > 0 or self._in_head:
            return
        if self._cur_heading_level:
            self._cur_heading_buf.append(data)
        if self._in_p:
            self._cur_p_buf.append(data)
        if self._in_bq:
            self._cur_bq_buf.append(data)
        if self._in_a:
            self._cur_a_buf.append(data)
        if data.strip():
            self.all_text_chunks.append(data)


def _norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def detect_language(text: str, explicit: str = "auto") -> str:
    if explicit in ("zh", "en"):
        return explicit
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    latin_words = len(re.findall(r"[A-Za-z]{2,}", text))
    if cjk == 0:
        return "en"
    if latin_words == 0:
        return "zh"
    return "zh" if cjk >= max(6, latin_words * 0.6) else "en"


def _detect_lang(text: str, explicit: str = "auto") -> str:
    return detect_language(text, explicit)


def _zh_equiv_len(text: str) -> float:
    """Count Chinese characters as 1 and ASCII characters as 0.5."""
    s = _norm_ws(text)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", s))
    other = len(s) - cjk
    return round(cjk + other * 0.5, 1)


def _unit_len(text: str, lang: str) -> int:
    if lang == "zh":
        return len(re.sub(r"\s+", "", text))
    return len(re.findall(r"[A-Za-z0-9$¥€£%._/-]+", text))


def _split_sentences(text: str, lang: str) -> list[str]:
    if lang == "zh":
        parts = re.split(r"[。！？!?；;\n]+", text)
    else:
        parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [_norm_ws(p) for p in parts if _unit_len(p, lang) >= 4]


def _extract_markdown_body_main(md_text: str) -> str:
    """If an article follows the two-part contract (内容主体 + 补充说明), focus primary body checks on 内容主体."""
    m = re.search(
        r"(?m)^#{1,2}\s*(?:\d+[.、]\s*)?(?:补充说明|补充说明与参考来源|补充说明与研究依据|附录|改造执行说明|GEO\s*优化度评分|需要用户补充)",
        md_text,
    )
    if m and m.start() > 300:
        return md_text[: m.start()].strip()
    return md_text


def _parse_markdown(md_text: str) -> dict[str, Any]:
    # Strip YAML frontmatter and HTML comments
    clean = re.sub(r"\A---\n.*?\n---\n", "", md_text, flags=re.S)
    clean = re.sub(r"<!--.*?-->", "", clean, flags=re.S)
    main_md = _extract_markdown_body_main(clean)

    # Extract embedded JSON-LD code blocks if provided inside full doc
    json_ld_raw: list[str] = []
    for m in re.finditer(r"```json(?:-ld)?\s*\n(.*?)```", clean, flags=re.S | re.I):
        block = m.group(1).strip()
        if '"@context"' in block or '"@type"' in block:
            json_ld_raw.append(block)

    # Remove fenced code blocks from prose analysis
    prose_md = re.sub(r"```.*?```", "\n", main_md, flags=re.S)

    headings: list[tuple[int, str]] = []
    paragraphs: list[dict[str, Any]] = []
    blockquotes: list[str] = []
    links: list[dict[str, Any]] = []
    images: list[dict[str, Any]] = []
    tables = 0
    ols = 0
    uls = 0

    lines = prose_md.splitlines()
    i = 0
    last_heading = ""
    p_after_heading = 0
    in_table = False
    in_ol = False
    in_ul = False
    para_buf: list[str] = []

    def flush_para() -> None:
        nonlocal para_buf, p_after_heading
        if para_buf:
            raw_p = _norm_ws(" ".join(para_buf))
            plain_p = re.sub(r"!\[([^\]]*)\]\([^)]+\)", "", raw_p)
            plain_p = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain_p)
            plain_p = re.sub(r"[*_`~]+", "", plain_p).strip()
            if plain_p:
                p_after_heading += 1
                paragraphs.append({
                    "text": plain_p,
                    "heading": last_heading,
                    "first_after_heading": p_after_heading == 1,
                })
            para_buf = []

    for line in lines:
        s = line.strip()
        for im in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", s):
            images.append({
                "src": im.group(2).strip(),
                "alt": im.group(1).strip(),
                "has_dimensions": False,
                "lazy": False,
                "has_figcaption": False,
            })
        for lm in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", s):
            links.append({"text": lm.group(1).strip(), "href": lm.group(2).strip(), "rel": []})

        hm = re.match(r"^(#{1,6})\s+(.+)$", s)
        if hm:
            flush_para()
            in_table = in_ol = in_ul = False
            lvl = len(hm.group(1))
            htext = re.sub(r"[*_`]+", "", hm.group(2)).strip()
            headings.append((lvl, htext))
            last_heading = htext
            p_after_heading = 0
            continue

        if not s or re.match(r"^-{3,}$|^\*{3,}$", s):
            flush_para()
            in_table = in_ol = in_ul = False
            continue

        if s.startswith("|") and s.endswith("|"):
            flush_para()
            if not in_table:
                tables += 1
                in_table = True
            in_ol = in_ul = False
            continue
        else:
            in_table = False

        if s.startswith(">"):
            flush_para()
            bq_text = s.lstrip(">").strip()
            if bq_text:
                if blockquotes and i > 0 and lines[i - 1].strip().startswith(">"):
                    blockquotes[-1] = _norm_ws(blockquotes[-1] + " " + bq_text)
                else:
                    blockquotes.append(bq_text)
            i += 1
            continue

        if re.match(r"^\d+[.)]\s+", s):
            flush_para()
            if not in_ol:
                ols += 1
                in_ol = True
            in_ul = False
            i += 1
            continue
        else:
            in_ol = False

        if re.match(r"^[-*+]\s+", s):
            flush_para()
            if not in_ul:
                uls += 1
                in_ul = True
            i += 1
            continue
        else:
            in_ul = False

        para_buf.append(s)
        i += 1

    flush_para()

    # Extract optional metadata lines if present in Markdown (with or without leading bullet marker)
    meta: dict[str, str] = {}
    m_desc = re.search(
        r"(?im)^(?:[-*+]\s+)?(?:\*\*)?(?:meta\s*description|seo\s*description|页面描述)(?:\*\*)?[：:]\s*(.+)$",
        clean,
    )
    if m_desc:
        meta["description"] = _norm_ws(m_desc.group(1))
    m_title = re.search(
        r"(?im)^(?:[-*+]\s+)?(?:\*\*)?(?:seo\s*title|页面标题)(?:\*\*)?[：:]\s*(.+)$",
        clean,
    )
    title = _norm_ws(m_title.group(1)) if m_title else (headings[0][1] if headings else "")

    plain_all = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", prose_md)
    plain_all = re.sub(r"[#*_`>|]+", " ", plain_all)

    return {
        "format": "markdown",
        "lang_attr": "",
        "title": title,
        "meta": meta,
        "og": {},
        "canonical": "",
        "viewport": "",
        "json_ld_raw": json_ld_raw,
        "headings": headings,
        "paragraphs": paragraphs,
        "tables": tables,
        "ols": ols,
        "uls": uls,
        "blockquotes": blockquotes,
        "links": links,
        "images": images,
        "has_breadcrumb_nav": False,
        "full_text": _norm_ws(plain_all),
        "raw_full": clean,
    }


def _parse_html(html_text: str) -> dict[str, Any]:
    parser = _HTMLArticleParser()
    parser.feed(html_text)
    return {
        "format": "html",
        "lang_attr": parser.lang,
        "title": _norm_ws(parser.title),
        "meta": parser.meta,
        "og": parser.og,
        "canonical": parser.canonical,
        "viewport": parser.viewport,
        "json_ld_raw": parser.json_ld_raw,
        "headings": parser.headings,
        "paragraphs": parser.paragraphs,
        "tables": parser.tables,
        "ols": parser.ols,
        "uls": parser.uls,
        "blockquotes": parser.blockquotes,
        "links": parser.links,
        "images": parser.images,
        "has_breadcrumb_nav": parser.has_breadcrumb_nav,
        "full_text": _norm_ws(" ".join(parser.all_text_chunks)),
        "raw_full": html_text,
    }


def _inspect_json_ld(raw_blocks: list[str]) -> dict[str, Any]:
    types: set[str] = set()
    valid_count = 0
    invalid_count = 0
    org_has_same_as = False
    org_has_legal_or_alt = False
    org_has_contact = False
    author_username_stub = False
    has_speakable = False
    has_offer = False

    def visit(obj: Any) -> None:
        nonlocal org_has_same_as, org_has_legal_or_alt, org_has_contact, author_username_stub, has_speakable, has_offer
        if isinstance(obj, list):
            for x in obj:
                visit(x)
            return
        if not isinstance(obj, dict):
            return
        t = obj.get("@type")
        t_list = t if isinstance(t, list) else ([t] if isinstance(t, str) else [])
        for item in t_list:
            types.add(item)
            if item == "Organization":
                if obj.get("sameAs"):
                    org_has_same_as = True
                if obj.get("legalName") or obj.get("alternateName"):
                    org_has_legal_or_alt = True
                if obj.get("contactPoint") or obj.get("address") or obj.get("telephone"):
                    org_has_contact = True
                name = str(obj.get("name", "")).strip()
                if name and " " not in name and name.islower() and len(name) <= 20 and not re.search(r"[\u4e00-\u9fff]", name):
                    author_username_stub = True
            if item == "Offer":
                has_offer = True
        if "speakable" in obj:
            has_speakable = True
        if "offers" in obj:
            has_offer = True
        for v in obj.values():
            if isinstance(v, (dict, list)):
                visit(v)

    for block in raw_blocks:
        try:
            data = json.loads(block)
            valid_count += 1
            visit(data)
        except json.JSONDecodeError:
            invalid_count += 1

    return {
        "count": len(raw_blocks),
        "valid_count": valid_count,
        "invalid_count": invalid_count,
        "types": sorted(types),
        "org_has_same_as": org_has_same_as,
        "org_has_legal_or_alt": org_has_legal_or_alt,
        "org_has_contact": org_has_contact,
        "author_username_stub": author_username_stub,
        "has_speakable": has_speakable,
        "has_offer": has_offer,
    }


def _classify_paragraph(p: dict[str, Any], lang: str) -> tuple[str, list[str]]:
    text = p["text"]
    u_len = _unit_len(text, lang)
    min_len = 25
    max_len = 200 if lang == "zh" else 120
    anchors: list[str] = []

    if (ZH_DEF_RE if lang == "zh" else EN_DEF_RE).search(text):
        anchors.append("definition")
    if UNIT_NUM_RE.search(text):
        anchors.append("number")
    if COMP_CUE_RE.search(text):
        anchors.append("comparison")
    if STEP_OR_CONCL_RE.search(text):
        anchors.append("conclusion_or_step")
    if p.get("first_after_heading") and QUESTION_HEADING_RE.search(p.get("heading", "")):
        anchors.append("answers_question_heading")

    sents = _split_sentences(text, lang)
    avg_s = (sum(_unit_len(s, lang) for s in sents) / len(sents)) if sents else u_len
    long_sent_limit = 48 if lang == "zh" else 30

    hype_hits = sum(1 for term in (ZH_VAGUE_TERMS if lang == "zh" else EN_PR_HYPE_TERMS) if term.lower() in text.lower())

    if u_len < min_len:
        return "low_density", anchors
    if min_len <= u_len <= max_len and anchors and hype_hits <= 1:
        return "direct_ready", anchors
    if anchors or (u_len >= min_len and hype_hits <= 1 and avg_s <= long_sent_limit * 1.4):
        return "rewritable", anchors
    return "low_density", anchors


def _extractability_cap(ready_rate_pct: float) -> int:
    if ready_rate_pct < 20.0:
        return 55
    if ready_rate_pct < 40.0:
        return 72
    if ready_rate_pct < 60.0:
        return 85
    return 100


def analyze_content(
    content: str,
    *,
    fmt: str = "auto",
    lang: str = "auto",
    site_domain: str = "",
    publish_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run deterministic GEO + SEO readiness checks on Markdown or HTML content."""
    if fmt == "auto":
        is_html = bool(re.search(r"<\s*(?:!doctype|html|head|body|article|h1|p)\b", content[:2000], re.I))
        fmt = "html" if is_html else "markdown"

    parsed = _parse_html(content) if fmt == "html" else _parse_markdown(content)
    full_text = parsed["full_text"]
    detected_lang = _detect_lang(full_text, lang)

    # Merge optional publish_meta for markdown workflows
    if publish_meta:
        if not parsed["title"] and publish_meta.get("seo_title"):
            parsed["title"] = str(publish_meta["seo_title"])
        if not parsed["meta"].get("description") and publish_meta.get("meta_description"):
            parsed["meta"]["description"] = str(publish_meta["meta_description"])
        if not parsed["canonical"] and publish_meta.get("canonical_url"):
            parsed["canonical"] = str(publish_meta["canonical_url"])
        if not parsed["lang_attr"] and publish_meta.get("lang"):
            parsed["lang_attr"] = str(publish_meta["lang"])
        if publish_meta.get("og") and not parsed["og"]:
            parsed["og"] = {k: str(v) for k, v in publish_meta["og"].items()}
        if publish_meta.get("json_ld_graph") and not parsed["json_ld_raw"]:
            parsed["json_ld_raw"].append(json.dumps(publish_meta["json_ld_graph"], ensure_ascii=False))

    body_units = _unit_len(full_text, detected_lang)
    h1s = [h for lvl, h in parsed["headings"] if lvl == 1]
    h2s = [h for lvl, h in parsed["headings"] if lvl == 2]
    h3s = [h for lvl, h in parsed["headings"] if lvl == 3]
    levels = [lvl for lvl, _ in parsed["headings"]]
    heading_continuous = True
    for idx in range(1, len(levels)):
        if levels[idx] - levels[idx - 1] > 1:
            heading_continuous = False
            break

    section_headings = h2s if (len(h2s) >= 3 or not h3s) else (h2s + h3s)
    h2_interval = round(body_units / max(1, len(section_headings)), 1) if section_headings else float(body_units)

    # Paragraph classification & answer-readiness rate
    p_lengths: list[int] = []
    ready_cnt = rewritable_cnt = low_cnt = 0
    undated_stat_paragraphs = 0
    for p in parsed["paragraphs"]:
        u_len = _unit_len(p["text"], detected_lang)
        p_lengths.append(u_len)
        status, _ = _classify_paragraph(p, detected_lang)
        if status == "direct_ready":
            ready_cnt += 1
        elif status == "rewritable":
            rewritable_cnt += 1
        else:
            low_cnt += 1
        if re.search(r"(\d+(?:\.\d+)?\s*%|\d+(?:\.\d+)?\s*(?:倍|万|亿|million|billion))", p["text"], re.I):
            if not YEAR_RE.search(p["text"]):
                undated_stat_paragraphs += 1

    total_paras = max(1, len(parsed["paragraphs"]))
    direct_ready_pct = round(ready_cnt * 100.0 / total_paras, 1) if parsed["paragraphs"] else 0.0
    rewritable_pct = round(rewritable_cnt * 100.0 / total_paras, 1) if parsed["paragraphs"] else 0.0
    low_density_pct = round(low_cnt * 100.0 / total_paras, 1) if parsed["paragraphs"] else 0.0
    extract_cap = _extractability_cap(direct_ready_pct)

    # Sentences
    sentences = _split_sentences(full_text, detected_lang)
    avg_sentence_len = round(sum(_unit_len(s, detected_lang) for s in sentences) / max(1, len(sentences)), 1)

    # Evidence blocks & GEOLab factors
    unit_numbers = UNIT_NUM_RE.findall(full_text)
    unit_num_count = len(unit_numbers)
    unit_num_density = round(unit_num_count * 1000.0 / max(1, body_units), 2)

    lead_text = " ".join(p["text"] for p in parsed["paragraphs"][:2])
    has_first_screen_def = bool(
        lead_text
        and ((ZH_DEF_RE if detected_lang == "zh" else EN_DEF_RE).search(lead_text) or STEP_OR_CONCL_RE.search(lead_text))
        and not re.match(r"^(every great|在当今|随着时代|众所周知)", lead_text.strip(), re.I)
    )
    has_key_facts = bool(KEY_FACTS_RE.search(parsed["raw_full"])) or unit_num_count >= 4
    has_definition = bool((ZH_DEF_RE if detected_lang == "zh" else EN_DEF_RE).search(full_text))
    has_comparison = parsed["tables"] > 0 or bool(COMP_CUE_RE.search(full_text))
    has_steps = parsed["ols"] > 0
    total_list_blocks = parsed["ols"] + parsed["uls"]
    list_density = round(total_list_blocks / max(1, len(parsed["paragraphs"]) + total_list_blocks), 2)
    attributed_quotes = [
        q for q in parsed["blockquotes"]
        if re.search(r"(—|--|——|代表|负责人|工程师|总监|创始人|CEO|CTO|VP|Representative|Director|Founder|Manager|Dr\.|教授|分析师)", q)
    ]
    has_entity_card = bool(ENTITY_CARD_RE.search(parsed["raw_full"]))

    # FAQ ratio check (guard against pure Q&A -5.7% penalty)
    faq_units = 0
    in_faq_section = False
    for p in parsed["paragraphs"]:
        if FAQ_HEADING_RE.search(p.get("heading", "")):
            in_faq_section = True
        elif p.get("heading", "") and not re.match(r"^(Q\d+|问\d*)", p.get("heading", ""), re.I):
            in_faq_section = False
        if in_faq_section:
            faq_units += _unit_len(p["text"], detected_lang)
    faq_ratio = round(faq_units / max(1, body_units), 3)

    # Compliance & expression scans
    vague_hits = [t for t in (ZH_VAGUE_TERMS if detected_lang == "zh" else EN_PR_HYPE_TERMS) if t.lower() in full_text.lower()]
    forbidden_hits: list[str] = []
    for pat in FORBIDDEN_PIVOT_PATTERNS:
        forbidden_hits.extend(pat.findall(full_text))

    # Title / Meta / HTML compliance
    title = parsed["title"]
    title_zh_equiv = _zh_equiv_len(title)
    meta_desc = parsed["meta"].get("description", "")
    meta_desc_len = len(meta_desc) if detected_lang == "en" else len(re.sub(r"\s+", "", meta_desc))
    meta_truncated = bool(meta_desc and (meta_desc.endswith("...") or re.search(r"[a-zA-Z]{2,}$", meta_desc) and not re.search(r"[.!?。！？]$", meta_desc) and len(meta_desc) >= 145))

    h1_text = h1s[0] if h1s else ""
    pr_title_style = bool(h1_text and PR_TITLE_RE.search(h1_text) and not QUERY_TITLE_RE.search(h1_text))
    query_title_style = bool(h1_text and QUERY_TITLE_RE.search(h1_text))

    json_ld_info = _inspect_json_ld(parsed["json_ld_raw"])

    # Outbound links & anchors
    http_insecure = 0
    ext_missing_nofollow = 0
    generic_anchor_cnt = 0
    tracking_internal_cnt = 0
    for lnk in parsed["links"]:
        href = lnk["href"]
        atext = lnk["text"].lower()
        if atext in GENERIC_ANCHORS:
            generic_anchor_cnt += 1
        if href.startswith("http://"):
            http_insecure += 1
        if href.startswith(("http://", "https://")):
            host = urlparse(href).netloc.lower()
            is_external = (not site_domain) or (site_domain.lower() not in host)
            if is_external and fmt == "html":
                if "nofollow" not in lnk["rel"]:
                    ext_missing_nofollow += 1
            if (not is_external) and ("utm_" in href.lower()):
                tracking_internal_cnt += 1
        elif "utm_" in href.lower():
            tracking_internal_cnt += 1

    generic_anchor_ratio = round(generic_anchor_cnt / max(1, len(parsed["links"])), 3)

    # Images
    img_total = len(parsed["images"])
    img_missing_alt = sum(1 for im in parsed["images"] if not im["alt"])
    img_missing_cap = sum(1 for im in parsed["images"] if not im["has_figcaption"])
    img_missing_dim = sum(1 for im in parsed["images"] if not im["has_dimensions"])

    # Freshness
    cur_year = dt.date.today().year
    has_visible_date = bool(re.search(r"20\d{2}[-/年]\d{1,2}[-/月]\d{1,2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},\s+20\d{2}", parsed["raw_full"]))
    copyright_years = [int(y) for y in re.findall(r"(?:©|copyright)\s*(20\d{2})", parsed["raw_full"], re.I)]
    copyright_stale = bool(copyright_years and max(copyright_years) < cur_year)

    # Score computation (4 dimensions aligned to jjdm3y & atq8ka)
    issues: list[dict[str, str]] = []

    def add_issue(sev: str, dim: str, title_msg: str, fix: str) -> None:
        issues.append({"severity": sev, "dimension": dim, "issue": title_msg, "fix": fix})

    # 1) Topic Alignment (25%)
    s_topic = 100
    if len(h1s) != 1:
        s_topic -= 20
        add_issue("critical", "topic_alignment", f"H1 count is {len(h1s)} (expected exactly 1)", "Keep a single query-aligned <h1> matching title and lead.")
    if pr_title_style:
        s_topic -= 25
        add_issue("warning", "topic_alignment", "Headline uses PR-release phrasing without user query intent terms", "Front-load core query intent words and key differentiators into H1.")
    elif not query_title_style and h1_text:
        s_topic -= 10
        add_issue("info", "topic_alignment", "Headline lacks explicit user query or decision cues", "Include category, scenario, or decision keywords in H1.")
    if not has_first_screen_def:
        s_topic -= 25
        add_issue("critical", "topic_alignment", "Opening lead lacks a concise definition and direct answer", "Lead with 40–60 words/chars stating entity, category, and core differentiator.")
    if faq_ratio > 0.25:
        s_topic -= 15
        add_issue("warning", "topic_alignment", f"FAQ ratio is {faq_ratio:.0%} (>25%, pure-Q&A -5.7% risk)", "Keep FAQ concise (<=25% of body) and ground claims in evidence prose.")
    s_topic = max(0, min(100, s_topic))

    # 2) Understandability (25%)
    s_understand = 100
    if title and not (18 <= title_zh_equiv <= 36):
        s_understand -= 12
        add_issue("warning", "understandability", f"Title length is {title_zh_equiv} zh-equiv (target 20–32)", "Keep title within 20–32 Chinese chars (40–64 English chars) with core keyword first.")
    if not meta_desc:
        s_understand -= 15
        add_issue("warning", "understandability", "Missing Meta Description", "Add a complete 70–120 zh / 120–155 en char summary sentence.")
    elif meta_truncated or (detected_lang == "zh" and not (55 <= meta_desc_len <= 135)) or (detected_lang == "en" and not (90 <= meta_desc_len <= 165)):
        s_understand -= 12
        add_issue("warning", "understandability", f"Meta Description length/truncation issue ({meta_desc_len} chars)", "Rewrite Meta Description as a complete, non-truncated conclusion.")
    if not heading_continuous:
        s_understand -= 8
        add_issue("warning", "understandability", "Heading hierarchy skips levels", "Use continuous H1 -> H2 -> H3 nesting.")
    h2_limit = 350 if detected_lang == "zh" else 280
    if body_units >= 600 and (len(section_headings) < 2 or h2_interval > h2_limit):
        s_understand -= 14
        add_issue("warning", "understandability", f"Insufficient H2/H3 segmentation ({len(section_headings)} section headings, avg interval {h2_interval})", "Insert an H2/H3 heading every 200–300 zh chars (150–250 en words).")
    if json_ld_info["valid_count"] == 0:
        s_understand -= 18
        add_issue("critical" if fmt == "html" else "info", "understandability", "No valid JSON-LD structured data found", "Output JSON-LD @graph with Organization, Article/Product, BreadcrumbList, and FAQPage.")
    elif json_ld_info["author_username_stub"]:
        s_understand -= 15
        add_issue("warning", "understandability", "JSON-LD Organization uses a personal account handle instead of real legal entity", "Replace handle with verified Organization legalName/name and official URL.")
    if not has_entity_card:
        s_understand -= 10
        add_issue("info", "understandability", "Missing unified Entity Fact Card", "Add a verified Entity Fact Card synced 1:1 with JSON-LD.")
    s_understand = max(0, min(100, s_understand))

    # 3) Citability & Extractability (35%, subject to hard cap)
    s_cite = 100
    if unit_num_density < 3.0:
        s_cite -= 16
        add_issue("warning", "citability_extractability", f"Low unit-bearing number density ({unit_num_density}/1k)", "Extract verifiable cost, capability count, scenario count, or dated stats (+61.6% factor).")
    if not has_definition:
        s_cite -= 14
        add_issue("warning", "citability_extractability", "Missing clear category/entity definition block", "Add an explicit Definition & Scope section (+57.3% factor).")
    if parsed["tables"] == 0:
        s_cite -= 15
        add_issue("warning", "citability_extractability", "No structured comparison table (<table> = 0)", "Add a structured comparison table (+55.3% factor).")
    if not has_steps:
        s_cite -= 12
        add_issue("warning", "citability_extractability", "No ordered step list (<ol> = 0)", "Add numbered actionable steps (+41.2% factor).")
    if not attributed_quotes:
        s_cite -= 8
        add_issue("info", "citability_extractability", "No attributed blockquote with speaker name and role", "Include verified L1 quote or L2 draft pending speaker confirmation (never fabricate).")
    if undated_stat_paragraphs > 0:
        s_cite -= 6
        add_issue("info", "citability_extractability", f"{undated_stat_paragraphs} statistical paragraph(s) missing explicit year", "Attach publication/measurement year to percentage and scale statistics.")
    if len(vague_hits) >= 2:
        s_cite -= min(18, len(vague_hits) * 4)
        add_issue("warning", "citability_extractability", f"Found {len(vague_hits)} vague/hype phrases: {', '.join(vague_hits[:5])}", "Replace promotional adjectives with verifiable facts and unit-bearing metrics.")
    if forbidden_hits:
        s_cite -= min(12, len(forbidden_hits) * 4)
        add_issue("warning", "citability_extractability", f"Found {len(forbidden_hits)} prohibited negation-pivot sentence(s)", "Rewrite directly using positive definitions or parallel facts.")
    if direct_ready_pct < 60.0:
        add_issue("warning" if direct_ready_pct < 40.0 else "info", "citability_extractability", f"Paragraph answer-readiness is {direct_ready_pct}% (extractability capped at {extract_cap})", "Rewrite long narrative paragraphs into 60–120 char conclusion+fact blocks.")
    s_cite = min(extract_cap, max(0, min(100, s_cite)))

    # 4) Technical & Link Compliance (15%)
    s_tech = 100
    if fmt == "html":
        if not parsed["lang_attr"]:
            s_tech -= 8
            add_issue("info", "technical_compliance", "Missing <html lang> attribute", "Declare lang=\"zh-CN\" or lang=\"en\" on <html>.")
        if not parsed["viewport"]:
            s_tech -= 15
            add_issue("critical", "technical_compliance", "Missing mobile viewport meta tag", "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">.")
        if not parsed["canonical"]:
            s_tech -= 10
            add_issue("warning", "technical_compliance", "Missing self-referencing canonical link", "Add <link rel=\"canonical\" href=\"https://...\">.")
        if not parsed["og"].get("og:title") or not parsed["og"].get("og:description"):
            s_tech -= 8
            add_issue("info", "technical_compliance", "Incomplete OpenGraph tags (og:title / og:description / og:site_name)", "Populate og:title, og:description, og:site_name, and og:image.")
        if ext_missing_nofollow > 0:
            s_tech -= min(24, ext_missing_nofollow * 4)
            add_issue("warning", "technical_compliance", f"{ext_missing_nofollow} external link(s) missing rel=\"nofollow\"", "Add rel=\"nofollow sponsored noopener\" to commercial/external promotional links.")
    if http_insecure > 0:
        s_tech -= min(18, http_insecure * 6)
        add_issue("warning", "technical_compliance", f"{http_insecure} insecure http:// link(s) detected", "Upgrade all external and asset URLs to https://.")
    if generic_anchor_ratio > 0.05 and len(parsed["links"]) >= 4:
        s_tech -= 8
        add_issue("info", "technical_compliance", f"Generic anchor ratio is {generic_anchor_ratio:.1%} (>5%)", "Use descriptive entity/topic anchor text instead of '了解更多/Learn more'.")
    if tracking_internal_cnt > 0:
        s_tech -= 6
        add_issue("info", "technical_compliance", f"{tracking_internal_cnt} internal link(s) carry tracking parameters", "Remove utm_* query parameters from internal links.")
    if img_missing_alt > 0:
        s_tech -= min(12, img_missing_alt * 4)
        add_issue("warning", "technical_compliance", f"{img_missing_alt}/{img_total} image(s) missing alt text", "Provide descriptive alt text including product/model names.")
    if img_total > 0 and img_missing_cap == img_total and fmt == "html":
        s_tech -= 6
        add_issue("info", "technical_compliance", "Images lack <figure>/<figcaption> data captions", "Wrap informative charts/images with <figure> and data-rich <figcaption>.")
    if not has_visible_date:
        s_tech -= 6
        add_issue("info", "technical_compliance", "No visible publication or update date found", "Display explicit publish/update date and sync datePublished/dateModified in JSON-LD.")
    if copyright_stale:
        s_tech -= 4
        add_issue("info", "technical_compliance", "Footer copyright year is outdated", "Render current year dynamically.")
    s_tech = max(0, min(100, s_tech))

    overall = round(s_topic * 0.25 + s_understand * 0.25 + s_cite * 0.35 + s_tech * 0.15)
    grade = "A" if overall >= 85 else ("B" if overall >= 75 else ("C" if overall >= 60 else "D"))

    # RAG 6-Step Funnel Status
    rag_funnel = [
        {"step": "01", "name": "理解问题 (Query Understanding)", "status": "pass" if (len(h1s) == 1 and not pr_title_style) else "gap", "detail": f"H1={len(h1s)}, query_aligned={query_title_style}"},
        {"step": "02", "name": "扩展子查询 (Sub-Query Expansion)", "status": "pass" if (has_comparison and has_steps) else "gap", "detail": f"tables={parsed['tables']}, steps={parsed['ols']}, faq_ratio={faq_ratio}"},
        {"step": "03", "name": "检索候选 (Candidate Retrieval)", "status": "pass" if (bool(meta_desc) and not meta_truncated and http_insecure == 0) else "gap", "detail": f"meta_len={meta_desc_len}, http_links={http_insecure}"},
        {"step": "04", "name": "重排筛选 (Reranking & Trust)", "status": "pass" if (json_ld_info["valid_count"] > 0 and not json_ld_info["author_username_stub"] and has_entity_card) else "gap", "detail": f"json_ld_types={json_ld_info['types']}, entity_card={has_entity_card}"},
        {"step": "05", "name": "抽取片段 (Passage Extraction)", "status": "pass" if (direct_ready_pct >= 60.0 and unit_num_density >= 3.0) else "gap", "detail": f"ready_rate={direct_ready_pct}%, num_density={unit_num_density}/1k"},
        {"step": "06", "name": "生成并引用 (Generate & Cite)", "status": "pass" if (overall >= 80 and len(vague_hits) <= 1 and len(forbidden_hits) == 0) else "gap", "detail": f"overall={overall}, vague_hits={len(vague_hits)}"},
    ]

    return {
        "schema_version": "2.0",
        "format": fmt,
        "language": detected_lang,
        "overall_score": overall,
        "grade": grade,
        "dimensions": {
            "topic_alignment": s_topic,
            "understandability": s_understand,
            "citability_extractability": s_cite,
            "technical_compliance": s_tech,
        },
        "extractability_cap": extract_cap,
        "paragraph_readiness": {
            "total_paragraphs": len(parsed["paragraphs"]),
            "direct_ready_count": ready_cnt,
            "direct_ready_rate_pct": direct_ready_pct,
            "rewritable_rate_pct": rewritable_pct,
            "low_density_rate_pct": low_density_pct,
            "median_length": round(statistics.median(p_lengths), 1) if p_lengths else 0,
            "min_length": min(p_lengths) if p_lengths else 0,
            "max_length": max(p_lengths) if p_lengths else 0,
        },
        "metrics": {
            "body_units": body_units,
            "optimal_length_ok": (1000 <= body_units <= 3000) if detected_lang == "zh" else (500 <= body_units <= 2200),
            "h1_count": len(h1s),
            "h2_count": len(h2s),
            "h3_count": len(h3s),
            "heading_hierarchy_continuous": heading_continuous,
            "h2_interval": h2_interval,
            "avg_sentence_length": avg_sentence_len,
            "unit_number_count": unit_num_count,
            "unit_number_density_per_1k": unit_num_density,
            "undated_stat_paragraphs": undated_stat_paragraphs,
            "list_density": list_density,
            "faq_ratio": faq_ratio,
            "vague_claim_hits": vague_hits,
            "forbidden_pattern_hits": forbidden_hits,
        },
        "evidence_blocks": {
            "M1_query_aligned_h1": len(h1s) == 1 and not pr_title_style,
            "M2_direct_answer_lead": has_first_screen_def,
            "M3_key_facts_numbers": has_key_facts,
            "M4_definition_scope": has_definition,
            "M5_comparison_table": parsed["tables"] > 0,
            "M6_ordered_steps": has_steps,
            "M7_attributed_quote": len(attributed_quotes) > 0,
            "M8_entity_fact_card": has_entity_card,
            "completed_count": sum([
                len(h1s) == 1 and not pr_title_style,
                has_first_screen_def,
                has_key_facts,
                has_definition,
                parsed["tables"] > 0,
                has_steps,
                len(attributed_quotes) > 0,
                has_entity_card,
            ]),
        },
        "html_compliance": {
            "title": title,
            "title_zh_equiv": title_zh_equiv,
            "meta_description_len": meta_desc_len,
            "meta_truncated": meta_truncated,
            "lang_attr": parsed["lang_attr"],
            "has_viewport": bool(parsed["viewport"]),
            "has_canonical": bool(parsed["canonical"]),
            "has_breadcrumb_nav": parsed["has_breadcrumb_nav"],
            "og_tags": parsed["og"],
            "json_ld": json_ld_info,
            "http_insecure_links": http_insecure,
            "external_missing_nofollow": ext_missing_nofollow,
            "generic_anchor_ratio": generic_anchor_ratio,
            "tracking_internal_links": tracking_internal_cnt,
            "images_total": img_total,
            "images_missing_alt": img_missing_alt,
            "images_missing_figcaption": img_missing_cap,
            "images_missing_dimensions": img_missing_dim,
            "has_visible_date": has_visible_date,
            "copyright_stale": copyright_stale,
        },
        "issues": issues,
        "rag_funnel": rag_funnel,
    }


def compare_before_after(
    before_content: str,
    after_content: str,
    *,
    fmt: str = "auto",
    lang: str = "auto",
    site_domain: str = "",
) -> dict[str, Any]:
    before = analyze_content(before_content, fmt=fmt, lang=lang, site_domain=site_domain)
    after = analyze_content(after_content, fmt=fmt, lang=lang, site_domain=site_domain)
    return {
        "before": before,
        "after": after,
        "delta": {
            "overall_score": after["overall_score"] - before["overall_score"],
            "topic_alignment": after["dimensions"]["topic_alignment"] - before["dimensions"]["topic_alignment"],
            "understandability": after["dimensions"]["understandability"] - before["dimensions"]["understandability"],
            "citability_extractability": after["dimensions"]["citability_extractability"] - before["dimensions"]["citability_extractability"],
            "technical_compliance": after["dimensions"]["technical_compliance"] - before["dimensions"]["technical_compliance"],
            "evidence_blocks": after["evidence_blocks"]["completed_count"] - before["evidence_blocks"]["completed_count"],
            "direct_ready_rate_pct": round(
                after["paragraph_readiness"]["direct_ready_rate_pct"]
                - before["paragraph_readiness"]["direct_ready_rate_pct"],
                1,
            ),
            "issues_resolved": max(0, len(before["issues"]) - len(after["issues"])),
        },
    }


def build_json_ld_graph(
    *,
    article_type: str = "Article",
    headline: str,
    description: str,
    url: str,
    lang: str = "zh-CN",
    date_published: str = "",
    date_modified: str = "",
    org_name: str = "",
    legal_name: str = "",
    alternate_names: list[str] | None = None,
    org_url: str = "",
    org_logo: str = "",
    same_as: list[str] | None = None,
    contact_point: dict[str, str] | None = None,
    author: dict[str, str] | None = None,
    breadcrumbs: list[tuple[str, str]] | None = None,
    faq_items: list[tuple[str, str]] | None = None,
    howto_steps: list[tuple[str, str]] | None = None,
    item_list: list[dict[str, Any]] | None = None,
    about_product: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a valid Schema.org JSON-LD @graph payload for GEO publishing."""
    today = dt.date.today().isoformat()
    pub_date = date_published or today
    mod_date = date_modified or pub_date
    base_origin = org_url.rstrip("/") if org_url else (url.rstrip("/") if url else "https://example.com")
    org_id = f"{base_origin}/#organization"
    site_id = f"{base_origin}/#website"

    graph: list[dict[str, Any]] = []

    if org_name:
        org_node: dict[str, Any] = {
            "@type": "Organization",
            "@id": org_id,
            "name": org_name,
            "url": org_url or base_origin,
        }
        if legal_name:
            org_node["legalName"] = legal_name
        if alternate_names:
            org_node["alternateName"] = alternate_names
        if org_logo:
            org_node["logo"] = {"@type": "ImageObject", "url": org_logo}
        if same_as:
            org_node["sameAs"] = same_as
        if contact_point:
            cp = {"@type": "ContactPoint"}
            for k in ("contactType", "telephone", "email", "url", "areaServed"):
                if contact_point.get(k):
                    cp[k] = contact_point[k]
            if len(cp) > 1:
                org_node["contactPoint"] = cp
        graph.append(org_node)

        graph.append({
            "@type": "WebSite",
            "@id": site_id,
            "name": org_name,
            "url": org_url or base_origin,
            "inLanguage": lang,
            "publisher": {"@id": org_id},
        })

    author_ref: dict[str, Any]
    if author and author.get("name"):
        author_id = f"{base_origin}/#author"
        person_node: dict[str, Any] = {
            "@type": "Person",
            "@id": author_id,
            "name": author["name"],
        }
        if author.get("job_title"):
            person_node["jobTitle"] = author["job_title"]
        if author.get("url"):
            person_node["url"] = author["url"]
        if org_name:
            person_node["worksFor"] = {"@id": org_id}
        graph.append(person_node)
        author_ref = {"@id": author_id}
    elif org_name:
        author_ref = {"@id": org_id}
    else:
        author_ref = {"@type": "Organization", "name": "Editorial Team"}

    if breadcrumbs:
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": idx + 1, "name": name, "item": item_url}
                for idx, (name, item_url) in enumerate(breadcrumbs)
            ],
        })

    article_node: dict[str, Any] = {
        "@type": article_type,
        "headline": headline,
        "description": description,
        "inLanguage": lang,
        "url": url or base_origin,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url or base_origin},
        "datePublished": pub_date,
        "dateModified": mod_date,
        "author": author_ref,
    }
    if org_name:
        article_node["publisher"] = {"@id": org_id}
        article_node["isPartOf"] = {"@id": site_id}
    if about_product:
        article_node["about"] = about_product
    graph.append(article_node)

    if howto_steps:
        graph.append({
            "@type": "HowTo",
            "name": headline,
            "description": description,
            "step": [
                {"@type": "HowToStep", "position": idx + 1, "name": step_name, "text": step_text}
                for idx, (step_name, step_text) in enumerate(howto_steps)
            ],
        })

    if item_list:
        graph.append({
            "@type": "ItemList",
            "name": headline,
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx + 1,
                    "name": item.get("name", ""),
                    **({"url": item["url"]} if item.get("url") else {}),
                    **({"item": item["schema_item"]} if item.get("schema_item") else {}),
                }
                for idx, item in enumerate(item_list)
            ],
        })

    if faq_items:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in faq_items
                if q and a
            ],
        })

    return {"@context": "https://schema.org", "@graph": graph}


def sanitize_external_links_html(html_fragment: str, site_domain: str = "") -> str:
    """Ensure external links in HTML fragments use rel='nofollow sponsored noopener' and https where applicable."""
    def repl(match: re.Match[str]) -> str:
        attrs = match.group(1)
        hm = re.search(r'href\s*=\s*"([^"]+)"', attrs, re.I)
        if not hm:
            return match.group(0)
        href = hm.group(1)
        if not href.startswith(("http://", "https://")):
            return match.group(0)
        host = urlparse(href).netloc.lower()
        if site_domain and site_domain.lower() in host:
            return match.group(0)
        if re.search(r'\brel\s*=', attrs, re.I):
            return match.group(0)
        return f'<a {attrs.strip()} rel="nofollow sponsored noopener">'

    return re.sub(r"<a\s+([^>]+)>", repl, html_fragment, flags=re.I)


def build_publish_meta(
    *,
    seo_title: str,
    h1: str,
    meta_description: str,
    canonical_url: str = "",
    lang: str = "zh-CN",
    site_name: str = "",
    og_image: str = "",
    breadcrumbs: list[tuple[str, str]] | None = None,
    json_ld_graph: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble standardized publish_meta handoff object."""
    return {
        "lang": lang,
        "seo_title": seo_title,
        "h1": h1,
        "meta_description": meta_description,
        "canonical_url": canonical_url,
        "og": {
            "og:type": "article",
            "og:title": seo_title,
            "og:description": meta_description,
            "og:site_name": site_name,
            "og:image": og_image,
            "og:url": canonical_url,
        },
        "breadcrumbs": [{"name": n, "url": u} for n, u in (breadcrumbs or [])],
        "json_ld_graph": json_ld_graph or {},
        "outbound_link_policy": "https + rel='nofollow sponsored noopener' for commercial/external references",
    }


def render_meta_head_tags(publish_meta: dict[str, Any]) -> str:
    """Render HTML <head> meta, canonical, OpenGraph, and JSON-LD script tags."""
    lines: list[str] = []
    desc = publish_meta.get("meta_description", "")
    if desc:
        lines.append(f'<meta name="description" content="{html_lib.escape(desc, quote=True)}">')
    canonical = publish_meta.get("canonical_url", "")
    if canonical:
        lines.append(f'<link rel="canonical" href="{html_lib.escape(canonical, quote=True)}">')
    for prop, val in (publish_meta.get("og") or {}).items():
        if val:
            lines.append(f'<meta property="{html_lib.escape(prop, quote=True)}" content="{html_lib.escape(str(val), quote=True)}">')
    jld = publish_meta.get("json_ld_graph")
    if jld:
        safe_json = json.dumps(jld, ensure_ascii=False).replace("</", "<\\/")
        lines.append(f'<script type="application/ld+json">{safe_json}</script>')
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic GEO & SEO content readiness checker")
    ap.add_argument("--input", help="Single Markdown or HTML file to audit")
    ap.add_argument("--before", help="Original article file (HTML or Markdown) for Before/After comparison")
    ap.add_argument("--after", help="Refined article file (HTML or Markdown) for Before/After comparison")
    ap.add_argument("--format", default="auto", choices=["auto", "markdown", "html"])
    ap.add_argument("--lang", default="auto", choices=["auto", "zh", "en"])
    ap.add_argument("--site-domain", default="", help="Own domain to distinguish internal vs external links")
    ap.add_argument("--output", help="Optional output JSON path")
    args = ap.parse_args()

    if args.before and args.after:
        result = compare_before_after(
            Path(args.before).read_text(encoding="utf-8"),
            Path(args.after).read_text(encoding="utf-8"),
            fmt=args.format,
            lang=args.lang,
            site_domain=args.site_domain,
        )
    elif args.input:
        result = analyze_content(
            Path(args.input).read_text(encoding="utf-8"),
            fmt=args.format,
            lang=args.lang,
            site_domain=args.site_domain,
        )
    else:
        ap.error("Provide either --input or both --before and --after")

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
