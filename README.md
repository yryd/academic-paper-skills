# academic-paper-skills

面向材料、化学、物理（含分子动力学与计算模拟）的两个 Agent Skill：

| Skill | 作用 |
|---|---|
| [`sci-paper-writing`](sci-paper-writing/) | 读已完成的科研项目目录 → 研究档案 → 故事线 → 中文初稿 → 修改 → 英文 |
| [`paper-publication`](paper-publication/) | Markdown → Word / LaTeX：引文按首次出现编号、图表公式交叉引用、图片 DPI、中文字体、三线表、旧稿回收 |

两者通过 `paper/` 目录与 `claim-ledger.csv`（含 `citation_keys` 列）交接。写作层零依赖；出版层需要 pandoc。

## 安装

```bash
# 写作层（无依赖）
cp -r sci-paper-writing ~/.claude/skills/          # 或 ~/.codex/skills/、~/.dsh/skills/

# 出版层
pip install --user pypandoc-binary python-docx bibtexparser PyYAML Pillow
cp -r paper-publication ~/.claude/skills/
```

`pypandoc-binary` 自带 pandoc，无需 root；已有 pandoc 时 `export PANDOC=/path/to/pandoc`。

## 快速开始

```bash
cd <论文项目>/
python <skill>/scripts/build.py --init      # 生成 publication.yaml 与 styles/reference.docx
python <skill>/scripts/build.py             # → build/manuscript.docx + build/audit.md
```

## 示例

[`examples/lammps-perf/`](examples/lammps-perf/) 是一篇完整中文稿的示例：6 张图（mdanal 风格）、2 张三线表、24 条参考文献（GB/T 7714）、公式 OMML。

```
examples/lammps-perf/
├── example-manuscript.docx   ← 编译成品（作者信息已隐去）
├── zh/                       ← 源稿 Markdown
├── figures/                  ← 图与生成脚本
├── references.bib            ← 24 条，DOI 可查
├── styles/                   ← GB/T 7714 CSL 与 Word 模板
├── claim-ledger.csv          ← 主张—证据—引用绑定
└── audit.md                  ← 编译验收报告
```

示例不含原始模拟数据；图由 `figures/fig_data.csv` 与脚本生成（mdanal 另需本地安装）。

## 检查脚本

写作层：`inventory.py`、`check_ledger.py`、`check_numbers.py`、`lint_style.py`
出版层：`build.py`、`cite_audit.py`、`docx_audit.py`、`legacy.py`、`make_reference_docx.py`

全部只用 Python 标准库 + 可选 python-docx / bibtexparser / Pillow / PyYAML。

## 来源与许可

设计参考了五个开源 Agent Skill 项目，逐项来源见各 skill 的 `THIRD_PARTY_NOTICES.md` 与 `PROVENANCE.md`。
本仓库以 MIT 发布；第三方工具（pandoc、CSL 样式等）各自遵循其许可证。
