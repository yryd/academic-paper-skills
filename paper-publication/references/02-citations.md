# 引文管理：key、编号、样式与台账

## 0 三个概念不能混

| 概念 | 例子 | 谁决定 | 何时变 |
|---|---|---|---|
| **citation key** | `smith2024md` | 你（锁定） | 只在文献身份变化时（几乎不该变） |
| **citation number** | `[1]` | 编译时按首次出现顺序计算 | 每次插入/移动引用后重排 |
| **claim–citation link** | `C3 → smith2024` | 作者在台账里写 | 论断变化时 |

正文只写 key（`[@smith2024md]`），**永不手写编号**。编号是编译产物。

## 1 书目来源与清洗

1. Elicit → 导出 BibTeX（或 RIS 再转）。
2. `cite_audit.py` 检查：
   - 必填字段（article: author/title/journal/year）；
   - 重复 DOI、重复标题；
   - 无 DOI（警告，不阻断）；
   - 正文引用 ↔ 书目双向闭合；
   - 未引用条目（可能是没用上，也可能是 key 写错）。
3. 补字段时**不要编**：缺卷期页标 `[待核]`，等原文核对。

Elicit 导出的常见问题：作者名 `Last, First` 与 `First Last` 混用；期刊名缩写不统一；DOI 带 `https://doi.org/` 前缀。清洗规则：

```bash
python scripts/cite_audit.py --bib references.bib --md paper/zh --lock
```

## 2 key 策略

- **优先用导出工具给的 key**（Elicit/Zotero 生成）。
- 自己的规则（无导出 key 时）：`首作者姓 + 年份 + 标题首词`，全小写，无空格。
- 同作者同年：加 `a/b` 后缀。
- **锁定**：`--lock` 写 `references.keys.json`。之后若 key 消失，审计报 error——因为正文引用会静默失效。
- 改 key 的唯一理由：发现两条文献其实是同一篇（合并）。合并后要全文替换。

## 3 编号与排序

- 由 Pandoc citeproc 按**正文首次出现**分配，参考文献表按同一顺序。
- 插入一条新文献后，**重新编译**即全篇重排（已实测）。
- 多篇文献同处：`[@a; @b]` → 连续编号 `[2,3]` 或上标，由 CSL 决定。
- 注意：Word 里的编号是**渲染后的静态文字**，不是 Word 域。在 Word 里直接拖动段落不会重排；要重排就改 Markdown 再编译。

## 4 CSL 样式

| 场景 | CSL |
|---|---|
| ACS（Macromolecules、JPC） | `american-chemical-society.csl` |
| Nature 系 | `nature.csl` |
| Elsevier | `elsevier-with-titles.csl`（或期刊专用） |
| RSC | `royal-society-of-chemistry.csl` |
| 中文期刊 / 学位论文 | `china-national-standard-gb-t-7714-2015-numeric.csl` |

换刊 = 换 `csl:` 一行，重新编译。**不要**手工改参考文献表。

许可：CSL 样式各自授权（常见 CC BY-SA 3.0），随稿使用可以，重新分发要保留署名。

## 5 与 claim 台账绑定

`paper/claim-ledger.csv` 增加一列：

```csv
claim_id,claim_text,...,citation_keys
C3,"盐含量升高使配位环境改变",...,"zhang2024spe;wang2025md"
```

`cite_audit.py --claims` 检查两件事：

1. 台账里的 key 是否都在 bib 里（防止记错 key）；
2. 正文引用的 key 是否都挂到了某条 claim（防止"引了但不知道为什么引"）。

这不判断"文献是否支持该句"——那需要读原文，只能人工。

## 6 编号审计（不编译也能预览）

`cite_audit.py` 按正文出现顺序输出 `key→[n]` 预览。编译前先看：

- 是否与你的预期顺序一致；
- 是否有意外的 key（拼写错误但恰好是另一条文献）；
- 中英文两稿的引用集合是否一致。

## 7 常见错误

| 错误 | 后果 | 修法 |
|---|---|---|
| 正文写 `[1]` | 插文献后编号错乱 | 改 `[@key]` |
| key 大小写不一致 | citeproc 找不到 | 统一小写 |
| bib 里两条同一 DOI | 文献表重复 | `cite_audit` 报重复，合并 |
| 引用挂在句末标点后 | 排版上标错位 | 放在标点前 |
| 中文稿引了、英文稿漏了 | 两稿不一致 | `cite_audit` 对比两个 md 目录的 key 集合 |
| 手工在 Word 里加编号 | 下次编译被覆盖 | 一切回到 Markdown |

## 8 与写作层的一致性

编译前应已通过写作层的 `check_numbers.py`（数字）与 `check_ledger.py`（主张强度）。出版层只处理"引用与格式"，不重复这两项。
