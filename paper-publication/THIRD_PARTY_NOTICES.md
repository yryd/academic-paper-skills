# 第三方来源与许可证

本 skill 的代码与文档为本次原创。使用的外部工具与数据如下，均作为**独立依赖**调用，不复制进本仓库。

| 组件 | 许可证 | 使用方式 | 义务 |
|---|---|---|---|
| Pandoc | GPL-2.0-or-later | 命令行调用（经 pypandoc-binary 或系统安装） | 仅调用不构成派生；不随本 skill 分发二进制 |
| pypandoc / pypandoc-binary | MIT | Python 包，用于定位 pandoc | 保留其许可证 |
| python-docx | MIT | 生成/修改 reference.docx 与后处理 | 保留许可证 |
| bibtexparser | MIT | 解析 BibTeX | 保留许可证 |
| PyYAML | MIT | 读 publication.yaml | 保留许可证 |
| Pillow | HPND | 读取图片尺寸/DPI | 保留许可证 |
| CSL 样式（如 american-chemical-society.csl） | 各样式不同（常见 CC BY-SA 3.0） | 作为 `styles/` 资源 | 保留样式文件内的 `rights` 署名 |
| crossref.lua、build.py、cite_audit.py、docx_audit.py、legacy.py、make_reference_docx.py | MIT（本仓库） | — | — |

## 设计来源

- 引文与格式的分层（Markdown 为源、citeproc + CSL、Word 只作输出）来自对 `建议.md` 调研结论的采纳；Quarto 未采用，理由见 CHANGELOG。
- "旧稿改造"的三个思路（docx→md、文末参考文献解析、上标引用替换）来自用户此前尝试的 `edit-paper`；匹配逻辑与解析器为重写，未复制其代码。
- 具体版本核实：pandoc 3.9（pypandoc-binary 1.17 内置）、python-docx 1.2.0、bibtexparser 2.1.0、Pillow、PyYAML。

## 本 skill 许可

MIT，见 `LICENSE`。
