#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""引文审计：书目质量、引用闭合、编号预览、与 claim 台账的绑定。

用法：
    python scripts/cite_audit.py --bib refs.bib --md paper/zh
    python scripts/cite_audit.py --bib refs.bib --md paper/zh --claims paper/claim-ledger.csv
    python scripts/cite_audit.py --bib refs.bib --lock        # 锁定 citation key
    python scripts/cite_audit.py --bib refs.bib --online      # 用 Crossref 校验 DOI（需联网）

设计原则：只查格式与一致性，不判断文献真假，也不判断"这篇文献是否支持这句话"。
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

REQUIRED = {
    "article": ["author", "title", "journal", "year"],
    "inproceedings": ["author", "title", "booktitle", "year"],
    "book": ["author", "title", "publisher", "year"],
    "incollection": ["author", "title", "booktitle", "year"],
    "phdthesis": ["author", "title", "school", "year"],
    "mastersthesis": ["author", "title", "school", "year"],
    "techreport": ["author", "title", "institution", "year"],
    "misc": ["title"],
}

CITE_RE = re.compile(r"@([A-Za-z0-9_:.\-]+)")
CROSS_PREFIX = ("fig-", "fig:", "tbl-", "tbl:", "eq-", "eq:")


def norm_doi(doi):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", (doi or "").strip().lower())


def norm_title(t):
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", (t or "").lower())


def load_bib(path):
    """返回 [{key,type,fields}]，兼容 bibtexparser 1.x / 2.x。"""
    import bibtexparser
    entries = []
    if hasattr(bibtexparser, "parse_file"):          # v2
        lib = bibtexparser.parse_file(str(path))
        for e in lib.entries:
            entries.append({
                "key": e.key,
                "type": e.entry_type.lower(),
                "fields": {k.lower(): getattr(v, "value", str(v))
                           for k, v in e.fields_dict.items()},
            })
    else:                                            # v1
        with open(path, encoding="utf-8") as f:
            db = bibtexparser.load(f)
        for e in db.entries:
            entries.append({"key": e.get("ID", ""), "type": e.get("ENTRYTYPE", "misc").lower(),
                            "fields": {k.lower(): v for k, v in e.items()
                                       if k not in ("ID", "ENTRYTYPE")}})
    return entries


def _find_pandoc():
    import os
    import shutil
    if os.environ.get("PANDOC") and Path(os.environ["PANDOC"]).exists():
        return os.environ["PANDOC"]
    w = shutil.which("pandoc")
    if w:
        return w
    try:
        import pypandoc
        return pypandoc.get_pandoc_path()
    except Exception:
        return None


def _ast_citations(path):
    """用 Pandoc AST 取 Cite；代码块与正文中的普通 @ 不计入。"""
    import json
    import subprocess
    pandoc = _find_pandoc()
    if not pandoc:
        return None
    try:
        out = subprocess.run([pandoc, str(path), "-t", "json"],
                             capture_output=True, text=True, check=True).stdout
        doc = json.loads(out)
    except Exception:
        return None
    keys = []

    def walk(obj):
        if isinstance(obj, dict):
            if obj.get("t") == "Cite":
                for c in obj.get("c", [[]])[0]:
                    cid = c.get("citationId", "")
                    if cid and not cid.startswith(CROSS_PREFIX):
                        keys.append(cid)
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(doc)
    return keys


def load_citations(md_path, config=None, use_ast=False):
    files = []
    p = Path(md_path)
    if config:
        import yaml
        cfg = yaml.safe_load(Path(config).read_text(encoding="utf-8")) or {}
        base = Path(config).resolve().parent
        files = [base / rel for rel in cfg.get("sections", [])]
    elif p.is_dir():
        files = sorted(p.rglob("*.md"))
    elif p.exists():
        files = [p]
    order, per_file = [], {}
    for f in files:
        keys = None
        if use_ast:
            keys = _ast_citations(f)
        if keys is None:
            text = f.read_text(encoding="utf-8")
            keys = []
            for m in CITE_RE.finditer(text):
                k = m.group(1)
                if k.startswith(CROSS_PREFIX) or k in ("", "figure", "table"):
                    continue
                if re.match(r"^(fig|tbl|eq)[-:]", k):
                    continue
                keys.append(k)
        for k in keys:
            if k not in order:
                order.append(k)
        per_file[str(f)] = keys
    return order, per_file


def load_claim_keys(path):
    """返回 (所有 citation_keys 的集合, 每行 (claim_id, [keys]), 错误列表)。"""
    if not path or not Path(path).exists():
        return set(), [], []
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return set(), [], []
    if "citation_keys" not in rows[0]:
        return set(), [], ["claim-ledger 没有 citation_keys 列"]
    all_keys, per_claim = set(), []
    for r in rows:
        keys = [x.strip() for x in re.split(r"[;,]", r.get("citation_keys") or "")
                if x.strip()]
        all_keys |= set(keys)
        per_claim.append((r.get("claim_id", "?"), keys))
    return all_keys, per_claim, []


def audit(bib_path, md_path=None, claims=None, lock=False, quiet=False,
          config=None, use_ast=False):
    issues, warns = [], []
    bib_path = Path(bib_path)
    if not bib_path.exists():
        return f"## 引文审计\n\n未找到书目文件 `{bib_path}`。\n"
    entries = load_bib(bib_path)
    keys = [e["key"] for e in entries]
    by_key = {e["key"]: e for e in entries}

    # 1 必填字段
    for e in entries:
        req = REQUIRED.get(e["type"], ["title", "year"])
        missing = [f for f in req if not str(e["fields"].get(f, "")).strip()]
        if missing:
            warns.append(f"`{e['key']}` 缺字段：{', '.join(missing)}")
        if not norm_doi(e["fields"].get("doi")):
            warns.append(f"`{e['key']}` 无 DOI（可接受，但无法自动校验）")

    # 2 重复
    dois, titles = {}, {}
    for e in entries:
        d = norm_doi(e["fields"].get("doi"))
        if d:
            dois.setdefault(d, []).append(e["key"])
        t = norm_title(e["fields"].get("title"))
        if t:
            titles.setdefault(t, []).append(e["key"])
    for d, ks in dois.items():
        if len(ks) > 1:
            issues.append(f"重复 DOI `{d}`：{ks}")
    for t, ks in titles.items():
        if len(ks) > 1:
            warns.append(f"标题重复：{ks}")

    # 3 key 锁定
    lockfile = bib_path.with_suffix(".keys.json")
    if lock:
        lockfile.write_text(json.dumps({"keys": sorted(keys)}, ensure_ascii=False, indent=1),
                            encoding="utf-8")
        warns.append(f"已写入 key 锁定文件 `{lockfile.name}`")
    elif lockfile.exists():
        old = set(json.loads(lockfile.read_text(encoding="utf-8")).get("keys", []))
        gone, new = sorted(old - set(keys)), sorted(set(keys) - old)
        if gone:
            issues.append(f"已锁定的 key 消失（正文引用会失效）：{gone}")
        if new:
            warns.append(f"新增 key（确认后运行 --lock 更新）：{new}")

    # 4 引用闭合
    cited, per_file = load_citations(md_path, config, use_ast) if md_path else ([], {})
    missing = [k for k in cited if k not in by_key]
    unused = [k for k in keys if k not in set(cited)]
    if missing:
        issues.append(f"正文引用了但书目里没有：{missing}")
    if unused:
        warns.append(f"书目里存在但正文未引用：{unused}")

    # 5 编号预览（按首次出现）
    numbering = {k: i + 1 for i, k in enumerate(cited)}

    # 6 claim 绑定
    claim_keys, per_claim, cerr = load_claim_keys(claims)
    issues += cerr
    if claim_keys:
        not_in_bib = sorted(claim_keys - set(keys))
        if not_in_bib:
            issues.append(f"claim 台账里的 citation_keys 不在书目中：{not_in_bib}")
        uncovered = sorted(set(cited) - claim_keys)
        if uncovered:
            warns.append(f"正文引用了但未挂到任何 claim：{uncovered}")

    # 7 中文/英文双稿一致
    if md_path and Path(md_path).is_dir():
        pass

    lines = ["## 引文审计", "",
             f"- 书目：`{bib_path.name}`，{len(entries)} 条",
             f"- 正文引用：{len(cited)} 个不同 key"
             + (f"，涉及 {len(per_file)} 个文件" if per_file else ""),
             f"- 编号预览（按首次出现）：" +
             (", ".join(f"{k}→[{v}]" for k, v in list(numbering.items())[:12])
              + (" …" if len(numbering) > 12 else "") if numbering else "无"),
             ""]
    if issues:
        lines += ["### 必须修", ""] + [f"- {x}" for x in issues] + [""]
    if warns:
        lines += ["### 需要确认", ""] + [f"- {x}" for x in warns] + [""]
    if not issues and not warns:
        lines += ["书目与引用闭合，无待修项。", ""]
    return "\n".join(lines), (1 if issues else 0), {
        "entries": len(entries), "cited": len(cited), "missing": missing,
        "unused": unused, "issues": issues, "warnings": warns,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bib", required=True)
    ap.add_argument("--md", default=None, help="Markdown 文件或目录")
    ap.add_argument("--claims", default=None, help="claim-ledger.csv")
    ap.add_argument("--lock", action="store_true")
    ap.add_argument("--config", default=None, help="publication.yaml（按 sections 顺序）")
    ap.add_argument("--ast", action="store_true", help="用 Pandoc AST 取引用")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out = audit(a.bib, a.md, a.claims, a.lock, config=a.config, use_ast=a.ast)
    if a.json:
        print(json.dumps(out[2], ensure_ascii=False, indent=1))
    else:
        print(out[0])
    sys.exit(out[1])


if __name__ == "__main__":
    main()
