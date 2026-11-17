# 旧稿改造：Word → Markdown → 可编译稿

## 0 适用场景

你手上已经有一份 Word 稿（自己写的、合作者给的、期刊模板里填的），文末有参考文献列表，正文用 `[1]` 或上标编号。目标不是把 Word 当源，而是**一次性提取出 Markdown，之后以 Markdown 为源**。

## 1 一条命令跑完

```bash
python scripts/legacy.py run old.docx --bib references.bib -o manuscript.md
```

它依次做：

1. `docx2md`：pandoc 把 docx 转 gfm，图片导出到 `./media/`；
2. `refs`：找"参考文献/References"标题，按 `[1]`/`1.`/`\(1\)` 切分，抽取 DOI 与年份；
3. `convert`：把文末列表与 `references.bib` 匹配（DOI 优先，其次全文相似度），把正文的编号引用换成 `[@key]`。

## 2 分步与检查

```bash
python scripts/legacy.py docx2md old.docx -o raw.md
python scripts/legacy.py refs raw.md -o refs.json
python scripts/legacy.py convert raw.md --refs refs.json --bib references.bib -o cited.md
```

看 `convert` 的输出：

```
匹配 10/10 条
  未匹配 [7]: Author, Title, Journal 2019, 12, 34.
  模糊匹配 [3] -> chen2026ion (相似度 0.63)
```

- **未匹配**：该编号在正文里保留原样，需要人工补 bib 或指出是哪条。
- **模糊匹配**：相似度 0.55–0.75 的要人工确认，别直接信。
- **多引用**：`^1,2^` / `[1,2]` / 上标块会被合并成 `[@a; @b]`。

## 3 匹配规则

1. **DOI 精确匹配**（最可靠）；
2. 全文相似度：把解析出的条目文本与 bib 的 `author+title+year` 归一化后比；
3. 阈值 0.55，低于则留空。

不做作者-年份硬匹配：同名同年的概率不低，错了很难发现。

## 4 转换后的清理

- 删除正文里残留的"参考文献"标题与列表（脚本只输出标题之前的部分）；
- 检查 `media/` 里的图片路径，必要时移到 `figures/` 并改成 `![图注](figures/x.png){#fig-x}`；
- 检查表格：pandoc 转出的 gfm 表格常丢表注，需要补 `: 表注 {#tbl-x}`；
- 公式：Word 公式转成 OMML 后，pandoc 一般能转回 LaTeX；复杂公式可能变成图片，需要重打。

## 5 做不到的事

- **不保证无损**：分栏、页眉页脚、Word 域、修订记录、内容控件都会丢。
- **不恢复图表编号**：旧稿里的"图 3"是文字，不会自动变成 `{#fig-x}`。
- **不判断文献真伪**：只做匹配。
- **不处理 EndNote/Zotero 域**：如果旧稿的引用是 Word 域，pandoc 只能拿到渲染后的文字（编号），仍然按编号处理。

## 6 什么时候不要用

- 旧稿结构混乱（标题层级没设、表格是图片）：先手工整理，或直接重写；
- 目标期刊要求 Word 原生动态引文（Zotero 插件那类）：本流程不提供，需转 Word 原生方案。

## 7 与 `edit-paper` 的关系

本流程吸收了 `edit-paper` 的三个思路（docx→md、文末列表解析、上标替换），但：

- 不依赖 Google Scholar API（原脚本用 serper，需要付费 key，且要联网抓取）；
- 匹配按 DOI/相似度，不按编号映射（编号一插就失效）；
- 解析器改为"能匹配就匹配，匹配不了留原样"，不猜。
