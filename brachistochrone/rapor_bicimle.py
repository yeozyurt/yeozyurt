"""
rapor.md -> rapor.docx dönüştürür ve akademik biçimlendirmeyi uygular:
A4, 2,5 cm kenar boşluğu, Times New Roman 12 pt, iki yana yaslı metin,
numaralı denklemler, üç çizgili tablolar, ortalı sayfa numarası.

Kullanım:  python3 rapor_bicimle.py [satir_araligi]   (varsayılan 1.5)
"""
import copy
import re
import subprocess
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SATIR = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
FONT = "Times New Roman"
GIRDI, CIKTI = "rapor.md", "rapor.docx"

subprocess.run(["pandoc", GIRDI, "-f", "markdown", "-o", "ham.docx"], check=True)
doc = Document("ham.docx")
body = doc.element.body

# ---------------------------------------------------------------- sayfa
for s in doc.sections:
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.5)
    s.footer_distance = Cm(1.25)
    s.header_distance = Cm(1.25)
    s.gutter = Cm(0)
METIN_GENISLIGI = Cm(16.0)


def yazi_tipi(style_or_run, size=None, bold=None, italic=None):
    f = style_or_run.font
    f.name = FONT
    f.color.rgb = RGBColor(0, 0, 0)
    if size is not None:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    rpr = style_or_run.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]


def paragraf(style, align=None, before=0, after=6, line=None, keep_next=None, indent_first=None):
    pf = style.paragraph_format
    if align is not None:
        pf.alignment = align
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    if line is not None:
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = line
    if keep_next is not None:
        pf.keep_with_next = keep_next
    pf.widow_control = True
    if indent_first is not None:
        pf.first_line_indent = indent_first


def stil(ad):
    for st in doc.styles:
        if st.name == ad:
            return st
    return None


# Belge varsayılanı: Türkçe dil etiketi (yazım denetimi ve heceleme için)
rpr_def = doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
lang = rpr_def.find(qn("w:lang"))
if lang is None:
    lang = OxmlElement("w:lang")
    rpr_def.append(lang)
for a in ("w:val", "w:eastAsia", "w:bidi"):
    lang.set(qn(a), "tr-TR")

# ---------------------------------------------------------------- stiller
for ad in ("Normal", "Body Text", "First Paragraph"):
    s = stil(ad)
    if s is not None:
        yazi_tipi(s, 12)
        paragraf(s, WD_ALIGN_PARAGRAPH.JUSTIFY, 0, 6, SATIR)

s = stil("Compact")  # tablo hücreleri
if s is not None:
    yazi_tipi(s, 11)
    paragraf(s, None, 1, 1, 1.0)

for ad, boy, once, sonra in (("Heading 1", 12, 12, 6), ("Heading 2", 12, 8, 4)):
    s = stil(ad)
    yazi_tipi(s, boy, bold=True, italic=False)
    paragraf(s, WD_ALIGN_PARAGRAPH.LEFT, once, sonra, SATIR, keep_next=True)

s = stil("RaporBaslik")
yazi_tipi(s, 14, bold=True)
paragraf(s, WD_ALIGN_PARAGRAPH.CENTER, 0, 6, 1.15)
s = stil("RaporAlt")
yazi_tipi(s, 12)
paragraf(s, WD_ALIGN_PARAGRAPH.CENTER, 0, 2, 1.15)

s = stil("Kaynak")
yazi_tipi(s, 11)
paragraf(s, WD_ALIGN_PARAGRAPH.LEFT, 0, 4, 1.0)
s.paragraph_format.left_indent = Cm(0.9)
s.paragraph_format.first_line_indent = Cm(-0.9)
s.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))

for ad in ("Image Caption", "Table Caption"):
    s = stil(ad)
    if s is not None:
        yazi_tipi(s, 11, italic=False)
        paragraf(s, WD_ALIGN_PARAGRAPH.CENTER, 2, 8, 1.0)
stil("Table Caption").paragraph_format.keep_with_next = True
stil("Table Caption").paragraph_format.space_before = Pt(6)
stil("Table Caption").paragraph_format.space_after = Pt(4)

for ad in ("Captioned Figure", "Figure"):
    s = stil(ad)
    if s is not None:
        paragraf(s, WD_ALIGN_PARAGRAPH.CENTER, 6, 0, 1.0, keep_next=True)

for ad in ("Hyperlink",):
    s = stil(ad)
    if s is not None:
        yazi_tipi(s)

# ---------------------------------------------------------------- başlık etiketleri kalın
for p in doc.paragraphs:
    if p.style.name in ("Image Caption", "Table Caption") and p.runs:
        r0 = p.runs[0]
        m = re.match(r"^((Şekil|Tablo) \d+\.)(.*)$", r0.text, re.S)
        if m:
            r0.text = m.group(3)
            yeni = copy.deepcopy(r0._element)
            r0._element.addprevious(yeni)
            yeni_t = yeni.find(qn("w:t"))
            yeni_t.text = m.group(1)
            rpr = yeni.find(qn("w:rPr"))
            if rpr is None:
                rpr = OxmlElement("w:rPr")
                yeni.insert(0, rpr)
            rpr.append(OxmlElement("w:b"))
    # Kaynakça satırlarında tüm runlar Times New Roman olsun
    for r in p.runs:
        yazi_tipi(r)


# ---------------------------------------------------------------- tablolar
def kenarlik(tc_or_tbl_pr, tag, kenarlar):
    el = OxmlElement(tag)
    for ad, kalinlik in kenarlar.items():
        e = OxmlElement(f"w:{ad}")
        if kalinlik:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(kalinlik))
            e.set(qn("w:color"), "000000")
        else:
            e.set(qn("w:val"), "nil")
        el.append(e)
    old = tc_or_tbl_pr.find(qn(tag))
    if old is not None:
        tc_or_tbl_pr.remove(old)
    # Şema sırasına uygun konuma ekle
    sonrakiler = {
        "w:tblBorders": ("w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"),
        "w:tcBorders": ("w:shd", "w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText", "w:vAlign", "w:hideMark"),
    }[tag]
    for ad in sonrakiler:
        hedef = tc_or_tbl_pr.find(qn(ad))
        if hedef is not None:
            hedef.addprevious(el)
            return
    tc_or_tbl_pr.append(el)


for tbl in doc.tables:
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    kenarlik(tblPr, "w:tblBorders", {"top": 12, "left": 0, "bottom": 12, "right": 0,
                                    "insideH": 0, "insideV": 0})
    w = tblPr.find(qn("w:tblW"))
    if w is not None:
        w.set(qn("w:type"), "auto")
        w.set(qn("w:w"), "0")
    for i, row in enumerate(tbl.rows):
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            if i == 0:
                kenarlik(tcPr, "w:tcBorders", {"bottom": 6})
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.bold = True
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True

# ---------------------------------------------------------------- numaralı denklemler
M_PARA = qn("m:oMathPara")
sayac = 0
for p in list(body.iter(qn("w:p"))):
    if p.find(M_PARA) is None or p.getparent() is not body:
        continue
    # Yalnızca denklemden oluşan (tek başına) paragraflar
    sayac += 1
    omp = p.find(M_PARA)

    tbl = OxmlElement("w:tbl")
    tblPr = OxmlElement("w:tblPr")
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), "9070")
    tw.set(qn("w:type"), "dxa")
    tblPr.append(tw)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    tblPr.append(jc)
    kenarlik(tblPr, "w:tblBorders", {k: 0 for k in ("top", "left", "bottom", "right", "insideH", "insideV")})
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    tbl.append(tblPr)
    grid = OxmlElement("w:tblGrid")
    for wd in (850, 7370, 850):
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(wd))
        grid.append(gc)
    tbl.append(grid)
    tr = OxmlElement("w:tr")
    trPr = OxmlElement("w:trPr")
    cs = OxmlElement("w:cantSplit")
    trPr.append(cs)
    tr.append(trPr)

    def hucre(genislik, icerik, hiza):
        tc = OxmlElement("w:tc")
        tcPr = OxmlElement("w:tcPr")
        tcw = OxmlElement("w:tcW")
        tcw.set(qn("w:w"), str(genislik))
        tcw.set(qn("w:type"), "dxa")
        tcPr.append(tcw)
        va = OxmlElement("w:vAlign")
        va.set(qn("w:val"), "center")
        tcPr.append(va)
        tc.append(tcPr)
        para = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:before"), "60")
        sp.set(qn("w:after"), "60")
        sp.set(qn("w:line"), "240")
        sp.set(qn("w:lineRule"), "auto")
        pPr.append(sp)
        j = OxmlElement("w:jc")
        j.set(qn("w:val"), hiza)
        pPr.append(j)
        para.append(pPr)
        if icerik is not None:
            para.append(icerik)
        tc.append(para)
        return tc

    tr.append(hucre(850, None, "left"))
    tr.append(hucre(7370, omp, "center"))
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), FONT)
    rpr.append(rf)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "24")
    rpr.append(sz)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = f"({sayac})"
    run.append(t)
    tr.append(hucre(850, run, "right"))
    tbl.append(tr)
    p.addprevious(tbl)
    body.remove(p)

# ---------------------------------------------------------------- sayfa numarası
for s in doc.sections:
    fp = s.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for tip, metin in (("begin", None), (None, "PAGE"), ("end", None)):
        r = fp.add_run()
        yazi_tipi(r, 11)
        if tip:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), tip)
            r._element.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = metin
            r._element.append(it)

doc.save(CIKTI)
print(f"{CIKTI} kaydedildi: {sayac} numaralı denklem, satır aralığı {SATIR}")
