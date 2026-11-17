#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inventory a research project directory for paper writing (S0 step 1).

Classifies files by probable role and prints a compact map, so the agent reads
the right files first instead of opening 200 at once.

    inventory.py <project-root> [--max-depth 3] [--json]

Read-only. Stdlib only. Python 3.8+.
"""
import argparse
import json
import os
import sys

ROLE_RULES = [
    ("figure", {".png", ".jpg", ".jpeg", ".svg", ".pdf", ".tif", ".tiff", ".eps"}),
    ("data", {".csv", ".tsv", ".dat", ".json", ".h5", ".hdf5", ".npz", ".npy",
              ".xvg", ".xyz", ".lammpstrj", ".dcd", ".xtc", ".trr"}),
    ("code", {".py", ".sh", ".bash", ".m", ".r", ".R", ".jl", ".c", ".cpp",
              ".f90", ".f", ".ipynb", ".pl"}),
    ("input", {".in", ".lmp", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".namd", ".mdp"}),
    ("note", {".md", ".txt", ".org", ".rst", ".docx", ".tex"}),
    ("archive", {".zip", ".tar", ".gz", ".7z", ".tgz"}),
]
ROLE_BY_NAME = [
    ("note", ("note", "notes", "记录", "笔记", "设想", "idea", "todo", "思考", "log")),
    ("conclusion", ("conclusion", "结论", "总结", "summary.md")),
    ("draft", ("draft", "manuscript", "草稿", "投稿", "paper", "submission")),
    ("data", ("result", "results", "data", "output", "结果", "analys")),
    ("figure", ("fig", "figure", "plot", "图")),
]

FIG_EXT = {".png", ".jpg", ".jpeg", ".svg", ".pdf", ".tif", ".tiff", ".eps"}
INPUT_EXT = {".in", ".lmp", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".namd",
             ".mdp", ".production", ".lammps"}
DATA_EXT = {".csv", ".tsv", ".dat", ".json", ".h5", ".hdf5", ".npz", ".npy",
            ".xvg", ".xyz", ".lammpstrj", ".dcd", ".xtc", ".trr", ".out"}
NOTE_EXT = {".md", ".txt", ".org", ".rst", ".docx", ".tex", ".rtf"}
ARCHIVE_EXT = {".zip", ".tar", ".gz", ".7z", ".tgz"}

SKIP_DIRS = {".git", ".svn", "__pycache__", "node_modules", ".ipynb_checkpoints",
             ".venv", "venv", "env", ".mypy_cache", ".pytest_cache", ".Rproj.user"}


def classify(path, is_dir):
    """Extension decides the coarse role; the file name only refines ambiguous ones.

    Order matters: a name-based rule must never override a unambiguous extension,
    otherwise `_build_data.py` (contains "data") is mistaken for a dataset and the
    actual input scripts are missed.
    """
    if is_dir:
        return "dir"
    base = os.path.basename(path)
    low = base.lower()
    ext = os.path.splitext(base)[1].lower()

    for role, exts in ROLE_RULES:
        if role == "code" and ext in exts:
            return "code"
    if ext in INPUT_EXT or low.startswith("in.") or low.endswith(".lammps"):
        return "input"
    if ext in FIG_EXT:
        return "figure"
    if ext in DATA_EXT:
        if any(k in low for k in ("fig", "plot")):
            return "figure"
        return "data"
    if ext in NOTE_EXT:
        if any(k in low for k in ("conclusion", "结论", "总结")):
            return "conclusion"
        if any(k in low for k in ("draft", "manuscript", "草稿", "投稿", "submission")):
            return "draft"
        return "note"
    if ext in ARCHIVE_EXT:
        return "archive"
    if low.startswith("data."):
        return "data"
    for role, names in ROLE_BY_NAME:
        if any(n in low for n in names):
            return "input" if role == "input" else role
    return "other"


def walk(root, max_depth):
    out = []
    root = os.path.abspath(root)
    for cur, dirs, files in os.walk(root):
        rel = os.path.relpath(cur, root)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        if depth > max_depth:
            dirs[:] = []
            continue
        for f in sorted(files):
            p = os.path.join(cur, f)
            try:
                size = os.path.getsize(p)
                mtime = int(os.path.getmtime(p))
            except OSError:
                size, mtime = -1, 0
            out.append({
                "path": os.path.relpath(p, root).replace(os.sep, "/"),
                "role": classify(f, False),
                "size": size,
                "mtime": mtime,
            })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--max-depth", type=int, default=4)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()

    if not os.path.isdir(a.root):
        print(f"not a directory: {a.root}", file=sys.stderr)
        sys.exit(2)

    files = walk(a.root, a.max_depth)
    roles = {}
    for f in files:
        roles.setdefault(f["role"], []).append(f)

    total = sum(max(0, f["size"]) for f in files)
    summary = {r: {"count": len(v), "bytes": sum(max(0, x["size"]) for x in v)}
               for r, v in sorted(roles.items())}

    if a.json:
        print(json.dumps({"root": a.root, "files": files, "summary": summary},
                         ensure_ascii=False, indent=1))
        return

    print(f"# {os.path.abspath(a.root)}")
    print(f"{len(files)} files, {total/1e6:.1f} MB\n")
    print("| role | files | size | hint |")
    print("|---|---|---|---|")
    hints = {
        "input": "先读：决定了实际做了什么",
        "note": "先读：作者的判断、假设、遗留问题",
        "conclusion": "先读：作者认定的结论",
        "code": "只读入口与参数，不读实现细节",
        "data": "用列名与量级代替全读",
        "figure": "逐张做图-数据-脚本三角核对",
        "draft": "已有表达与术语习惯",
        "archive": "解压后再判断",
        "other": "按需",
        "dir": "",
    }
    for r, s in summary.items():
        print(f"| {r} | {s['count']} | {s['bytes']/1e6:.2f} MB | {hints.get(r,'')} |")

    for r in ("input", "conclusion", "note"):
        if r in roles:
            print(f"\n## {r}（建议先读）")
            for f in sorted(roles[r], key=lambda x: -x["mtime"])[:a.top]:
                print(f"  {f['path']}  ({f['size']/1024:.0f} KB)")

    big = sorted(files, key=lambda x: -x["size"])[:8]
    print("\n## 最大的 8 个文件（通常不必读，只确认是什么）")
    for f in big:
        if f["size"] > 200_000:
            print(f"  {f['path']}  ({f['size']/1e6:.1f} MB, {f['role']})")

    print("\n下一步：按 references/02-research-dossier.md 的三遍读法建档；"
          "图表先做三角核对，不要先读结论。")


if __name__ == "__main__":
    main()
