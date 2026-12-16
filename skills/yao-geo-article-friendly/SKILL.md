---
name: yao-geo-article-friendly
description: 当用户提供已有文章正文或本地文件（.md/.txt/.html/.docx/.pdf），希望在保留原文核心观点与主体文风的前提下，做轻量级 GEO/AI 搜索友好化改写，输出单份结构化 Markdown（改写稿、对题标题/Meta/轻量 JSON-LD 建议、100 分实证评分表、改造说明、建议补充清单与轻量 RAG 断点示意）时使用；需要四格式重型报告、并排对比交互 HTML 或全套页面技术重构请转用 yao-geo-content-refiner；不用于从零写新文、虚构数据/引语或排名承诺。
metadata:
  author: Yao Team
  maturity: production
---

<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-article-friendly
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Yao GEO Article Friendly

## 定位与边界

面向公众号、博客、专栏与日常草稿的**单文件轻量 AI 友好化改写**工作流。

- **适用**：输入粘贴文本或本地文件（`.md`/`.txt`/`.html`/`.htm`/`.docx`/`.pdf`），低侵入提升 AI 检索与引用就绪度，默认交付单份结构化 Markdown。
- **路由分流**：需要官网/PR 深度证据页重构、原子事实卡、并排对比交互 HTML 或 Word/PDF 四格式交付，转用 `yao-geo-content-refiner`；从零写新文章转用 `explainer`/`comparison`/`ranking`；纯标题库转用 `yao-geo-title-optimizer`。
- **禁止**：虚构数据、来源、引语或案例；输出排名保证、合规法律裁决或贬损竞品文案；使用“不是……而是……”等否定转向句式。

## 必读参考

- `references/geo-article-transformation-method.md`：100 分实证权重模型、双语阈值、零虚构数字提炼、具名引语三级安全阀与 HTML 轻量体检项。
- `references/geo-output-contract.md`：单份 Markdown 标准输出模板、标题/Meta/JSON-LD 轻量片段、100 分评分表与轻量 RAG 断点示意模板。

## 执行流程

1. **解析输入与模式**：读取原文，确认深度（`light` / `standard` 默认 / `deep`）与市场语言（`domestic` 中文国内 5 平台 / `global` 英文出海平台）。无法读取文件时返回阻塞并请用户粘贴正文。
2. **确定性基线体检**：对本地文件或输入文本调用 `scripts/check_article_friendly.py`，获取原文的段落作答就绪率、H1/H2 间隔、平均句长、带单位数字密度、模糊词、HTML 合规缺陷（若为 HTML）与四维得分。
3. **保留原标题 + 产出对题标题套件**：保留原标题作基准对照，同时生成 `1–3 个`对题优化标题（中文 `20–32 字` / 英文 `40–64 chars`，`r = 0.432`）、完整不截断 Meta Description（中文 `70–120 字` / 英文 `120–155 chars`）及轻量 JSON-LD 粘贴片段。
4. **按实证权重轻量改写**：
   - 首段补齐 `40–60 字` 清晰定义与直答句，清除抒情套话与空洞形容词；
   - 运用“原稿零虚构数字二次提炼法”提炼 `Key Facts` 关键数字速览（`+61.6%`）；
   - 按每 `200–300 字`（英文 `150–250 words`）优化问句式 H2/H3，拆分超长段与超长句，提升段落作答就绪率至 `>= 60%`；
   - 原文含差异点时补强 `<table>` 对比表（`+55.3%`），含流程时转为 `<ol>` 步骤（`+41.2%`）；控制 FAQ 字数 `<= 25%`（规避 `-5.7%` 惩罚）；
   - 具名引语严守三级安全阀（L1 实名授权 / L2 官方愿景拟稿标待确认 / L3 无来源仅写 `[建议补充具名引语：...]`）；
   - 文末附轻量实体与证据边界卡（主体全称、产品名、官网 HTTPS、作者、更新时间）。
5. **复跑脚本并交付**：对改写稿运行 `scripts/check_article_friendly.py --before ... --after ...` 获取精确前后指标，按 `references/geo-output-contract.md` 输出完整单文件 Markdown（若用户要求落盘则返回绝对路径）。

## 证据纪律

严格区分 `原文支持`、`外部已核验`、`建议补充` 三类来源标签；所有未核验事实保留 `[建议补充...]` 标记，禁止以肯定事实写入正文。
