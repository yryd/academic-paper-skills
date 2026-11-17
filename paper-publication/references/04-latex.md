# LaTeX 输出与期刊模板

## 1 什么时候用 LaTeX

- 目标期刊提供 `.cls`/`.sty`（Elsevier `elsarticle`、REVTeX、ACS、Springer `svjour3`）；
- 需要精确控制公式、交叉引用、参考文献样式；
- 合作者用 Overleaf。

Word 够用时不必上 LaTeX：`build.py` 一次编译两份，按需取用。

## 2 编译

```yaml
# publication.yaml
outputs: [docx, tex]
```

```bash
python scripts/build.py --tex
# → build/manuscript.tex
```

生成的 `.tex` 已包含：`\documentclass{article}`（默认）、`\usepackage{graphicx,amsmath,booktabs}`、`\bibliography{references}`、`\includegraphics`。

## 3 换期刊模板

Pandoc 支持 `--template`：

```bash
pandoc build/manuscript.md -o manuscript.tex \
  --lua-filter=scripts/crossref.lua \
  --citeproc --bibliography=references.bib --csl=styles/acs.csl \
  --template=styles/elsarticle-template.tex
```

要点：

- `elsarticle` 需要 `\documentclass[preprint,12pt]{elsarticle}` + `\journal{...}`；
- REVTeX 用 `\documentclass{revtex4-2}`，参考文献走 BibTeX；
- ACS 用 `achemso` 文档类，`\bibliography` 自动套 ACS 样式；
- 中文期刊常用 `ctexart`，需要 `xelatex` 编译（需自行安装 TeX 发行版）。

## 4 图与公式

- 图：`\includegraphics[width=...]{figures/fig1.png}`；矢量图优先（PDF/EPS）。
- 公式：Markdown 的 `$...$` / `$$...$$` 原样转成 LaTeX，编号由 `crossref.lua` 加的 `(N)` 是**文本**，不是 `\label`。
  若期刊要求 `\ref{}` 交叉引用，需要在 LaTeX 层改用 `\label/\ref`（本 skill 暂不生成）。
- 表格：Pandoc 生成 `longtable`；三线表需 `booktabs`（模板已含），但列宽与对齐要人工调。

## 5 参考文献

- `--citeproc` 会把文献表**内联**进 `.tex`（不生成 `.bbl`），适合直接编译。
- 若期刊要求 BibTeX 工作流：去掉 `--citeproc`，改用 `\bibliography{references}` + `\bibliographystyle{...}`，并在 md 里保留 `[@key]` 转成 `\cite{}`（Pandoc 的 `--natbib` 可做）。
- 中文文献 + GB/T 7714：用 `gbt7714` 宏包 + BibTeX。

## 6 编译验证

环境未安装 TeX 时，可先安装用户级发行版，再验证编译：

```bash
# 安装 TinyTeX（用户级，无需 root）
wget -qO- "https://yihui.org/tinytex/install-bin-unix.sh" | sh
tlmgr install elsarticle revtex booktabs gbt7714
xelatex manuscript.tex && bibtex manuscript && xelatex manuscript.tex
```

编译失败常见原因：缺宏包、中文缺 `ctex`、图片路径、文献 key 未定义。

## 7 取舍

| 场景 | 建议 |
|---|---|
| 投中文期刊 | Word（期刊多要 docx） |
| 投 Elsevier/APS | LaTeX（模板成熟） |
| 投 ACS | Word 或 LaTeX 都可，ACS 有 Word 模板 |
| 合作者在 Word 里改 | Word 为主，LaTeX 只作最终排版 |
