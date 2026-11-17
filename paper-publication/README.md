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
cp -r paper-publication ~/.claude/skills/        # 或 ~/.codex/skills/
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
| `cite_audit.py --bib --md --claims [--config --ast]` | 书目质量、引用闭合、编号预览、claim 绑定；`--config` 按 sections 顺序，`--ast` 只认 Pandoc AST 的 Cite |
| `cite_audit.py --bib --lock` | 锁定 citation key，防止改稿后引用失效 |
| `docx_audit.py build/manuscript.docx` | 图片 DPI、OMML、字体、编号、文献条数 |
| `legacy.py run old.docx --bib refs.bib -o md` | 旧 Word 稿 → 可编译 Markdown |
| `make_reference_docx.py base.docx out.docx` | 重新生成样式模板 |

## 能力

- 插入或删除文献后重新编译，正文编号与文献表整体重排；
- 图按显示宽度与像素计算有效 DPI，低于阈值直接报错；
- 公式输出为 OMML（Word 原生公式），可编辑；
- 中文 eastAsia 字体、三线表、行号与页码由 `reference.docx` 控制；
- 旧 Word 稿可转换为 Markdown，并把编号引用换回 `[@key]`。


## LaTeX 模板

`publication.yaml` 增加三个字段即可走模板路径：

```yaml
outputs: [docx, tex]
latex_template: styles/els-cas/pandoc-cas-sc.tex   # Pandoc 适配模板
latex_cite_method: citeproc                        # citeproc | natbib
abstract_section: paper/zh/06-abstract.md           # 摘要与关键词进入 LaTeX 元数据
cjk: true                                           # 中文稿加 ctex/Fandol（英文投稿可省略）
```

- `citeproc`：参考文献内联进 `.tex`，与 Word 共用同一套 CSL；
- `natbib`：输出 `\citep{}` + `\bibliography{references}`（`.bib` 自动复制到 build/），适合 Elsevier 等要求 BibTeX 工作流的期刊；
- 两者互斥，不能同时启用。

打包上传 Overleaf：

```bash
python scripts/package_tex.py --root <项目>   # → build/cas-project.zip
```

zip 内含 `.tex`、`.bib`、`cas-sc.cls`、`cas-common.sty`、`cas-model2-names.bst` 与正文引用的图；上传后以 `manuscript.tex` 为主文件编译即可。

编译前会校验标签：重复定义或引用了未定义的 `fig-/tbl-/eq-` 标签直接失败；pandoc 低于 3.1 报错，非 3.9 给出提示（本项目以 3.9 验证）。

随包提供 Elsevier CAS 单栏类（`templates/styles/els-cas/`，LPPL-1.2）与适配模板；生成 `.tex` 后需在本地 TeX 环境实际编译，只有 `.tex` 写出不算验证。

## 已知限制

- **Word 只作输出**：编号是渲染后的静态文字，不是 Word 域；在 Word 里拖动段落不会重排。
- **图注位置**由 Pandoc 固定（图表标题样式），中文期刊要求"表注在下"需后处理。
- **LaTeX 交叉引用**：`(N)` 是文本，不是 `\label/\ref`；需要时在 LaTeX 层改。
- **渲染检查需在 Word 或 LibreOffice 中完成**：字体回落、分栏错位、PDF 压缩脚本查不出。
- **不做文献真伪判断**，也不判断"这篇文献是否支持这句话"。
- 期刊模板的"完整继承"做不到：复杂模板要 python-docx/docxtpl 后处理。

## 许可

MIT。pandoc 为 GPL-2.0+，仅作为外部命令调用，不随本 skill 分发；CSL 样式各自授权（常见 CC BY-SA 3.0）。

第三方组件与许可见 `THIRD_PARTY_NOTICES.md`。


## 验证状态

| 项 | 状态 |
|---|---|
| Word 构建、引文编号、图表标签、图片 DPI、三线表 | 已在本仓库示例上验证 |
| CAS `.tex` 生成（元数据、natbib、书目路径） | 已验证转换结果 |
| CAS 实际编译 | **已验证**：tectonic 0.17 + `cas-sc` + `ctex`（Fandol），示例 8 页 PDF |
| Word 渲染目检（分页、字体回落、表格溢出） | **未验证**：需要 Word 或 LibreOffice |
| Overleaf 工程包 | 已生成，可直接上传编译 |
