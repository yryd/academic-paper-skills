# 示例：LAMMPS 作业性能预测（中文稿）

这是一篇完整中文论文的**输出示例**，用于展示 `sci-paper-writing` + `paper-publication` 的端到端结果。作者信息从略；原始模拟数据不在本仓库中。

## 内容

- `example-manuscript.docx`：编译成品（A4、宋体/Times、三线表、图注、OMML 公式、GB/T 7714 参考文献）
- `zh/*.md`：源稿（摘要、引言、方法、结果、讨论、结论、参考文献）
- `figures/`：6 张图（400 dpi）、`plotstyle.py` 与 `fig_data.csv`
- `references.bib`：24 条文献，均含 DOI
- `claim-ledger.csv` / `evidence-registry.csv`：主张—证据—引用绑定
- `audit.md`：编译与验收报告

## 重新编译

```bash
pip install --user pypandoc-binary python-docx bibtexparser PyYAML Pillow
python <skill>/scripts/build.py --root .
```

## 重新生成图

```bash
python figures/make_figures.py
```

绘图样式由 `figures/plotstyle.py` 提供（SciencePlots + 中文衬线字体）。图的数据来自 `fig_data.csv`；原始样本与作业日志不在本仓库，脚本中的数据加载部分需自备数据才能重跑。
