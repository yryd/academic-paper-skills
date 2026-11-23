#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""docx 验收：图片 DPI/显示宽度、公式 OMML、字体、编号连续性、文献条数。

用法：
    python scripts/docx_audit.py build/manuscript.docx
    python scripts/docx_audit.py build/manuscript.docx --json
"""
import argparse
import json
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path

MEDIA_W = 6.30   # A4、2.54 cm 边距时的正文宽度（inch）
TEXT_WIDTHS = {"single": 3.30, "double": 6.30}


def _text_of(xml):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))


def audit(path, cfg=None):
    path = Path(path)
    z = zipfile.ZipFile(path)
    doc = z.read("word/document.xml").decode("utf-8")
    styles = z.read("word/styles.xml").decode("utf-8") if "word/styles.xml" in z.namelist() else ""
    problems, warns = [], []

    # 图片
    try:
        from PIL import Image
    except ImportError:
        Image = None
    media = [n for n in z.namelist() if n.startswith("word/media/")]
    exts = re.findall(r'<wp:extent cx="(\d+)" cy="(\d+)"', doc)
    rels = ""
    if "word/_rels/document.xml.rels" in z.namelist():
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
    rid2file = {m.group(1): "word/media/" + m.group(2)
                for m in re.finditer(r'Id="([^"]+)"[^>]*Target="media/([^"]+)"', rels)}
    size_by_media = {}
    for blk in re.findall(r"<wp:(?:inline|anchor).*?</wp:(?:inline|anchor)>", doc, re.S):
        e = re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', blk)
        r = re.search(r'r:embed="([^"]+)"', blk)
        if e and r and r.group(1) in rid2file:
            size_by_media[rid2file[r.group(1)]] = (int(e.group(1)), int(e.group(2)))

    imgs = []
    for i, m in enumerate(media):
        data = z.read(m)
        px = None
        if Image:
            try:
                im = Image.open(BytesIO(data))
                px = im.size
            except Exception:
                pass
        cx = size_by_media.get(m, (int(exts[i][0]), 0) if i < len(exts) else None)
        width_in = cx[0] / 914400 if cx else None
        dpi = round(px[0] / width_in) if (px and width_in) else None
        imgs.append({"file": m.split("/")[-1], "px": px, "width_in": width_in, "dpi": dpi})
        if dpi is not None and dpi < 250:
            problems.append(f"{m.split('/')[-1]}：有效 {dpi} dpi（< 250），投稿会被拒")
        elif dpi is not None and dpi < 300:
            warns.append(f"{m.split('/')[-1]}：有效 {dpi} dpi（< 300），建议缩小显示宽度或重出图")
        if width_in is not None and width_in > MEDIA_W + 0.01:
            problems.append(f"{m.split('/')[-1]}：宽 {width_in:.2f} in 超出正文宽 {MEDIA_W} in")

    # 公式
    omath = len(re.findall(r"<m:oMath[ >]", doc))
    if omath == 0:
        warns.append("没有检测到 OMML 公式（若正文无公式可忽略）")

    # 字体
    ea_raw = re.findall(r'w:eastAsia="([^"]+)"', doc + styles)
    ea = sorted({x for x in ea_raw if not re.fullmatch(r"[a-z]{2}(-[A-Z]{2})?", x)})
    cjk_text = bool(re.search(r"[\u4e00-\u9fff]", _text_of(doc)))
    if cjk_text and not ea:
        problems.append("有中文但没有设置 eastAsia 字体（Word 里可能回落）")

    # 编号连续性
    text = _text_of(doc)
    for kind, pat in (("图", r"图\s*(\d+)\."), ("表", r"表\s*(\d+)\.")):
        nums = [int(x) for x in re.findall(pat, text)]
        seq = sorted(set(nums))
        if seq and seq != list(range(1, len(seq) + 1)):
            problems.append(f"{kind}编号不连续：{seq}")
    eq = [int(x) for x in re.findall(r"\((\d+)\)\s*$", text, re.M)]
    if eq:
        seq = sorted(set(eq))
        if seq != list(range(1, len(seq) + 1)):
            problems.append(f"公式编号不连续：{seq}")

    # 参考文献条数
    paras = re.findall(r"<w:p[ >].*?</w:p>", doc, re.S)
    texts = [_text_of(p).strip() for p in paras]
    start = 0
    for i, t in enumerate(texts):
        if re.match(r"^(参考文献|References)\s*$", t, re.I):
            start = i + 1
            break
    refs = sum(1 for t in texts[start:]
               if re.match(r"^[\[(]\d+[\])]\s*", t))
    try:
        core = z.read("docProps/core.xml").decode("utf-8", "ignore")
        for tag, label in (("dc:creator", "作者"), ("cp:lastModifiedBy", "最后修改者"),
                           ("dc:description", "备注")):
            m = re.search(rf"<{tag}[^>]*>([^<]*)</{tag}>", core)
            if m and m.group(1).strip():
                warns.append(f"文档属性残留{label}：{m.group(1).strip()[:40]}")
    except KeyError:
        pass

    if "图 图" in text or "表 表" in text:
        problems.append("发现重复的图表前缀（如“图 图 1”）：检查源稿是否写成“图 @fig-x”")
    if refs == 0:
        warns.append("未识别到参考文献条目（(1) 开头）")

    # 行号 / 页码
    if "<w:lnNumType" not in doc:
        warns.append("没有行号（若期刊要求行号，检查 reference.docx）")
    if not any("footer" in n for n in z.namelist()):
        warns.append("没有页脚/页码")

    lines = ["## docx 验收", "",
             f"- 文件：`{path.name}`（{path.stat().st_size/1e3:.0f} KB）",
             f"- 图片：{len(media)} 张；公式：{omath} 个；表格：{doc.count('<w:tbl>')} 个；"
             f"参考文献：{refs} 条；超链接：{doc.count('<w:hyperlink')} 个",
             f"- eastAsia 字体：{ea or '无'}",
             ""]
    if imgs:
        lines += ["| 图片 | 像素 | 显示宽度 (in) | 有效 DPI |", "|---|---|---|---|"]
        for im in imgs:
            px = f"{im['px'][0]}×{im['px'][1]}" if im["px"] else "?"
            w = f"{im['width_in']:.2f}" if im["width_in"] else "?"
            lines.append(f"| {im['file']} | {px} | {w} | {im['dpi'] or '?'} |")
        lines.append("")
    if problems:
        lines += ["### 必须修", ""] + [f"- {x}" for x in problems] + [""]
    if warns:
        lines += ["### 需要确认", ""] + [f"- {x}" for x in warns] + [""]
    if not problems and not warns:
        lines += ["检查通过。", ""]
    return "\n".join(lines), (1 if problems else 0), {
        "images": imgs, "omml": omath, "refs": refs,
        "eastAsia": ea, "problems": problems, "warnings": warns}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out = audit(a.docx)
    if a.json:
        print(json.dumps(out[2], ensure_ascii=False, indent=1))
    else:
        print(out[0])
    sys.exit(out[1])


if __name__ == "__main__":
    main()
