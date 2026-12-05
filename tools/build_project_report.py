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

FIG_DIR = Path(tempfile.mkdtemp(prefix="tiq_fig_"))
CONTENT = ROOT / "tools/report_content"
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\((?!https?:)([^)]+)\)")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
PATHLIKE = re.compile(r"`([^`]*(?:/|\.(?:md|py|sql|json|csv|ipynb|svg|dot|xlsx|pbip|png|txt|joblib|parquet))[^`]*)`")
PB = '```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```'
# Figures placed on landscape pages (identified by caption key) and their width there.
LANDSCAPE = {"LANDFIG_ARCH": 9.4, "LANDFIG_FLOW": 9.0}
CAPTIONS = {  # captions for images embedded in source documents
    "01_evaluation.png": "FIG_EVAL: Held-out test evaluation: ROC curve, precision-recall curve, calibration and confusion matrix at the 0.20 threshold",
    "02_permutation_importance.png": "FIG_IMP: Permutation importance on the held-out test set",
}


def evaluation_grid() -> Path:
    """Same four evaluation panels, arranged 2 x 2 instead of in one strip so they are legible on a page."""
    im = Image.open(ROOT / "06_Machine_Learning/figures/01_evaluation.png"); w, h = im.size; q = w / 4
    panels = [im.crop((round(i * q), 0, round((i + 1) * q), h)) for i in range(4)]
    pw = max(x.width for x in panels); grid = Image.new("RGB", (pw * 2, h * 2), "white")
    for i, x in enumerate(panels):
        grid.paste(x, ((i % 2) * pw, (i // 2) * h))
    out = FIG_DIR / "01_evaluation_grid.png"; grid.save(out)
    return out


def clean(src: str, keep=None, drop=(), drop_para=(), shift=0, replace=()) -> str:
    """Turn a project document into report prose: no title line, no file-path jargon, no version labels,
    headings renumbered by the report, images given numbered captions."""
    path = ROOT / src
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    text = "\n".join(lines)
    for a, b in replace:
        assert a in text, (src, a[:50]); text = text.replace(a, b)
    # sections: keep/drop by level-2 heading text
    parts = re.split(r"(?m)^(?=## )", text)
    out = []
    for part in parts:
        head = part.splitlines()[0] if part.startswith("## ") else ""
        if keep is not None and not any(k in head for k in keep) and not (head == "" and "PREAMBLE" in keep):
            continue
        if any(d in head for d in drop) and head:
            continue
        out.append(part)
    text = "".join(out)
    # paragraphs that only point at files or record build metadata
    blocks = re.split(r"\n\s*\n", text)
    blocks = [b for b in blocks if not any(b.lstrip().startswith(d) for d in drop_para)]
    text = "\n\n".join(blocks)
    text = re.sub(r"(?m)^(#{2,6}) +\d+(?:\.\d+)*\.? +", r"\1 ", text)                     # source numbering
    text = re.sub(r" ?\((?:v1\.\d(?:, delivered)?)\)", "", text)                             # version labels
    text = re.sub(r"\*\*Also delivered \(v1\.\d\):\*\*", "**Also delivered:**", text)
    text = re.sub(r" ?\((?:see |executed, |evidence: )?`[^`]*`(?:[,;] (?:and )?`[^`]*`)*\)", "", text)  # path-only parentheses
    text = PATHLIKE.sub(lambda m: Path(m.group(1).rstrip("/")).name, text)                   # remaining paths -> file name

    def img(m):
        name = Path(m.group(2)).name
        target = evaluation_grid() if name == "01_evaluation.png" else (path.parent / m.group(2)).resolve()
        cap = CAPTIONS.get(name, m.group(1))
        width = "5.6in" if name == "01_evaluation.png" else "6.0in"
        return f"![{cap}]({target}){{width={width}}}"
    text = IMG.sub(img, text)
    text = LINK.sub(lambda m: m.group(1), text)
    if shift:
        text = re.sub(r"(?m)^(#{2,5}) ", lambda m: "#" * shift + m.group(1) + " ", text)
    return text.strip() + "\n"


def top_crop(src: Path, ratio: float) -> Path:
    """Top part of a full-page screenshot (height = ratio x width) so the figure fits one page with its caption."""
    im = Image.open(src); w, h = im.size
    out = FIG_DIR / (src.stem + "_top.png"); im.crop((0, 0, w, min(h, round(w * ratio)))).save(out)
    return out


def content(name: str) -> str:
    return (CONTENT / name).read_text(encoding="utf-8").strip() + "\n"


def unnumbered(md: str) -> str:
    return re.sub(r"(?m)^(#{1,6} .*?)(?: \{-\})?$", r"\1 {-}", md)


def number_figures(md: str) -> tuple[str, dict]:
    """Replace FIG_* / LANDFIG_* keys with sequential figure numbers, in caption order."""
    keys = []
    for m in re.finditer(r"!\[((?:LAND)?FIG_[A-Z0-9]+):", md):
        if m.group(1) not in keys:
            keys.append(m.group(1))
    num = {k: i + 1 for i, k in enumerate(keys)}
    for k in sorted(num, key=len, reverse=True):
        md = md.replace(f"![{k}:", f"![Figure {num[k]}:").replace(f"({k})", f"(Figure {num[k]})").replace(k, f"{num[k]}")
    return md, num


def assemble() -> tuple[str, dict]:
    D = ROOT / "03_Data_Modelling/diagrams"
    S = ROOT / "13_Portfolio/screenshots/app"
    parts = [
        content("executive_summary.md"),
        "# Introduction\n",
        clean("10_Documentation/01_Problem_Statement.md", drop_para=("**TalentIQ:",),
              replace=[("(official brief, Project 9)", "(official brief, Project Brief 9)")]),
        content("introduction_approach.md"),
        "# Data and Data Quality\n",
        content("data_intro.md"),
        clean("10_Documentation/02_Data_Quality_Report.md", drop_para=("Executed by",), shift=1),
        "# Architecture and Data Model\n",
        content("architecture.md"),
        "## Data model\n",
        clean("10_Documentation/03_Data_Model.md", drop_para=("Diagram:",), shift=1),
        f"![FIG_STAR: Star schema of the Gold layer]({D / '03_star_schema.png'}){{width=6.3in}}\n",
        f"![LANDFIG_ARCH: TalentIQ architecture, from the verified raw file to the dashboard, application and assistant]({D / '01_architecture.png'}){{width=6.3in}}\n",
        f"![LANDFIG_FLOW: Data flow from Bronze to Gold]({D / '02_data_flow.png'}){{width=6.3in}}\n",
        content("eda.md"),
        "# Attrition Prediction and Retention Risk\n",
        clean("10_Documentation/04_ML_Evaluation_Report.md", drop_para=("Notebook:",)),
        "# Training Effectiveness KPI\n",
        clean("10_Documentation/06_Training_Effectiveness_Demo.md",
              replace=[("`src/talentiq/training_demo.py` generates a reproducible demonstration", "A seeded generator produces a reproducible demonstration")]),
        "# External Labour-Market Context\n",
        clean("10_Documentation/12_External_Benchmarks.md", keep=("PREAMBLE", "Design rules", "UCI results", "JOLTS results", "Comparability caveats"),
              drop_para=("Approved by the team",),
              replace=[(" and by `tests/test_benchmarks.py` (no reference to benchmarks in the model code)", " and by an automated test confirming that the model code never references benchmarks"),
                       ("If the files are not present, `load_benchmarks.py` reports \"awaiting manual download\" and the rest of the build is unaffected.", "If the files are not present, the benchmark loader reports that they are awaiting download and the rest of the build is unaffected.")]),
        content("dashboard.md"),
        clean("10_Documentation/09_Application_Guide.md", drop_para=("Run:",), shift=1,
              replace=[(" Screenshots: `13_Portfolio/screenshots/app/`. Tests: `tests/test_app.py`.", " Automated tests render every page and exercise the filters and chat.")]),
        f"![FIG_APP: Predictive retention module of the Streamlit application (top of the page)]({top_crop(S / '06_predictive_retention.png', 0.85)}){{width=6.0in}}\n",
        "## AI workforce assistant\n",
        clean("10_Documentation/08_AI_Assistant_Report.md", shift=1),
        f"![FIG_ASSIST: The assistant answering a method question by quoting project documents with citations]({S / '10_assistant_docs_answer.png'}){{width=6.3in}}\n",
        "# Governance and Responsible AI\n",
        clean("09_Governance/Governance_Framework.md", drop_para=("Applies to v1.0",),
              replace=[("- Model card: `Model_Card.md`.", "- Model card: Appendix B."),
                       ("in `00_Project_Management/Contribution_Register.xlsx`, not inferred.", "in the contribution register (Appendix C), not inferred.")]),
        "# Business Recommendations and Roadmap\n",
        clean("10_Documentation/05_Business_Recommendations_and_Roadmap.md",
              replace=[("Each recommendation is linked to evidence (insight IDs from `08_AI_Insights/AI_Insights_Report.md`).",
                        "Each recommendation is linked to evidence from the grounded insights engine (insight labels I01 to I13), whose figures are reported in Chapters 4 and 5.")]),
        content("conclusion.md"),
        unnumbered("# Appendix A: Data Sources, Licences and Lineage\n\n" + clean("DATA_SOURCES.md") + "\n## Data lineage\n\n" + clean("09_Governance/lineage.md")),
        unnumbered("# Appendix B: Model Card\n\n" + clean("09_Governance/Model_Card.md")),
        unnumbered(contributions_md()),
    ]
    return number_figures("\n\n".join(parts))

def contributions_md() -> str:
    ws = openpyxl.load_workbook(ROOT / "00_Project_Management/Contribution_Register.xlsx")["Contribution_Register"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    ix = {h: i for i, h in enumerate(hdr)}
    v = lambda r, k: "" if r[ix[k]] in (None, "None") else str(r[ix[k]]).replace("|", "/").replace("\n", " ")
    md = ["# Appendix C: Contribution Register", "", "The register records the team member who directed, owns and is accountable for each workstream, with the date and evidence. It is reproduced as recorded.", "",
          "| ID | Workstream | Implemented by | Date | Notes |",
          "|:" + "-"*3 + "|:" + "-"*20 + "|:" + "-"*15 + "|:" + "-"*8 + "|:" + "-"*30 + "|"]
    for r in rows[1:]:
        if not r[0]:
            continue
        md.append("| " + " | ".join([v(r, "ID"), v(r, "Workstream"), v(r, "Implemented by"), v(r, "Implemented (date)"), v(r, "Notes")]) + " |")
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


def post_process(src: Path, dst: Path, landscape: dict | None = None):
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
    widths = [0.45, 1.55, 1.2, 0.85, 2.22]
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
    # figure captions and figure paragraphs
    for par in doc.paragraphs:
        sn = par.style.name if par.style is not None else ""
        if sn in ("Image Caption", "Table Caption"):
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_after = Pt(10)
            for r in par.runs:
                r.font.size = Pt(9.5); r.italic = True; r.font.color.rgb = MUTED
        elif sn in ("Captioned Figure", "Figure"):
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.keep_with_next = True
    if landscape:
        place_landscape(doc, landscape)
    doc.save(str(dst))


def place_landscape(doc: Document, landscape: dict):
    """Put the wide diagrams on landscape pages (one section) instead of rotating them."""
    from copy import deepcopy
    body = doc.element.body
    final = body.find(qn("w:sectPr"))
    caps = {}
    for par in doc.paragraphs:
        m = re.match(r"Figure (\d+):", par.text.strip())
        if m and int(m.group(1)) in landscape:
            caps[int(m.group(1))] = par
    nums = sorted(caps)
    assert nums == sorted(landscape), ("landscape captions not found", nums)
    first_img = caps[nums[0]]._p.getprevious()
    # end the preceding portrait section just before the first landscape figure
    sp = OxmlElement("w:p"); ppr = OxmlElement("w:pPr"); ppr.append(deepcopy(final)); sp.append(ppr)
    first_img.addprevious(sp)
    for n in nums[1:]:
        img = caps[n]._p.getprevious()
        ip = img.find(qn("w:pPr"))
        if ip is None:
            ip = OxmlElement("w:pPr"); img.insert(0, ip)
        pb = OxmlElement("w:pageBreakBefore"); ip.insert(0, pb)
    for n in nums:  # widen the drawings to the landscape text width
        img = caps[n]._p.getprevious(); f = landscape[n]
        for tag in ("wp:extent", "a:ext"):
            for e in img.iter(qn(tag)):
                cx, cy = int(e.get("cx")), int(e.get("cy"))
                scale = f * 914400 / cx
                e.set("cx", str(int(cx * scale))); e.set("cy", str(int(cy * scale)))
    land = deepcopy(final)
    for e in list(land):
        if e.tag in (qn("w:headerReference"), qn("w:footerReference"), qn("w:titlePg")):
            land.remove(e)
    pg = land.find(qn("w:pgSz")); w, h = pg.get(qn("w:w")), pg.get(qn("w:h"))
    pg.set(qn("w:w"), h); pg.set(qn("w:h"), w); pg.set(qn("w:orient"), "landscape")
    last_cap = caps[nums[-1]]._p
    cp = last_cap.find(qn("w:pPr"))
    if cp is None:
        cp = OxmlElement("w:pPr"); last_cap.insert(0, cp)
    cp.append(land)
    for e in list(final):  # later portrait pages show the footer on their first page
        if e.tag == qn("w:titlePg"):
            final.remove(e)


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
    md, fignum = assemble()
    landscape = {fignum[k]: w for k, w in LANDSCAPE.items()}
    with tempfile.TemporaryDirectory() as td:
        mdp = Path(td) / "report.md"; mdp.write_text(md, encoding="utf-8")
        raw = Path(td) / "raw.docx"
        subprocess.run(["pandoc", str(mdp), "-f", "markdown+pipe_tables+implicit_figures", "-o", str(raw),
                        "--toc", "--toc-depth=1", "--number-sections", "--resource-path", str(ROOT)], check=True)
        out = OUT_DIR / "TalentIQ_Project_Report.docx"
        post_process(raw, out, landscape)
    pdf = OUT_DIR / "TalentIQ_Project_Report.pdf"
    if pdf.exists():
        pdf.unlink()
    update_toc_and_pdf(out, pdf)
    if not pdf.exists():
        sys.exit("PDF export failed")
    print("written", out, OUT_DIR / "TalentIQ_Project_Report.pdf")


if __name__ == "__main__":
    main()
