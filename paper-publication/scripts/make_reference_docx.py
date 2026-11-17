#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成论文用 reference.docx（Word 样式模板）。

用法：
    pandoc -o base.docx --print-default-data-file reference.docx
    python3 make_reference_docx.py base.docx reference.docx [--zh] [--double]

做的事：
- A4、页边距 2.54 cm、行号、页脚页码
- 正文：Times New Roman + 宋体（eastAsia），10.5 pt，1.5 倍行距，首行缩进 2 字符
- 标题：黑体，三级字号
- 图注/表注：9 pt，居中
- 参考文献：9 pt，悬挂缩进
- 表格样式 Table：三线表
"""
import argparse
import copy

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

LATIN = "Times New Roman"
CJK = "宋体"
CJK_HEAD = "黑体"


def set_east_asia(style, font):
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), font)
    rFonts.set(qn("w:ascii"), LATIN)
    rFonts.set(qn("w:hAnsi"), LATIN)


def style_or_none(doc, name):
    try:
        return doc.styles[name]
    except KeyError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("out")
    ap.add_argument("--double", action="store_true", help="双倍行距（英文投稿）")
    ap.add_argument("--boxed-table", action="store_true", help="保留全框线表格")
    a = ap.parse_args()

    doc = Document(a.base)

    # ---- 页面 ----
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.right_margin = Cm(2.54)
        s.top_margin = s.bottom_margin = Cm(2.54)
        s.header_distance = s.footer_distance = Cm(1.5)
        # 行号
        sectPr = s._sectPr
        if sectPr.find(qn("w:lnNumType")) is None:
            ln = OxmlElement("w:lnNumType")
            ln.set(qn("w:countBy"), "1")
            ln.set(qn("w:restart"), "continuous")
            sectPr.append(ln)

    # ---- 正文 ----
    normal = doc.styles["Normal"]
    normal.font.name = LATIN
    normal.font.size = Pt(10.5)
    set_east_asia(normal, CJK)
    pf = normal.paragraph_format
    pf.line_spacing_rule = (WD_LINE_SPACING.DOUBLE if a.double
                            else WD_LINE_SPACING.ONE_POINT_FIVE)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    for name in ("Body Text", "First Paragraph", "Compact"):
        st = style_or_none(doc, name)
        if st is not None:
            st.font.name = LATIN
            st.font.size = Pt(10.5)
            set_east_asia(st, CJK)
            st.paragraph_format.line_spacing_rule = (
                WD_LINE_SPACING.DOUBLE if a.double else WD_LINE_SPACING.ONE_POINT_FIVE)
            if name != "Compact":
                st.paragraph_format.first_line_indent = Pt(21)  # 2 字符
                st.paragraph_format.space_after = Pt(0)

    # ---- 标题 ----
    heads = {"Heading 1": 16, "Heading 2": 14, "Heading 3": 12}
    for name, size in heads.items():
        st = style_or_none(doc, name)
        if st is None:
            continue
        st.font.name = LATIN
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = None
        set_east_asia(st, CJK_HEAD)
        st.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 6)
        st.paragraph_format.space_after = Pt(6 if name == "Heading 1" else 3)
        st.paragraph_format.first_line_indent = Pt(0)

    # ---- 图注 / 表注 ----
    for name in ("Image Caption", "Table Caption", "Caption"):
        st = style_or_none(doc, name)
        if st is None:
            continue
        st.font.name = LATIN
        st.font.size = Pt(9)
        st.font.bold = False
        st.font.italic = False
        set_east_asia(st, CJK)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        st.paragraph_format.first_line_indent = Pt(0)
        st.paragraph_format.space_before = Pt(4)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.0

    # ---- 参考文献 ----
    st = style_or_none(doc, "Bibliography")
    if st is not None:
        st.font.name = LATIN
        st.font.size = Pt(9)
        set_east_asia(st, CJK)
        st.paragraph_format.first_line_indent = Pt(0)
        st.paragraph_format.left_indent = Cm(0.74)
        st.paragraph_format.first_line_indent = Cm(-0.74)
        st.paragraph_format.line_spacing = 1.0
        st.paragraph_format.space_after = Pt(2)

    # ---- 三线表 ----
    if not a.boxed_table:
        styles_el = doc.styles.element
        for st_el in styles_el.findall(qn("w:style")):
            if st_el.get(qn("w:styleId")) != "Table":
                continue
            tblPr = st_el.find(qn("w:tblPr"))
            if tblPr is None:
                tblPr = OxmlElement("w:tblPr")
                st_el.append(tblPr)
            for old in tblPr.findall(qn("w:tblBorders")):
                tblPr.remove(old)
            borders = OxmlElement("w:tblBorders")
            spec = [("top", "12"), ("bottom", "12"), ("insideH", "0"),
                    ("insideV", "0"), ("left", "0"), ("right", "0")]
            for edge, sz in spec:
                el = OxmlElement(f"w:{edge}")
                el.set(qn("w:val"), "single" if sz != "0" else "nil")
                if sz != "0":
                    el.set(qn("w:sz"), sz)
                    el.set(qn("w:space"), "0")
                    el.set(qn("w:color"), "000000")
                borders.append(el)
            tblPr.append(borders)

            # 表头下的一条细线（三线表的中线）
            for old in st_el.findall(qn("w:tblStylePr")):
                st_el.remove(old)
            style_pr = OxmlElement("w:tblStylePr")
            style_pr.set(qn("w:type"), "firstRow")
            tc_pr = OxmlElement("w:tcPr")
            tc_borders = OxmlElement("w:tcBorders")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "0")
            bottom.set(qn("w:color"), "000000")
            tc_borders.append(bottom)
            tc_pr.append(tc_borders)
            style_pr.append(tc_pr)
            st_el.append(style_pr)

    # ---- 页脚页码 ----
    for s in doc.sections:
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        run._r.addnext(fld)

    # ---- docDefaults 里的 eastAsia ----
    styles_el = doc.styles.element
    dd = styles_el.find(qn("w:docDefaults"))
    if dd is not None:
        rpr = dd.find(qn("w:rPrDefault"))
        if rpr is not None:
            rpr2 = rpr.find(qn("w:rPr"))
            if rpr2 is not None:
                rf = rpr2.find(qn("w:rFonts"))
                if rf is None:
                    rf = OxmlElement("w:rFonts")
                    rpr2.insert(0, rf)
                rf.set(qn("w:eastAsia"), CJK)
                rf.set(qn("w:ascii"), LATIN)
                rf.set(qn("w:hAnsi"), LATIN)

    doc.save(a.out)
    print(f"written: {a.out}")


if __name__ == "__main__":
    main()
