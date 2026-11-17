# sci-paper-writing

面向**材料、化学、物理**（含分子动力学与计算模拟）的学术写作 skill：从一个**已经做完**的研究项目目录出发，建研究档案与主张—证据台账，先与作者确认故事线，再写中文初稿、逐段修订、去 AI 腔，最后译成英文并润色。

它不是"论文生成器"。它的价值在于**不让 AI 编**、**不让 AI 越写越虚**、**不让同一句话在摘要和正文里出现两个数**。

```text
你的项目目录                      本 skill 产出
simulation/ analysis/     ──►     research/dossier.md        研究档案（十节）
results/ figures/                 research/evidence-registry.csv
notes/ conclusions.md             paper/claim-ledger.csv      主张台账
                                  paper/outline.md            结构草案
                                  paper/zh/*.md               中文稿
                                  paper/en/*.md               英文稿
```

---

## 为什么是"一个 skill"，不是五个

先实际下载并逐文件审查了五个社区项目（paper-skill、academic-writing-skills、K-Dense scientific-agent-skills、nature-skills、research-skills），结论是：**没有一个是合适的主干**，但它们各有一块不可替代的东西。

| 项目 | 最强的一块 | 作为主干的问题 |
|---|---|---|
| paper-skill | 分章节写作规则（段落契约、引言四问、方法模块契约） | 无研究档案、无访谈协议、无中文 AI 腔词表；学科词汇是 ML/机器人 |
| academic-writing-skills | 稿件状态对象（contract/alignment/facts/terminology） | 中文层是机翻；中文扫描脚本静默 PASS；状态机过重 |
| scientific-agent-skills | Claim–Evidence 账本与跨节数值闭包 | 零中文、零中译英；临床/PRISMA 世界观 |
| nature-skills | 主文纪律（结果分配、段落必要性测试）、一致性清查 | ML/CV 句子骨架；555 KB 组装式 prompt，维护成本高 |
| research-skills | 去 AI 腔的模式目录 | 纯英文；claim 强度分级是流行病学框架，对模拟无用 |

所以这里采用**一个主 skill + 九个 references + 四个脚本**：主干自建，只把上述"最强的一块"改写成中文、改造成材料化学语境。逐项来源与改动见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)，决策记录见 [`CHANGELOG.md`](CHANGELOG.md)。

---

## 安装

Skill 就是一个目录（含 `SKILL.md` 与 YAML frontmatter），放到宿主的 skills 目录即可。

**Claude Code**

```bash
cp -r sci-paper-writing ~/.claude/skills/          # 用户级
# 或 cp -r sci-paper-writing <项目>/.claude/skills/  # 项目级
```

**Codex / 兼容 Agent Skills 的宿主**

```bash
cp -r sci-paper-writing ~/.codex/skills/           # 常见位置；以你所装版本的文档为准
```

`agents/openai.yaml` 提供可选的界面元数据（显示名、默认提示），不装也不影响功能。

**本机 DSH**

```bash
mkdir -p ~/.dsh/skills && cp -r sci-paper-writing ~/.dsh/skills/
```

装完开新会话（或重载 skills）才可见。验证：向 agent 说"列出可用 skills"，应看到 `sci-paper-writing`。

**依赖**：无。四个脚本只用 Python 标准库（3.8+），不联网、不装包。不装 Python 也能用，只是少了自检脚本。

---

## 快速开始

把项目路径给 agent，说清三件事：**这是已经做完的研究**、**要中文初稿**、**先谈结构再写**。

```text
用 sci-paper-writing 读 /path/to/my-md-project。
这是已完成的研究，不要再做模拟，也不要帮我找文献（我用 Elicit）。
先建研究档案，然后给我 2–3 个故事线候选，我确认后再写中文初稿。
```

推荐的第一轮对话（skill 会按这个节奏走）：

1. **S0**：agent 读目录，产出 `research/dossier.md` 与 `evidence-registry.csv`，并给你 5–8 条"需要你确认"的清单。
2. **S1**：给 2–3 个候选故事线（各四行）+ 推荐 + 3–5 个带默认答案的问题。你回"1 是 2 是 3 改 B"即可。
3. **S2**：按 方法 → 结果 → 讨论 → 引言 → 摘要 → 标题 的顺序写中文稿，每节写完回填 claim 台账。
4. **S3**：三轮修改（逻辑 / 一致性 / 表达），跑脚本。
5. **S4**：术语锁定 → 逐节翻译 → 回译抽检 → 中英数字对齐。

只改一段、只想润色、只想翻译时，可以直接跳到对应阶段，见 [`references/01-workflow.md`](references/01-workflow.md) 的"可跳过的情形"。

---

## 目录

```
sci-paper-writing/
├── SKILL.md                       主入口：五条铁律、五阶段与门禁、交互方式
├── references/
│   ├── 01-workflow.md             五阶段流程、目录约定、门禁、断点续跑
│   ├── 02-research-dossier.md     怎么读项目、三遍读法、档案十节、缺口五类
│   ├── 03-story-design.md         候选故事线、访谈协议、结构设计、G1 门禁
│   ├── 04-evidence-ledger.md      两张台账、L0–L5 证据阶梯、四类主张、越界修法
│   ├── 05-zh-writing.md           中文写作引擎：段落契约、摘要六单元、引言四问、
│   │                              方法三抽屉、结果镜像、讨论与局限六类、语言细则
│   ├── 06-zh-deai.md              中文 AI 腔诊断表（30+ 条，附改写例）
│   ├── 07-zh2en.md                中译英五步、十类重构、语域、回译抽检、英文去 AI 腔
│   ├── 08-consistency.md          七类一致性、少数派判读、四处一致、交付清单
│   └── 09-domain-md-materials.md  MD/计算材料领域规范：可复现十项、单位、RDF/MSD/
│                                  电导/迁移数、统计、与实验可比性、审稿意见对照
├── templates/                     档案、两张台账、结构草案、术语表、数值表、修订台账
├── scripts/                       inventory / check_ledger / check_numbers / lint_style
├── agents/openai.yaml             可选界面元数据
├── licenses/Apache-2.0.txt        第三方许可证全文
├── THIRD_PARTY_NOTICES.md         来源与许可证义务
├── PROVENANCE.md                  逐节来源对照：哪些是移植、哪些是启发、哪些原创
├── CHANGELOG.md                   架构决策与被取舍的能力
└── LICENSE                        MIT
```

---

## 四个脚本

```bash
# 1. 索引项目（S0 第一步，只读）
python scripts/inventory.py /path/to/project

# 2. 台账完整性 + 强度规则（claim 必须有证据；established 不能配 mechanism）
python scripts/check_ledger.py --claims paper/claim-ledger.csv \
       --evidence research/evidence-registry.csv --root .

# 3. 正文数字能否追溯到数据（表样式文件算强匹配；长序列文件里的命中记为 weak）
python scripts/check_numbers.py paper/zh/*.md \
       --data results --data simulation --data paper/numbers.csv

# 4. 中英数字对齐（翻译是否漏数/改数）
python scripts/check_numbers.py --compare paper/zh/results.md paper/en/results.md

# 5. 摘要的数字必须是正文的子集（--one-way）；中英对齐用双向
python scripts/check_numbers.py --compare paper/zh/05-abstract.md paper/zh/ --one-way
python scripts/check_numbers.py --compare paper/zh/ paper/en/

# 6. 中文/英文 AI 腔与格式
python scripts/lint_style.py paper/zh/*.md --lang zh
python scripts/lint_style.py paper/en/*.md --lang en --extra paper/banned.txt
```

脚本是**筛查器，不是法官**。命中不等于必删，每条都要有取舍理由；反过来，脚本通过也不代表句子成立——语义必须靠台账。

---

## 设计要点

**1. 主张—证据双向闭环。** `claim-ledger.csv` 里每条 claim 至少挂一个 `evidence_id`；`evidence-registry.csv` 里每条证据至少被一条 claim 引用。正文里多出来的实质句，要么补证据、要么删。

**2. L0–L5 证据阶梯，替代"研究设计"分级。** 通用写作 skill 常把 claim 强度绑在横断面/队列/RCT 上，这对模拟工作没有对象。这里用：单轨迹 → 收敛采样 → 参数敏感性 → 与实验定量对照 → 预测性验证 → 多尺度一致。`established` 不允许配 `mechanism`（脚本会警告）。

**3. 先谈结构，再动笔。** 未经作者确认一句话主张与 non-claims，不写正文。访谈一次只问 3–5 个问题，每个都带默认答案。

**4. 数字可追溯。** 正文里的数值必须能在项目数据文件里找到；中英稿之间必须双向对齐。这是唯一能机械拦截"顺手编一个数"的环节。

**5. 领域硬约束单独成册。** 方法段十项、单位换算、RDF 截断、MSD 拟合区间、σ_NE 与集体电导的方向、迁移数定义、三个温度点不能声称 Arrhenius/VFT、与实验可比性五条——这些通用写作规范不会写。

---

## 已知不足

- **数字匹配只能筛"来源"，不能判"语义"。** 一个编造的数若恰好等于某个数据文件里的值（尤其 g(r)、MSD 这类长序列），会被记为 weak 或误判为已追溯。语义仍要靠 claim 台账与作者判断。
- **不做文献检索与核对。** 引用真实性需要作者用 Elicit/Zotero 或联网核对；本 skill 只做"引用与论断是否错位"的结构检查，离线环境下不联网验证 DOI。
- **不解析 PDF/DOCX 稿件。** 输入假定为 Markdown/CSV/PNG/脚本等文本与数据文件；已有 Word 稿需先转 Markdown。
- **不重画图。** 只做图—数据—脚本三角核对与图注撰写；期刊级排版（LaTeX 模板、字体、尺寸）不在范围内。
- **中文 AI 腔词表是起点，不是终点。** 学科与个人风格差异大，建议在自己的 `paper/banned.txt` 里补充；`lint_style.py --extra` 支持。
- **英文语域仍需母语级审读。** 译文的科学含义与数字有保证，行文地道程度建议投稿前请同行或润色服务过一遍。
- **`check_numbers.py` 会把单位刻度（1e-12）与组成标签（EO:Li=8）排除**，若你的写作习惯不同，用 `--strict-numbers` 或 `--allow` 调整。

---

## 许可

MIT，见 [`LICENSE`](LICENSE)。第三方来源与许可证义务见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
