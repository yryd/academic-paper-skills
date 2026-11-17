#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 paper/ 下的 Markdown 编译成 docx / LaTeX。

用法：
    python scripts/build.py                     # 在含 publication.yaml 的目录运行
    python scripts/build.py --init              # 生成 publication.yaml 与 reference.docx
    python scripts/build.py --docx-only
    python scripts/build.py --tex
    python scripts/build.py --check             # 只跑审计，不编译

依赖：pandoc 3.1+（PATH 或 PANDOC 环境变量，或 pypandoc-binary）。
"""
import argparse
import re
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent

DEFAULT_CONFIG = """\
# publication.yaml — 编译配置
title: "论文标题"
author: ["作者"]
lang: zh                 # zh | en
crossref_lang: zh        # 图/表/式 用中文还是英文标签
bibliography: references.bib
csl: styles/acs.csl
reference_doc: styles/reference.docx
sections:                # 按最终稿顺序拼接
  - paper/zh/04-introduction.md
  - paper/zh/01-methods.md
  - paper/zh/02-results.md
  - paper/zh/03-discussion.md
  - paper/zh/05-abstract-title.md
number_sections: true
dpi: 300
outputs: [docx]
"""


def find_pandoc():
    env = os.environ.get("PANDOC")
    if env and Path(env).exists():
        return env
    w = shutil.which("pandoc")
    if w:
        return w
    try:
        import pypandoc
        p = pypandoc.get_pandoc_path()
        if Path(p).exists():
            return p
    except Exception:
        pass
    return None


LABEL_DEF = re.compile(r"\{#((?:fig|tbl|eq)-[A-Za-z0-9_-]+)")
LABEL_REF = re.compile(r"@((?:fig|tbl|eq)-[A-Za-z0-9_-]+)")


def check_labels(text):
    """返回 (重复定义, 未定义引用)。标签只允许 fig-/tbl-/eq- 前缀。"""
    defs = LABEL_DEF.findall(text)
    seen, dup = set(), []
    for d in defs:
        if d in seen:
            dup.append(d)
        seen.add(d)
    refs = set(LABEL_REF.findall(text))
    return sorted(set(dup)), sorted(refs - seen)


def pandoc_version(pandoc):
    out = subprocess.run([pandoc, "--version"], capture_output=True, text=True).stdout
    m = re.search(r"pandoc(?:\.exe)?\s+(\d+)\.(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        sys.exit("需要 PyYAML：pip install --user PyYAML")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def init_project(root):
    cfg = root / "publication.yaml"
    if not cfg.exists():
        cfg.write_text(DEFAULT_CONFIG, encoding="utf-8")
        print(f"created {cfg}")
    styles = root / "styles"
    styles.mkdir(exist_ok=True)
    ref = styles / "reference.docx"
    if not ref.exists():
        base = root / "build" / "_base.docx"
        base.parent.mkdir(exist_ok=True)
        pandoc = find_pandoc()
        if not pandoc:
            print("未找到 pandoc，跳过 reference.docx 生成")
        else:
            data = subprocess.run([pandoc, "--print-default-data-file", "reference.docx"],
                                  capture_output=True, check=True).stdout
            if not data:
                sys.exit("无法从 pandoc 取出默认 reference.docx")
            base.write_bytes(data)
            subprocess.run([sys.executable, str(HERE / "make_reference_docx.py"),
                            str(base), str(ref)], check=True)
    for name in ("acs.csl",):
        src = SKILL / "templates" / "styles" / name
        dst = styles / name
        if src.exists() and not dst.exists():
            shutil.copy(src, dst)
            print(f"copied styles/{name}")
    print("下一步：编辑 publication.yaml 的 sections，然后运行 python scripts/build.py")


def build_front_matter(cfg):
    def y(v):
        if isinstance(v, list):
            return "[" + ", ".join('"%s"' % x for x in v) + "]"
        return '"%s"' % str(v).replace('"', '\\"')

    lines = ["---", f"title: {y(cfg['title'])}"]
    if cfg.get("subtitle"):
        lines.append(f"subtitle: {y(cfg['subtitle'])}")
    lines.append(f"author: {y(cfg.get('author', ['']))}")
    lines.append(f"lang: {cfg.get('lang', 'zh')}")
    if cfg.get("bibliography"):
        lines.append(f"bibliography: {cfg['bibliography']}")
    if cfg.get("csl"):
        lines.append(f"csl: {cfg['csl']}")
    for key in ("shorttitle", "shortauthors", "affiliation", "keywords"):
        if cfg.get(key):
            lines.append(f"{key}: {y(cfg[key])}")
    if cfg.get("latex_cite_method", "citeproc") == "natbib":
        lines.append("natbib: true")
    lines += ["link-citations: true", f"crossref-lang: {cfg.get('crossref_lang', 'zh')}",
              "---", ""]
    return "\n".join(lines)


def concat_sections(root, sections):
    parts = []
    for rel in sections:
        p = root / rel
        if not p.exists():
            sys.exit(f"缺少章节文件：{rel}")
        parts.append(p.read_text(encoding="utf-8").strip())
    return "\n\n".join(parts)


def run_pandoc(pandoc, args, cwd):
    print("  " + " ".join([Path(pandoc).name] + args[:3]) + " …")
    r = subprocess.run([pandoc] + args, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        sys.exit(f"pandoc 失败（{r.returncode}）")
    warn = [l for l in r.stderr.splitlines() if "translation" not in l and l.strip()]
    for l in warn[:8]:
        print("  " + l)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--docx-only", action="store_true")
    ap.add_argument("--tex", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    root = Path(a.root).resolve()
    if a.init:
        init_project(root)
        return

    cfg_path = root / "publication.yaml"
    if not cfg_path.exists():
        sys.exit(f"未找到 {cfg_path}；先运行 build.py --init")
    cfg = load_yaml(cfg_path)
    pandoc = find_pandoc()
    if not pandoc:
        sys.exit("未找到 pandoc。安装：pip install --user pypandoc-binary，"
                 "或设置 PANDOC=/path/to/pandoc")

    build = root / "build"
    build.mkdir(exist_ok=True)
    md = build / "manuscript.md"
    md.write_text(build_front_matter(cfg) + concat_sections(root, cfg["sections"]),
                  encoding="utf-8")
    print(f"源文件：{md}  ({len(md.read_text(encoding='utf-8'))} 字符)")

    ver = pandoc_version(pandoc)
    if ver < (3, 1):
        sys.exit(f"pandoc {ver[0]}.{ver[1]} 过旧；本项目以 3.9 验证，请升级到 3.1 以上。")
    if ver != (3, 9):
        print(f"  提示：当前 pandoc {ver[0]}.{ver[1]}，本项目以 3.9 验证；特性差异需自行确认。")

    dup, unknown = check_labels(md.read_text(encoding="utf-8"))
    if dup or unknown:
        if dup:
            print("标签重复定义：" + ", ".join(dup), file=sys.stderr)
        if unknown:
            print("引用未定义的标签：" + ", ".join(unknown), file=sys.stderr)
        sys.exit(1)

    base = [str(md), "--lua-filter", str(HERE / "crossref.lua"),
            "--dpi", str(cfg.get("dpi", 300)),
            "--resource-path", f"{root}:{root / 'figures'}",
            "-M", f"crossref-lang={cfg.get('crossref_lang', 'zh')}"]
    if cfg.get("bibliography"):
        base += ["--bibliography", str(root / cfg["bibliography"])]
    if cfg.get("csl"):
        base += ["--csl", str(root / cfg["csl"])]
    if cfg.get("number_sections", True):
        base += ["--number-sections"]

    outputs = cfg.get("outputs", ["docx"])
    bib = root / cfg["bibliography"] if cfg.get("bibliography") else None
    out_docx = build / "manuscript.docx"
    if not a.check and ("docx" in outputs or a.docx_only):
        args = base + ["--citeproc", "--reference-doc", str(root / cfg.get(
            "reference_doc", "styles/reference.docx")), "-o", str(out_docx)]
        run_pandoc(pandoc, args, root)
        try:
            from docx import Document
            from docx.shared import Pt
            doc = Document(str(out_docx))
            for para in doc.paragraphs:
                if para.style.name == "Heading 1" and para.text.strip() in ("摘要", "Abstract"):
                    para.style = doc.styles["Abstract Title"]
            from docx.enum.table import WD_TABLE_ALIGNMENT
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.oxml.ns import qn
            from docx.oxml import OxmlElement
            for para in doc.paragraphs:
                if para._p.findall(".//" + qn("w:drawing")):
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for tbl in doc.tables:
                tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                tblPr = tbl._tbl.tblPr
                tblW = tblPr.find(qn("w:tblW"))
                if tblW is None:
                    tblW = OxmlElement("w:tblW")
                    tblPr.append(tblW)
                tblW.set(qn("w:type"), "pct")
                tblW.set(qn("w:w"), "5000")
                layout = tblPr.find(qn("w:tblLayout"))
                if layout is None:
                    layout = OxmlElement("w:tblLayout")
                    tblPr.append(layout)
                layout.set(qn("w:type"), "autofit")
                for row in tbl.rows:
                    for cell in row.cells:
                        for para in cell.paragraphs:
                            for run in para.runs:
                                run.font.size = Pt(9)
            doc.save(str(out_docx))
        except Exception as exc:
            print(f"  警告：docx 后处理跳过（{exc}）")
        print(f"  → {out_docx}")

    if not a.check and ("tex" in outputs or a.tex):
        out_tex = build / "manuscript.tex"
        args = base + ["--standalone", "-t", "latex", "-o", str(out_tex)]
        if cfg.get("latex_cite_method", "citeproc") == "natbib":
            args += ["--natbib"]
            if bib and bib.exists():
                import shutil
                shutil.copy2(bib, build / "references.bib")
                args += ["-M", "bibliography=references"]
        else:
            args += ["--citeproc"]
        if cfg.get("latex_template"):
            tpl = root / cfg["latex_template"]
            if not tpl.exists():
                sys.exit(f"LaTeX 适配模板不存在：{tpl}")
            if not any(tpl.parent.glob("*.cls")):
                sys.exit(f"模板目录缺少文档类（.cls）：{tpl.parent}")
            args += ["--template", str(tpl)]
            if cfg.get("cjk"):
                args += ["-M", "cjk=true"]
        if cfg.get("abstract_section"):
            raw = (root / cfg["abstract_section"]).read_text(encoding="utf-8")
            m = re.search(r"^#\s*Abstract\b[^\n]*\n(.*?)(?=^#\s|\Z)", raw, re.S | re.M | re.I)
            if m:
                en = " ".join(x.strip() for x in m.group(1).splitlines() if x.strip())
                en = re.sub(r"\*\*(Keywords|关键词)：?\*\*.*", "", en, flags=re.I).strip()
                if en:
                    args += ["-M", f"abstract={en}"]
            kw = re.search(r"\*\*Keywords[:：]\*\*\s*(.+)", raw, re.I)
            if kw:
                args += ["-M", f"keywords={kw.group(1).strip()}"]
        run_pandoc(pandoc, args, root)
        tex = out_tex.read_text(encoding="utf-8")
        if cfg.get("latex_cite_method") == "natbib":
            tex = re.sub(r"\\bibliography\{[^}]*\}", r"\\bibliography{references}", tex)
        sup = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
               "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9",
               "⁻": "−", "⁺": "+"}
        def _sup(m):
            return "\\textsuperscript{" + "".join(sup[c] for c in m.group(0)) + "}"
        tex = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+", _sup, tex)
        tex = re.sub(r"[\x80-\x9f]", "", tex)
        def _strip_alt(t):
            out, i = [], 0
            while True:
                j = t.find(",alt={", i)
                if j < 0:
                    out.append(t[i:]); break
                out.append(t[i:j]); k = j + len(",alt="); depth = 0
                while k < len(t):
                    if t[k] == "{":
                        depth += 1
                    elif t[k] == "}":
                        depth -= 1
                        if depth == 0:
                            k += 1; break
                    k += 1
                i = k
            return "".join(out)
        tex = _strip_alt(tex)
        if cfg.get("abstract_section"):
            tex = re.sub(r"\\section\*\{(摘要|Abstract)\}.*?(?=\\section)", "", tex, flags=re.S)
        out_tex.write_text(tex, encoding="utf-8")

        # 让 build/ 自包含：模板类文件与正文引用的图
        import shutil
        if cfg.get("latex_template"):
            for pat in ("*.cls", "*.sty", "*.bst"):
                for f in tpl.parent.glob(pat):
                    shutil.copy2(f, build / f.name)
        for rel in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex):
            src = root / rel
            if src.exists():
                dst = build / "figures" / src.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        print(f"  → {out_tex}")

    # 审计
    report = []
    audit_failed = False
    sys.path.insert(0, str(HERE))
    bib = root / cfg["bibliography"] if cfg.get("bibliography") else None
    claims = root / cfg.get("claims", "paper/claim-ledger.csv")
    if bib and bib.exists():
        try:
            import cite_audit
            text, code, _data = cite_audit.audit(
                bib, md, claims if claims.exists() else None, use_ast=True)
            report.append(text)
            audit_failed = audit_failed or code != 0
        except Exception as e:
            report.append(f"## 引文审计\n\n审计失败：{e}\n")
    else:
        report.append("## 引文审计\n\n未配置 bibliography，跳过。\n")

    if out_docx.exists():
        try:
            import docx_audit
            text, code, _data = docx_audit.audit(out_docx, cfg)
            report.append(text)
            audit_failed = audit_failed or code != 0
        except Exception as e:
            report.append(f"## docx 验收\n\n审计失败：{e}\n")

    (build / "audit.md").write_text("\n".join(report), encoding="utf-8")
    print(f"  → {build / 'audit.md'}")
    if audit_failed:
        print("验收未通过：产物已写出，但 audit.md 中有必须修复的错误。")
        sys.exit(1)


if __name__ == "__main__":
    main()
