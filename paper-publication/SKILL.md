---
name: paper-publication
description: 把已经写好的论文 Markdown（中文或英文）编译成可投稿的 Word 与 LaTeX：按正文首次出现顺序自动编号引文并生成参考文献表、图表公式编号与交叉引用、插入图片并检查有效 DPI、输出 Word 可编辑公式、套用期刊样式与中文宋体字体、清理旧稿 docx 的编号引用。Use when converting a manuscript draft to docx/LaTeX, managing BibTeX/CSL citations and numbering, inserting figures with journal-compliant sizing, applying a journal template, or repairing citations in an existing Word manuscript. 不做文献检索，不改写作内容。
license: MIT
compatibility: 需要 pandoc 3.1+（可用 pypandoc-binary 安装）与 Python 3.10+；可选 python-docx、bibtexparser、Pillow。无网络依赖。
metadata:
  version: "0.1.0"
  requires: "pandoc>=3.1"
  optional_python: "python-docx, bibtexparser, Pillow, PyYAML"
---

# 论文出版层：Markdown → Word / LaTeX

这个 skill 只做一件事：**把已经写好的稿子变成符合期刊格式的文件**。它不改论证、不改措辞、不查文献。

写作由 `sci-paper-writing` 负责，产出 `paper/` 目录；本 skill 消费它。

## 五条规则

1. **Markdown 是唯一正式源。** Word/LaTeX 是输出。不要反向以 Word 为主稿（往返会丢样式、域、公式结构）。
2. **引文只写稳定 key**：`[@smith2024]`，不写 `[1]`。编号由编译时按首次出现顺序计算。
3. **图表公式只写标签**：`{#fig-xxx}`、`{#tbl-xxx}`、`$$...$$ {#eq-xxx}`；正文用 `@fig-xxx`，不手写"图 3"。
4. **不编造书目。** 缺字段就标出来，不补 DOI。审计脚本只检查格式与一致性，不判断文献真假。
5. **Word 只作输出。** 作者在 Word 里改完，提取文字回 Markdown 再重新编译；不做双向无损。

## 工作流

| 阶段 | 做什么 | 命令 | 产出 |
|---|---|---|---|
| **P0 准备** | 生成/更新 Word 样式模板；确认 pandoc | `scripts/build.py --init` | `styles/reference.docx`、`publication.yaml` |
| **P1 引文** | bib 清洗、去重、key 锁定、引用与台账核对 | `scripts/cite_audit.py --bib refs.bib --md paper/zh --claims paper/claim-ledger.csv` | 审计报告 |
| **P2 编译** | md → docx/tex，编号、图、公式、文献表 | `scripts/build.py` | `build/manuscript.docx`、`build/manuscript.tex` |
| **P3 验收** | 图片 DPI、公式 OMML、字体、编号连续性、文献条数 | `scripts/docx_audit.py build/manuscript.docx` | 验收报告 |
| **P4 旧稿** | 已有 Word 稿 → md，编号引用 → `[@key]` | `scripts/legacy.py` 子命令 | 可编译的 md |

细节：`references/01-workflow.md`。

## 引文与编号

- 书目：Elicit 导出 BibTeX（`references.bib`），`cite_audit.py` 去重、补字段检查、锁定 key。
- 样式：CSL（`styles/*.csl`），ACS / Nature / GB-T 7714 自带；换刊只换 CSL 文件。
- 编号：编译时由 Pandoc citeproc 按**正文首次出现顺序**生成；插入新文献后重新编译即重排。
- 与写作台账绑定：`paper/claim-ledger.csv` 增加 `citation_keys` 列，记录"哪条论断由哪篇文献支撑"。

细节：`references/02-citations.md`。

## Word 输出

- `styles/reference.docx` 控制样式：A4、2.54 cm 边距、行号、页码；正文 Times New Roman + 宋体 10.5 pt、首行缩进 2 字符；三级标题黑体；图注/表注 9 pt 居中；三线表；参考文献 9 pt 悬挂缩进。
- 图片：`![图注](figs/f1.png){#fig-x width=6in}`，编译时按 300 dpi 嵌入；`docx_audit.py` 检查有效 DPI 与显示宽度。
- 公式：`$...$` / `$$...$$` 输出为 OMML（Word 里可双击编辑）。
- 期刊模板：把期刊给的 `.docx` 当 `reference.docx` 用之前先检查样式是否完整；复杂模板用 `python-docx` 后处理。

细节：`references/03-docx.md`。

## LaTeX 输出

`build.py --tex` 同时输出 `.tex`（`elsarticle`、REVTeX、ACS 等模板需要 `--template` 或手工套用）。图片以 `\includegraphics` 引用，公式保持 LaTeX。

细节：`references/04-latex.md`。

## 旧稿改造

已有 Word 稿（编号引用、文末列表）→ Markdown + `[@key]`：

```bash
python scripts/legacy.py docx2md old.docx -o manuscript.md
python scripts/legacy.py refs manuscript.md -o refs.json
python scripts/legacy.py convert manuscript.md --refs refs.json --bib references.bib -o manuscript_cited.md
```

不做的事：不把 Word 当源、不保证往返无损、不自动判断"这条文献是否支持这句话"。

细节：`references/05-legacy-docx.md`。

## 依赖

```bash
pip install --user pypandoc-binary python-docx bibtexparser PyYAML Pillow
# 或已有 pandoc：export PANDOC=/path/to/pandoc
```

无 pandoc 时 `build.py` 会提示安装方式，不会静默失败。

## 与写作 skill 的契约

输入：`paper/` 下的 Markdown（按 `publication.yaml` 的 `sections` 顺序）、`figures/`、`claim-ledger.csv`、`references.bib`。
输出：`build/manuscript.docx`、`build/manuscript.tex`、`build/audit.md`。
