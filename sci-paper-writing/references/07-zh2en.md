# 中译英：保持科学含义的专业转换

目标不是"把中文换成英文"，而是**用英文重写同一套论证**。判断标准只有一条：一位英语母语的同领域审稿人读完英文稿，得到的结论、条件、强度与读中文稿完全一致，且读起来像这个领域的论文。

## 0 五条铁律

1. **数字、单位、符号、图号、引用编号逐字不变**。翻译不产生新数字，也不"顺手"换单位。
2. **主张强度不变**。中文"提示"不能译成 suggests 之外的 indicates/demonstrates；中文"表明"不能升级为 proves。
3. **不增不减信息**。不加中文里没有的限定（that may…），也不删中文里的条件（在 298 K 下）。
4. **结构可以变，逻辑不能变**。允许拆句、合句、调整从句顺序，不允许改变因果方向或对比对象。
5. **代码、公式、参数名、文件名不动**。

## 1 前置条件

开始翻译前必须已具备：

- [ ] 中文稿已通过逻辑轮与一致性轮（`05-zh-writing.md` 第 8 节）
- [ ] `paper/terminology.csv` 已锁定（中英对照 + 缩写 + 首次出现位置）
- [ ] `paper/claim-ledger.csv` 与中文稿一致
- [ ] 目标期刊的语言要求（英式/美式、时态惯例、摘要字数）

任一项缺失，先补齐。**不要边翻边改科学内容** —— 那会把翻译问题和技术问题混在一起。

## 2 五步流程

### 第一步：术语锁定

先把术语表填满，再动笔。规则：

| 规则 | 说明 |
|---|---|
| 一概念一译名 | 同一中文术语全文对应同一个英文词 |
| 优先领域惯用 | "配位数"→coordination number（不是 coordination number value） |
| 缩写首现展开 | lithium bis(trifluoromethanesulfonyl)imide (LiTFSI) |
| 保留作者既有用法 | 作者已发表论文里的译名优先于"更标准"的译名 |
| 不造新词 | 找不到对应词时，用描述性短语 + 保留中文原词并标注 |

`templates/terminology.csv` 列：`zh,en,abbr,first_use,note`

### 第二步：按信息单元重构（不是逐句对译）

把中文段落拆成信息单元（判断、证据、条件、限定、过渡），再用英文重新组装：

```
中文：高盐体系的链段弛豫更快，但离子对比例更高，其 Li⁺ 扩散系数反而更低。
单元：[对比 1] 链段弛豫更快 | [对比 2] 离子对比例更高 | [结果] D_Li 更低 | [关系] 反而
英文：Segmental relaxation is faster in the high-salt system, yet its Li+ diffusion
      coefficient is lower, consistent with the higher fraction of contact ion pairs.
```

注意：英文版把"离子对比例更高"从句中搬到句末作为**解释性限定**，逻辑没变，但英文更顺。这就是"重构"而非"对译"。

### 第三步：语域校准

- **时态**：Methods 与 Results 用过去时；图表描述、普遍成立的事实、机理解释用现在时；Discussion 中"本研究显示"用过去时，"这提示"用现在时。
- **人称**：全文统一 we（或 impersonal）。不要一段 we、一段被动。
- **hedging 一次**：一个限定只出现一次（`may` 或 `suggest`，不要 `may potentially suggest`）。
- **动词强度**按 `04-evidence-ledger.md` 第 4 节的表选，不按"听起来高级"选。
- **句长**：英文平均 18–25 词；超过 40 词拆句。
- **连接**：显性连接（however, therefore, in contrast）每段不超过 2 个；其余靠语序。

### 第四步：回译抽检

抽 3 段（建议：摘要、一个结果段、一个讨论段），把英文**回译**成中文，与原文逐句比对，只问三个问题：

1. 有没有多出中文里没有的信息？（最常见：加了限定、加了因果）
2. 有没有丢掉条件、范围、不确定度？
3. 主张强度是否变了？

发现偏差就改英文，不要改中文原意。抽检记录写进 `paper/en/backtranslation-check.md`。

### 第五步：一致性与去 AI 腔

```bash
python scripts/check_numbers.py --compare paper/zh/results.md paper/en/results.md
python scripts/lint_style.py paper/en/*.md --lang en
```

数字必须双向对齐（中文有的英文有，英文有的中文有）。

## 3 十类中文结构 → 英文重构

| # | 中文结构 | 英文处理 | 例子 |
|---|---|---|---|
| 1 | 长定语（"…的…的…"） | 拆成从句 / 介词短语 / 分词 | "在 298 K 下表现出高电导的体系" → "the system that shows high conductivity at 298 K" |
| 2 | 无主句 | 补 we / the data / passive | "通过 RDF 计算得到配位数" → "Coordination numbers were obtained from the RDFs" |
| 3 | "进行了/开展了 + 名词" | 直接用动词 | "对 MSD 进行了拟合" → "MSD was fitted" |
| 4 | 意合（靠语序） | 形合（显性连接） | "温度升高，扩散加快" → "As the temperature increases, diffusion accelerates" |
| 5 | 四字格/口号 | 具体动词 | "系统深入地研究了" → "We examined" |
| 6 | 范畴词（问题/情况/现象/工作） | 删除 | "输运现象" → "transport" |
| 7 | 重复名词 | 代词/省略 | "该体系…该体系…" → "This system … It …" |
| 8 | 中文标点 | 英文标点 + 空格 | "298 K，" → "298 K, " |
| 9 | 名词化堆叠 | 动词化 | "对…的实现" → "implementing …" |
| 10 | "分别" | respectively 放句末，或改写 | "A 和 B 分别为 1 和 2" → "A and B are 1 and 2, respectively" |

## 4 英文语域细则

- **不用**：obviously, it is well known that, needless to say, of great significance, plays a crucial role, paves the way for（除非确有后续工作）。
- **少用**：novel, first, dramatically, significantly（非统计）, robust（非统计/非算法义）。
- **数字**：句首不用阿拉伯数字（"Three systems were…"）；单位与数字间空格；范围用 en dash（298–373 K）。
- **缩写**：摘要中首次出现给全称；标题中避免未定义缩写。
- **图引用**：Fig. 1a（期刊格式为准）；句首写 Figure 1。
- **公式变量**：斜体；单位正体；SI 单位用空格分隔（m² s⁻¹）。

## 5 英文去 AI 腔（精简清单）

完整诊断见 `06-zh-deai.md`，英文侧高频项：

| 症状 | 改法 |
|---|---|
| significance inflation（plays a pivotal role） | 删，或给数据 |
| vague attribution（studies show） | 点名并引用 |
| trailing -ing 结论（…, highlighting the importance of…） | 说机制，或断句 |
| rule of three（efficient, scalable, and reliable） | 只留成立的两项 |
| em dash 作分隔 | 逗号/分号/括号/句号 |
| It is important to note that | 直接说 |
| In conclusion / Overall, | 删，直接给结论 |
| delve / leverage / harness / underscore | examine / use / show |
| 正文加粗强调 | 删 |
| 每段以 Moreover/Furthermore 开头 | 删，靠逻辑衔接 |

## 6 双语交付格式

`paper/en/section.md` + 可选 `paper/en/bilingual-table.md`：

```markdown
| # | 中文（定稿） | English | 变更说明 |
|---|---|---|---|
| 1 | 盐浓度升高使… | Increasing salt content shifts … | 拆句；补 consistent with |
```

"变更说明"只记三类：拆合句、语序调整、增删连接词。**凡涉及科学内容的改动，不允许只写在表里** —— 必须回到中文稿与作者确认。

## 7 常见错误

| 错误 | 例子 | 修正 |
|---|---|---|
| 直译套话 | "具有重要的理论意义" → "has important theoretical significance" | 删 |
| 强度漂移 | "提示" → "demonstrates" | 用 suggests |
| 条件丢失 | 中文"在 298 K"英文漏写 | 补回 |
| 单位混用 | mS/cm 与 S/m 混排 | 全文统一 |
| 主语漂移 | 同段 we/the study/it 混用 | 统一 |
| 时态混乱 | Results 用现在时 | 改过去时 |
| 逐句对译 | 一句中文对一句英文，读起来像翻译腔 | 按信息单元重构 |
| 术语漂移 | ion pair / contact ion pair / ion association 混用 | 术语表锁定 |
| 过度 respectively | 每句都用 respectively | 只在并列对应时用 |
| 图注与正文不一致 | 图注写 20%，正文写 18% | 统一到数据源 |

## 8 自检清单

- [ ] 所有数字与中文稿一致（脚本比对）
- [ ] 主张强度逐条对得上 ledger
- [ ] 术语表 100% 覆盖正文术语，无同物异名
- [ ] 时态、人称、hedging 全文一致
- [ ] 每段有一个明确的主题句
- [ ] 没有 significance inflation、vague attribution、trailing -ing
- [ ] 无 em dash 滥用、无正文加粗
- [ ] 抽检 3 段回译，无信息增删
- [ ] 摘要字数与期刊要求一致
- [ ] 图注、表注、补充材料标题均已译且口径一致
