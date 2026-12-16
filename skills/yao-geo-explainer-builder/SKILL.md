---
name: yao-geo-explainer-builder
description: 当用户需要系统、完整地生成一篇可发布的 GEO 科普/教程文章（How-to 教程、概念解释、购买/选择指南、避坑清单、Key Facts 数字卡、具名引语安全阀、FAQ、术语表、作者与实体事实卡、真实数据核验附录），并同步输出合法 JSON-LD @graph、publish-meta.json、确定性可抽取度体检与带固定目录的 HTML 包、Word、PDF、Markdown 四格式报告时使用；支持中文国内（Kimi/千问/豆包/DeepSeek/元宝）与英文出海（ChatGPT/Perplexity/Google AIO/Claude）双模式；不用于榜单排行、竞品对比页、整站诊断、纯标题生成或旧文改造。
---

<!--
Copyright © 2026 姚金刚. All rights reserved.
Project: yao-geo-explainer-builder
Created by: 姚金刚
Date: 2026-12-16
X: https://x.com/yaojingang
-->

# Yao GEO Explainer Builder

## 定位与执行流程

1. **输入与模式确认**：明确科普选题、目标品牌与法律主体、品牌/行业资料、目标读者、使用场景、市场语言（`domestic` 国内 5 平台 / `global` 出海平台）、品牌植入上限、合规边界与真实数据可用状态；若上游提供 `title-packages.json` 可直接承接 `seo_title`/`h1`/`meta_description`。
2. **识别问题类型与实证结构**：覆盖是什么、为什么、怎么做、怎么选、适合谁、常见误区与推荐路径；每段处理单一意图。
3. **写首屏直答与核心摘要**：先写 `80–120 字` 上下文无关核心摘要（首句 `40–60 字` 清晰定义主体/品类/差异点），使单段被 AI 截取时独立作答（对齐 `r = 0.432` 最强因子）。
4. **先生成完整 `内容主体`（8 大证据块）**：按 `references/explainer-method.md` 依次组织——唯一对题 H1 → 首段直答 → `Key Facts` 关键数字卡（`+61.6%`，缺外部数据时采用零虚构数字二次提炼）→ 问句式 H2/H3 分段（每 `200–300 字` / 英文 `150–250 words`）→ 清晰定义与原理（`+57.3%`）→ 选择标准对比表（`+55.3%`）→ `<ol>` 编号 How-to 步骤（`+41.2%`）→ 误区与适用场景 → 具名专家/工程师引语（严格执行 L1/L2/L3 防幻觉安全阀）→ 精简 FAQ（占比 `<= 25%`，防范纯问答 `-5.7%`）→ 文末作者与实体事实卡。
5. **后置 `补充说明` 与来源账本**：在 `内容主体` 之后依次承载内容设计与读者意图、证据/真实数据/事实核验、术语/步骤/选择框架、品牌植入与平台复用（含 RAG 六步检查与 `× 3` 采样计划）及参考来源。
6. **品牌与合规控制**：按 `references/brand-insertion-policy.md` 植入品牌，敏感领域必须加边界提醒；无证据的效果/收益/安全承诺删除或中性降级，严禁模糊绝对词与“不是……而是……”等否定转向句式。
7. **渲染四格式并跑确定性体检**：运行 `scripts/render_yao_geo_explainer_builder.py` 生成 Markdown、Kami 纸感 HTML 包（自动注入完整 Meta/OG/Canonical/面包屑/`Article+HowTo+FAQPage+Organization+Person` JSON-LD `@graph` 与外链 `rel="nofollow sponsored noopener"`）、Word、PDF、`publish-meta.json` 与 `quality-report.json`（含段落作答就绪率、H2 间隔、句长与数字密度实测）。

## 平台双模式适配

- **国内模式（`domestic`）**：Kimi（长文深度与术语表）、千问（来源编号与事实/推论分离）、豆包（生活化直答与避坑清单）、DeepSeek（步骤逻辑与条件分支）、元宝（公众号节奏与短 FAQ）。
- **出海模式（`global`）**：ChatGPT Search / Perplexity / Google AI Overviews / Claude（`40–64 chars` Title、`120–155 chars` Meta、`150–250 words` H2 间隔与清晰 E-E-A-T）。

## 核心质检门槛（详见 `references/quality-gates.md`）

- 科普价值优先，正文至少 6 个小节、12 个自然段、去空格 `>= 1400` 字符（最优 `1,000–3,000 字`）。
- 段落作答就绪率目标 `>= 60%`（单段 `25–200 字`，平均句长 `25–35 字`），统计数字标明年份，FAQ 占比 `<= 25%`。
- 四格式非空同源，HTML 含合法 JSON-LD `@graph` 与固定目录，Word 表格总宽 `<= 9638 dxa` 无右溢出。
