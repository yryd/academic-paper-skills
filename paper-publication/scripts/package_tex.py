#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 LaTeX 产物打成可直接上传 Overleaf 的 zip。"""
import argparse
import re
import shutil
import sys
import zipfile
from pathlib import Path

import yaml


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("-o", "--output", default=None)
    a = ap.parse_args()
    root = Path(a.root).resolve()
    cfg = yaml.safe_load((root / "publication.yaml").read_text(encoding="utf-8")) or {}
    build = root / cfg.get("build_dir", "build")
    tex = build / "manuscript.tex"
    if not tex.exists():
        sys.exit(f"未找到 {tex}；先运行 build.py 生成 .tex")
    out = Path(a.output) if a.output else build / "cas-project.zip"

    style_dir = (root / cfg["latex_template"]).parent if cfg.get("latex_template") else None
    assets = []
    if style_dir:
        assets += sorted(p for p in style_dir.iterdir()
                         if p.suffix in (".cls", ".sty", ".bst"))
    body = tex.read_text(encoding="utf-8")
    figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body)
    fig_paths = []
    for rel in figs:
        p = (root / rel)
        if p.exists():
            fig_paths.append((p, Path(p.name)))
    bib = root / cfg.get("bibliography", "references.bib")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(tex, "manuscript.tex")
        if bib.exists():
            z.write(bib, "references.bib")
        for p in assets:
            z.write(p, p.name)
        for src, name in fig_paths:
            z.write(src, "figures/" + name.name)
    print(f"{out}  ({out.stat().st_size // 1024} KB)")
    for n in zipfile.ZipFile(out).namelist():
        print("  " + n)


if __name__ == "__main__":
    main()
