# paper-publication

把已经写好的论文 Markdown 编译成可投稿的 **Word** 与 **LaTeX**：引文按首次出现顺序自动编号、图表公式编号与交叉引用、图片按 DPI 插入、Word 可编辑公式、中文字体与三线表、旧 Word 稿回收。

它是 `sci-paper-writing` 的出版层。写作层管内容，这一层管编号与格式。

```
paper/ + figures/ + references.bib
        │
        ▼
  build.py  ──►  build/manuscript.docx
        │        build/manuscript.tex
        └──────►  build/audit.md
```

## 安装

```bash
pip install --user pypandoc-binary python-docx bibtexparser PyYAML Pillow
cp -r paper-publication ~/.dsh/skills/          # 或 ~/.claude/skills/ ~/.codex/skills/
```

`pypandoc-binary` 自带 pandoc（3.9），不需要 root，也不需要单独装 pandoc。
若已有 pandoc：`export PANDOC=/path/to/pandoc`。

## 快速开始

```bash
cd <论文项目>/
python <skill>/scripts/build.py --init      # 生成 publication.yaml 与 styles/reference.docx
# 编辑 publication.yaml：title、sections、csl
python <skill>/scripts/build.py             # 编译 + 审计
```

产物：

```
build/manuscript.docx
build/manuscript.tex
build/audit.md
```

## 命令

| 命令 | 作用 |
|---|---|
| `build.py --init` | 初始化配置与 Word 样式模板 |
| `build.py` | 拼接 sections → docx（+tex）→ 审计 |
| `build.py --check` | 只审计，不编译 |
| `cite_audit.py --bib --md --claims` | 书目质量、引用闭合、编号预览、claim 绑定 |
| `cite_audit.py --bib --lock` | 锁定 citation key，防止改稿后引用失效 |
| `docx_audit.py build/manuscript.docx` | 图片 DPI、OMML、字体、编号、文献条数 |
| `legacy.py run old.docx --bib refs.bib -o md` | 旧 Word 稿 → 可编译 Markdown |
| `make_reference_docx.py base.docx out.docx` | 重新生成样式模板 |

## 已实测（2026-11-16）

在 pandoc 3.9 + python-docx 1.2.0 + bibtexparser 2.1.0 上：

- 插入一条新文献后重新编译，正文编号与文献表**全部重排**（1→2→3…）；
- 3 张多面板图（2100 px）以 300 dpi 嵌入，显示 6.00 in，有效 350 dpi；
- 5 个公式输出为 OMML（`<m:oMath>`），Word 中可编辑；
- 中文 eastAsia 字体为宋体/黑体，正文 Times New Roman；
- 三线表（顶/底 1.5 pt、表头下 0.75 pt、无竖线）；
- docx → md → 重新匹配 10/10 条文献 → `[@key]` 还原。

## 已知限制

- **Word 只作输出**：编号是渲染后的静态文字，不是 Word 域；在 Word 里拖动段落不会重排。
- **图注位置**由 Pandoc 固定（图表标题样式），中文期刊要求"表注在下"需后处理。
- **LaTeX 交叉引用**：`(N)` 是文本，不是 `\label/\ref`；需要时在 LaTeX 层改。
- **本机无 Word/LibreOffice**：字体回落、分栏错位、PDF 压缩只能目检，脚本查不出。
- **不做文献真伪判断**，也不判断"这篇文献是否支持这句话"。
- 期刊模板的"完整继承"做不到：复杂模板要 python-docx/docxtpl 后处理。

## 许可

MIT。pandoc 为 GPL-2.0+，仅作为外部命令调用，不随本 skill 分发；CSL 样式各自授权（常见 CC BY-SA 3.0）。

来源与改动见 `THIRD_PARTY_NOTICES.md`。
