#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Number traceability for manuscript drafts.

Mode 1 (default): every number in the draft should be findable in the project's
data files. Hits found only in long series files (g(r), MSD, ...) are reported
as *weak*: such files hold so many values that almost anything matches, so a
weak hit needs a manual look. Untraced numbers are printed for the author.

    check_numbers.py paper/zh/results.md --data results --data paper/numbers.csv

Mode 2 (--compare): number parity between two drafts (e.g. Chinese and English).

    check_numbers.py --compare paper/zh/results.md paper/en/results.md

Stdlib only. Python 3.8+.
"""
import argparse
import os
import re
import sys

NUM_RE = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
EXT = {".csv", ".tsv", ".txt", ".dat", ".json", ".md", ".log"}


def numbers_in_text(path, strict=False):
    """Return list of (value, line_no, context, literal)."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        in_code = False
        for ln, line in enumerate(f, 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in NUM_RE.finditer(line):
                s = m.group(0)
                try:
                    v = float(s)
                except ValueError:
                    continue
                if s.isdigit() and 1900 <= int(s) <= 2100:          # years
                    continue
                if re.search(r"\[" + re.escape(s) + r"\]", line):   # [12] refs
                    continue
                prev = line[m.start() - 1] if m.start() else ""
                if (prev in "=:" and m.start() >= 2
                        and line[m.start() - 2].isalnum()):            # EO:Li=8, pH=7
                    continue
                nxt = line[m.end():m.end() + 1]
                prefix = line[max(0, m.start() - 3):m.start()]
                if (prev in "见第图表式" or nxt in "节章图表"
                        or any(ch in prefix for ch in "见第图表式")):   # 见 5.3 / 第 3 节 / 图 4
                    continue
                if not strict and re.fullmatch(r"[-+]?1e[-+]?\d+", s):
                    continue                                         # unit scale
                ctx = line.strip()
                if len(ctx) > 90:
                    i = max(0, m.start() - 40)
                    ctx = ("…" if i else "") + line[i:i + 90].strip() + "…"
                out.append((v, ln, ctx, s))
    return out


def pool_from_data(paths, dense_rows=200, dense_vals=150, exclude=()):
    """Return list of (value, source_file, dense_flag)."""
    pool = []
    for p in paths:
        if os.path.isfile(p):
            files = [p]
        else:
            files = []
            for root, _dirs, names in os.walk(p):
                for n in names:
                    if os.path.splitext(n)[1].lower() in EXT:
                        files.append(os.path.join(root, n))
        for fp in files:
            if os.path.abspath(fp) in exclude:
                continue
            low = os.path.basename(fp).lower()
            if low.startswith("manuscript") and low.endswith(".md"):
                continue
            if os.sep + "build" + os.sep in fp:
                continue
            try:
                with open(fp, encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
            except OSError:
                continue
            vals = []
            for line in lines:
                for m in NUM_RE.finditer(line):
                    try:
                        vals.append(float(m.group(0)))
                    except ValueError:
                        pass
            dense = len(lines) >= dense_rows and len(vals) >= dense_vals
            pool.extend((v, os.path.basename(fp), dense) for v in vals)
    return pool


def traced(v, pool, tol):
    """Return ('strong'|'weak'|None, source)."""
    weak_src = None
    for p, src, dense in pool:
        if p == 0:
            ok = (v == 0)
        else:
            ok = abs(v - p) <= tol * max(abs(p), 1e-12)
        if ok:
            if not dense:
                return "strong", src
            weak_src = weak_src or src
    return ("weak", weak_src) if weak_src else (None, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", nargs="*")
    ap.add_argument("--data", action="append", default=[])
    ap.add_argument("--compare", nargs=2, metavar=("A", "B"))
    ap.add_argument("--tol", type=float, default=0.01)
    ap.add_argument("--allow", default="", help="comma list of values to always allow")
    ap.add_argument("--strict-numbers", dest="strict_numbers", action="store_true",
                    help="also trace pure powers of ten (1e-12 etc.)")
    ap.add_argument("--fail-on-weak", dest="fail_on_weak", action="store_true",
                    help="exit 1 when any number matches only a long series file")
    ap.add_argument("--ignore-weak", dest="ignore_weak", action="store_true",
                    help="do not print hits found only in dense series files")
    ap.add_argument("--one-way", dest="one_way", action="store_true",
                    help="only require A's numbers to appear in B (e.g. abstract vs body)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.compare:
        def collect(p):
            """A file, or every .md file directly inside a directory."""
            if os.path.isdir(p):
                out = set()
                for n in sorted(os.listdir(p)):
                    if n.lower().endswith(".md"):
                        out |= {x[3] for x in numbers_in_text(os.path.join(p, n))}
                return out
            return {x[3] for x in numbers_in_text(p)}

        A, B = a.compare
        na, nb = collect(A), collect(B)
        only_a, only_b = sorted(na - nb), sorted(nb - na)
        print(f"{A}: {len(na)} distinct numbers; {B}: {len(nb)}")
        def show(label, items):
            if not items:
                return
            print(f"\n{label} ({len(items)}):")
            for x in items[:60]:
                print("  " + x)
            if len(items) > 60:
                print(f"  … and {len(items)-60} more")

        show("only in A (missing from B)", only_a)
        if not a.one_way:
            show("only in B (added on the other side)", only_b)
        if not only_a and (a.one_way or not only_b):
            print("\nnumeric parity OK" + (" (A ⊆ B)" if a.one_way else ""))
        sys.exit(1 if (only_a or (only_b and not a.one_way)) else 0)

    if not a.draft:
        ap.error("need one or more draft paths, or --compare A B")
    if not a.data:
        ap.error("need at least one --data path in traceability mode")

    allow = {float(x) for x in a.allow.split(",") if x.strip()}
    drafts = {os.path.abspath(f) for f in a.draft}
    data_paths = [d for d in a.data
                  if not (os.path.isfile(d) and os.path.abspath(d) in drafts)]
    pool = pool_from_data(data_paths, exclude=drafts)
    if not pool:
        print("ERROR: no numeric values found in --data paths", file=sys.stderr)
        sys.exit(2)

    all_bad, all_weak, total = [], [], 0
    for d in a.draft:
        nums = numbers_in_text(d, strict=a.strict_numbers)
        total += len(nums)
        bad, weak = [], []
        for v, ln, ctx, raw in nums:
            if v in allow:
                continue
            kind, src = traced(v, pool, a.tol)
            if kind is None:
                bad.append((d, ln, raw, ctx))
            elif kind == "weak":
                weak.append((d, ln, raw, ctx, src))
        all_bad += bad
        all_weak += weak
        if not a.json:
            print(f"{d}: {len(nums)} numbers, untraced {len(bad)}, weak {len(weak)}")
            if weak and not a.ignore_weak:
                for _d, ln, raw, ctx, src in weak[:8]:
                    print(f"  weak L{ln}: {raw}  <- {src}   | {ctx}")
                if len(weak) > 8:
                    print(f"  … and {len(weak)-8} more weak")
            for _d, ln, raw, ctx in bad:
                print(f"  UNTRACED L{ln}: {raw}   | {ctx}")

    if a.json:
        import json
        print(json.dumps({
            "drafts": list(a.draft), "numbers": total, "pool": len(pool),
            "untraced": [{"file": f, "line": l, "value": r, "context": c}
                         for f, l, r, c in all_bad],
            "weak": [{"file": f, "line": l, "value": r, "context": c, "source": s}
                     for f, l, r, c, s in all_weak]}, ensure_ascii=False, indent=1))
    else:
        print(f"\ntotal: {total} numbers, pool {len(pool)} values, "
              f"untraced {len(all_bad)}, weak {len(all_weak)}")
        if all_bad:
            print("Every untraced number must be confirmed against a data file, "
                  "rewritten with the correct value, or deleted.")
        elif not all_weak:
            print("all numbers traced")
    sys.exit(1 if (all_bad or (all_weak and a.fail_on_weak)) else 0)



if __name__ == "__main__":
    main()
