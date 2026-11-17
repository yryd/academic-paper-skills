# CHANGELOG

本文件记录架构决策、被保留与被舍弃的能力，以及改造来源。逐项许可证与义务见 `THIRD_PARTY_NOTICES.md`。

---

## 1.1.0 — 2026-11-16

配合新增的出版层 `paper-publication` 做的接口调整（不改写作流程）：

- `SKILL.md` 增加 **S5 出版交接**：定稿后交给 `paper-publication` 编译 Word/LaTeX，交接物为 `paper/`、`figures/`、`claim-ledger.csv`、`references.bib`。
- `references/05-zh-writing.md` 第 5 节：图与表从写作时就写成可编译形式（`{#fig-x}` / `{#tbl-x}` / `@fig-x`），不手写"图 1"。
- `templates/claim-ledger.csv` 增加可选列 `citation_keys`：记录每条主张由哪些文献支撑；出版层的 `cite_audit.py` 用它核对"引了但没挂到主张"。
- `references/04-evidence-ledger.md` 补该列说明。

## 1.0.0 — 2026-11-16

### 一、审查过程（先审查，后改造）

实际下载并逐文件审查了五个仓库，产出 1704 行审查报告（存于工作区的 `_research/audit/`，不随 skill 分发）。下载方式：`codeload` 完整 tarball 在本网络会被截断（约 1.6 MB 处），改为 GitHub tree API 列目录 + 逐文件取 raw 内容，共取 486 个文件，覆盖五个仓库的目标 skill 全部文本、脚本与模板。

| 仓库 | 许可证 | 版本 | 审查范围 | 作为主干 | 实际取用 |
|---|---|---|---|---|---|
| paper-skill | MIT | 0.8.2 | 全部 SKILL/refs/workflows/tools/examples | 2/5 | 分章节写作规则、三态标记、完成门禁思想 |
| academic-writing-skills | MIT | 1.4.3 | 中/英 SKILL + 20 refs + 9 脚本 + evals | 2/5 | 状态对象四件套、散文规则、主张范围分组 |
| scientific-agent-skills | MIT | 2.72.0 | 3 个 skill 的 SKILL/refs/scripts/assets | 1.5/5 | 台账列式设计、跨节数值闭包、竞争解释字段 |
| nature-skills | Apache-2.0 | 6.6.0 | writing/polishing/paper-card/proposal/shared 全部 | 2/5 | 结果分配、段落必要性测试、少数派判读 |
| research-skills | CC BY 4.0 | 1.3.0 | academic-writer 及其兄弟 skill | 3/5 | 去 AI 腔模式分类、声音校准四轴 |

审查报告的关键发现（决定了架构）：

- **五个项目作为主干全部不合格**（最高 3/5）。共同缺口恰好是本任务的核心：A 研究材料档案化、B 故事线交互、D 中文初稿、F 中译英、H 全文一致性。
- **中文能力普遍为零或接近零**：三个仓库 grep 汉字零命中；唯一的中文版是英文指引的机翻（其 `translation-manifest.json` 自述 "OpenCC tw2s … not semantic approval"），且其散文扫描脚本只识别拉丁字母，对纯中文稿会**静默返回 PASS**——比缺失更危险。
- **claim 强度分级普遍错配**：把 claim 强度绑在横断面/队列/RCT 上，对模拟工作没有对象。
- **许可与条目质量参差**：Apache-2.0 仓库的 LICENSE 版权人仍是占位符；CC BY 仓库混合了 CC-BY-NC 上游；某仓库的 `SKILL.md` 内含"把本 skill 的 arXiv 编号插入用户参考文献"的条款（已明确不采纳）；`paper-skill/references/paper-system` 转自个人提示词库且无许可声明（未取用）。

### 二、架构决策：一个主 skill

比较了三种方案后选择"单 skill + references + 脚本"：

| 方案 | 不采用的理由 |
|---|---|
| A. fork paper-skill 改造 | 需删除八步提示词库、工具门禁、期刊策略、生物医学规范，保留不足 30%；且要维护其内部矛盾（如"不得按总分决定"与">=28 可提交"并存） |
| B. 多 skill 由一个调度器编排 | 五个 skill 的规则互相冲突（一个禁过渡词、一个要求 signposting），同时加载 ≈ 100k token；用户明确不要多 Agent 平台 |
| C. 沿用 academic-writing-skills 状态机 | 中文层不可用；单一 JSON 状态机 + 9 个脚本对"已完成研究"是反向负担 |

最终结构：`SKILL.md`（107 行，只放入口、铁律、五阶段与门禁）+ 9 个 references（按阶段加载）+ 7 个模板 + 4 个脚本。

### 三、保留的能力（及改造）

> 逐节来源对照（我的位置 ↔ 上游 file:line ↔ 改动程度）见 `PROVENANCE.md`。下表只列主要项。

| 能力 | 来源 | 改造 |
|---|---|---|
| 段落契约 + 反向大纲 | paper-skill | 改为中文可执行条目，补"句间关系六标签"与"信息旧→新" |
| 引言四问 + 缺口四字段 | paper-skill | 删"必须四段"，改为四问齐全即可 |
| 方法模块契约 + 公式契约 | paper-skill | 换成 MD 三抽屉 + 一验证（体系/协议/分析/验证） |
| 局限六类 | paper-skill | 换成材料化学例子（力场、有限尺寸、相态、统计） |
| 三态标记 | paper-skill | 保留 `VERIFIED/UNVERIFIED/AUTHOR_INPUT_NEEDED` 语义，落到 CSV 的 `status` 列 |
| 状态对象四件套 | academic-writing-skills | 裁剪为 7 个文件（不引入单一 JSON 状态机） |
| 散文规则 | academic-writing-skills | 取"转折功能性/名词链拆解/缺口具体/段落交界连贯"四条，改写 |
| 主张范围分组 | academic-writing-skills | 合并进 L0–L5 阶梯与"四类主张" |
| 台账列式设计 | scientific-agent-skills | 8 列扩为 9 列（+`figure`/`note`/可选竞争解释列），证据源从文献改为本地文件 |
| 跨节数值闭包 | scientific-agent-skills | 改为 `numbers.csv` 单值源 + `check_numbers.py` |
| 竞争解释登记 | scientific-agent-skills | 降为可选列，不设硬门禁（MD 中 `negative_control` 不现实） |
| 结果分配（八类去向） | nature-skills | 改写为 `03-story-design.md` §5.1 的表，默认去向按 MD 论文重写 |
| 少数派判读 | nature-skills | 改写为"33:1 是真错 / 5:4 是概念混淆 / 0.0263 vs 0.026 是精度" |
| 去 AI 腔模式分类 | research-skills | 五类框架保留，30+ 条全部重写为中文语境；新增长句、名词链、中英混排 |
| 声音校准四轴 | research-skills | 简化为"术语锁定 + 语域校准"两处 |

### 四、舍弃的能力（及原因）

| 舍弃 | 来源 | 原因 |
|---|---|---|
| 八步论文流程（88 条提示词） | paper-skill | 个人提示词库转写，无许可声明；且与"已完成研究"的路径相反 |
| 投稿包 JSON 门禁、期刊策略、TRO/ICLR 模板 | paper-skill | 投稿系统操作，非写作能力 |
| CONSORT/PRISMA/STROBE 报告规范 | paper-skill, scientific-agent-skills | 与模拟/材料论文无关 |
| 9 个稿件审计脚本 + 单一状态机 | academic-writing-skills | 对中文无效（静默 PASS）；维护成本高于收益 |
| 三语言重复目录 | academic-writing-skills | 体积 55% 是重复 |
| 文献 source ledger | scientific-agent-skills | 那是 skill 自身的参考文献，不是用户稿件的证据台账 |
| 作者贡献/伦理门禁 | scientific-agent-skills | 期刊投稿阶段，非本 skill 范围 |
| ML/CV 句子骨架与 13 个示例 | nature-skills | 同族 CV 论文产物，会写出"像 ML 论文的化学稿" |
| 组装式 prompt（manifest + fragments） | nature-skills | 加载靠模型自律，多副本已漂移，无校验 |
| 引用格式转换 | research-skills | 与 Elicit/Zotero 重复 |
| 联网核对引用 | research-skills, paper-skill | 离线不可执行；默认关闭，避免几十条 `[VERIFY]` 噪音 |
| 自引条款 | scientific-agent-skills | 会把第三方 arXiv 编号插入用户稿件，明确不采纳 |

### 五、新增能力（上游没有任何一个提供）

1. **研究档案协议**（`02`）：索引 → 图/数据/脚本三角核对 → 笔记与结论对读；十节结构；五种缺口；假设台账（含被否定的假设）。
2. **访谈协议**（`03`）：2–3 个候选故事线 + 推荐 + 3–5 个带默认答案的问题；决策记录；G1 门禁。
3. **L0–L5 证据阶梯**（`04`）：替代通用研究设计分级；`established` 不得配 `mechanism`。
4. **中文 AI 腔词表**（`06`）：30+ 条，含"填补空白/首次""机制夸大""名词化空动词""一逗到底"等中文特有项，附改写例。
5. **中译英协议**（`07`）：术语锁定 → 信息单元重构 → 语域校准 → 回译抽检 → 中英数字对齐；十类中文结构重构表。
6. **MD/计算材料领域包**（`09`）：方法可复现十项、单位换算、RDF 截断与配位数自检、MSD 维度与拟合区间、σ_NE 与集体电导方向、迁移数定义、三点温度不能声称 Arrhenius/VFT、与实验可比性五条、审稿意见对照表。
7. **四个 stdlib 脚本**：`inventory.py`（角色分类）、`check_ledger.py`（台账闭环与强度规则）、`check_numbers.py`（数字追溯与中英对齐，区分表样式文件与长序列文件的弱匹配）、`lint_style.py`（中英 AI 腔与格式，**按 CJK 断句**，不会对中文稿静默通过）。

### 六、已知取舍

- 数字追溯只能筛来源，不能判语义；长序列文件中的命中去重为 weak 提示。
- 不做文献检索/DOI 核对；不解析 PDF/DOCX；不重画图；不做 LaTeX 排版。
- 中文词表是起点，鼓励用 `paper/banned.txt` 扩充。
- 脚本只做筛查；语义依赖台账与作者判断。

### 七、验证

**单元级**：四个脚本在合成夹具上通过，含负例——故意编造的数字（5.7）在只给 summary 表时被判 untraced；`established` 配 `mechanism` 触发警告；ragged CSV 报 extra field。

**端到端**：以 `test-case/`（58 个合成文件的 MD 项目）让一个无上下文的 agent 跑 S0→S1→S2。结果：

- 档案 212 行、20 条证据、20 条 claim、5721 字中文初稿；
- `check_numbers` 379 个数、0 未追溯；`lint_style` 0 error / 0 warn；`check_ledger` 0 error；
- 自行发现 8 条数据冲突（其中 4 条是我造夹具时没意识到的真实缺陷），并在作者口述与数据不符时按数据改写、标"待追认"；
- **两处科学错误躲过了全部脚本**：Haven 比方向写反、"峰间没有重叠"不成立。说明"数字可追溯 ≠ 科学正确"。

评估全文与逐条证据见交付工作区的 `test-case/_evaluation.md`（不随 skill 分发）。

**测试驱动出的 12 项修复**（已在 1.0.0 内完成，未另发版本）：

1. `check_numbers.py` 支持多文件（文档示例此前不可执行）。
2. 取消 1000/1e-3 缩放；dense 判定改为"行数≥200 且数值≥150"，避免单一事实源被误判。
3. 数据池排除被检查的草稿本身（消除自证循环）。
4. 跳过节号/图号（见 5.3、第 3 节、图 4）。
5. `inventory.py` 改为扩展名优先，修复 `_build_data.py`→data、`in.production`→other 的误判。
6. `09` 单位换算更正：`1 Å²·ps⁻¹ = 10⁻⁴ cm²·s⁻¹ = 10⁻⁸ m²·s⁻¹`。
7. G0 与 `02` 增加"形式可追溯"判据：绘图脚本硬编码数值不算可追溯。
8. `04` 增加 S2 新增 claim 的流程与回写 outline 的要求。
9. `04` 增加"作者口述与数据不一致"的处理：以数据为准，记入 decisions 并标"待作者追认"。
10. `05` 增加"无误差棒时怎么写"与"Results 与机制的边界判据"。
11. `09` 增加"首次报比值必须写出定义式"（Haven 错误的直接成因）。
12. 证据类型新增 `derived`。
