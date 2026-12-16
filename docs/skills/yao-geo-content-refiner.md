# yao-geo-content-refiner

`yao-geo-content-refiner` 用于把已有 SEO 文章、公众号文章、官网文章、白皮书和产品页文案改造成结构化、可信、可引用、可抽取的 GEO 内容。

## 核心能力

- 原文 GEO 8 维评分。
- 分析完整性总览。
- 真实数据获取与核验计划：区分公开网页、用户资料、授权连接/API、内部系统和无法访问项。
- 原子事实卡与证据强度/缺口账本。
- GEO 改造版文章、差异报告、FAQ 与同义问法。
- 语义与实体地图、平台适配矩阵。
- 页面发布版 HTML 建议。
- 发布与追踪建议。
- Word、PDF、HTML、Markdown 四格式输出。
- Word/PDF 防右溢出排版：宽表自动转纵向事实卡，表格固定宽度。
- HTML 可视化报告带 sticky 菜单栏，页面下拉时固定跟随。
- 按 Kami 长文档排版原则优化：白底、墨蓝强调、serif 标题、暖灰边框、紧凑行距、无 rgba。

## HubSpot 国内 AI 平台测试示例

- [输入模型](../../skills/yao-geo-content-refiner/examples/hubspot-cn-demo/report_input.json)
- [Markdown](../../skills/yao-geo-content-refiner/examples/hubspot-cn-demo/hubspot-cn-geo-content-refiner-report.md)
- [HTML](../../skills/yao-geo-content-refiner/examples/hubspot-cn-demo/hubspot-cn-geo-content-refiner-report.html)
- [Word](../../skills/yao-geo-content-refiner/examples/hubspot-cn-demo/hubspot-cn-geo-content-refiner-report.docx)
- [PDF](../../skills/yao-geo-content-refiner/examples/hubspot-cn-demo/hubspot-cn-geo-content-refiner-report.pdf)
- [质量报告](../../skills/yao-geo-content-refiner/examples/hubspot-cn-demo/quality-report.json)
- [版式溢出检查](../../skills/yao-geo-content-refiner/reports/layout-overflow-review.md)
- [参考扫描](../../skills/yao-geo-content-refiner/reports/reference-scan-2026-05-21.md)
- [Artifact Design Profile](../../skills/yao-geo-content-refiner/reports/artifact-design-profile-2026-05-21.md)
- [能力迭代记录](../../skills/yao-geo-content-refiner/reports/capability-iteration-2026-05-21.md)

## 2026-12-16 v2.0 实证标准升级

- **成熟度**：`stable`
- **核心升级摘要**：对标“4 项底层改造 + 8 大证据块”深度重构旧文与公关稿，支持中英双语、audit_article_geo.py 确定性前后体检、Kami 暖纸交互并排对比 HTML（8 模块高亮/批注开关/JSON-LD 对照/RAG 六步漏斗/模拟 AI 问答）、publish-meta.json 与四格式包。
- **实证与技术底座**：已对齐 GEO Citation Lab（`r = 0.432`、数字 `+61.6%`、定义 `+57.3%`、对比 `+55.3%`、步骤 `+41.2%`、纯问答 `-5.7%`）、段落作答就绪率确定性校验、具名引语三级防幻觉安全阀、合法 JSON-LD `@graph`、外链合规与中英双语口径。
