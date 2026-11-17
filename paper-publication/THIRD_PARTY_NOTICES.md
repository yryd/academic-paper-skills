# 第三方组件与许可

本项目的代码与文档为原创；运行时依赖以下外部组件，均作为独立依赖调用，不随本项目分发。

| 组件 | 许可证 | 用途 |
|---|---|---|
| Pandoc | GPL-2.0-or-later | Markdown → docx/LaTeX、citeproc |
| pypandoc / pypandoc-binary | MIT | 定位或安装 pandoc |
| python-docx | MIT | 生成与后处理 reference.docx |
| bibtexparser | MIT | 解析 BibTeX |
| PyYAML | MIT | 读取 publication.yaml |
| Pillow | HPND | 读取图片尺寸与 DPI |
| CSL 样式 | 各样式不同（常见 CC BY-SA 3.0） | 引文格式，见文件内 `rights` 字段 |
| Elsevier CAS 文档类 | LPPL-1.2 | `templates/styles/els-cas/`，随模板分发 |

本项目自身以 MIT 发布，见 `LICENSE`。
