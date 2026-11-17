#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""旧稿转换：docx → Markdown，解析文末参考文献，把编号引用换成 [@key]。

子命令：
    legacy.py docx2md old.docx -o manuscript.md
    legacy.py refs manuscript.md -o refs.json
    legacy.py convert manuscript.md --refs refs.json --bib references.bib -o cited.md
    legacy.py run old.docx --bib references.bib -o manuscript.md   # 串起来

原则：宁可留下未匹配的标记，也不猜。未匹配项会列在输出里，交给人工。
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

REF_HEAD = re.compile(r"^\s{0,3}#{1,6}\s*(参考文献|参考资料|References|Bibliography)\s*$", re.I)
ENTRY = re.compile(r"^\s*(?:\\\((\d+)\\\)|\[(\d+)\]|(\d+)[.)、])\s*(.+)$")
DOI = re.compile(r"10\.\d{4,9}/[^\s\"<>]+")
YEAR = re.compile(r"\b(19|20)\d{2}\b")


def find_pandoc():
    import os, shutil
    env = os.environ.get("PANDOC")
    if env and Path(env).exists():
        return env
    w = shutil.which("pandoc")
    if w:
        return w
    try:
        import pypandoc
        return pypandoc.get_pandoc_path()
    except Exception:
        return None


def docx2md(src, out):
    pandoc = find_pandoc()
    if not pandoc:
        sys.exit("需要 pandoc（pip install --user pypandoc-binary）")
    r = subprocess.run([pandoc, str(src), "-t", "gfm", "--wrap=none",
                        "--extract-media=.", "-o", str(out)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr)
    print(f"→ {out}")
    return out


def split_refs(md_text):
    """返回 (正文, 参考文献条目列表)。"""
    lines = md_text.splitlines()
    head = None
    for i, l in enumerate(lines):
        if REF_HEAD.match(l):
            head = i
            break
    if head is None:
        return md_text, []
    body = "\n".join(lines[:head])
    entries, cur = [], None
    for l in lines[head + 1:]:
        m = ENTRY.match(l)
        if m:
            if cur:
                entries.append(cur.strip())
            cur = m.group(4)
        elif l.strip() and cur is not None:
            cur += " " + l.strip()
    if cur:
        entries.append(cur.strip())
    return body, entries


def parse_refs(md_path, out_json):
    text = Path(md_path).read_text(encoding="utf-8")
    _body, entries = split_refs(text)
    if not entries:
        sys.exit("没有找到参考文献列表（需要 '## 参考文献' 或 '## References' 标题）")
    parsed = []
    for i, e in enumerate(entries, 1):
        doi = DOI.search(e)
        year = YEAR.search(e)
        parsed.append({
            "index": i,
            "raw": e,
            "doi": doi.group(0).rstrip(".,;") if doi else "",
            "year": year.group(0) if year else "",
            "text": e,
        })
    Path(out_json).write_text(json.dumps(parsed, ensure_ascii=False, indent=1),
                              encoding="utf-8")
    print(f"→ {out_json}（{len(parsed)} 条）")
    return parsed


def norm(s):
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", (s or "").lower())


def load_bib(path):
    import bibtexparser
    out = {}
    if hasattr(bibtexparser, "parse_file"):
        lib = bibtexparser.parse_file(str(path))
        for e in lib.entries:
            f = {k.lower(): getattr(v, "value", str(v)) for k, v in e.fields_dict.items()}
            out[e.key] = f
    else:
        with open(path, encoding="utf-8") as fh:
            for e in bibtexparser.load(fh).entries:
                out[e.get("ID")] = {k.lower(): v for k, v in e.items()}
    return out


def match_refs(parsed, bib):
    """DOI 优先，其次整体文本相似度。返回 {index: key or None}。"""
    by_doi = {}
    for k, f in bib.items():
        d = re.sub(r"^(https?://(dx\.)?doi\.org/)", "", (f.get("doi", "") or "").lower())
        if d:
            by_doi[d.rstrip(".,;")] = k
    mapping, scores = {}, {}
    for r in parsed:
        key = None
        if r["doi"]:
            key = by_doi.get(r["doi"].lower())
        if not key:
            target = norm(r["text"])
            best, best_k = 0.0, None
            for k, f in bib.items():
                cand = norm(" ".join(str(f.get(x, "")) for x in ("author", "title", "year")))
                s = difflib.SequenceMatcher(None, target, cand).ratio()
                if s > best:
                    best, best_k = s, k
            if best >= 0.55:
                key, scores[r["index"]] = best_k, round(best, 2)
        mapping[r["index"]] = key
    return mapping, scores


def expand(nums):
    out = []
    for part in nums.split(","):
        part = part.strip()
        m = re.match(r"^(\d+)\s*[-–—]\s*(\d+)$", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            out.extend(str(i) for i in range(a, b + 1))
        elif part.isdigit():
            out.append(part)
    return out


def convert(md_path, refs_json, bib_path, out_path):
    text = Path(md_path).read_text(encoding="utf-8")
    body, _entries = split_refs(text)
    parsed = json.loads(Path(refs_json).read_text(encoding="utf-8"))
    bib = load_bib(bib_path)
    mapping, scores = match_refs(parsed, bib)

    def repl(m):
        nums = m.group(1) or m.group(2)
        keys = [mapping.get(int(n)) for n in expand(nums)]
        if not keys or any(k is None for k in keys):
            return m.group(0)          # 有未匹配项：原样保留
        return "[@" + "; @".join(keys) + "]"

    # 优先用 pandoc 生成的锚点：#ref-<key>
    def repl_sup_block(m):
        keys = re.findall(r"\(#ref-([^)]+)\)", m.group(1))
        return "[@" + "; @".join(keys) + "]" if keys else m.group(0)

    body = re.sub(r"<sup>(.*?)</sup>", repl_sup_block, body, flags=re.S)
    body = re.sub(r"\[\s*<sup>[^<]*</sup>\s*\]\(#ref-([^)]+)\)",
                  lambda m: "[@" + m.group(1) + "]", body)

    # 无锚点时退回编号：上标 ^1,2^ 与方括号 [1,2]，排除链接 [1](...)
    body = re.sub(r"\^([\d,\s\-–—]+)\^", repl, body)
    body = re.sub(r"\[(\d[\d,\s\-–—]*)\](?!\()", repl, body)

    unmatched = [i for i, k in mapping.items() if not k]
    Path(out_path).write_text(body, encoding="utf-8")
    print(f"→ {out_path}")
    print(f"匹配 {len(mapping)-len(unmatched)}/{len(mapping)} 条")
    for i in unmatched:
        print(f"  未匹配 [{i}]: {parsed[i-1]['text'][:80]}")
    for i, s in sorted(scores.items()):
        print(f"  模糊匹配 [{i}] -> {mapping[i]} (相似度 {s})")
    return len(unmatched)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("docx2md")
    p1.add_argument("docx"); p1.add_argument("-o", "--out", required=True)

    p2 = sub.add_parser("refs")
    p2.add_argument("md"); p2.add_argument("-o", "--out", default="refs.json")

    p3 = sub.add_parser("convert")
    p3.add_argument("md"); p3.add_argument("--refs", required=True)
    p3.add_argument("--bib", required=True); p3.add_argument("-o", "--out", required=True)

    p4 = sub.add_parser("run")
    p4.add_argument("docx"); p4.add_argument("--bib", required=True)
    p4.add_argument("-o", "--out", default="manuscript.md")

    a = ap.parse_args()
    if a.cmd == "docx2md":
        docx2md(a.docx, a.out)
    elif a.cmd == "refs":
        parse_refs(a.md, a.out)
    elif a.cmd == "convert":
        sys.exit(1 if convert(a.md, a.refs, a.bib, a.out) else 0)
    elif a.cmd == "run":
        tmp = Path(a.out).with_suffix(".raw.md")
        docx2md(a.docx, tmp)
        parse_refs(tmp, "refs.json")
        convert(tmp, "refs.json", a.bib, a.out)


if __name__ == "__main__":
    main()
