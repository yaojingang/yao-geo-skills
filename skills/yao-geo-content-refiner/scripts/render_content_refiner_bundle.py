#!/usr/bin/env python3
# Copyright © 2026 姚金刚. All rights reserved.
# Project: yao-geo-content-refiner
# Created by: 姚金刚
# Date: 2026-05-16
# X: https://x.com/yaojingang

from __future__ import annotations

import argparse, datetime as dt, html, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_article_geo as geo_audit

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

MODULES = ["报告摘要","分析完整性总览","真实数据获取与核验计划","原文 GEO 评分","GEO 改造版文章","改造前后差异报告","原子事实卡","FAQ 与同义问法","语义与实体地图","平台适配矩阵","理论依据与改造映射","证据强度与缺口","页面发布版 HTML 建议","发布与追踪建议","自 Review 结果"]
SECTION_IDS = {
    "元信息": "meta",
    "报告摘要": "summary",
    "分析完整性总览": "completeness",
    "真实数据获取与核验计划": "data-access",
    "原文 GEO 评分": "scorecard",
    "GEO 改造版文章": "article",
    "改造前后差异报告": "diff",
    "原子事实卡": "facts",
    "FAQ 与同义问法": "faq",
    "语义与实体地图": "semantic-map",
    "平台适配矩阵": "platform-matrix",
    "理论依据与改造映射": "research",
    "证据强度与缺口": "evidence",
    "页面发布版 HTML 建议": "cms",
    "发布与追踪建议": "publishing",
    "自 Review 结果": "self-review",
}
HEADERS = {
    "completeness_map": ["分析维度","覆盖内容","对应输出","缺失风险","当前状态"],
    "data_access_plan": ["数据项","获取方式","来源/接口","权限与边界","新鲜度","失败处理"],
    "source_access_log": ["来源","访问方式","访问时间","提取字段","核验状态","备注"],
    "scorecard": ["维度","评分","证据判断","优先动作"],
    "diff_report": ["位置","原文问题","改造动作","改造后效果","风险"],
    "fact_cards": ["主体","属性","数值","时间","来源","适用边界","核验状态","可引用句"],
    "faq": ["问题","答案","类型"],
    "semantic_entity_map": ["实体/术语","全称或别名","语义关系","对应用户问题","补强建议"],
    "platform_matrix": ["平台/场景","推荐结构","适配重点","风险控制"],
    "research_alignment": ["理论","研究启发","落地改造"],
    "sources": ["事实项","来源","来源类型","证据强度","证据状态","备注"],
    "publishing_plan": ["发布动作","目的","交付物","检查点"],
    "measurement_plan": ["观察指标","观察方式","建议周期","解释边界"],
    "self_review": ["检查项","检查结果","状态"],
}
REQUIRED_DATA_SECTIONS = ["completeness_map","data_access_plan","source_access_log","scorecard","diff_report","fact_cards","faq","semantic_entity_map","platform_matrix","research_alignment","sources","publishing_plan","measurement_plan","self_review"]
DOCX_TABLE_WIDTH_DXA = 15260

def h(x: Any) -> str:
    return html.escape(str(x), quote=True)

def print_wrap(x: Any) -> str:
    text = str(x)
    if "http://" in text or "https://" in text:
        for token in ["/", ".", "?", "&", "=", "-"]:
            text = text.replace(token, token + " ")
    return text

def cells_for(headers, row):
    cells = list(row)
    if len(cells) < len(headers):
        cells += [""] * (len(headers) - len(cells))
    return cells[:len(headers)]

def md_table(headers, rows) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(c).replace("|","｜").replace("\n","<br>") for c in cells_for(headers, row)) + " |")
    return "\n".join(out)

def _assemble_publish_meta(d: dict[str, Any]) -> dict[str, Any]:
    pm = dict(d.get("publish_meta") or {})
    meta = d.get("meta") or {}
    brand = pm.get("site_name") or meta.get("品牌") or "GEO Editorial"
    legal_name = (d.get("entity_fact_card") or {}).get("legal_entity") or brand
    org_url = (d.get("entity_fact_card") or {}).get("official_website") or pm.get("org_url") or "https://example.com"
    seo_title = pm.get("seo_title") or d["title"]
    h1 = pm.get("h1") or seo_title
    first_para = ""
    if d.get("refined_article"):
        ps = d["refined_article"][0].get("paragraphs") or []
        if ps:
            first_para = ps[0]
    meta_desc = pm.get("meta_description") or (first_para[:118] if first_para else d.get("subtitle", ""))
    canonical = pm.get("canonical_url") or org_url
    lang = pm.get("lang") or ("zh-CN" if geo_audit.detect_language(d["title"] + " " + first_para) == "zh" else "en")
    faq_pairs = [(r[0], r[1]) for r in (d.get("faq") or []) if len(r) >= 2]
    steps = []
    for sec in d.get("refined_article") or []:
        for idx, st in enumerate(sec.get("steps") or [], 1):
            steps.append((f"步骤 {idx}", st))
    breadcrumbs = pm.get("breadcrumbs") or [("首页", org_url), ("GEO 证据页改造", canonical)]
    bc_tuples = [(b["name"], b["url"]) if isinstance(b, dict) else (b[0], b[1]) for b in breadcrumbs]
    jld = pm.get("json_ld_graph") or geo_audit.build_json_ld_graph(
        article_type=pm.get("article_type", "Article"),
        headline=h1,
        description=meta_desc,
        url=canonical,
        lang=lang,
        date_published=meta.get("生成日期") or dt.date.today().isoformat(),
        date_modified=dt.date.today().isoformat(),
        org_name=brand,
        legal_name=legal_name,
        alternate_names=pm.get("alternate_names") or [brand],
        org_url=org_url,
        same_as=pm.get("same_as") or ([org_url] if org_url.startswith("https://") else []),
        contact_point=pm.get("contact_point"),
        author=pm.get("author"),
        breadcrumbs=bc_tuples,
        faq_items=faq_pairs,
        howto_steps=steps or None,
        about_product=pm.get("about_product"),
    )
    return geo_audit.build_publish_meta(
        seo_title=seo_title,
        h1=h1,
        meta_description=meta_desc,
        canonical_url=canonical,
        lang=lang,
        site_name=brand,
        og_image=pm.get("og_image", ""),
        breadcrumbs=bc_tuples,
        json_ld_graph=jld,
    )


def _render_refined_article_md(d: dict[str, Any]) -> str:
    parts: list[str] = []
    if d.get("key_facts"):
        parts.append("### 关键数字速览（Key Facts）")
        for kf in d["key_facts"]:
            parts.append(f"- **{kf.get('value', '')}**：{kf.get('label', '')}")
    for sec in d["refined_article"]:
        parts.append(f"### {sec['heading']}")
        parts.extend(sec.get("paragraphs", []))
        if sec.get("steps"):
            parts.extend(f"{i}. {st}" for i, st in enumerate(sec["steps"], 1))
        if sec.get("bullets"):
            parts.extend(f"- {b}" for b in sec["bullets"])
        if "table" in sec:
            parts.append(md_table(sec["table"]["headers"], sec["table"]["rows"]))
        if sec.get("quote"):
            q = sec["quote"]
            if isinstance(q, dict):
                parts.append(f"> “{q.get('text', '')}” — {q.get('speaker', '')}（{q.get('role', '')}）")
            else:
                parts.append(f"> {q}")
    if d.get("attributed_quote"):
        q = d["attributed_quote"]
        parts.append("### 具名观点与一手背书")
        parts.append(f"> “{q.get('text', '')}” — {q.get('speaker', '')}，{q.get('role', '')} {q.get('note', '')}".strip())
    if d.get("entity_fact_card"):
        ec = d["entity_fact_card"]
        parts.append("### 企业事实卡（Verified Entity Fact Card）")
        rows = [[k, v] for k, v in ec.items() if v]
        parts.append(md_table(["实体字段", "核验信息"], rows))
    return "\n\n".join(parts)


def render_markdown(d):
    pm = _assemble_publish_meta(d)
    meta = "\n".join(f"- {k}：{v}" for k, v in d["meta"].items())
    summary = "\n".join(f"- {x}" for x in d["summary"])
    article_md = _render_refined_article_md(d)
    cms = "\n".join(f"{i}. {x}" for i, x in enumerate(d["cms_html_advice"], 1))
    jld_str = json.dumps(pm["json_ld_graph"], ensure_ascii=False, indent=2)
    return f"""# {d['title']}

**{d['subtitle']}**

> {d['notice']}

- **SEO Title**：{pm['seo_title']}
- **Meta Description**：{pm['meta_description']}

## 元信息

{meta}

## 报告摘要

{summary}

## 分析完整性总览

{md_table(HEADERS['completeness_map'], d.get('completeness_map', []))}

## 真实数据获取与核验计划

{md_table(HEADERS['data_access_plan'], d.get('data_access_plan', []))}

### 来源访问记录

{md_table(HEADERS['source_access_log'], d.get('source_access_log', []))}

## 原文 GEO 评分

{md_table(HEADERS['scorecard'], d['scorecard'])}

## GEO 改造版文章

{article_md}

## 改造前后差异报告

{md_table(HEADERS['diff_report'], d['diff_report'])}

## 原子事实卡

{md_table(HEADERS['fact_cards'], d['fact_cards'])}

## FAQ 与同义问法

{md_table(HEADERS['faq'], d['faq'])}

## 语义与实体地图

{md_table(HEADERS['semantic_entity_map'], d.get('semantic_entity_map', []))}

## 平台适配矩阵

{md_table(HEADERS['platform_matrix'], d.get('platform_matrix', []))}

## 理论依据与改造映射

{md_table(HEADERS['research_alignment'], d['research_alignment'])}

## 证据强度与缺口

{md_table(HEADERS['sources'], d['sources'])}

## 页面发布版 HTML 建议

{cms}

### 标准 JSON-LD（`@graph`）

```json
{jld_str}
```

## 发布与追踪建议

{md_table(HEADERS['publishing_plan'], d.get('publishing_plan', []))}

## 效果观察计划

{md_table(HEADERS['measurement_plan'], d.get('measurement_plan', []))}

## 自 Review 结果

{md_table(HEADERS['self_review'], d['self_review'])}
"""

def html_table(headers, rows):
    th = "".join(f"<th>{h(x)}</th>" for x in headers)
    trs = "".join("<tr>" + "".join(f"<td>{h(c)}</td>" for c in cells_for(headers, r)) + "</tr>" for r in rows)
    return f"<div class='table-wrap'><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>"

def _render_interactive_compare_html(d: dict[str, Any], pm: dict[str, Any]) -> str:
    mods = d.get("before_after_modules") or []
    jld_before = d.get("json_ld_before")
    jld_after = json.dumps(pm["json_ld_graph"], ensure_ascii=False, indent=2)
    rag_steps = d.get("rag_funnel") or []
    sims = d.get("simulated_ai_qa") or []
    parts: list[str] = []

    if mods:
        pills = "<button class='mpill active' data-m='all'>全部模块</button>" + "".join(
            f"<button class='mpill' data-m='{h(m.get('id', f'm{i}'))}'>{h(m.get('label', f'模块 {i}'))}</button>"
            for i, m in enumerate(mods, 1)
        )
        bef_blocks = "".join(
            f"<div class='ab' data-m='{h(m.get('id', f'm{i}'))}'><div class='ab-hd'>{h(m.get('before_title', m.get('label', '')))}</div>"
            f"<p>{h(m.get('before_text', ''))}</p>"
            f"<div class='diag-note'><strong>诊断：</strong>{h(m.get('before_note', ''))}</div></div>"
            for i, m in enumerate(mods, 1)
        )
        aft_blocks = "".join(
            f"<div class='ab' data-m='{h(m.get('id', f'm{i}'))}'><div class='ab-hd'>{h(m.get('after_title', m.get('label', '')))}</div>"
            f"<p>{h(m.get('after_text', ''))}</p>"
            f"<div class='diag-note ok'><strong>改写依据：</strong>{h(m.get('after_note', ''))}</div></div>"
            for i, m in enumerate(mods, 1)
        )
        parts.append(
            f"<div class='compare-bar'><span class='bar-lb'>聚焦证据模块：</span>{pills}</div>"
            f"<div class='compare-grid'>"
            f"<div class='col-bef'><h3>改写前（原文诊断）</h3>{bef_blocks}</div>"
            f"<div class='col-aft'><h3>改写后（8 大证据页标准）</h3>{aft_blocks}</div>"
            f"</div>"
        )

    parts.append(
        "<div id='code-panel' class='code-grid'>"
        + (f"<div class='code-box'><h4>改写前 JSON-LD（诊断）</h4><pre>{h(jld_before)}</pre></div>" if jld_before else "")
        + f"<div class='code-box'><h4>改写后标准 JSON-LD（@graph）</h4><pre>{h(jld_after)}</pre></div>"
        + "</div>"
    )

    if rag_steps:
        cards = "".join(
            f"<div class='rag-card'><div class='rag-step'>STEP {h(s.get('step',''))} · {h(s.get('name',''))}</div>"
            f"<p><strong>原稿：</strong>{h(s.get('before',''))}</p>"
            f"<p><strong>改写：</strong>{h(s.get('after',''))}</p></div>"
            for s in rag_steps
        )
        parts.append(f"<h3>AI 生成答案六步 RAG 漏斗定位</h3><div class='rag-grid'>{cards}</div>")

    if sims:
        tabs = "".join(
            f"<button class='ai-tab' data-q='{idx}' aria-pressed='{'true' if idx == 0 else 'false'}'>问句 {idx + 1}：{h(s.get('tab', s.get('q', '')[:24]))}</button>"
            for idx, s in enumerate(sims)
        )
        parts.append(f"<h3>模拟 AI 搜索引擎回答对比</h3><div class='ai-tabs'>{tabs}</div><div id='aiSim' class='ai-sim-grid'></div>")

    return "".join(parts)


def render_html(d):
    pm = _assemble_publish_meta(d)
    article = []
    if d.get("key_facts"):
        kf_cards = "".join(
            f"<div class='kf-card'><div class='kf-val'>{h(kf.get('value',''))}</div><div class='kf-lb'>{h(kf.get('label',''))}</div></div>"
            for kf in d["key_facts"]
        )
        article.append(f"<div class='kf-grid'>{kf_cards}</div>")
    for sec in d["refined_article"]:
        article.append(f"<h3>{h(sec['heading'])}</h3>")
        article += [f"<p>{h(p)}</p>" for p in sec.get("paragraphs", [])]
        if sec.get("steps"):
            article.append("<ol>" + "".join(f"<li>{h(st)}</li>" for st in sec["steps"]) + "</ol>")
        if sec.get("bullets"):
            article.append("<ul>" + "".join(f"<li>{h(b)}</li>" for b in sec["bullets"]) + "</ul>")
        if "table" in sec:
            article.append(html_table(sec["table"]["headers"], sec["table"]["rows"]))
        if sec.get("quote"):
            q = sec["quote"]
            if isinstance(q, dict):
                article.append(f"<blockquote class='geo-quote'>“{h(q.get('text',''))}”<footer>— {h(q.get('speaker',''))} · {h(q.get('role',''))}</footer></blockquote>")
            else:
                article.append(f"<blockquote class='geo-quote'>{h(q)}</blockquote>")
    if d.get("attributed_quote"):
        q = d["attributed_quote"]
        article.append(f"<h3>具名观点与一手背书</h3><blockquote class='geo-quote'>“{h(q.get('text',''))}”<footer>— {h(q.get('speaker',''))}，{h(q.get('role',''))} {h(q.get('note',''))}</footer></blockquote>")
    if d.get("entity_fact_card"):
        ec = d["entity_fact_card"]
        article.append("<h3>企业事实卡（Verified Entity Fact Card）</h3>" + html_table(["实体字段", "核验信息"], [[k, v] for k, v in ec.items() if v]))

    compare_html = _render_interactive_compare_html(d, pm)
    sections = [
        ("元信息", html_table(["字段","内容"], [[k,v] for k,v in d["meta"].items()])),
        ("报告摘要", f"<ul>{''.join(f'<li>{h(x)}</li>' for x in d['summary'])}</ul>"),
        ("分析完整性总览", html_table(HEADERS["completeness_map"], d.get("completeness_map", []))),
        ("真实数据获取与核验计划", html_table(HEADERS["data_access_plan"], d.get("data_access_plan", [])) + "<h3>来源访问记录</h3>" + html_table(HEADERS["source_access_log"], d.get("source_access_log", []))),
        ("原文 GEO 评分", html_table(HEADERS["scorecard"], d["scorecard"])),
        ("GEO 改造版文章", "".join(article)),
        ("改造前后差异报告", compare_html + html_table(HEADERS["diff_report"], d["diff_report"])),
        ("原子事实卡", html_table(HEADERS["fact_cards"], d["fact_cards"])),
        ("FAQ 与同义问法", html_table(HEADERS["faq"], d["faq"])),
        ("语义与实体地图", html_table(HEADERS["semantic_entity_map"], d.get("semantic_entity_map", []))),
        ("平台适配矩阵", html_table(HEADERS["platform_matrix"], d.get("platform_matrix", []))),
        ("理论依据与改造映射", html_table(HEADERS["research_alignment"], d["research_alignment"])),
        ("证据强度与缺口", html_table(HEADERS["sources"], d["sources"])),
        ("页面发布版 HTML 建议", f"<ol>{''.join(f'<li>{h(x)}</li>' for x in d['cms_html_advice'])}</ol>"),
        ("发布与追踪建议", html_table(HEADERS["publishing_plan"], d.get("publishing_plan", [])) + "<h3>效果观察计划</h3>" + html_table(HEADERS["measurement_plan"], d.get("measurement_plan", []))),
        ("自 Review 结果", html_table(HEADERS["self_review"], d["self_review"])),
    ]
    nav = "".join(f"<a class='nav-link' href='#{SECTION_IDS[title]}'>{h(title)}</a>" for title, _ in sections)
    body = "".join(f"<section id='{SECTION_IDS[title]}'><h2>{h(title)}</h2>{content}</section>" for title, content in sections)
    body = geo_audit.sanitize_external_links_html(body)
    bc_html = " / ".join(f"<a href='{h(b['url'])}'>{h(b['name'])}</a>" for b in pm.get("breadcrumbs", []))
    head_meta = geo_audit.render_meta_head_tags(pm)
    sims_json = json.dumps(d.get("simulated_ai_qa") or [], ensure_ascii=False).replace("</", "<\\/")
    report_label = h(d.get("report_label", "Yao GEO Content Refiner"))
    cur_year = dt.date.today().year
    controls_html = """<div class="ctrl-bar" aria-label="视图切换"><div class="seg"><button id="mSide" aria-pressed="true">并排对比</button><button id="mAfter" aria-pressed="false">仅看改写后证据页</button><button id="mCode" aria-pressed="false">聚焦代码与效果</button></div><button id="bNotes" class="chk-btn" aria-pressed="true">✓ 中文诊断批注</button></div>""" if (d.get("before_after_modules") or d.get("simulated_ai_qa")) else ""
    script_html = f"""<script>
(function(){{
  var body=document.body;
  var modes=[['mSide','view-side'],['mAfter','view-after'],['mCode','view-code']];
  modes.forEach(function(pair){{
    var el=document.getElementById(pair[0]);
    if(!el)return;
    el.onclick=function(){{
      body.classList.remove('view-side','view-after','view-code');
      body.classList.add(pair[1]);
      modes.forEach(function(p){{var b=document.getElementById(p[0]);if(b)b.setAttribute('aria-pressed',String(p[0]===pair[0]));}});
      if(pair[1]==='view-code'){{var cp=document.getElementById('code-panel');if(cp)cp.scrollIntoView({{behavior:'smooth'}});}}
    }};
  }});
  var bn=document.getElementById('bNotes');
  if(bn){{bn.onclick=function(){{var hide=body.classList.toggle('hide-notes');bn.setAttribute('aria-pressed',String(!hide));bn.textContent=(!hide?'✓ ':'')+'中文诊断批注';}};}}
  var pills=Array.prototype.slice.call(document.querySelectorAll('.mpill'));
  var abs=Array.prototype.slice.call(document.querySelectorAll('.ab'));
  pills.forEach(function(p){{
    p.onclick=function(){{
      var m=p.getAttribute('data-m');
      pills.forEach(function(x){{x.classList.toggle('active',x===p);}});
      abs.forEach(function(a){{
        if(m==='all'){{a.classList.remove('dim','lit');}}
        else{{var match=a.getAttribute('data-m')===m;a.classList.toggle('lit',match);a.classList.toggle('dim',!match);}}
      }});
    }};
  }});
  var sims={sims_json};
  var simBox=document.getElementById('aiSim');
  function renderSim(i){{
    if(!simBox||!sims[i])return;
    var s=sims[i];
    simBox.innerHTML='<div class="ai-card bef"><h4>改写前 · AI 检索模拟</h4><p class="ai-q">'+s.q+'</p><p>'+s.bef+'</p><div class="ai-foot">'+s.befFoot+'</div></div>'
      +'<div class="ai-card aft"><h4>改写后 · AI 检索模拟</h4><p class="ai-q">'+s.q+'</p><p>'+s.aft+'</p><div class="ai-foot ok">'+s.aftFoot+'</div></div>';
  }}
  var tabs=Array.prototype.slice.call(document.querySelectorAll('.ai-tab'));
  tabs.forEach(function(t){{
    t.onclick=function(){{
      tabs.forEach(function(x){{x.setAttribute('aria-pressed',String(x===t));}});
      renderSim(Number(t.getAttribute('data-q')||0));
    }};
  }});
  if(sims.length)renderSim(0);
}})();
</script>"""
    return f"""<!doctype html><html lang="{h(pm['lang'])}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{h(pm['seo_title'])}</title>
{head_meta}
<style>
html{{scroll-behavior:smooth}}
:root{{--paper:#ffffff;--ivory:#faf9f5;--brand:#1B365D;--near:#141413;--dark:#3d3d3a;--charcoal:#4d4c48;--olive:#5e5d59;--stone:#87867f;--border:#e8e5da;--border-strong:#e0ddd2;--tag:#EEF2F7;--warm:#9A3412;--warm-bg:#FDF3EE;--ok:#166534;--ok-bg:#ECFDF3}}
body{{margin:0;background:var(--paper);color:var(--near);font-family:"Inter",-apple-system,BlinkMacSystemFont,"Source Han Sans SC","Noto Sans CJK SC","PingFang SC","Microsoft YaHei",Arial,sans-serif;line-height:1.55;letter-spacing:0}}
main,.nav-inner,header,footer.site-foot{{width:min(1080px,calc(100vw - 44px));margin:0 auto}} main{{padding:30px 0 60px}}
header{{padding:36px 0 24px;border-bottom:1px solid var(--border-strong)}} .eyebrow{{font-size:12px;line-height:1.35;color:var(--brand);letter-spacing:.3px;margin:0 0 10px;font-weight:600}}
.breadcrumb{{font-size:12px;color:var(--olive);margin:0 0 12px}} .breadcrumb a{{color:var(--brand);text-decoration:none}}
h1,h2,h3,h4{{font-family:"TsangerJinKai02","Source Han Serif SC","Noto Serif CJK SC","Songti SC","STSong",Georgia,serif;font-weight:500;color:var(--near)}}
h1{{font-size:32px;line-height:1.2;margin:0 0 10px;max-width:920px}} .subtitle{{margin:0 0 14px;color:var(--olive);font-size:15px}}
h2{{font-size:22px;line-height:1.25;border-left:4px solid var(--brand);padding-left:10px;margin:36px 0 14px}} h3{{font-size:17px;line-height:1.3;margin:24px 0 10px}}
p,li{{font-size:14px}} ul,ol{{padding-left:22px}} li{{margin:5px 0}} section{{scroll-margin-top:72px}}
.report-nav{{position:sticky;top:0;z-index:20;background:var(--paper);border-bottom:1px solid var(--border)}} .nav-inner{{display:flex;gap:8px;overflow-x:auto;white-space:nowrap;padding:10px 0}}
.nav-link{{color:var(--brand);text-decoration:none;border:1px solid var(--border);border-radius:6px;padding:5px 10px;font-size:12px;line-height:1.35;background:var(--tag)}} .nav-link:hover{{background:#E4ECF5}}
.ctrl-bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:14px 0 0}} .seg{{display:inline-flex;gap:4px;background:var(--ivory);padding:3px;border-radius:8px;border:1px solid var(--border)}}
.seg button,.chk-btn,.mpill,.ai-tab{{font:inherit;font-size:12px;padding:5px 11px;border-radius:6px;border:1px solid var(--border);background:var(--paper);color:var(--charcoal);cursor:pointer}}
.seg button[aria-pressed=true],.chk-btn[aria-pressed=true],.mpill.active,.ai-tab[aria-pressed=true]{{background:var(--brand);color:#ffffff;border-color:var(--brand)}}
.notice{{padding:14px 16px;border:1px solid var(--border);border-left:4px solid var(--brand);background:var(--ivory);color:var(--charcoal);font-size:14px;line-height:1.55}}
.kf-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:14px 0 20px}}
.kf-card{{background:var(--ivory);border:1px solid var(--border);border-top:3px solid var(--brand);padding:12px 14px;border-radius:6px}}
.kf-val{{font-size:22px;font-weight:700;color:var(--brand)}} .kf-lb{{font-size:12px;color:var(--olive);margin-top:4px}}
.geo-quote{{margin:14px 0;padding:14px 16px;background:var(--ivory);border-left:4px solid var(--brand);color:var(--near);font-size:14px}}
.geo-quote footer{{margin-top:8px;font-size:12px;color:var(--olive)}}
.compare-bar{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:14px 0}} .bar-lb{{font-size:12px;color:var(--olive);font-weight:600}}
.compare-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:12px 0 20px}}
.col-bef,.col-aft{{background:var(--ivory);border:1px solid var(--border);border-radius:8px;padding:14px}}
.ab{{background:var(--paper);border:1px solid var(--border);border-radius:6px;padding:10px 12px;margin:10px 0}} .ab.lit{{border-color:var(--brand);box-shadow:0 0 0 1px var(--brand)}} .ab.dim{{opacity:0.45}}
.ab-hd{{font-weight:600;font-size:13px;color:var(--brand);margin-bottom:6px}}
.diag-note{{margin-top:8px;padding:8px 10px;border-radius:4px;background:var(--warm-bg);color:var(--warm);font-size:12px}} .diag-note.ok{{background:var(--ok-bg);color:var(--ok)}}
body.hide-notes .diag-note{{display:none}} body.view-after .col-bef{{display:none}} body.view-after .compare-grid{{grid-template-columns:1fr}}
.code-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;margin:16px 0}}
.code-box{{background:var(--ivory);border:1px solid var(--border);border-radius:8px;padding:12px}} .code-box pre{{white-space:pre-wrap;word-break:break-word;font-size:11.5px;line-height:1.45;margin:0;color:var(--near)}}
.rag-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:12px 0 20px}}
.rag-card{{background:var(--ivory);border:1px solid var(--border);border-radius:8px;padding:12px}} .rag-step{{font-size:12px;font-weight:700;color:var(--brand);margin-bottom:6px}}
.ai-tabs{{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}} .ai-sim-grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:10px 0 20px}}
.ai-card{{background:var(--ivory);border:1px solid var(--border);border-radius:8px;padding:14px}} .ai-q{{font-weight:600;color:var(--near)}} .ai-foot{{margin-top:8px;font-size:12px;color:var(--warm);font-weight:600}} .ai-foot.ok{{color:var(--ok)}}
.table-wrap{{width:100%;overflow-x:auto;margin:12px 0 20px;border:1px solid var(--border);border-radius:8px;background:var(--paper)}} table{{width:100%;border-collapse:collapse;table-layout:fixed;background:var(--paper);font-size:13px}}
th,td{{border:0;border-bottom:1px solid var(--border);border-right:1px solid var(--border);padding:9px 10px;text-align:left;vertical-align:top;overflow-wrap:anywhere;word-break:break-word}} tr:last-child td{{border-bottom:0}} th:last-child,td:last-child{{border-right:0}} th{{background:var(--ivory);color:var(--brand);font-weight:600;font-size:12px;line-height:1.35}} td{{color:var(--charcoal);line-height:1.45}}
footer.site-foot{{padding:20px 0 40px;border-top:1px solid var(--border);font-size:12px;color:var(--olive)}}
@media (max-width:820px){{.compare-grid,.ai-sim-grid{{grid-template-columns:1fr}}}}
@media (max-width:700px){{main,.nav-inner,header,footer.site-foot{{width:min(100% - 28px,1080px)}} h1{{font-size:26px}} h2{{font-size:20px}}}}
@media print{{.report-nav,.ctrl-bar,.compare-bar,.ai-tabs{{display:none !important}} .compare-grid,.ai-sim-grid{{grid-template-columns:1fr}}}}
</style></head><body class="view-side"><header><nav class="breadcrumb" aria-label="Breadcrumb">{bc_html}</nav><p class="eyebrow">{report_label} · 更新日期 {h(d.get('meta',{}).get('生成日期', dt.date.today().isoformat()))}</p><h1>{h(pm['h1'])}</h1><p class="subtitle">{h(d['subtitle'])}</p><p class="notice">{h(d['notice'])}</p>{controls_html}</header><nav class="report-nav" aria-label="报告目录"><div class="nav-inner">{nav}</div></nav><main>{body}</main><footer class="site-foot">© {cur_year} {h(pm.get('og',{}).get('og:site_name') or report_label)} · GEO 证据页重构交付</footer>{script_html}</body></html>"""

def set_rfont(run, size=9.0, bold=None, color=None):
    run.font.name = "宋体"; run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    if color is not None: run.font.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.rFonts
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    rf.set(qn("w:eastAsia"), "宋体")

def cell_margins(cell):
    pr = cell._tc.get_or_add_tcPr()
    mar = pr.first_child_found_in("w:tcMar")
    if mar is None:
        mar = OxmlElement("w:tcMar")
    if mar.getparent() is None: pr.append(mar)
    for name, val in {"top":120,"start":110,"bottom":120,"end":110}.items():
        node = mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
        if node.getparent() is None: mar.append(node)
        node.set(qn("w:w"), str(val)); node.set(qn("w:type"), "dxa")

def shade(cell, color="FAF9F5"):
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), color); cell._tc.get_or_add_tcPr().append(shd)

def widths(headers):
    weights = []
    for x in headers:
        if x in {"评分","风险","类型","状态","时间","格式","核验状态"}: weights.append(.75)
        elif x in {"问题","答案","证据判断","优先动作","备注","可引用句"}: weights.append(1.8)
        else: weights.append(1.2)
    total = sum(weights)
    out = [max(900, int(DOCX_TABLE_WIDTH_DXA * w / total)) for w in weights]
    out[-1] += DOCX_TABLE_WIDTH_DXA - sum(out)
    return out

def set_table(table, ws, font=8.4):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT; table.autofit = False
    tbl = table._tbl; pr = tbl.tblPr
    tw = pr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW")
    if tw.getparent() is None: pr.append(tw)
    tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(sum(ws)))
    layout = pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
    if layout.getparent() is None: pr.append(layout)
    layout.set(qn("w:type"), "fixed")
    grid = tbl.find(qn("w:tblGrid"))
    if grid is None:
        grid = OxmlElement("w:tblGrid")
    if grid.getparent() is None: tbl.insert(0, grid)
    for child in list(grid): grid.remove(child)
    for w in ws:
        gc = OxmlElement("w:gridCol"); gc.set(qn("w:w"), str(w)); grid.append(gc)
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP; cell_margins(cell)
            cpr = cell._tc.get_or_add_tcPr()
            tcw = cpr.find(qn("w:tcW"))
            if tcw is None:
                tcw = OxmlElement("w:tcW")
            if tcw.getparent() is None: cpr.append(tcw)
            tcw.set(qn("w:type"), "dxa"); tcw.set(qn("w:w"), str(ws[c]))
            if r == 0: shade(cell)
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.12; p.paragraph_format.space_after = Pt(0)
                for run in p.runs: set_rfont(run, font, r == 0)

def add_table(doc, headers, rows):
    if len(headers) > 4:
        for i, row in enumerate(rows, 1):
            row_cells = cells_for(headers, row)
            p = doc.add_paragraph(f"记录 {i}"); p.paragraph_format.space_before = Pt(5); p.paragraph_format.space_after = Pt(3)
            for run in p.runs: set_rfont(run, 9.5, True)
            t = doc.add_table(rows=len(headers), cols=2)
            for r, head in enumerate(headers):
                t.rows[r].cells[0].text = head
                t.rows[r].cells[1].text = print_wrap(row_cells[r])
            set_table(t, [2500, DOCX_TABLE_WIDTH_DXA - 2500], 8.8)
        return
    t = doc.add_table(rows=1, cols=len(headers))
    for i, x in enumerate(headers): t.rows[0].cells[i].text = x
    for row in rows:
        row_cells = cells_for(headers, row)
        cs = t.add_row().cells
        for i, x in enumerate(row_cells): cs[i].text = print_wrap(x)
    set_table(t, widths(headers), 8.4)

def heading(doc, text, level=2):
    p = doc.add_heading(text, level=level)
    for run in p.runs: set_rfont(run, 15 if level == 2 else 11.5, True, (27,54,93) if level == 2 else (20,20,19))

def render_docx(d, path):
    doc = Document(); sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE; sec.page_width = Cm(29.7); sec.page_height = Cm(21.0)
    sec.top_margin = sec.bottom_margin = Cm(1.25); sec.left_margin = sec.right_margin = Cm(1.35)
    normal = doc.styles["Normal"]
    normal.font.size = Pt(10)
    normal.font.name = "宋体"
    rpr = normal._element.get_or_add_rPr()
    rf = rpr.rFonts
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), "宋体")
    title = doc.add_heading(d["title"], 0); title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs: set_rfont(run, 18, True, (20,20,19))
    for text in [d["subtitle"], d["notice"]]:
        p = doc.add_paragraph(text)
        for run in p.runs: set_rfont(run, 10)
    heading(doc, "元信息"); add_table(doc, ["字段","内容"], [[k,v] for k,v in d["meta"].items()])
    heading(doc, "报告摘要")
    for x in d["summary"]:
        p = doc.add_paragraph(x, style="List Bullet")
        for run in p.runs: set_rfont(run, 10)
    heading(doc, "分析完整性总览"); add_table(doc, HEADERS["completeness_map"], d.get("completeness_map", []))
    heading(doc, "真实数据获取与核验计划"); add_table(doc, HEADERS["data_access_plan"], d.get("data_access_plan", []))
    heading(doc, "来源访问记录"); add_table(doc, HEADERS["source_access_log"], d.get("source_access_log", []))
    heading(doc, "原文 GEO 评分"); add_table(doc, HEADERS["scorecard"], d["scorecard"])
    heading(doc, "GEO 改造版文章")
    if d.get("key_facts"):
        heading(doc, "关键数字速览（Key Facts）", 3)
        add_table(doc, ["核心数值", "说明与口径"], [[kf.get("value", ""), kf.get("label", "")] for kf in d["key_facts"]])
    for sec_data in d["refined_article"]:
        heading(doc, sec_data["heading"], 3)
        for para in sec_data.get("paragraphs", []):
            p = doc.add_paragraph(para)
            for run in p.runs: set_rfont(run, 10)
        for st_item in sec_data.get("steps", []):
            p = doc.add_paragraph(st_item, style="List Number")
            for run in p.runs: set_rfont(run, 10)
        for b_item in sec_data.get("bullets", []):
            p = doc.add_paragraph(b_item, style="List Bullet")
            for run in p.runs: set_rfont(run, 10)
        if "table" in sec_data: add_table(doc, sec_data["table"]["headers"], sec_data["table"]["rows"])
        if sec_data.get("quote"):
            q = sec_data["quote"]
            q_text = f"“{q.get('text', '')}” — {q.get('speaker', '')}（{q.get('role', '')}）" if isinstance(q, dict) else str(q)
            p = doc.add_paragraph(q_text)
            for run in p.runs: set_rfont(run, 9.5, True, (27, 54, 93))
    if d.get("attributed_quote"):
        q = d["attributed_quote"]
        heading(doc, "具名观点与一手背书", 3)
        p = doc.add_paragraph(f"“{q.get('text', '')}” — {q.get('speaker', '')}，{q.get('role', '')} {q.get('note', '')}".strip())
        for run in p.runs: set_rfont(run, 9.5, True, (27, 54, 93))
    if d.get("entity_fact_card"):
        heading(doc, "企业事实卡（Verified Entity Fact Card）", 3)
        add_table(doc, ["实体字段", "核验信息"], [[k, v] for k, v in d["entity_fact_card"].items() if v])
    for key, title in [("diff_report","改造前后差异报告"),("fact_cards","原子事实卡"),("faq","FAQ 与同义问法"),("semantic_entity_map","语义与实体地图"),("platform_matrix","平台适配矩阵"),("research_alignment","理论依据与改造映射"),("sources","证据强度与缺口")]:
        heading(doc, title); add_table(doc, HEADERS[key], d.get(key, []))
    heading(doc, "页面发布版 HTML 建议")
    for x in d["cms_html_advice"]:
        p = doc.add_paragraph(x, style="List Number")
        for run in p.runs: set_rfont(run, 10)
    heading(doc, "发布与追踪建议"); add_table(doc, HEADERS["publishing_plan"], d.get("publishing_plan", []))
    heading(doc, "效果观察计划"); add_table(doc, HEADERS["measurement_plan"], d.get("measurement_plan", []))
    heading(doc, "自 Review 结果"); add_table(doc, HEADERS["self_review"], d["self_review"])
    doc.save(path)

def pstyle():
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light")); s = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("t", parent=s["Title"], fontName="STSong-Light", fontSize=19, leading=24, alignment=TA_CENTER, textColor=colors.HexColor("#141413")),
        "h2": ParagraphStyle("h2", parent=s["Heading2"], fontName="STSong-Light", fontSize=14, leading=17.5, spaceBefore=11, spaceAfter=6, textColor=colors.HexColor("#1B365D")),
        "h3": ParagraphStyle("h3", parent=s["Heading3"], fontName="STSong-Light", fontSize=11.5, leading=15.5, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#141413")),
        "p": ParagraphStyle("p", parent=s["Normal"], fontName="STSong-Light", fontSize=9.4, leading=14, spaceAfter=5, textColor=colors.HexColor("#3d3d3a")),
        "td": ParagraphStyle("td", parent=s["Normal"], fontName="STSong-Light", fontSize=7.25, leading=9.6, textColor=colors.HexColor("#4d4c48")),
        "th": ParagraphStyle("th", parent=s["Normal"], fontName="STSong-Light", fontSize=7.5, leading=9.8, textColor=colors.HexColor("#1B365D")),
    }

def pp(x, style): return Paragraph(h(print_wrap(x)).replace("\n","<br/>"), style)

def add_pdf_table(story, headers, rows, st):
    page_w = A4[0] - 3.0 * cm
    if len(headers) > 4:
        for i, row in enumerate(rows, 1):
            row_cells = cells_for(headers, row)
            story.append(pp(f"记录 {i}", st["h3"]))
            data = [[pp(head, st["th"]), pp(row_cells[j], st["td"])] for j, head in enumerate(headers)]
            t = Table(data, colWidths=[3.0*cm, page_w-3.0*cm], hAlign="LEFT")
            t.setStyle(TableStyle([("BACKGROUND",(0,0),(0,-1),colors.HexColor("#faf9f5")),("GRID",(0,0),(-1,-1),.45,colors.HexColor("#e8e5da")),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
            story += [t, Spacer(1, .16*cm)]
        return
    weights = [0.75 if x in {"评分","风险","类型","状态","时间"} else 1.5 for x in headers]
    tw = sum(weights); cols = [page_w*w/tw for w in weights]
    data = [[pp(x, st["th"]) for x in headers]] + [[pp(x, st["td"]) for x in cells_for(headers, row)] for row in rows]
    t = Table(data, colWidths=cols, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#faf9f5")),("GRID",(0,0),(-1,-1),.45,colors.HexColor("#e8e5da")),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    story += [t, Spacer(1, .22*cm)]

def render_pdf(d, path):
    st = pstyle(); story = [pp(d["title"], st["title"]), pp(d["subtitle"], st["p"]), pp(d["notice"], st["p"])]
    story.append(pp("元信息", st["h2"])); add_pdf_table(story, ["字段","内容"], [[k,v] for k,v in d["meta"].items()], st)
    story.append(pp("报告摘要", st["h2"]))
    for x in d["summary"]: story.append(pp("· " + x, st["p"]))
    story.append(pp("分析完整性总览", st["h2"])); add_pdf_table(story, HEADERS["completeness_map"], d.get("completeness_map", []), st)
    story.append(pp("真实数据获取与核验计划", st["h2"])); add_pdf_table(story, HEADERS["data_access_plan"], d.get("data_access_plan", []), st)
    story.append(pp("来源访问记录", st["h2"])); add_pdf_table(story, HEADERS["source_access_log"], d.get("source_access_log", []), st)
    story.append(pp("原文 GEO 评分", st["h2"])); add_pdf_table(story, HEADERS["scorecard"], d["scorecard"], st)
    story.append(pp("GEO 改造版文章", st["h2"]))
    if d.get("key_facts"):
        story.append(pp("关键数字速览（Key Facts）", st["h3"]))
        add_pdf_table(story, ["核心数值", "说明与口径"], [[kf.get("value", ""), kf.get("label", "")] for kf in d["key_facts"]], st)
    for sec in d["refined_article"]:
        story.append(pp(sec["heading"], st["h3"]))
        for para in sec.get("paragraphs", []): story.append(pp(para, st["p"]))
        for i, st_item in enumerate(sec.get("steps", []), 1): story.append(pp(f"{i}. {st_item}", st["p"]))
        for b_item in sec.get("bullets", []): story.append(pp(f"· {b_item}", st["p"]))
        if "table" in sec: add_pdf_table(story, sec["table"]["headers"], sec["table"]["rows"], st)
        if sec.get("quote"):
            q = sec["quote"]
            q_text = f"“{q.get('text', '')}” — {q.get('speaker', '')}（{q.get('role', '')}）" if isinstance(q, dict) else str(q)
            story.append(pp(q_text, st["p"]))
    if d.get("attributed_quote"):
        q = d["attributed_quote"]
        story.append(pp("具名观点与一手背书", st["h3"]))
        story.append(pp(f"“{q.get('text', '')}” — {q.get('speaker', '')}，{q.get('role', '')} {q.get('note', '')}".strip(), st["p"]))
    if d.get("entity_fact_card"):
        story.append(pp("企业事实卡（Verified Entity Fact Card）", st["h3"]))
        add_pdf_table(story, ["实体字段", "核验信息"], [[k, v] for k, v in d["entity_fact_card"].items() if v], st)
    for key, title in [("diff_report","改造前后差异报告"),("fact_cards","原子事实卡"),("faq","FAQ 与同义问法"),("semantic_entity_map","语义与实体地图"),("platform_matrix","平台适配矩阵"),("research_alignment","理论依据与改造映射"),("sources","证据强度与缺口")]:
        story.append(pp(title, st["h2"])); add_pdf_table(story, HEADERS[key], d.get(key, []), st)
    story.append(pp("页面发布版 HTML 建议", st["h2"]))
    for i, x in enumerate(d["cms_html_advice"], 1): story.append(pp(f"{i}. {x}", st["p"]))
    story.append(pp("发布与追踪建议", st["h2"])); add_pdf_table(story, HEADERS["publishing_plan"], d.get("publishing_plan", []), st)
    story.append(pp("效果观察计划", st["h2"])); add_pdf_table(story, HEADERS["measurement_plan"], d.get("measurement_plan", []), st)
    story.append(pp("自 Review 结果", st["h2"])); add_pdf_table(story, HEADERS["self_review"], d["self_review"], st)
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=1.5*cm, rightMargin=1.5*cm, topMargin=1.5*cm, bottomMargin=1.5*cm).build(story)

def inspect_docx_layout(path):
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    sects = root.findall(".//w:sectPr", ns)
    if not sects:
        return {"status": "needs-fix", "problems": ["DOCX has no section properties."]}
    sect = sects[-1]
    pg = sect.find("w:pgSz", ns)
    mar = sect.find("w:pgMar", ns)
    if pg is None or mar is None:
        return {"status": "needs-fix", "problems": ["DOCX page size or margins missing."]}
    w_ns = "{" + ns["w"] + "}"
    page_width = int(pg.attrib[w_ns + "w"])
    usable_width = page_width - int(mar.attrib[w_ns + "left"]) - int(mar.attrib[w_ns + "right"])
    tables = []
    bad = []
    for idx, tbl in enumerate(root.findall(".//w:tbl", ns), 1):
        cols = []
        for col in tbl.findall("./w:tblGrid/w:gridCol", ns):
            width = col.attrib.get(w_ns + "w")
            if width:
                cols.append(int(width))
        total = sum(cols)
        item = {"index": idx, "columns": len(cols), "width_dxa": total, "right_margin_dxa": usable_width - total}
        tables.append(item)
        if total > usable_width:
            bad.append(item)
    return {
        "status": "pass" if not bad else "needs-fix",
        "orientation": pg.attrib.get(w_ns + "orient", "portrait"),
        "usable_width_dxa": usable_width,
        "table_count": len(tables),
        "max_table_width_dxa": max((x["width_dxa"] for x in tables), default=0),
        "min_right_margin_dxa": min((x["right_margin_dxa"] for x in tables), default=usable_width),
        "overflow_tables": bad,
    }

def write_quality(d, paths, outdir):
    md = paths["markdown"].read_text(encoding="utf-8"); ht = paths["html"].read_text(encoding="utf-8")
    problems = []
    checks = []
    for k, p in paths.items():
        checks.append({"format": k, "path": str(p), "exists": p.exists(), "bytes": p.stat().st_size if p.exists() else 0})
        if not p.exists() or p.stat().st_size < 512: problems.append(f"{k} missing or too small")
    module_checks = [{"module": m, "in_markdown": m in md, "in_html": m in ht} for m in MODULES]
    problems += [f"module missing: {x['module']}" for x in module_checks if not x["in_markdown"] or not x["in_html"]]
    data_section_checks = [{"key": key, "rows": len(d.get(key, [])), "present": bool(d.get(key))} for key in REQUIRED_DATA_SECTIONS]
    problems += [f"data section missing or empty: {x['key']}" for x in data_section_checks if not x["present"]]
    if "/Users/" in ht:
        problems.append("html contains local absolute path")
    if "rgba(" in ht:
        problems.append("html contains rgba, violates print-safe token rule")
    html_layout = {"sticky_nav_present": "report-nav" in ht and "position:sticky" in ht, "nav_anchor_count": ht.count("class='nav-link'"), "section_anchor_count": ht.count("<section id="), "kami_tokens_present": all(x in ht for x in ["--brand:#1B365D", "--ivory:#faf9f5", "border-left:4px solid var(--brand)"])}
    if not html_layout["sticky_nav_present"]:
        problems.append("html sticky navigation missing")
    if not html_layout["kami_tokens_present"]:
        problems.append("html kami editorial tokens missing")
    if html_layout["nav_anchor_count"] < len(MODULES):
        problems.append("html navigation anchors incomplete")
    docx_layout = inspect_docx_layout(paths["docx"])
    if docx_layout["status"] != "pass":
        problems.append("docx table width exceeds page usable width")
    pm = _assemble_publish_meta(d)
    (outdir / "publish-meta.json").write_text(json.dumps(pm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    article_only_md = f"# {pm['h1']}\n\n## GEO 改造版文章\n\n{_render_refined_article_md(d)}"
    geo_metrics = geo_audit.analyze_content(article_only_md, fmt="markdown", publish_meta=pm)
    html_metrics = geo_audit.analyze_content(ht, fmt="html")
    if html_metrics["html_compliance"]["json_ld"]["valid_count"] == 0:
        problems.append("html missing valid JSON-LD @graph")
    if geo_metrics["metrics"]["forbidden_pattern_hits"]:
        problems.append("refined article contains prohibited negation-pivot phrasing")
    (outdir/"quality-report.json").write_text(json.dumps({"title": d["title"], "checks": checks, "module_checks": module_checks, "data_section_checks": data_section_checks, "layout_profile": "kami-editorial-white-fixed-width-docx-wide-table-cards-sticky-html-nav-interactive-compare", "layout_logic": {"docx_orientation": "landscape", "docx_table_width_dxa": DOCX_TABLE_WIDTH_DXA, "wide_table_rule": "Word/PDF 中超过 4 列的表格自动转纵向事实卡", "url_wrapping": "Word/PDF 中长 URL 强制可换行", "html_navigation": "HTML 报告使用 sticky 菜单栏，支持并排对比、模块高亮与批注开关", "kami_adaptation": "保留白底，采用 kami 的墨蓝强调、serif 标题、暖灰边框、紧凑行距和无 rgba 打印安全规则"}, "html_layout": html_layout, "docx_layout": docx_layout, "geo_readiness_metrics": geo_metrics, "html_geo_compliance": html_metrics["html_compliance"], "publish_meta_path": str(outdir / "publish-meta.json"), "problems": problems, "status": "pass" if not problems else "needs-fix"}, ensure_ascii=False, indent=2), encoding="utf-8")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--input", type=Path, required=True); ap.add_argument("--output-dir", type=Path, required=True); ap.add_argument("--basename", required=True)
    a = ap.parse_args(); d = json.loads(a.input.read_text(encoding="utf-8")); a.output_dir.mkdir(parents=True, exist_ok=True)
    paths = {"markdown": a.output_dir/f"{a.basename}.md", "html": a.output_dir/f"{a.basename}.html", "docx": a.output_dir/f"{a.basename}.docx", "pdf": a.output_dir/f"{a.basename}.pdf"}
    paths["markdown"].write_text(render_markdown(d), encoding="utf-8"); paths["html"].write_text(render_html(d), encoding="utf-8")
    render_docx(d, paths["docx"]); render_pdf(d, paths["pdf"]); write_quality(d, paths, a.output_dir)

if __name__ == "__main__":
    main()
