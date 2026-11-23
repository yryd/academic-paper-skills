# sci-paper-writing

面向**材料、化学、物理**（含分子动力学与计算模拟）的学术写作 skill：从一个**已经做完**的研究项目目录出发，建立研究档案与主张—证据台账，先与作者确认故事线，再写中文初稿、逐段修订、去 AI 腔，最后译成英文。

它不改科研内容，不重做模拟，也不替代作者的判断；它负责把已完成的材料变成可投稿的论证。

## 安装

```bash
cp -r sci-paper-writing ~/.claude/skills/      # Claude Code（项目级：<项目>/.claude/skills/）
cp -r sci-paper-writing ~/.codex/skills/       # Codex 或兼容 Agent Skills 的宿主
```

纯 Markdown + 标准库 Python，无第三方依赖。`agents/openai.yaml` 为可选的界面元数据。

## 快速开始

```text
用 sci-paper-writing 读 /path/to/project。
这是已完成的研究，先建研究档案，给我 2–3 个故事线候选，我确认后再写中文初稿。
```

五阶段：建底座（S0）→ 定故事（S1）→ 写中文（S2）→ 修中文（S3）→ 译英文（S4）。每阶段有门禁，见 `references/01-workflow.md`。

## 目录

```
sci-paper-writing/
├── SKILL.md                       入口：铁律、五阶段、交互方式
├── references/
│   ├── 01-workflow.md             流程、目录约定、门禁、断点续跑
│   ├── 02-research-dossier.md     读项目、建档、缺口
│   ├── 03-story-design.md         候选故事线、访谈协议、结构设计
│   ├── 04-evidence-ledger.md      台账、L0–L5 证据阶梯、越界修法
│   ├── 05-zh-writing.md           中文写作：段落、章节、语言
│   ├── 06-zh-deai.md              中文 AI 腔诊断表
│   ├── 07-zh2en.md                中译英五步与回译抽检
│   ├── 08-consistency.md          七类一致性与交付清单
│   ├── 09-domain-md-materials.md  MD/计算材料领域规范
│   └── 10-literature-positioning.md 有边界的文献定位与近邻工作表
├── templates/                     档案、台账、结构、决策记录、术语、数值、修订记录
├── scripts/                       inventory / check_ledger / check_numbers / lint_style
└── agents/openai.yaml             可选界面元数据
```

## 核心机制

**主张—证据台账**：`claim-ledger.csv` 与 `evidence-registry.csv` 双向闭环；每条主张至少挂一个证据，每个证据至少被一条主张引用。

**L0–L5 证据阶梯**：单轨迹 → 收敛采样 → 参数敏感性 → 与实验定量对照 → 预测性验证 → 多尺度一致。`established` 不能配 `mechanism`。

**符号可检查**：重复上标、单位指数、离子电荷、10 的幂由 `check_symbols.py` 拦截。

**数字可追溯**：正文里的数值必须能在项目数据文件中找到；中英稿之间必须双向对齐。

**领域硬约束**：方法可复现十项、单位换算、RDF 截断、MSD 维度、σ_NE 与集体电导方向、迁移数定义、三点温度不能声称 Arrhenius/VFT、与实验可比性五条。

## 脚本

```bash
python scripts/inventory.py <项目根>
python scripts/check_ledger.py --claims paper/claim-ledger.csv \
       --evidence research/evidence-registry.csv --root .
python scripts/check_numbers.py paper/zh/*.md --data results --data simulation
python scripts/lint_style.py paper/zh/*.md --lang zh
python scripts/check_symbols.py paper/zh/*.md --lang zh
```

脚本只做筛查；每条命中都要有取舍理由。

## 已知限制

- 证据路径可用 `external:` 前缀表示"不在本仓库"的原始数据，避免误报缺失。
- 数字匹配只保留符号与量级一致的候选来源，不判语义；匹配到同值不等于已核实，需回到列名、条件与单位确认。
- 不做文献检索与 DOI 核对（可用 Elicit 等外部工具）。
- 不解析 PDF/DOCX 稿件；不重画图；不做 LaTeX 排版（发布层负责）。
- 中文 AI 腔词表是起点，建议按学科与个人风格扩充。

## 许可

MIT。第三方组件与许可见 `THIRD_PARTY_NOTICES.md`。
