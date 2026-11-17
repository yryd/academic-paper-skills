# Word 输出：样式、字体、图、表、公式

## 1 reference.docx 是什么

Pandoc 用一份"样式参考文档"决定 Word 里各级样式的字体、字号、行距、边距、页眉页脚。它**不是**把你的内容复制进某个模板，而是取用其中的样式定义。

`build.py --init` 会用 `make_reference_docx.py` 生成默认模板：

| 元素 | 设置 |
|---|---|
| 页面 | A4，边距 2.54 cm，行号，页脚页码 |
| 正文 | Times New Roman + 宋体（eastAsia），10.5 pt（五号），1.5 倍行距，首行缩进 2 字符 |
| 各级标题 | 黑体 16 / 14 / 12 pt，加粗 |
| 图注 / 表注 | 9 pt，居中，段前 4 pt、段后 6 pt |
| 参考文献 | 9 pt，悬挂缩进 0.74 cm |
| 表格 | 三线表（顶/底 1.5 pt，表头下 0.75 pt，无竖线） |

改样式：在 Word 里打开 `styles/reference.docx`，改"正文/标题 1/Image Caption/Table Caption/Bibliography/Table"样式，保存。**不要**改样式名。

## 2 中文最容易出问题的地方

Word 的字体分两套：`w:ascii/hAnsi`（西文）与 `w:eastAsia`（中文）。只设 `font.name` 不会设中文，必须写 `w:eastAsia`。模板已处理；自建模板时检查：

```bash
python scripts/docx_audit.py build/manuscript.docx   # 会打印 eastAsia 字体
```

若显示"无"，说明中文会按 Word 默认（常见是宋体，但换了机器可能变）。修法：在模板的 `Normal`、`Body Text`、`First Paragraph`、`Heading 1-3`、`Image Caption` 上补 `w:eastAsia`。

## 3 图：尺寸、DPI 与编号

写法：

```markdown
![Li–O 径向分布函数（298 K）。](figures/fig1.png){#fig-rdf width=6.0in}
```

- `#fig-xxx` 是编号用的标签；正文写 `@fig-rdf`，编译成"图 1"。
- `width` 只在需要固定版式时写；不写则按图片原始尺寸与页面宽度自动缩放。
- **有效 DPI = 像素宽 ÷ 显示英寸**。`docx_audit.py` 会算：
  - < 250：必改（投稿会被拒）；
  - 250–300：建议缩小 width 或重出图。

常见版面宽度：单栏 3.3 in、双栏 6.3 in、全页 6.9 in。按 300 dpi 反推像素：单栏 ≥ 990 px、双栏 ≥ 1890 px。

多面板图：先用 matplotlib 拼成一张再插入，不要让 Word 自己拼。

## 4 表：三线表

```markdown
| 体系 | σ_NE/σ_coll | t⁺ |
|---|---|---|
| EO20 | 3.19 | 0.31 |

: 输运量汇总（298 K） {#tbl-ratio}
```

`reference.docx` 的 `Table` 样式已设为三线表，表头下加线用 `firstRow` 条件格式实现。若期刊要全框线，用 `make_reference_docx.py --boxed-table` 重生成模板。

表注位置：Pandoc 把 `: 表注` 放在表格上方；中文期刊常要求表注在下方。需要时在编译后用 `python-docx` 调整，或改模板的 `Table Caption` 段落位置（pandoc 不支持配置）。

## 5 公式

```markdown
行内 $D = 6Dt$；独立：

$$ D = \lim_{t\to\infty}\frac{1}{6t}\left\langle |\mathbf{r}(t)-\mathbf{r}(0)|^2 \right\rangle $$ {#eq-diff}
```

- Pandoc 输出 **OMML**（Word 原生公式），可在 Word 里双击编辑。
- `{#eq-x}` 由 `crossref.lua` 处理：去掉标签，在公式后加 `(1)`。
- 不要用 `\begin{equation}`（pandoc 会当原始 LaTeX 文本）；不要用图片代替公式。
- 复杂化学式/单位：用 `\mathrm{}`，避免斜体。

## 6 期刊模板怎么套

按复杂度分三档：

| 模板 | 做法 |
|---|---|
| 只规定字体字号 | 照它改 `reference.docx` 的样式，最稳 |
| 有固定版式（分栏、页眉） | 先编译出 docx，再用 `python-docx` 套版式；或把期刊模板的样式导入 reference.docx（Word"管理样式→导入"） |
| 有占位符/内容控件 | 用 `docxtpl` 填充（LGPL，仅作依赖，不打包） |

套模板后必须重跑 `docx_audit.py`：样式名变了、字号变了都要重新确认。

## 7 输出前后检查

```bash
python scripts/build.py
python scripts/docx_audit.py build/manuscript.docx
```

`docx_audit.py` 检查：图片数量/像素/显示宽度/有效 DPI、OMML 数量、eastAsia 字体、图/表/公式编号连续、参考文献条数、行号与页脚。

**它查不出的**：字体在 Word 里实际是否回落、图在 PDF 里是否被压缩、分栏是否错位、公式在特定 Word 版本是否兼容。这些需要在 Word（或 LibreOffice）里目检一次。

## 8 已知限制

- Pandoc 的图注样式固定为 `Image Caption`，不能按期刊改位置（图注在图上/图下）。
- 表格列宽由内容决定，复杂跨页表需要后处理。
- 行号是全文连续；按节重置需要改 `sectPr`。
- 页码从 1 开始；封面不编号需要分节，模板里没做。
