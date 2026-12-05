"""Build TalentIQ_Project_Report.docx/.pdf by compiling the existing project documentation.

The report adds no new analysis: chapters are the team's existing documents, compiled in order,
with an academic cover page, the acknowledgement, a table of contents and page numbering.
Run from the repo root: python3 tools/build_project_report.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl
from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "12_Final_Submission"
ACAD = json.loads((ROOT / "assets/branding/academic.json").read_text())
NAVY, TEAL, MUTED = RGBColor(0x14, 0x32, 0x4F), RGBColor(0x1A, 0x9E, 0x8F), RGBColor(0x5B, 0x6B, 0x7F)

ACK = ("We would like to express our sincere gratitude to our instructor, K. D. Pathak, for his guidance and support "
       "throughout the AI for Data Engineering & Analytics programme. We also extend our appreciation to BITS Pilani, "
       "Dubai Campus, and Tecoholic for providing us with the opportunity to undertake this capstone project as part of "
       "the Career Readiness Program for the Academic Year 2026–27. The programme enabled us to apply our learning across "
       "data engineering, analytics, machine learning and artificial intelligence to a practical workforce intelligence problem.")

D = "03_Data_Modelling/diagrams/"
# (source, chapter title, figures inserted after the chapter heading)
CHAPTERS = [
    ("10_Documentation/01_Problem_Statement.md", "Problem Statement", []),
    ("10_Documentation/10_Technical_Architecture_Review.md", "Technical Architecture",
     [(D + "01_architecture.png", "System architecture"), (D + "02_data_flow.png", "Data flow, Bronze to Gold")]),
    ("10_Documentation/02_Data_Quality_Report.md", "Data Quality", []),
    ("10_Documentation/03_Data_Model.md", "Data Model (Star Schema)", [(D + "03_star_schema.png", "Star schema")]),
    ("10_Documentation/04_ML_Evaluation_Report.md", "Machine Learning Evaluation", []),
    ("10_Documentation/06_Training_Effectiveness_Demo.md", "Training Effectiveness KPI", []),
    ("10_Documentation/12_External_Benchmarks.md", "External Benchmarks", []),
    ("10_Documentation/08_AI_Assistant_Report.md", "AI Workforce Assistant", []),
    ("10_Documentation/09_Application_Guide.md", "Web Application", []),
    ("10_Documentation/05_Business_Recommendations_and_Roadmap.md", "Business Recommendations and Roadmap", []),
    ("09_Governance/Governance_Framework.md", "Governance Framework", []),
    ("09_Governance/Model_Card.md", "Model Card", []),
    ("09_Governance/lineage.md", "Data Lineage", []),
    ("09_Governance/Data_Licence_and_Provenance.md", "Data Licence and Provenance", []),
    ("DATA_SOURCES.md", "Data Sources and Acknowledgements", []),
]
PB = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```'
ROT_DIR = Path(tempfile.mkdtemp(prefix="tiq_fig_"))
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\((?!https?:)([^)]+)\)")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def chapter_md(src: str, title: str, figs) -> str:
    path = ROOT / src
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    body = "\n".join(lines)
    body = re.sub(r"^(#{1,5}) ", lambda m: "#" + m.group(1) + " ", body, flags=re.M)  # demote one level
    body = IMG.sub(lambda m: f"![{m.group(1)}]({(path.parent / m.group(2)).resolve()}){{width=6in}}", body)
    body = LINK.sub(lambda m: m.group(1), body)  # local file links become plain text
    out = [f"# {title}", "", f"*Source document: `{src}`*", ""]
    tail = []
    for f, cap in figs:
        src_img = ROOT / f
        w, h = Image.open(src_img).size
        if w / h > 1.8:  # wide diagram: rotate onto its own page so it prints at full page height
            rot = ROT_DIR / (src_img.stem + "_rotated.png")
            Image.open(src_img).rotate(90, expand=True).save(rot)
            tail += ["", PB, "", f"![{cap} (rotated for legibility)]({rot}){{height=8.3in}}", ""]
        else:
            out += [f"![{cap}]({src_img}){{width=6.2in}}", ""]
    return "\n".join(out) + body + "\n" + "\n".join(tail) + "\n"


def contributions_md() -> str:
    ws = openpyxl.load_workbook(ROOT / "00_Project_Management/Contribution_Register.xlsx")["Contribution_Register"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    ix = {h: i for i, h in enumerate(hdr)}
    v = lambda r, k: "" if r[ix[k]] in (None, "None") else str(r[ix[k]]).replace("|", "/").replace("\n", " ")
    md = ["# Contribution Register", "", "*Source: `00_Project_Management/Contribution_Register.xlsx` (reproduced as recorded; "
          "validation entries are completed only by the named member).*", "",
          "| ID | Workstream | Implemented by | Date | Shambhavi Jha | Jessica Thomas | Siddhi Mishra | Notes |",
          "|:" + "-"*3 + "|:" + "-"*20 + "|:" + "-"*15 + "|:" + "-"*8 + "|:" + "-"*9 + "|:" + "-"*9 + "|:" + "-"*9 + "|:" + "-"*20 + "|"]
    for r in rows[1:]:
        if not r[0]:
            continue
        md.append("| " + " | ".join([v(r, "ID"), v(r, "Workstream"), v(r, "Implemented by"), v(r, "Implemented (date)"),
                                     v(r, "Validated by Shambhavi Jha"), v(r, "Validated by Jessica Thomas"),
                                     v(r, "Validated by Siddhi Mishra"), v(r, "Notes")]) + " |")
    return "\n".join(md) + "\n"


def field(par, code: str):
    r = par.add_run()
    for tag, text in (("begin", None), (None, code), ("separate", None), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = text; r._r.append(e)
    return r


def sty(doc, name):
    for s in doc.styles:
        if s.name and s.name.lower() == name.lower():
            return s
    raise KeyError(name)


def style_doc(doc: Document):
    st = doc.styles
    sty(doc, "Normal").font.name = "Calibri"; sty(doc, "Normal").font.size = Pt(11)
    for name in ("Body Text", "First Paragraph", "Compact"):
        if name in [s.name for s in st]:
            st[name].font.name = "Calibri"; st[name].font.size = Pt(11)
    for lvl, size in ((1, 18), (2, 13.5), (3, 12), (4, 11)):
        s = sty(doc, f"Heading {lvl}")
        s.font.name = "Cambria"; s.font.size = Pt(size); s.font.bold = True; s.font.color.rgb = NAVY
        rpr = s.element.get_or_add_rPr(); fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts"); rpr.append(fonts)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(a), "Cambria")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if fonts.get(qn(a)) is not None:
                del fonts.attrib[qn(a)]
    sty(doc, "Heading 1").paragraph_format.page_break_before = True
    for name in ("Body Text", "First Paragraph"):
        try:
            pf = sty(doc, name).paragraph_format
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; pf.widow_control = True
        except KeyError:
            pass
    for lvl in (1, 2, 3, 4):
        pf = sty(doc, f"Heading {lvl}").paragraph_format; pf.keep_with_next = True; pf.keep_together = True
    try:
        th = sty(doc, "TOC Heading")
        th.paragraph_format.page_break_before = False
        th.font.name = "Cambria"; th.font.size = Pt(18); th.font.bold = True; th.font.color.rgb = NAVY
    except KeyError:
        pass
    for s in st:
        if s.name in ("Source Code", "Verbatim Char"):
            s.font.size = Pt(9)


def build_cover(doc: Document, anchor):
    """Insert cover page and acknowledgement before `anchor` (the first body element)."""
    def para(text="", size=11, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=4, italic=False):
        p = doc.add_paragraph(); p.alignment = align
        p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
        if text:
            r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
            if color: r.font.color.rgb = color
        anchor.addprevious(p._p)
        return p

    # logos row: one centred paragraph, both logos at their supplied proportions
    lp = doc.add_paragraph(); lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lp.add_run().add_picture(str(ROOT / ACAD["logos"]["institution"]), height=Inches(1.25))
    lp.add_run("\u2003" * 6)
    lp.add_run().add_picture(str(ROOT / ACAD["logos"]["training_partner"]), height=Inches(1.15))
    anchor.addprevious(lp._p)

    para(ACAD["programme"], 12, True, NAVY, before=26)
    para(ACAD["course"], 12, False, NAVY)
    para(ACAD["institution"] + "  |  Training Partner: " + ACAD["training_partner"], 10.5, False, MUTED, after=30)
    para("TalentIQ", 40, True, NAVY, after=2)
    para(ACAD["project_subtitle"], 16, False, TEAL, after=18)
    para(ACAD["capstone"], 12, True, NAVY, after=4)
    para("Capstone Project Report", 12, False, MUTED, italic=True, after=48)
    para("Submitted by", 10.5, False, MUTED, after=2)
    for n in ACAD["submitted_by"]:
        para(n, 13, True, NAVY, after=1)
    para("Instructor: " + ACAD["instructor"], 12, False, NAVY, before=22, after=2)
    para(ACAD["submission_date"], 12, False, NAVY, after=30)
    para("Built on fictional IBM HR Analytics data. No real or employer data was used.", 9, False, MUTED, italic=True)
    p = para(); p.add_run().add_break(WD_BREAK.PAGE)

    h = doc.add_paragraph("Acknowledgement", style=sty(doc, "Heading 1")); h.paragraph_format.page_break_before = False
    anchor.addprevious(h._p)
    p = para(ACK, 11.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=10, after=18)
    p.paragraph_format.line_spacing = 1.35
    para(", ".join(ACAD["submitted_by"][:-1]) + " and " + ACAD["submitted_by"][-1], 11, True, NAVY, align=WD_ALIGN_PARAGRAPH.RIGHT)
    para(ACAD["submission_date"], 11, False, MUTED, align=WD_ALIGN_PARAGRAPH.RIGHT)
    p = para(); p.add_run().add_break(WD_BREAK.PAGE)


def post_process(src: Path, dst: Path):
    doc = Document(str(src))
    style_doc(doc)
    body = doc.element.body
    first = body[0]
    # pandoc's TOC is an sdt at the top; drop its own title paragraph text if present
    build_cover(doc, first)
    # tables: smaller font, header row repeat, light grid
    for t in doc.tables:
        tblPr = t._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "C9D3DD")
            borders.append(e)
        tblPr.append(borders)
        for i, row in enumerate(t.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(0)
                    for r in p.runs:
                        r.font.size = Pt(8.5)
                        if i == 0:
                            r.bold = True
        if t.rows:
            trPr = t.rows[0]._tr.get_or_add_trPr(); e = OxmlElement("w:tblHeader"); trPr.append(e)
    reg = doc.tables[-1]  # Contribution Register: fixed column widths so IDs and names do not break mid-word
    widths = [0.4, 1.15, 0.9, 0.5, 0.8, 0.62, 0.62, 1.28]
    tblPr = reg._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for e in tblPr.findall(qn("w:tblW")):
        e.set(qn("w:type"), "dxa"); e.set(qn("w:w"), str(int(sum(widths) * 1440)))
    grid = reg._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 1440)))
    for row in reg.rows:
        e = OxmlElement("w:cantSplit"); row._tr.get_or_add_trPr().append(e)  # rows never split across pages
        for cell, w in zip(row.cells, widths):
            cell.width = Inches(w)
    for par in doc.paragraphs:
        if any(r.style is not None and r.style.name == "Verbatim Char" for r in par.runs):
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.left_margin = sec.right_margin = Inches(1.0); sec.top_margin = sec.bottom_margin = Inches(0.9)
    sec.different_first_page_header_footer = True
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("TalentIQ  |  " + ACAD["capstone_short"] + "  |  " + ACAD["institution"] + "  ·  " + ACAD["training_partner"] + "  |  Page ")
    r.font.size = Pt(8.5); r.font.color.rgb = MUTED
    fr = field(fp, "PAGE"); fr.font.size = Pt(8.5); fr.font.color.rgb = MUTED
    doc.save(str(dst))


UNO = r'''
import sys, time, uno
from com.sun.star.beans import PropertyValue
def pv(n, v):
    p = PropertyValue(); p.Name = n; p.Value = v; return p
ctx = uno.getComponentContext(); res = ctx.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", ctx)
for _ in range(60):
    try:
        rctx = res.resolve("uno:socket,host=localhost,port=%s;urp;StarOffice.ComponentContext" % sys.argv[3]); break
    except Exception: time.sleep(1)
desk = rctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", rctx)
doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(sys.argv[1]), "_blank", 0, (pv("Hidden", True),))
for _ in range(2):
    idx = doc.getDocumentIndexes()
    for i in range(idx.getCount()): idx.getByIndex(i).update()
    doc.refresh()
doc.storeToURL(uno.systemPathToFileUrl(sys.argv[1]), (pv("FilterName", "MS Word 2007 XML"),))
doc.storeToURL(uno.systemPathToFileUrl(sys.argv[2]), (pv("FilterName", "writer_pdf_Export"),))
doc.close(True)
try: desk.terminate()
except Exception: pass
'''


def update_toc_and_pdf(docx: Path, pdf: Path):
    env = dict(os.environ)
    helper = os.environ.get("OFFICE_HELPER_DIR")  # optional: directory providing office.soffice (sandbox socket shim)
    if helper:
        sys.path.insert(0, helper)
        from office.soffice import get_soffice_env
        env = get_soffice_env()
    with tempfile.TemporaryDirectory() as prof:
        port = "2087"
        proc = subprocess.Popen(["soffice", f"-env:UserInstallation=file://{prof}", "--headless", "--invisible", "--norestore",
                                 f"--accept=socket,host=localhost,port={port};urp;"], env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            script = Path(prof) / "uno_toc.py"; script.write_text(UNO)
            subprocess.run([sys.executable, str(script), str(docx), str(pdf), port], env=env, check=False, timeout=400)  # soffice may crash on shutdown after storing
        finally:
            proc.terminate()
            try: proc.wait(20)
            except Exception: proc.kill()


def main():
    md = ["---", f'title: "TalentIQ Project Report"', "---", ""]
    md = []
    for src, title, figs in CHAPTERS:
        md.append(chapter_md(src, title, figs))
    md.append(contributions_md())
    with tempfile.TemporaryDirectory() as td:
        mdp = Path(td) / "report.md"; mdp.write_text("\n\n".join(md), encoding="utf-8")
        raw = Path(td) / "raw.docx"
        subprocess.run(["pandoc", str(mdp), "-f", "markdown+pipe_tables-implicit_figures+implicit_figures", "-o", str(raw),
                        "--toc", "--toc-depth=2", "--resource-path", str(ROOT)], check=True)
        out = OUT_DIR / "TalentIQ_Project_Report.docx"
        post_process(raw, out)
    pdf = OUT_DIR / "TalentIQ_Project_Report.pdf"
    if pdf.exists():
        pdf.unlink()
    update_toc_and_pdf(out, pdf)
    if not pdf.exists():
        sys.exit("PDF export failed")
    print("written", out, OUT_DIR / "TalentIQ_Project_Report.pdf")


if __name__ == "__main__":
    main()
