# 示例：LAMMPS 作业性能预测（中文稿）

这是一篇完整中文论文的**输出示例**，用于展示 `sci-paper-writing` + `paper-publication` 的端到端结果。作者信息已隐去；原始模拟数据不在本仓库中。

## 内容

- `example-manuscript.docx`：编译成品（A4、宋体/Times、三线表、图注、OMML 公式、GB/T 7714 参考文献）
- `zh/*.md`：源稿（摘要、引言、方法、结果、讨论、结论、参考文献）
- `figures/`：6 张图（mdanal 风格，400 dpi）与 `fig_data.csv`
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
export MDANAL_SRC=/path/to/mdanal/src
python figures/make_figures.py
```

图的数据来自 `fig_data.csv`；原始 `samples.jsonl` 与作业日志不在本仓库，故脚本中的数据加载部分需自备数据才能重跑。
