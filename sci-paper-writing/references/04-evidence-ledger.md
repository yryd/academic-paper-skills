# 主张—证据台账：让每一句话都可追溯

台账解决三个具体问题：**这句话有没有证据**、**这个动词配不配这个证据**、**这句话和摘要/图/结论是否一致**。它不是学术官僚流程，而是写作时唯一能防止"越写越顺、越写越虚"的机制。

## 1 两张表，一个闭环

`research/evidence-registry.csv`（我有什么证据）

```
evidence_id,evidence_type,path_or_source,what_it_shows,claim_ids
E01,data,results/transport_summary.csv,"D_Li 随盐浓度和温度的变化",C1;C2
E02,figure,figures/fig3_coordination_decoupling.png,"CN 分项与 τ_α–D_Li 反向关系",C1;C3
E03,code,analysis/msd.py,"MSD→D 的计算口径（6Dt，5–20 ns 拟合）",M1
E04,author_note,notes/数据问题清单.md:12-16,"力场无极化导致离子对比例可能高估",L1
```

`paper/claim-ledger.csv`（我要说什么话）

```
claim_id,claim_text,claim_kind,strength,evidence_ids,figure,section,status,note
C1,"盐浓度升高使 Li+ 第一壳层由醚氧主导转为 TFSI 参与增强",observation,established,E01;E02,fig3a,Results,verified,"只报分项，不报总和"
```

字段约束（`scripts/check_ledger.py` 会检查）：

| 字段 | 取值 | 含义 |
|---|---|---|
| `claim_kind` | observation / comparison / mechanism / extrapolation / method | 主张的性质 |
| `strength` | established / supported / suggested / speculative | 证据强度（见第 3 节） |
| `status` | verified / unverified / author_input_needed | 是否已核对来源 |
| `evidence_ids` | 分号分隔 | 至少一个，且必须在 registry 中存在 |
| `citation_keys`（可选） | 分号分隔的 BibTeX key | 这条主张由哪些文献支撑；出版层用它核对"引了但没有主张" |

证据登记表可选加两列：

- `locator`：页/节/表/行/列，指出"读到哪"；不要只写文件名。
- `check_note`：读到了什么、支持范围、核查日期；没有它，`verified` 只表示"做过格式检查"，不表示"内容已核"。

**闭环规则**：正文里出现的每一条实质性主张，都必须在 claim-ledger 里有一行；ledger 里的每一条，都必须能指回至少一个证据。写完后把正文的句子与 ledger 逐条对一遍，多出来的句子要么补证据，要么删。

## 2 四种主张，四种写法

| 类型 | 例子 | 允许的写法 | 禁止 |
|---|---|---|---|
| **观察**（observation） | 298 K、EO:Li=8 时 D_Li = 2.3×10⁻¹² m²/s | 直接陈述数值 + 条件 + 不确定度 | 加"显著""优异" |
| **比较**（comparison） | 高盐下 D_Li 比低盐低 3.6 倍 | 给两边数值 + 同条件 + 误差是否重叠 | 只说"更高/更低" |
| **机制**（mechanism） | 离子对解离是限速步骤 | "与…一致""提示""可解释为" + 限定条件 | "证明""阐明""揭示了本质" |
| **外推**（extrapolation） | 该趋势可推广到其他聚醚体系 | "在本工作条件下""对同类体系可能成立" | "普遍适用""具有普适性" |

`method` 类型用于方法学主张（"该分析口径可复现文献值"），证据应为代码 + 对照。

## 3 证据强度阶梯（模拟类工作的领域参考）

> 这是参考尺，不是所有材料/理论/性能论文的统一评分标准。先判断主张类型与所需证据，再决定用哪几条；不要为了套阶梯而排除合理的机制讨论。

通用的"横断面/队列/RCT"分级在这类工作里没有对象。用下面这张表，**先定层级，再选动词**：

| 层级 | 证据形态 | 可写的强度 | 典型措辞 |
|---|---|---|---|
| **L0** | 单条轨迹、单帧快照、单次计算 | 仅作观察，不作为结论 | "在该条轨迹中观察到" |
| **L1** | 收敛采样：平衡判据 + 统计不确定度（≥3 条独立轨迹，或块平均/bootstrap） | supported | "在本模型内，D = 8.4 ± 0.3" |
| **L2** | 参数敏感性：种子/尺寸/截断/控温器/力场版本 | supported（限定在模型类内） | "该趋势对盒子尺寸与控温器不敏感" |
| **L3** | 与实验可观测量定量对照（密度、g(r)、D、ΔG、谱） | supported → established（偏差已报告） | "与实验值相差 12%" |
| **L4** | 预测性验证：用模型预测未参与拟合的条件并被证实 | established | "该模型预测 333 K 下…，与后续计算一致" |
| **L5** | 多尺度/多方法一致（QM/MM、CG↔AA、连续介质）或可区分竞争假设的控制变量实验 | established（可接近"证明"） | "三种独立方法给出一致结论" |

分支：

- **实验类**：单次表征（L0–L1）→ 多批次 + 对照（L2）→ 与标准样品/文献一致（L3）→ 盲测/预测（L4）。
- **理论类**：解析解须写"在…近似下成立"；数值解须与已知极限对照。

**关键判据**：在模拟工作里，"最硬的证据"不是某种研究设计，而是**多种子/多力场复现 + 与实验定量一致 + 通过预测性检验**。三者齐备才可以写 "shows/demonstrates/证明"。

## 4 强度与动词对照（中 / 英）

| 强度 | 中文动词 | 英文动词 | 适用层级 |
|---|---|---|---|
| established | 表明、显示、给出、在…条件下为 | shows, yields, is, gives | L3–L5 |
| supported | 支持、与…一致、可解释为 | supports, is consistent with, indicates | L1–L3 |
| suggested | 提示、可能与…有关、倾向于 | suggests, may reflect, points to | L0–L2 |
| speculative | 我们推测、一个可能的解释是 | we speculate, one possible explanation | 仅 Discussion |

硬规则：

1. `established` + `mechanism` 视为错误（`check_ledger.py` 会警告）。经典 MD 极少能"确立"机制。
2. `speculative` 不得出现在 Results / Conclusion。
3. 同一段落里，强度只能单调下降（结论不能比它依据的结果更强）。

## 5 段落级三层分离（机制段的标准写法）

一段涉及解释的文字，按三层写，读者能清楚知道哪句是事实：

```
[观察] 在 298 K，CN(Li–O_TFSI) 从 0.45 增至 1.84，同时 τ_res 从 0.9 ns 增至 3.4 ns。
[关联] D_Li 与 1/τ_res 在三个体系内近似同比例变化（D_Li·τ_res ≈ 7.6–8.2）。
[推测] 这一标度关系提示离子对解离可能是限速环节；但本工作只有一个温度点，
       无法排除链段协同的贡献。
```

三层不必各占一句，但**必须都能被指出来**。审稿人最常攻击的不是推测本身，而是推测与观察共用同一种语气。

## 6 六种典型越界与修法

| 越界 | 表现 | 修法 |
|---|---|---|
| 由数据跳到机制 | "离子对增加导致电导下降"（只有同时变化） | 改为"与…同时发生/一致"；或补控制变量 |
| 由单体系跳到普遍 | "聚醚电解质普遍如此" | 限定"在本工作考察的三个盐浓度内" |
| 由趋势跳到因果 | "盐浓度升高使…"（未排除温度/密度耦合） | 说明其他变量是否固定；否则改"伴随" |
| 由模拟跳到实验 | "与实验吻合"（相态/温度不可比） | 见 `09-domain-md-materials.md` 第 6 节的五个前置条件 |
| 由相关跳到定量 | "电导率提高 3 倍"（NE 估计而非实际电导） | 明确是哪个量、哪种定义 |
| 由一次跳到稳定 | 单条 20 ns 轨迹给结论 | 补轨迹或降级为 L0/L1 |

## 7 与正文的同步流程

1. **写前**：先列 claim-ledger（10–20 行），再写正文。顺序反了就会边写边编。
2. **写中**：每写完一节，回到 ledger 检查该节的 claim 是否都在表里、强度是否匹配。
3. **写后**：
   ```bash
   python scripts/check_ledger.py --claims paper/claim-ledger.csv \
          --evidence research/evidence-registry.csv --root .
   python scripts/check_numbers.py paper/zh/*.md --data results --data paper
   ```
4. **改后**：任何数值改动，同步改 ledger、摘要、图注、结论 —— 四处必须一致（见 `08-consistency.md`）。
5. **S2 允许新增 claim**：写作过程中发现的新主张（例如某个幅度随温度变化）必须新增一行，并回写 `paper/outline.md` 的章节地图。新增行要在 `note` 里写"本轮新增"，交付时一并列出，避免悄悄扩大主张范围。
6. **作者口述与数据不一致时**，以数据为准，但**必须在 `paper/decisions.md` 记为"【本轮新增，待作者追认】"** 并写清依据；不要在正文里悄悄按数据改掉作者的说法，也不要为了顺从作者写出数据不支持的数字。

## 8 什么时候必须停下来问作者

- 两个数据源给出不同的值（哪怕差 5%）。
- 作者的结论与数据方向相反。
- 需要判断"这个差异算不算显著"。
- 需要决定"这条推测能不能写进 Discussion"。
- 需要选择权威版本（多个 manuscript / 多批数据）。

问的时候给默认处理，不要空问："我按 A 处理，除非你说 B。"作者只需回一个字。

## 9 反模式

- [ ] 先写正文，再补台账（顺序错了，台账会变成"给已写的话找理由"）
- [ ] 一条 claim 挂五个证据，但没一个能直接支撑它
- [ ] 用"我们认为"绕开证据强度
- [ ] 台账里全是 established，没有一条 speculative
- [ ] 证据路径是"数据分析结果"这种空描述，不是文件路径
- [ ] ledger 更新了，摘要和图注没更新


## 读取范围与 `verified`

- **全文级**：读到方法、图表与条件，可支撑 `established` 的比较或机制判断。
- **摘要级**：只据摘要明确写出的结论，最多 `supported`，并注明"仅摘要"。
- **图表级**：读到图/表但未读方法时，只写该图条件下的观察，不外推。

`verified` 只表示"完成了与主张强度相称的核查"，不表示作者批准，也不表示脚本没报错。
核查记录写进 `check_note`：读了什么、支持到哪、什么没读。
