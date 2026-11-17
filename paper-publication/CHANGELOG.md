# CHANGELOG

## 0.1.0 — 2026-11-16

首个版本。目标：把 `sci-paper-writing` 产出的 Markdown 变成可投稿的 Word/LaTeX，并回收旧 Word 稿。

### 技术选型（实测后确定）

- 编译：**pandoc 3.9**（经 `pypandoc-binary` 安装，无 root；也可用独立 pandoc ≥3.1）。
- 引文：pandoc `--citeproc` + CSL，按正文首次出现顺序编号。
- 编号与交叉引用：自写 `crossref.lua`（图/表/式；在 citeproc 之前运行）。
- Word 样式：`make_reference_docx.py` 生成 `reference.docx`（A4、中文 eastAsia、三线表、行号、页码）。
- 书目：`bibtexparser` 2.x；docx 后处理：`python-docx`；图片检查：`Pillow`。
- **未采用 Quarto**：需要 139 MB 下载，且当前 1.12.x 为 prerelease；自写 Lua filter 已覆盖本次所需的编号与交叉引用。若期刊模板需要更强的交叉引用能力，再评估 Quarto。

### 已验证（可复现）

| 项 | 结果 |
|---|---|
| 插入新文献后重排 | 正文编号与文献表全部重排（1→2→3…），参考文献按首次出现排序 |
| 图片 | 2100×780 px 以 6.00 in 显示，有效 350 dpi；3 张嵌入 |
| 公式 | 5 个 `<m:oMath>`（OMML），Word 可编辑 |
| 中文 | eastAsia = 宋体/黑体；西文 Times New Roman |
| 三线表 | 顶/底 1.5 pt、表头下 0.75 pt、无竖线 |
| 旧稿回收 | docx → md → 解析 10 条文献 → 匹配 10/10 → `[@key]` 还原 |
| DPI 检查 | 1020 px 图以 4.5 in 显示被判 227 dpi 并报错（正确拦截） |

### 与 `sci-paper-writing` 的接口

- 写作层新增：S5 交接说明、图表编译语法（`{#fig-x}` / `@fig-x`）、`claim-ledger.csv` 的 `citation_keys` 列。
- 出版层读取 `paper/`、`figures/`、`references.bib`、`claim-ledger.csv`，输出 `build/`。

### 已知限制

- Word 只作输出，编号不是 Word 域，拖动段落不会重排。
- LaTeX 的公式编号是文本，不是 `\label/\ref`。
- 本机无 Word/LibreOffice，字体回落与分页只能目检。
- 期刊模板的完整继承不支持，复杂模板需后处理。
