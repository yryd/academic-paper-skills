# 第三方来源与许可证说明

本 skill 的设计来自对五个开源 Agent Skill 项目的实际下载与源码审查。**没有复制任何仓库的文件、代码或整段文字**；借鉴集中在**写作技法的组织方式**（段落契约与反向大纲、引言四问、模块契约、局限分类、去 AI 腔模式目录、一致性判读），这部分约占 references 章节的四成；具体文字、示例、领域内容（MD/材料）、流程骨架（S0–S4）、脚本与模板均为本次重写或原创。逐节判定见 `PROVENANCE.md`。以下逐项说明来源、许可证、借鉴内容与改动。

被审查仓库的本地副本位于工作区的 `_research/repos/`（不随本 skill 分发）。

> 说明：下文中反引号内的路径（如 `references/section-guides/method.md`）均指**被审查的上游仓库内**的路径，不是本 skill 内的文件；本 skill 的目录结构见 `README.md`。

---

## 1. paper-skill

- 地址：https://github.com/cLin-c/paper-skill
- 许可证：MIT（`LICENSE`，Copyright (c) 2026 cLin-c）
- 版本：0.8.2
- 借鉴内容（改写为中文并重组）：
  - 段落契约与反向大纲的概念（`references/section-guides/paragraph-architecture.md`）
  - 引言的"四问"与缺口有效性检验（`references/section-guides/introduction.md`）
  - 方法的 Need–Design–Effect 模块契约与公式契约（`references/section-guides/method.md`）
  - 讨论的六类效度局限分类（`references/section-guides/discussion-conclusion.md`）
  - 三态标记（VERIFIED / UNVERIFIED / AUTHOR_INPUT_NEEDED）与完成门禁思想（`SKILL.md`、`references/verification-policy.md`）
  - 中文写作规范的部分组织方式（`references/personal-writing-style.md`）
- 未采用：`references/paper-system/` 全部八步提示词存档（该部分转自作者个人 HTML 提示词库，无明确许可声明，不复制）、工具的提交门禁 JSON、期刊策略与生物医学报告规范、安装脚本与 CI。
- 改动：去除 ML/机器人学词汇与固定章节数约束；重写为材料/化学/物理语境；补入 MD 领域检查项。

## 2. academic-writing-skills

- 地址：https://github.com/WenyuChiou/academic-writing-skills
- 许可证：MIT（`LICENSE`，Copyright 2026 Wenyu Chiou）
- 版本：plugin 1.4.3
- 借鉴内容：
  - 稿件状态对象中 `contract / alignment / facts / terminology` 四件套的分层思路（`assets/manuscript_state_template.json`）
  - 若干散文规则的概念：转折的功能性、名词链拆解、缺口必须具体、段落交界的连贯检验（`references/prose-and-citation-editing.md`）
  - 主张范围分组与"模型解释的层级"（`references/universal-integrity.md`）
  - "不要把可修正的错误包装成研究局限"的判断（`references/discussion-and-limitations.md`）
  - 术语禁变体、编号与符号总账的做法（`references/display-notation-provenance.md`）
- 未采用：整套状态机与 9 个审计脚本（其 `audit_prose_patterns.py` 只识别拉丁字母，对纯中文稿会静默返回 PASS）、三语言重复目录、审稿回复工作流、DOCX 结构审计。
- 改动：状态对象裁剪为 7 个文件（不使用单一 JSON 状态机）；散文规则改写为中文可执行的条目；新增中文 AI 腔词表（上游完全没有中文词表）。

## 3. scientific-agent-skills

- 地址：https://github.com/K-Dense-AI/scientific-agent-skills
- 许可证：MIT（`LICENSE.md`，Copyright (c) 2025 K-Dense Inc.）
- 版本：plugin 2.72.0
- 借鉴内容：
  - Claim–Evidence 账本的列式设计（`claim_id / section / claim_kind / evidence_ids / verification_status / uncertainty / analysis_intent`，见 `assets/claim_evidence_template.csv`）
  - 跨节数值一致性的 `(concept, conditions)` 键与"同一量跨节必须严格相等"的检查思想（`consistency_manifest_template.json`、`scripts/check_consistency.py`）
  - 机制推断必须登记竞争解释与"不确定结果"的思路（`assets/falsification_controls_template.json`）
  - 证据强度的层级化表述（本 skill 改写为 L0–L5 模拟证据阶梯）
  - 脚本卫生：只用标准库、无网络、无 subprocess
- 未采用：文献类 source ledger（其 `source_ledger.md` 是 skill 自身的参考文献目录，不是用户稿件的证据台账）、15 条临床报告规范、作者贡献与伦理门禁脚本、6 个需手工维护的注册表。
- **特别声明**：上游三份 `SKILL.md` 含一条"引用 Scientific Agent Skills"的要求，会指示 agent 把其 arXiv 编号插入用户稿件参考文献。**本 skill 不包含、也不会执行该要求。**
- 改动：证据来源从"文献"改为"本地文件/图/代码"；容差从 `1e-12` 相对严格相等改为可在正文中检查的口径；新增中文语境与 MD 领域字段。

## 4. nature-skills

- 地址：https://github.com/Yuan1z0825/nature-skills
- 许可证：Apache License 2.0（`LICENSE`；注意上游 `LICENSE` 第 189 行仍为 `Copyright [yyyy] [name of copyright owner]` 占位符，仓库内无 NOTICE 文件）
- 借鉴内容：
  - 主文纪律中的"结果分配"与"段落必要性测试"（`skills/nature-shared/core/main-text-discipline.md`）
  - 引言的反向大纲表与句子的"职务"分层（`skills/nature-shared/core/nature-introduction.md`、`skills/nature-writing/references/nature-summary-paragraph.md`）
  - 一致性清查的"少数派判读"启发式：差异极大多半是真错，差异中等多半是概念混淆（`skills/nature-shared/core/consistency-sweep.md`）
  - 中文作者写作的若干症状清单
- 未采用：`method.md` / `experiments.md` / `introduction.md` 的英文句子骨架（同族 ML/CV 论文产物）、13 个 CV 示例文件、ML 五维拒稿表、`phrasebank-playbook.md`（上游自述衍生自 Manchester Academic Phrasebank，许可存在灰区，完全未使用）、manifest 组装机制。
- 改动：删除期刊特化（Nature/Nat Comms）与 ML 骨架；改写为中文可执行条目；未复制其脚本（本 skill 的检查脚本为独立实现）。

## 5. research-skills

- 地址：https://github.com/drarunmitra/research-skills
- 许可证：CC BY 4.0（`LICENSE`）
- 借鉴内容：
  - 去 AI 腔的五类模式划分（内容与论证 / 语言 / 结构与风格 / 模糊与填充 / 学术诚信）及其"模式目录 → 诊断 → 改写"的组织方式（`academic-writer/SKILL.md` 的 Pattern Catalogue）
  - 声音校准的四个轴（句长节奏、hedging 强度、词汇指纹、人称）
  - "主张强度必须匹配研究设计"的原则（但**不采用**其流行病学分级：cross-sectional/cohort/RCT 对模拟工作没有对象；本 skill 改为 L0–L5 证据阶梯）
- 未采用：其英文词表原文（本 skill 的中文词表为自建；英文部分为按领域重写）、引用格式转换模式、联网核对模式。
- 改动：模式目录重写为中文语境（新增"意义通胀""填补空白""机制夸大""名词化空动词""一逗到底"等中文特有项）；强度分级整体替换。
- 说明：该仓库自述其内容混合了 MIT（humanizer）与 CC-BY-NC（academic-research-skills）来源，许可边界不完全清晰。本 skill 只借鉴通用模式思想并完全重写表述，未复制其文字。

---

## 许可证文本

- Apache-2.0 全文见 `licenses/Apache-2.0.txt`（随附以满足 Apache-2.0 §4(a)）。
- MIT 全文见本 skill 的 `LICENSE`（本 skill 自身亦以 MIT 发布）。
- CC BY 4.0 全文：https://creativecommons.org/licenses/by/4.0/legalcode

## 本 skill 的许可

本 skill 自身以 MIT 发布（见 `LICENSE`）。上述第三方的名称与链接仅用于署名与溯源，不构成对其商标的任何主张。
