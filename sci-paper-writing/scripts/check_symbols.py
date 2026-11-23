#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""符号与上下标检查：重复上标、单位指数、离子电荷、混合写法。

只报告位置与候选，不自动替换。
"""
import argparse
import glob
import re
import sys

SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
RULES = [
    ("S1", "error", rf"([{SUP}])\1",
     "重复上标（如 R²²）：检查是否多打了一次指数"),
    ("S2", "error", r"(?<![\w])(?:cm|mm|nm|kg|min|mol|mL|mM|m|s|h|g|L|K|Pa|eV|bar|M)([23])(?=[/\s,;)，。；、）]|$)",
     "单位指数未上标（如 m2/s）：改为 m²/s 或 $m^2$"),
    ("S3", "error", r"(?<![\w])(?:s|min|h)-1(?![\w])",
     "时间单位负一次方未上标（如 s-1）：改为 s⁻¹"),
    ("S4", "error", r"(?<![\w^×])10-?[1-9](?![\d{])",
     "10 的幂未用数学式（如 10-3）：改为 $10^{-3}$"),
    ("S5", "error", r"\b(?:Li|Na|K|Mg|Ca|Fe|Cu|Zn|Al)(?:\d?)\+(?![\w])",
     "离子电荷未上标（如 Li+）：改为 Li⁺ 或 $Li^+$"),
    ("S6", "error", r"\b(?:Cl|Br|I|OH|NH4|TFSI|PF6|BF4)-(?![\w])",
     "阴离子电荷未上标（如 TFSI-）：改为 TFSI⁻"),
    ("S7", "warn", r"×10\^[-\d]",
     "×10^ 建议改为 $\\times10^{-3}$ 形式"),
    ("S8", "warn", r"(?<![\w])oC(?![\w])|\+/-|(?<![\w])~(?=\d)",
     "度号/正负号/约等号不规范：用 °C、±、≈"),
]

MATH_RE = re.compile(r"\$[^$\n]*\$")
CODE_RE = re.compile(r"`[^`\n]*`")
FENCE_RE = re.compile(r"```.*?```", re.S)


def mask(text):
    """把公式与代码替换为等长空格，保留行号。"""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    text = FENCE_RE.sub(blank, text)
    text = CODE_RE.sub(blank, text)
    text = MATH_RE.sub(blank, text)
    return text


def scan(path, lang="zh"):
    raw = open(path, encoding="utf-8").read()
    text = mask(raw)
    findings = []
    for code, level, pat, msg in RULES:
        for m in re.finditer(pat, text):
            line = text.count("\n", 0, m.start()) + 1
            findings.append((line, code, level, m.group(0), msg))
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--lang", default="zh", choices=["zh", "en"])
    a = ap.parse_args()

    paths = []
    for pattern in a.files:
        paths.extend(sorted(glob.glob(pattern)) or [pattern])

    errors = warns = 0
    for path in paths:
        try:
            findings = scan(path, a.lang)
        except OSError as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            continue
        if not findings:
            print(f"{path}: clean")
            continue
        print(f"\n{path}")
        for line, code, level, token, msg in sorted(findings):
            print(f"  L{line}: [{code}] {level}  {token!r}  {msg}")
            if level == "error":
                errors += 1
            else:
                warns += 1
    print(f"\ntotals: error={errors} warn={warns}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
