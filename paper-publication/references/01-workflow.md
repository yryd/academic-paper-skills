# 工作流与文件契约

## 0 与写作 skill 的分工

```
sci-paper-writing                      paper-publication
  S0 档案 ─┐                             P1 引文（bib / CSL / 审计）
  S1 故事线 ├──► paper/ 与 figures/ ───► P2 编译（docx / tex）
  S2 中英文稿│                          P3 验收（docx_audit）
  S3 修改   │                           P4 旧稿（docx → md）
  S4 英文  ─┘
```

写作层保证"内容对"；出版层保证"编号、样式、字体、图、公式对"。两层不互相改内容。

## 1 输入契约

出版层只读以下文件（不写回）：

| 文件 | 必需 | 说明 |
|---|---|---|
| `paper/**.md` | 是 | 按 `publication.yaml` 的 `sections` 顺序拼接；标题层级决定 Word 样式 |
| `figures/*.png` | 视稿 | 正文中以 `![图注](figures/x.png){#fig-x width=6in}` 引用 |
| `references.bib` | 有引文时 | Elicit 导出的 BibTeX；可多条文件 |
| `styles/*.csl` | 有引文时 | 目标期刊的 CSL |
| `styles/reference.docx` | 建议 | Word 样式模板 |
| `paper/claim-ledger.csv` | 可选 | 用于核对"每条引用是否挂在主张上"（需 `citation_keys` 列） |

## 2 输出契约

```
build/
├── manuscript.md      # 拼接后的单一源（可复查）
├── manuscript.docx    # 交付
├── manuscript.tex     # 可选
└── audit.md           # 引文 + docx 验收报告
```

`audit.md` 分两段：**引文审计**（key 缺失、未引用、编号预览、claim 绑定）与 **docx 验收**（图片 DPI/宽度、OMML、字体、编号连续、文献条数、行号页脚）。

## 3 五个阶段

### P0 初始化

```bash
python scripts/build.py --init
```

生成 `publication.yaml` 与 `styles/reference.docx`，复制默认 CSL。然后：

1. 改 `publication.yaml` 的 `title/author/sections/csl`；
2. 若期刊有 Word 模板，见 `03-docx.md` 第 6 节。

### P1 引文

```bash
python scripts/cite_audit.py --bib references.bib --md paper/zh \
       --claims paper/claim-ledger.csv
python scripts/cite_audit.py --bib references.bib --lock     # 锁定 key
```

先让审计无 error，再编译。规则见 `02-citations.md`。

### P2 编译

```bash
python scripts/build.py                 # docx（+ tex 若 outputs 含 tex）
python scripts/build.py --tex           # 只出 tex
python scripts/build.py --check         # 只审计，不编译
```

### P3 验收

```bash
python scripts/docx_audit.py build/manuscript.docx
```

必过项：图片有效 DPI ≥ 250（建议 ≥300）、宽度 ≤ 正文宽、中文有 eastAsia 字体、编号连续、文献条数与引用数一致。

### P4 旧稿

```bash
python scripts/legacy.py run old.docx --bib references.bib -o manuscript.md
```

见 `05-legacy-docx.md`。

## 4 publication.yaml

```yaml
title: "论文标题"
author: ["张三", "李四"]
lang: zh                  # zh | en
crossref_lang: zh         # 图/表/式 标签语言
bibliography: references.bib
csl: styles/acs.csl
reference_doc: styles/reference.docx
sections:
  - paper/zh/05-abstract-title.md
  - paper/zh/04-introduction.md
  - paper/zh/01-methods.md
  - paper/zh/02-results.md
  - paper/zh/03-discussion.md
number_sections: true
dpi: 300
outputs: [docx, tex]
```

## 5 常见失败与处理

| 现象 | 原因 | 处理 |
|---|---|---|
| `citation key not found` | 正文 key 与 bib 不一致 | `cite_audit --bib --md` 查缺失项 |
| 图编号重复/断号 | 手工写了"图 3"而不是 `@fig-x` | 全文改标签引用 |
| 图片显示模糊 | 有效 DPI < 250 | 重出图（300 dpi）或缩小 width |
| 中文变成宋体外的字体 | reference.docx 没有 eastAsia | 重跑 `--init` 或改模板 |
| 公式变成图片/文本 | 用了 `\begin{equation}` 而 pandoc 解析失败 | 用 `$$...$$`，见 `03-docx.md` |
| 参考文献条数不对 | 有未引用的 bib 条目 | 正常；Citeproc 只列被引条目 |
| Word 打开提示样式缺失 | 期刊模板样式 ID 不同 | 见 `03-docx.md` 第 6 节 |

## 6 不做的事

- 不改正文内容（发现内容问题，回写作层）；
- 不判断文献是否支持某句话（只查格式与闭合）；
- 不做 Word → Markdown 的无损往返；
- 不把 pandoc / CSL 复制进 skill 分发（GPL/许可）。
