# 来源对照表（逐节）

这份文件的用途：让"借鉴了什么"可以被逐条核验，而不是听作者自述。
上游文件均在 `_research/repos/` 下；行号以 2026-11-16 下载的版本为准。

关系分四档：

| 档 | 含义 |
|---|---|
| **A 结构移植** | 章节的组织方式、表格列、检查顺序来自上游；文字全部译写/重写，无一句照抄 |
| **B 概念启发** | 上游先提出了这个念头，我按本任务重做成不同的东西 |
| **C 原创** | 上游没有，或只有一句话带过，具体内容是本次设计的 |
| **D 声称未落地** | 曾在 CHANGELOG 声称借鉴、实际没写进去——已修正 |

---

## 1 `SKILL.md`

| 我的位置 | 上游 | 档 | 说明 |
|---|---|---|---|
| "五条铁律"的写法（编号 + 不可协商） | research-skills `academic-writer/SKILL.md:64-74`（IRON RULES 7 条） | A | 组织方式一致；内容换成"不编造/可追溯/先定故事/含义优先/不动原文件"，原文件是关于改写与引用的规则 |
| 路由与"任务分流"表 | paper-skill `SKILL.md:22-43`（Route the task 表） | B | 它按 read/literature/write/review… 分路由；我按 S0–S4 阶段分，并加了门禁列 |
| 完成门禁 | paper-skill `SKILL.md:151-163`（Completion gates） | B | 保留"不满足就不许称 ready"的思路；条件换成档案/故事线/数字可追溯 |
| 输出契约（产物 + 追溯 + 未决项 + 自检） | paper-skill `SKILL.md:131-139`（Deliver with uncertainty visible）+ `references/output-contracts.md` | A | 五段式几乎对应；内容按本流程改写 |
| 五阶段 S0–S4 与 G0–G4 | — | C | 上游的五种流程（八步、lifecycle、workflow fragments…）都不是这个切分 |

## 2 `references/01-workflow.md`

| 我的位置 | 上游 | 档 | 说明 |
|---|---|---|---|
| 目录约定（research/ 与 paper/） | paper-skill `workflows/paper-system-eight-steps.md` 的产出约定（笼统） | C | 具体分层与文件名是本次设计的 |
| "断点续跑"四步 | academic-writing-skills `references/state-and-authority.md` 的权威来源思路 | B | 它用单一状态对象；我改成"读 decisions→outline→缺口→跑一次台账"的轻量恢复 |
| "什么时候可以跳过某个阶段"表 | — | C | 上游没有；为降低使用成本而加 |
| 门禁 G0–G4 的具体判定 | paper-skill 完成门禁 + academic-writing-skills `execution-and-acceptance.md` | B | 两者都只给原则；具体四条判定是本次定的 |

## 3 `references/02-research-dossier.md`

| 我的位置 | 上游 | 档 | 说明 |
|---|---|---|---|
| 三遍读法（结构扫描 → 图-数据-脚本三角核对 → 笔记与结论对读） | — | C | 五个仓库都没有目录 ingest 协议（审计逐项确认）；"图-数据-脚本三角核对"受 research-skills `numbers-audit` 的"每个数字回到管线输出"启发，但对象与做法不同（B/C 之间） |
| 档案十节 | — | C | 自定 |
| 结果间四种逻辑关系（递进/对照/支撑/冲突） | nature-skills `main-text-discipline.md` 的"最短充分证据链" | B | 它讲"按顺序搭链"，我讲"先判断关系再排序"，冲突处理是新增的 |
| 假设台账（含被否定的假设） | academic-writing-skills `manuscript_state_template.json` 的 `contract/alignment` 字段 | B | 它记录"问题—方法—证据—解释—局限"对齐；没有"假设被证实/否定的状态"，这一列是新增的 |
| 缺口五类 | paper-skill `introduction.md:44-56` 的 gap 四字段 | B | 四字段是"引言里怎么论证缺口"；五类是"建档时怎么登记缺口"，加了文献与复现两类 |
| "形式可追溯"判据 | — | C | 测试驱动出来的（见 `test-case/_evaluation.md` 缺陷 #8） |

## 4 `references/03-story-design.md`

| 我的位置 | 上游 | 档 | 说明 |
|---|---|---|---|
| 三个叙事原型（机制/比较/方法） | — | C | 自定 |
| 候选故事线 A/B/C + 推荐 + 带默认答案的问题 | — | C | 五个仓库都没有面向作者的访谈协议（审计确认 B 项：paper-skill 弱、其余无） |
| 决策记录 `decisions.md` | — | C | 自定 |
| 结果分配表（八类去向） | nature-skills `main-text-discipline.md:34-49`（结果分类表 8 类） | A | 类别与判断方式对应；默认去向按 MD 论文改写，删掉统计/亚组语境 |
| Results 骨架（现象→对照→机制→综合） | nature-skills 同上（最短充分证据链） | B | 重新组织为四段式 |
| 引言四问 / 缺口四字段 | paper-skill `section-guides/introduction.md:44-56` | A | 四字段（场景/现有能力/残余限制/后果）逐项对应，文字重写 |
| 贡献三段式 | paper-skill `introduction.md:57-70`（Contribution test） | A | "对象+机制+可检验结果"对应 Artifact + mechanism + supported outcome |
| non-claims | research-skills `peer-reviewer` 的 significance/novelty 追问 | B | 它用于审稿反问；我改成写前自设的三条边界 |

## 5 `references/04-evidence-ledger.md`

| 我的位置 | 上游 | 档 | 说明 |
|---|---|---|---|
| 两张表 + 双向闭环 | scientific-agent-skills `assets/claim_evidence_template.csv`（8 列） | A | 列名对应（claim_id/claim_kind/evidence_ids/verification_status/uncertainty）；我扩成 9 必填 + 3 可选，证据源从文献改为本地文件 |
| `strength` 四级 | paper-skill `references/verification-policy.md` 三态 + research-skills IRON RULE 3 | B | 三态是"核验状态"，四级是"证据强度"，两者拼合后重新定义 |
| **L0–L5 证据阶梯** | research-skills `academic-writer/SKILL.md:70`（IRON RULE 3 的 cross-sectional/cohort/RCT 分级） | B | 上游框架对模拟无效。六级阶梯由审计报告提出草案（`_research/audit/05-...md` §6.1），我重排为 L0–L5 并替换动词表 |
| 三层分离（观察/关联/推测） | academic-writing-skills `references/universal-integrity.md` 的模型解释层级 | B | 它区分"规则允许什么 / 规则不能证明趋势"；我做成段落级三段式 |
| 四类主张、六种越界 | — | C | MD 语境自定 |
| 无误差棒/机制边界/新增 claim 规则 | — | C | 测试驱动（见评估缺陷 #9–#11） |

## 6 `references/05-zh-writing.md`

这一份是**结构性借鉴最集中**的一份，逐节标注：

| 我的位置 | 上游 | 档 |
|---|---|---|
| 0 写作顺序（方法→结果→讨论→引言→摘要→标题） | research-skills `academic-writer/SKILL.md:92` 原句 | A |
| 1 段落契约（角色/主题句/展开/出口） | paper-skill `paragraph-architecture.md:5-12` | A |
| 1 反向大纲表（段/角色/一句话判断/证据/claim/桥） | `paragraph-architecture.md:16-28` 的六列表 | A |
| 1 句间关系六标签（因果/转折/细化/证据/后果/限定） | `paragraph-architecture.md:32-35`（CAUSE/CONTRAST/DETAIL/EVIDENCE/CONSEQUENCE/QUALIFICATION） | A |
| 1 信息顺序旧→新 | `paragraph-architecture.md:36-43` | A |
| 2 摘要六单元 | paper-skill `personal-writing-style.md:101` | A |
| 3 引言四问 + 缺口四字段 + 贡献三段式 | paper-skill `introduction.md:44-70` | A |
| 4 方法三抽屉 + 一验证 | research-skills `academic-writer/SKILL.md:107-111`（Participants / Data / Statistics） | B |
| 4 模块契约"需求—设计—效果" | paper-skill `method.md:34-46`（Need–Design–Effect，连名字都保留了中文直译） | A |
| 4 公式契约五点 | paper-skill `method.md:48-56` | A |
| 4 复现拆分 | paper-skill `method.md` 的 Reproducibility split | A |
| 5 结果镜像方法、每节一问、文字/表/图分工 | research-skills `academic-writer/SKILL.md:113-115` | A |
| 6 局限六类（内部/外部/构念/统计/可复现/操作） | paper-skill `discussion-conclusion.md:14-36` | A |
| 6 语言校准表（证据→措辞） | paper-skill `discussion-conclusion.md:37-45` + `personal-writing-style.md:73-83` | A |
| 6 结论三功能 | paper-skill `discussion-conclusion.md` 的 Conclusion contract | A |
| 7.1 句子负担 | — | C |
| 7.2 拆名词链（"的"字链） | academic-writing-skills `prose-and-citation-editing.md:108-111` 的概念（名词链拆解） | B |
| 7.3 连接词语义表 | paper-skill `personal-writing-style.md:69-71` | A |
| 7.4 主张与措辞表 | paper-skill `personal-writing-style.md:73-83` | A |
| 7.5 数字与单位 / 7.6 术语与中英混排 / 7.7 标点 | — | C |
| 8 三轮修改（逻辑/一致性/表达） | paper-skill `personal-writing-style.md:271` | A |
| 9 篇幅预算 | — | C |
| 10 自检清单 | — | C |

**说明**：A 档指"章节的组织方式与检查顺序来自上游"，不是文字。例如段落契约在原文是四个英文短语，这里是四段中文说明 + 中文例子；反向大纲的六列被改成中文表头并加了"对应 claim"一列（原文是"Link to paper claim"）。全文无整句照搬。

## 7 `references/06-zh-deai.md`

| 我的位置 | 上游 | 档 |
|---|---|---|
| 五类框架（A 意义与创新 / B 空泛修饰 / C 结构与衔接 / D 术语一致 / E 论证） | research-skills `academic-writer/SKILL.md:135-170`（A–E 五类） | A |
| A1 意义通胀、A2 首次/填补空白（后者为中文特有）、A3 机制夸大 | `:136-141` | A/B |
| B1 无标定形容词、B4 三连排比 | `:144-149`（rule of three、hollow intensifiers） | A |
| C1 路标句、C2 机械过渡 | `:152-158`（signposting、formulaic transitions） | A |
| D1–D4 术语/中英混排/单位/连接词 | — | C |
| E1 因果越界、E2 推测当结论、E3 选择性报告、E4 引用错位 | `:165-171`（mismatched strength、uncited claim、cherry-picking） | A/B |
| F 排版（加粗/破折号/标点/列表） | `:152-158` + 中文排版惯例 | B |
| "一键自检"字符串表 | — | C |

## 8 `references/07-zh2en.md`

| 我的位置 | 上游 | 档 |
|---|---|---|
| 五条铁律 | research-skills IRON RULE 1/2/6（数字、引用、代码不动）+ 自加"结构可变逻辑不变" | B |
| 五步流程（术语→重构→语域→回译→一致性） | — | C |
| 十类中文结构重构 | — | C |
| 英文语域细则 | research-skills `:121-129` Voice calibration 四轴 | B |
| 英文去 AI 腔清单 | research-skills A–E 类 + academic-writer Pattern Catalogue | A |
| 回译抽检、双语交付表 | — | C |

## 9 `references/08-consistency.md`

| 我的位置 | 上游 | 档 |
|---|---|---|
| 少数派判读（33:1 是真错、5:4 是概念混淆） | nature-skills `consistency-sweep.md:28-30` 原例 | A |
| 单一事实源 `numbers.csv`（key/concept/value/unit/conditions/source） | research-skills `numbers-audit` 的 `numbers.csv`（key/what/value/source） | A |
| 七类一致性、检查顺序、四处一致、修订台账、交付三段 | — | C |

## 10 `references/09-domain-md-materials.md`

| 我的位置 | 上游 | 档 |
|---|---|---|
| 方法可复现十项、单位换算、RDF/MSD/电导/迁移数、统计、实验可比性、审稿意见表 | — | C |
| "三抽屉"这个提法 | research-skills `academic-writer/SKILL.md:107-111` | B |
| 图表规范 | nature-skills `nature-figure` 的图表检查思路 | B |

## 11 脚本与模板

四个脚本（约 790 行 Python）、七个模板、测试夹具、评估报告：**全部原创**，未参考上游代码。唯一的结构影响是 K-Dense 的 `claim_evidence_template.csv` 列名与 nature 的检查顺序。

---

## 修正记录

| 项 | 原说法 | 实际 | 处理 |
|---|---|---|---|
| 结果分配（八类） | CHANGELOG 称"概念并入故事线设计与结果组织" | 最初并未真正写入任何 references | 已补 `03-story-design.md` §5.1，现为 A 档 |
| 借鉴比例 | 口头估计"文字 80% 自写 / 结构 20% 借鉴" | 文字确为 100% 重写；但**结构上约四成章节有明确上游来源**，且这些恰好是写作技法的主干 | 以本表为准 |
| nature 引言反向大纲 | CHANGELOG 未单独列 | 读过但未采用（我的引言层用 paper-skill 的四问） | 不列为来源 |

## 如何自行核验

```bash
# 上游原文
sed -n '5,43p' _research/repos/paper-skill/references/section-guides/paragraph-architecture.md
sed -n '34,56p' _research/repos/paper-skill/references/section-guides/method.md
sed -n '92p'    _research/repos/research-skills/academic-writer/SKILL.md
sed -n '26,32p' _research/repos/nature-skills/skills/nature-shared/core/consistency-sweep.md

# 我的对应段落
sed -n '13,52p' sci-paper-writing/references/05-zh-writing.md
sed -n '117,140p' sci-paper-writing/references/05-zh-writing.md
```

也可以用 `diff` 眼查：把上游段落与我的段落并排，判断是"同一结构的重写"还是"巧合"。
