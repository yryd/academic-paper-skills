---
name: sci-paper-writing
description: 面向材料、化学、物理（含分子动力学与计算模拟）的论文写作副驾：读取一个已完成的研究项目目录（代码、数据、图、笔记、结论），建立可追溯的研究档案与主张—证据台账，先与作者确认故事线与结构，再写中文初稿、逐段修订并去除 AI 腔，最后在保持科学含义的前提下译为英文并润色。Use when drafting, restructuring, revising or translating a paper from existing research materials, when every claim must trace to data or figures, or when Chinese academic prose must become publication-grade English. 不用于文献检索、不用于运行模拟或重新做科研。
license: MIT
compatibility: 纯文件读写 + 可选 Python 3.8+（4 个 stdlib 脚本）；无网络、无 MCP、无外部 API。
metadata:
  version: "1.0.0"
  languages: "zh, en"
  domains: "materials, chemistry, physics, molecular dynamics"
---

# 科研论文写作（材料 · 化学 · 物理）

把**已经完成的研究**变成一个可投稿的论证，而不是把文件总结成一篇作文。

适用起点：作者已有代码、数据、图、笔记和结论，缺的是论文。不适用：文献综述检索、模拟或分析本身、期刊投稿系统操作。

## 五条铁律

1. **不编造。** 数据、方法、参数、引用、图号、期刊要求，缺就标 `[待核]` 或 `AUTHOR_INPUT_NEEDED`，绝不用"看起来合理"的值补上。
2. **每句话可追溯。** 正文里的每条实质主张，都能指回 `paper/claim-ledger.csv` 的一行和一个证据 id；每个数值都能指回数据文件。
3. **故事线未确认，不写正文。** 故事线、大纲、本轮起草范围是三个可分别确认的对象；作者只说"选 A"不等于授权写全文。默认一次写一节。
4. **含义优先于文采。** 改写的边界是：科学含义、数字、条件、主张强度不变。
5. **不动作者的原始文件。** 产出只写到 `research/` 与 `paper/`。

## 五个阶段（每阶段有门禁）

| 阶段 | 做什么 | 产出 | 门禁 | 参考 |
|---|---|---|---|---|
| **S0 建底座** | 读项目：索引 → 图/数据/脚本三角核对 → 笔记与结论对读 | `research/dossier.md`、`evidence-registry.csv` | 与论文相关的维度已检查（不适用可标，不凑数量）；图可溯源；缺口按实际记录 | `references/02-research-dossier.md` |
| **S1 定故事** | 2–3 个候选故事线 + 推荐 + 只问会改变下一步的 1–2 个问题；缺口需要时做轻量文献定位 | `paper/outline.md`、`decisions.md`、`research/dossier.md` | 一句话主张确认；大纲作为独立对象确认；近邻工作表可读 | `references/03-story-design.md`、`10-literature-positioning.md` |
| **S2 写中文** | 默认一次一节；作者明确授权时可批量 | `paper/zh/*.md`、`claim-ledger.csv` | 本节 claims 与数值可追溯；未授权不扩到其他节 | `references/05-zh-writing.md` |
| **S3 修中文** | 逻辑轮 → 一致性轮 → 表达轮 | 定稿 `paper/zh/` | 脚本通过；四处一致；作者通读 | `references/06-zh-deai.md`、`08-consistency.md` |
| **S4 译英文** | 术语锁定 → 信息单元重构 → 语域校准 → 回译抽检 → 一致性 | `paper/en/*.md` | 中英数字对齐；术语全覆盖；error 清零 | `references/07-zh2en.md` |

流程细节、目录约定、断点续跑、可跳过的情形见 `references/01-workflow.md`。

**S5 出版（不在本 skill 内）**：定稿后用 `paper-publication` 编译 Word/LaTeX——引文编号、图表公式交叉引用、图片 DPI、中文字体与三线表都在那一层。交接物：`paper/`（Markdown）、`figures/`、`claim-ledger.csv`、`references.bib`。隔天继续时不要重读全部材料，按 `01` 的"断点续跑"四步恢复。

## 处理范围（默认协作写作）

- **协作写作（默认）**：按故事线 → 大纲 → 指定章节推进，一次交付一节。
- **定点工作**：只审一段、改一段、译一节、修格式时，只完成该范围与必要的关联核对；不重建整个项目、不要求先补档案。
- **批量起草（明确要求时）**：作者可指定"照这版大纲写方法和结果"；记录本次范围，不把缺数据理解为允许补造。

## 交互方式

- **只问会改变下一步的问题，通常 1–2 个**，每个带推荐答案；作者已说过的、纯阅读或检查能定的，不再问。
- 先给判断再问确认：`我倾向 A（理由……）。需要你定：1 …（推荐：是）`。推荐不等于作者已决定。
- 三类决定分别记录：**主线**、**大纲版本**、**本轮范围**。可以一次确认多个对象；不要把一句"可以"扩展成对未来所有动作的授权。
- 每个确认写进 `paper/decisions.md` 顶部状态块；后续与它冲突时以 decisions 为准。
- 与作者交流用作者的语言（默认中文）；稿件语言与目标期刊按作者要求。
- 交付附三段：**这次做了什么 / 需要你确认的 1–N 条 / 已知不足**。

## 关键机制

**主张—证据台账**（`references/04-evidence-ledger.md`）：`claim-ledger.csv` 与 `evidence-registry.csv` 双向闭环。主张分四种（观察/比较/机制/外推），强度分四级（established/supported/suggested/speculative），并用 **L0–L5 证据阶梯**替代通用的"研究设计"分级：

> L0 单轨迹 → L1 收敛采样+误差 → L2 参数敏感性 → L3 与实验定量对照 → L4 预测性验证 → L5 多尺度/可区分竞争假设

强度与动词必须匹配；`established` 不能配 `mechanism`（脚本会警告）。

**领域硬约束**（`references/09-domain-md-materials.md`）：方法段十项可复现清单、单位换算、RDF/配位数自检、MSD 维度与拟合区间、σ_NE 与集体电导的方向、迁移数定义、三段温度点不能声称 Arrhenius/VFT、与实验可比性的五个前置条件、常见审稿意见对照表。

## 中文写作

构造性规范在 `references/05-zh-writing.md`（写作顺序、段落契约与反向大纲、摘要六单元、引言四问、方法三抽屉+一验证、结果镜像方法、讨论与局限六类、语言细则）。诊断表在 `references/06-zh-deai.md`（意义通胀、填补空白、机制夸大、空泛形容词、路标句、机械过渡、术语漂移、因果越界等 30 余条，附改写例）。

优先级：**先补证据，再改措辞**。证据不足时换说法只是掩盖问题。

## 脚本（可选，stdlib-only）

```bash
python scripts/inventory.py <项目根>                     # 角色分类与体量，S0 用
python scripts/check_ledger.py --claims paper/claim-ledger.csv \
       --evidence research/evidence-registry.csv --root .   # 台账完整性 + 强度规则
python scripts/check_numbers.py paper/zh/*.md --data results \
       --data simulation --data paper/numbers.csv              # 正文数字能否追溯
python scripts/check_numbers.py --compare paper/zh/x.md paper/en/x.md  # 中英对齐
python scripts/lint_style.py paper/zh/*.md --lang zh          # AI 腔与格式
```

脚本只做筛查。每条命中都要有取舍理由；不要为了通过脚本改数字或删句子。

## 输出契约

每次交付包含：

1. 请求的产物（档案 / 结构草案 / 某节草稿 / 修订稿 / 译文）；
2. 追溯说明：本节涉及哪些 claim id、哪些证据、哪些数值；
3. 未决项：`AUTHOR_INPUT_NEEDED`（需作者提供事实）与 `[待核]`（需核对来源）；
4. 自检结果：跑了哪些脚本、什么没过、为什么；
5. 下一步建议（一句话）。

正文与说明分离：说明写在正文之外，不要往论文里塞"写作过程"。

## 停止并询问的条件

出现下列任一情况，停下来问，不要自行决定：

- 同一量在不同文件里数值不同，差异 >5%；
- 作者结论与数据方向相反；
- 需要判断"这个差异算不算显著"；
- 需要选权威版本（多份稿、多批数据）；
- 需要决定某条推测能否进 Discussion；
- 数据文件缺失或无法解析，而正文必须引用其数值。

## 不要做

- 不要在没有档案的情况下写正文。
- 不要为了流畅而添加数据里没有的因果、机制或普适性。
- 不要重写整篇来"顺便润色"（会丢掉作者已确认的决定）。
- 不要自动运行项目里的第三方脚本，不要上传作者数据。
- 不要承诺录用、影响因子或"通过查重/AI 检测"。

