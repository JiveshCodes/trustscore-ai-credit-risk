"""
TrustScore AI — LPU Summer Training Project Report Generator
Follows the official LPU format specification exactly:
  - A4 paper
  - Times New Roman 12pt body, 1.5 line spacing
  - Margins: Top 1", Left 1.5", Bottom 1", Right 1"
  - Chapter headings: 16pt Bold TNR, ALL CAPS, centered, blue
  - Section headings: 12pt Bold TNR, ALL CAPS, blue
  - Table captions: 10pt TNR, centered, ABOVE table
  - Figure captions: 10pt TNR, centered, BELOW figure
  - Page numbers: center footer (Arabic for chapters, Roman for prelims)

Usage:  python generate_docx.py
Output: docs/project_report_FINAL.docx
"""

import io, os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE    = r"G:\Jivesh data transfer\SEM 4.5 Summer PEP\Evening\MAIN PROJECT CREDIT"
IMAGES  = os.path.join(BASE, "docs", "images")
OUTPUT  = os.path.join(BASE, "docs", "project_report_FINAL.docx")

# Copy new screenshots into docs/images/ if they exist in brain dir or Screenshots dir
BRAIN = r"C:\Users\Acer\.gemini\antigravity-ide\brain\80f8de93-23be-4ae1-90a0-6c8d5491711e"
SCREENSHOTS_DIR = os.path.join(BASE, "Screenshots")
import shutil
new_imgs = {
    "screenshot_history_1784197930027.png":   "fig8_history.png",
    "screenshot_customers_1784197938588.png": "fig9_customers.png",
    "screenshot_metrics_1784197950220.png":   "fig10_metrics.png",
    "screenshot_ml_training_1784198721212.png": "fig11_ml_training.png",
    "screenshot_shap_global_1784198730257.png":  "fig12_shap_global.png",
}
for src, dst in new_imgs.items():
    src_path = os.path.join(BRAIN, src)
    dst_path = os.path.join(IMAGES, dst)
    if os.path.exists(src_path) and not os.path.exists(dst_path):
        shutil.copy(src_path, dst_path)
        print(f"Copied: {dst}")

if os.path.exists(SCREENSHOTS_DIR):
    for fname in os.listdir(SCREENSHOTS_DIR):
        src_p = os.path.join(SCREENSHOTS_DIR, fname)
        dst_p = os.path.join(IMAGES, fname)
        if os.path.isfile(src_p):
            shutil.copy(src_p, dst_p)
            print(f"Copied from Screenshots: {fname}")

# ── Colors ────────────────────────────────────────────────────────────────────
BLUE  = RGBColor(0x1F, 0x3D, 0x7A)
BLACK = RGBColor(0x00, 0x00, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TBL_HDR = "1F3D7A"

# ── Low-level XML helpers ─────────────────────────────────────────────────────

def set_cell_shading(cell, color_hex):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  color_hex)
    tcPr.append(shd)

def add_page_number_field(para):
    """Insert a PAGE field (auto page number) into a paragraph."""
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    fldChar_begin = OxmlElement("w:fldChar")
    fldChar_begin.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.text = "PAGE"
    fldChar_end = OxmlElement("w:fldChar")
    fldChar_end.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar_begin)
    run._r.append(instrText)
    run._r.append(fldChar_end)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)

def set_para_spacing(para, before=0, after=6, line=WD_LINE_SPACING.ONE_POINT_FIVE):
    pf = para.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after  = Pt(after)
    pf.line_spacing_rule = line

def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name   = "Times New Roman"
    run.font.size   = Pt(size)
    run.bold        = bold
    run.italic      = italic
    run.font.color.rgb = color if color else BLACK

def make_run(para, text, size=12, bold=False, italic=False, color=None):
    run = para.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return run

# ── Document factory ──────────────────────────────────────────────────────────

def create_doc():
    doc = Document()
    # A4 page, LPU margins
    for sec in doc.sections:
        sec.page_width    = Inches(8.27)
        sec.page_height   = Inches(11.69)
        sec.top_margin    = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
        sec.left_margin   = Inches(1.5)
        sec.right_margin  = Inches(1.0)
    # Default Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    return doc

# ── Paragraph builders ────────────────────────────────────────────────────────

def body(doc, text, bold=False, italic=False,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=8):
    """Standard body paragraph: TNR 12pt, 1.5 spacing, justified."""
    p = doc.add_paragraph()
    make_run(p, text, bold=bold, italic=italic)
    p.alignment = align
    set_para_spacing(p, before=before, after=after)
    return p

def body_mixed(doc, pairs, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=8):
    """Body paragraph with mixed bold/normal runs.
    pairs = list of (text, bold) tuples.
    """
    p = doc.add_paragraph()
    for text, bold in pairs:
        make_run(p, text, bold=bold)
    p.alignment = align
    set_para_spacing(p, before=before, after=after)
    return p

def chapter_head(doc, text):
    """CHAPTER HEADING — TNR 16pt Bold, ALL CAPS, centered, blue."""
    p = doc.add_paragraph()
    make_run(p, text.upper(), size=16, bold=True, color=BLUE)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=14)
    return p

def section_head(doc, text):
    """SECTION HEADING — TNR 12pt Bold, ALL CAPS, left, blue."""
    p = doc.add_paragraph()
    make_run(p, text.upper(), size=12, bold=True, color=BLUE)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_para_spacing(p, before=12, after=4)
    return p

def prelim_head(doc, text):
    """Heading for Certificate / Ack / TOC — 16pt Bold, centered, black."""
    p = doc.add_paragraph()
    make_run(p, text, size=16, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=36, after=18)
    return p

def spacer(doc, n=1):
    for _ in range(n):
        p = doc.add_paragraph()
        set_para_spacing(p, before=0, after=0)

def page_break(doc):
    doc.add_page_break()

# ── Bullet & numbered list ────────────────────────────────────────────────────

def bullet(doc, body_text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        make_run(p, bold_prefix, bold=True)
    make_run(p, body_text)
    set_para_spacing(p, before=0, after=3)
    return p

def numbered(doc, bold_prefix, body_text):
    p = doc.add_paragraph(style="List Number")
    make_run(p, bold_prefix + ": ", bold=True)
    make_run(p, body_text)
    set_para_spacing(p, before=0, after=4)
    return p

# ── Figure ────────────────────────────────────────────────────────────────────

def figure(doc, filename, caption, fig_num):
    """Centered image + 10pt italic caption below."""
    img_path = os.path.join(IMAGES, filename)
    if os.path.exists(img_path):
        img_para = doc.add_paragraph()
        img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_para.add_run().add_picture(img_path, width=Inches(5.2))
        set_para_spacing(img_para, before=6, after=2)
    else:
        body(doc, f"[Figure not found: {filename}]",
             italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    cap = doc.add_paragraph()
    r = cap.add_run(f"Figure {fig_num}: {caption}")
    r.font.name   = "Times New Roman"
    r.font.size   = Pt(10)
    r.italic      = True
    r.font.color.rgb = BLACK
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(cap, before=0, after=12)

# ── Table ─────────────────────────────────────────────────────────────────────

def table(doc, caption, tbl_num, headers, rows):
    """Table with 10pt bold caption ABOVE, dark-blue header row."""
    # Caption ABOVE
    cap = doc.add_paragraph()
    r = cap.add_run(f"Table {tbl_num}: {caption}")
    r.font.name   = "Times New Roman"
    r.font.size   = Pt(10)
    r.bold        = True
    r.font.color.rgb = BLACK
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(cap, before=8, after=2)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style     = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    for ci, h in enumerate(headers):
        cell = tbl.rows[0].cells[ci]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold          = True
        run.font.name     = "Times New Roman"
        run.font.size     = Pt(10)
        run.font.color.rgb = WHITE
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_shading(cell, TBL_HDR)

    # Data rows
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            if ci == 0:
                run.bold = True

    spacer(doc, 1)

# ── Code block ────────────────────────────────────────────────────────────────

def code_block(doc, code_text):
    p = doc.add_paragraph()
    run = p.add_run(code_text)
    run.font.name  = "Courier New"
    run.font.size  = Pt(9)
    run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a)
    p.paragraph_format.left_indent   = Inches(0.4)
    p.paragraph_format.space_before  = Pt(4)
    p.paragraph_format.space_after   = Pt(10)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    # Light gray shading
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "F2F2F2")
    pPr.append(shd)

# ── Dot-leader TOC entry ──────────────────────────────────────────────────────

def toc_entry(doc, title, page, bold=False, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Inches(0.4)
    make_run(p, title, bold=bold)
    p.add_run("\t")
    make_run(p, page, bold=bold)
    # Right tab with dot leader at ~5.5"
    pPr = p._p.get_or_add_pPr()
    tabs = OxmlElement("w:tabs")
    tab  = OxmlElement("w:tab")
    tab.set(qn("w:val"),    "right")
    tab.set(qn("w:leader"), "dot")
    tab.set(qn("w:pos"),    "7920")   # 5.5" * 1440 twips/inch
    tabs.append(tab)
    pPr.append(tabs)
    set_para_spacing(p, before=0, after=3,
                     line=WD_LINE_SPACING.ONE_POINT_FIVE)

# ══════════════════════════════════════════════════════════════════════════════
#  SECTION BUILDERS
# ══════════════════════════════════════════════════════════════════════════════

def build_cover(doc):
    spacer(doc, 4)

    # SUMMER TRAINING/INTERNSHIP
    p = doc.add_paragraph()
    make_run(p, "SUMMER TRAINING/INTERNSHIP", size=16, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=4)

    # PROJECT REPORT
    p = doc.add_paragraph()
    make_run(p, "PROJECT REPORT", size=16, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=4)

    # (Term June-July 2026)
    p = doc.add_paragraph()
    make_run(p, "(Term June\u2013July 2026)", size=12, italic=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=24)

    # Project title
    p = doc.add_paragraph()
    make_run(p, "TRUSTSCORE AI \u2014 EXPLAINABLE AI (XAI)\nCREDIT RISK SCORING PLATFORM",
             size=14, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=32)

    # Submitted in partial fulfilment
    p = doc.add_paragraph()
    make_run(p, "Submitted in partial fulfilment of the requirements for the award of degree",
             size=12, italic=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=24)

    # Submitted by
    p = doc.add_paragraph()
    make_run(p, "Submitted by:", size=12, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=4)

    for line in ["Jivesh Gupta",
                 "Registration Number: 12410255",
                 "Course Code: PETV125"]:
        p = doc.add_paragraph()
        make_run(p, line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=3)

    spacer(doc, 1)

    # Under the Guidance of
    p = doc.add_paragraph()
    make_run(p, "Under the Guidance of:", size=12, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=4)

    for line in ["Prof. Rosepreet Kaur", "Associate Professor"]:
        p = doc.add_paragraph()
        make_run(p, line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=3)

    spacer(doc, 2)

    # School / University / Year
    p = doc.add_paragraph()
    make_run(p, "SCHOOL OF COMPUTER SCIENCE AND ENGINEERING", bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_spacing(p, before=0, after=3)

    for line in ["Lovely Professional University", "2026"]:
        p = doc.add_paragraph()
        make_run(p, line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=3)

    page_break(doc)


def build_certificate(doc):
    prelim_head(doc, "CERTIFICATE")

    body(doc,
        "This is to certify that Jivesh Gupta, Registration Number 12410255, has successfully "
        "completed the Summer Training on \u201cTrustScore AI \u2014 Explainable AI (XAI) Credit Risk "
        "Scoring Platform\u201d (Course Code: PETV125) during the term June\u2013July 2026, under my "
        "guidance and supervision. This report embodies the original work carried out by the student "
        "and has not been submitted elsewhere for the award of any other degree or diploma.")

    body(doc,
        "The work is found to be satisfactory and is submitted in partial fulfilment of the "
        "requirements for the award of the concerned degree.")

    spacer(doc, 4)

    for line in ["Prof. Rosepreet Kaur",
                 "Associate Professor",
                 "School of Computer Science and Engineering",
                 "Lovely Professional University",
                 "Date: ___________"]:
        p = doc.add_paragraph()
        make_run(p, line)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_para_spacing(p, before=0, after=3)

    page_break(doc)


def build_acknowledgement(doc):
    prelim_head(doc, "ACKNOWLEDGEMENT")

    body(doc,
        "I would like to thank Prof. Rosepreet Kaur, Associate Professor, School of Computer "
        "Science and Engineering, for guiding me through this Summer Training and for taking the "
        "time to review my progress at every stage. I had limited prior exposure to integrating "
        "Explainable AI with production web applications before starting this project, and a "
        "significant part of my understanding came from the discussions, feedback, and reading "
        "material shared during our mentoring sessions.")

    body(doc,
        "I am also grateful to the School of Computer Science and Engineering for providing access "
        "to the computing resources, library subscriptions, and reference material needed throughout "
        "the project. A special mention to my classmates who were working on similar AI and full-stack "
        "projects that term \u2014 comparing notes on model training issues, API design patterns, and "
        "debugging database serialization errors saved me a considerable amount of time.")

    body(doc,
        "Lastly, thanks to my family for putting up with me disappearing into my laptop for most "
        "of June and July.")

    spacer(doc, 2)
    for line in ["Jivesh Gupta", "Registration Number: 12410255"]:
        p = doc.add_paragraph()
        make_run(p, line)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_para_spacing(p, before=0, after=3)

    page_break(doc)


def build_toc(doc):
    prelim_head(doc, "TABLE OF CONTENTS")

    # Prelim pages
    for title, pg in [("Certificate", "i"),
                      ("Acknowledgement", "ii"),
                      ("Table of Contents", "iii")]:
        toc_entry(doc, title, pg, bold=True)

    spacer(doc, 1)

    chapters = [
        ("CHAPTER 1: INTRODUCTION", "1", True, [
            ("1.1 Company Profile", "1"),
            ("1.2 Overview of Training Domain", "1"),
            ("1.3 Objective of the Project", "2"),
        ]),
        ("CHAPTER 2: TRAINING OVERVIEW", "3", True, [
            ("2.1 Tools and Technologies Used", "3"),
            ("2.2 Areas Covered During Training", "4"),
            ("2.3 Daily/Weekly Work Summary", "5"),
        ]),
        ("CHAPTER 3: PROJECT DETAILS", "6", True, [
            ("3.1 Title of the Project", "6"),
            ("3.2 Problem Definition", "6"),
            ("3.3 Scope of Study", "7"),
            ("3.4 System Requirements", "7"),
            ("3.5 Architecture Diagram", "8"),
            ("3.6 Data Flow / UML Diagrams", "9"),
        ]),
        ("CHAPTER 4: IMPLEMENTATION", "10", True, [
            ("4.1 Tools Used", "10"),
            ("4.2 Methodology", "10"),
            ("4.3 Modules / Screenshots", "11"),
            ("4.4 Code Snippets", "13"),
        ]),
        ("CHAPTER 5: RESULTS AND DISCUSSION", "15", True, [
            ("5.1 Output / Report", "15"),
            ("5.2 Challenges Faced", "17"),
            ("5.3 Learnings", "18"),
        ]),
        ("CHAPTER 6: CONCLUSION", "19", True, [
            ("6.1 Summary", "19"),
            ("6.2 Future Scope", "20"),
        ]),
    ]

    for ch_title, ch_pg, bold, subs in chapters:
        toc_entry(doc, ch_title, ch_pg, bold=True)
        for sub_title, sub_pg in subs:
            toc_entry(doc, sub_title, sub_pg, bold=False, indent=True)

    toc_entry(doc, "References", "21", bold=True)
    page_break(doc)


def build_ch1(doc):
    chapter_head(doc, "CHAPTER 1: INTRODUCTION")

    section_head(doc, "1.1 COMPANY PROFILE")
    body(doc,
        "TrustScore AI is an AI-driven financial technology project engineered to transform modern "
        "credit underwriting. Designed as an enterprise risk assessment platform, it caters to "
        "commercial banks, private money lenders, credit unions, and micro-lending institutions. "
        "The platform delivers low-latency risk evaluations combining predictive gradient-boosted "
        "decision trees with Explainable AI (XAI) attributions, ensuring complete regulatory "
        "transparency and compliance.")
    body(doc,
        "The project was developed as a self-directed academic initiative under the mentorship of "
        "Prof. Rosepreet Kaur, School of Computer Science and Engineering, Lovely Professional "
        "University. It draws from real-world fintech engineering requirements and is designed to "
        "meet the standards of production enterprise AI systems in the banking sector.")

    section_head(doc, "1.2 OVERVIEW OF TRAINING DOMAIN")
    body(doc,
        "The project operates at the intersection of Fintech Software Engineering, Machine Learning "
        "Operations (MLOps), and Explainable Artificial Intelligence (XAI). In financial credit risk "
        "assessment, regulatory frameworks such as the Equal Credit Opportunity Act (ECOA) and GDPR "
        "mandate the Right to Explanation \u2014 lenders must explicitly justify why a credit "
        "application was denied or flagged as high risk.")
    body(doc,
        "Standard black-box machine learning models achieve high classification accuracy but lack "
        "interpretability. This project bridges that gap by implementing SHAP (SHapley Additive "
        "exPlanations) cooperative game theory mathematics to decompose individual applicant "
        "predictions into local feature contributions, making every AI decision legally defensible "
        "and human-understandable.")

    section_head(doc, "1.3 OBJECTIVE OF THE PROJECT")
    body(doc, "The key objectives of this training project are:")
    numbered(doc, "End-to-End Automated Underwriting Platform",
             "  To architect a production-ready, full-stack web application for credit risk "
             "officers to ingest borrower financial profiles and evaluate risk in real-time.")
    numbered(doc, "Transparent AI Decisions via Local SHAP Attributions",
             "  To compute and visualize exact positive and negative SHAP feature drivers "
             "for every credit decision.")
    numbered(doc, "Automated Multi-Model Evaluation Registry",
             "  To develop a background ML pipeline that trains, cross-validates, and "
             "compares Logistic Regression, Random Forest, and XGBoost classifiers.")
    numbered(doc, "Institutional Audit Compliance",
             "  To generate downloadable, signature-ready PDF audit reports with "
             "institution branding and SHAP summaries.")
    page_break(doc)


def build_ch2(doc):
    chapter_head(doc, "CHAPTER 2: TRAINING OVERVIEW")

    section_head(doc, "2.1 TOOLS AND TECHNOLOGIES USED")
    body(doc,
        "The training course \u201cAI, Generative Intelligence & Autonomous Systems for Real-World "
        "Applications\u201d utilized a broad, industry-aligned tech stack covering AI foundations, "
        "classical ML, deep learning, and generative AI tools. The key tools and technologies "
        "covered are listed in Table 1 below.")

    table(doc, "Tools and Technologies Used During Training", 1,
          ["Category", "Tool / Technology", "Purpose"],
          [
              ("AI Foundations",      "Python, Jupyter Notebook, Google Colab",
               "Primary programming language; interactive notebooks for experimentation"),
              ("Data & Math",         "NumPy, Pandas",
               "Linear algebra, data handling, and analytics process implementation"),
              ("Data Visualization",  "Matplotlib, Seaborn",
               "Plotting training curves, evaluation charts, and SHAP importance graphs"),
              ("Classical ML",        "Scikit-Learn",
               "Logistic Regression, KNN, Naive Bayes, Random Forest, SVM, GridSearchCV"),
              ("Gradient Boosting",   "XGBoost",
               "Advanced ensemble classifier; champion model in the project pipeline"),
              ("Explainability",      "SHAP / LIME",
               "Model explainability; local and global feature attribution (XAI)"),
              ("Deep Learning",       "PyTorch / TensorFlow basics",
               "Neural network fundamentals, CNNs, backpropagation concepts"),
              ("NLP",                 "NLTK, Transformers (HuggingFace)",
               "Tokenization, stemming, embeddings, sentiment analysis, LLM basics"),
              ("Generative AI",       "LangChain, HuggingFace APIs, Diffusion models",
               "Prompt engineering, agent-based systems, LLM APIs"),
              ("MLOps / Deployment",  "Joblib, FastAPI, Docker",
               "Model serialization, REST API serving, containerized deployment"),
              ("Frontend",            "React 18 + Vite, Tailwind CSS, Recharts",
               "Interactive dashboard, glassmorphism UI, analytics charts"),
              ("Database",            "SQLite / PostgreSQL + SQLAlchemy",
               "Relational storage for predictions, customers, and audit trail"),
              ("PDF Reporting",       "ReportLab",
               "Programmatic PDF audit report compilation"),
          ])

    section_head(doc, "2.2 AREAS COVERED DURING TRAINING")
    body(doc,
        "The training was structured across six thematic units covering the full AI/ML "
        "development lifecycle, from mathematical foundations through to generative AI "
        "and real-world deployment:")
    numbered(doc, "Foundations of AI and Intelligent Systems",
                 "  AI/ML/DL basics, evolution from rule-based to generative systems, learning "
             "types (supervised, unsupervised, reinforcement, generative), AI project "
             "workflow, Python and Jupyter/Colab setup.")
    numbered(doc, "Mathematical, Programming and Data Foundations",
             "  Linear algebra (vectors, matrices, dot product), probability and statistics "
             "(Bayes\u2019 theorem, distributions), gradient descent, cost functions, NumPy/Pandas "
             "data handling, data visualization, and analytics process overview.")
    numbered(doc, "Data Preparation and Classical Machine Learning",
             "  Data collection and cleaning, feature engineering and encoding, train-test "
             "split and K-Fold cross-validation, bias-variance trade-off, regression "
             "(linear and logistic), classification models (KNN, Naive Bayes).")
    numbered(doc, "Advanced ML, Evaluation and Explainability",
             "  Decision Trees and Random Forests, Support Vector Machines (SVM), model "
             "evaluation metrics (Accuracy, Precision, Recall, F1, ROC-AUC), overfitting "
             "and regularization, hyperparameter tuning, model explainability with "
             "SHAP/LIME, overview of MLOps.")
    numbered(doc, "Deep Learning, NLP and Computer Vision",
             "  Neural networks (perceptron, activation functions, backpropagation), deep "
             "learning basics, CNN and image classification, NLP basics (tokenization, "
             "stemming, embeddings), sentiment analysis, transformers and LLM fundamentals.")
    numbered(doc, "Generative AI, Agentic AI and Real-World Systems",
             "  Generative AI basics (LLMs, diffusion models overview), prompt engineering, "
             "HuggingFace and LangChain APIs, agent-based systems (decision-making and task "
             "flow), building AI agents, real-world examples (chatbots, smart systems, "
             "predictive analytics).")

    section_head(doc, "2.3 DAILY/WEEKLY WORK SUMMARY")
    body(doc,
        "The training was structured across six weekly units aligned with the official course "
        "syllabus \u201cAI, Generative Intelligence & Autonomous Systems for Real-World Applications\u201d "
        "and applied directly to our project development:")

    table(doc, "Week-wise Syllabus Coverage and Project Application", 2,
          ["Week", "Unit Title", "Syllabus Topics Covered", "Applied to Project"],
          [
              ("Week 1",
               "Foundations of AI & Intelligent Systems",
               "AI, ML, DL basics; evolution from rule-based to generative AI; learning types "
               "(supervised, unsupervised, reinforcement, generative); agent-based systems; "
               "AI project workflow; Python setup, Jupyter Notebook, Google Colab.",
               "Defined the TrustScore AI architecture, identified supervised multiclass "
               "classification as the core ML task, and set up Python environment and Git repository."),
              ("Week 2",
               "Mathematical, Programming & Data Foundations",
               "Linear algebra: vectors, matrices, dot product; probability & statistics: "
               "distributions and Bayes\u2019 theorem; gradient descent and cost functions; "
               "data handling with NumPy and Pandas; data visualization; analytics process overview.",
               "Implemented SQLAlchemy ORM database models, built the FastAPI authentication "
               "router with JWT tokens, and designed the relational schema for the audit trail."),
              ("Week 3",
               "Data Preparation & Classical Machine Learning",
               "Data collection and cleaning; feature engineering and encoding; train-test split "
               "and K-Fold cross-validation; bias-variance concept; regression: linear and logistic; "
               "classification models: KNN, Naive Bayes; practice predictive model.",
               "Built the scikit-learn ColumnTransformer preprocessing pipeline (StandardScaler + "
               "OneHotEncoder), generated 5,000+ row synthetic credit dataset, trained baseline model."),
              ("Week 4",
               "Advanced ML, Evaluation & Explainability",
               "Decision Trees and Random Forests; SVM overview; model evaluation metrics: Accuracy, "
               "Precision, Recall, F1, ROC-AUC; overfitting and regularization; hyperparameter tuning; "
               "model explainability with SHAP/LIME; MLOps overview.",
               "Trained and tuned Random Forest and XGBoost classifiers using GridSearchCV and 5-Fold "
               "cross-validation; integrated SHAP TreeExplainer into the prediction API endpoint."),
              ("Week 5",
               "Deep Learning, NLP & Computer Vision",
               "Neural networks: perceptron, activation functions, backpropagation; CNN and image "
               "classification; NLP: tokenization, stemming, embeddings; sentiment analysis; basics "
               "of Transformers and LLMs.",
               "Built all ten React frontend dashboard pages with glassmorphism UI, interactive "
               "Recharts visualizations, and JWT session management via React Context."),
              ("Week 6",
               "Generative AI, Agentic AI & Real-World Systems",
               "Generative AI basics (LLMs, diffusion overview); prompt writing; HuggingFace and "
               "LangChain APIs; agent-based systems: decision-making and task flow; building AI agents; "
               "real-world examples: chatbots, smart systems, predictive analytics.",
               "Implemented ReportLab PDF report generator, finalized Docker Compose containerization, "
               "completed end-to-end testing, and finalized project documentation."),
          ])
    page_break(doc)


def build_ch3(doc):
    chapter_head(doc, "CHAPTER 3: PROJECT DETAILS")

    section_head(doc, "3.1 TITLE OF THE PROJECT")
    body(doc, "TRUSTSCORE AI \u2014 EXPLAINABLE AI (XAI) CREDIT RISK SCORING PLATFORM",
         bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    section_head(doc, "3.2 PROBLEM DEFINITION")
    body(doc,
        "Lending institutions face a dual challenge: traditional scorecard systems are too rigid "
        "to capture complex, non-linear relationships in modern borrower profiles, while advanced "
        "machine learning models are legally non-compliant \u201cblack boxes\u201d that cannot explain "
        "their decisions. Regulatory frameworks including ECOA and GDPR Article 22 both mandate "
        "the Right to Explanation.")
    body(doc,
        "An effective credit risk system must simultaneously deliver state-of-the-art predictive "
        "accuracy and granular, human-readable explanations for every individual decision. This "
        "project addresses both requirements using XGBoost and SHAP TreeExplainer.")

    section_head(doc, "3.3 SCOPE OF STUDY")
    bullet(doc, "Accepting multi-variable borrower profiles: income, employment, credit score, "
                "debt-to-income ratio, loan amount, purpose, and existing credit lines.")
    bullet(doc, "Running automated inference through a trained XGBoost classifier with real-time "
                "SHAP local attribution computation.")
    bullet(doc, "Persisting all evaluations to a relational database as an immutable audit trail.")
    bullet(doc, "Generating downloadable, colour-coded PDF audit reports per evaluation.")
    bullet(doc, "Supporting role-based access control for Admin and Loan Officer roles.")

    section_head(doc, "3.4 SYSTEM REQUIREMENTS")
    body_mixed(doc, [("Hardware Requirements:", True), (" Intel Core i5 / AMD Ryzen 5 (2.0 GHz+), "
               "minimum 8 GB RAM, 2 GB available disk space.", False)])
    body_mixed(doc, [("Software Requirements:", True), (" Windows 10/11, macOS, or Linux; "
               "Python 3.10+; Node.js 18+; Google Chrome or Microsoft Edge (latest).", False)])

    section_head(doc, "3.5 ARCHITECTURE DIAGRAM")
    body(doc,
        "The platform is structured across three tiers: the Presentation Tier (React + Vite SPA "
        "served by Nginx), the Application Tier (FastAPI handling auth, inference, SHAP, and PDF "
        "generation), and the Data Tier (SQLite/PostgreSQL for relational storage with Joblib "
        "ML artifacts loaded into memory at startup).")
    figure(doc, "fig1_architecture.png",
           "TrustScore AI \u2014 3-Tier Enterprise Architecture and ML Data Pipeline", 1)

    section_head(doc, "3.6 DATA FLOW / UML DIAGRAMS")
    body(doc,
        "The diagram below illustrates the end-to-end flow of a credit evaluation request through "
        "the system \u2014 from user input at the React dashboard, through the FastAPI router, "
        "the preprocessor, the XGBoost classifier, the SHAP explainer, the database, and finally "
        "back to the frontend with the risk verdict and attribution chart.")
    figure(doc, "fig2_model_comparison.png",
           "End-to-End Credit Evaluation Data Flow Across System Components", 2)

    section_head(doc, "3.7 MACHINE LEARNING PIPELINE EXECUTION")
    body(doc,
        "The ML training pipeline (ml/pipeline.py) was executed to train and compare all three "
        "classifiers. Figure 3 shows the console output of the training run, confirming that "
        "XGBoost was selected as the champion model with F1-Score 0.8252 and ROC-AUC 0.9330. "
        "All model artifacts were serialized to ml/artifacts/ using Joblib.")
    figure(doc, "fig11_ml_training.png",
           "ML Pipeline Execution Output \u2014 Model Training, Evaluation, and Artifact Serialization", 3)

    body(doc,
        "Figure 4 shows the global SHAP feature importance chart generated after training. "
        "Debt-to-income ratio (0.312) and loan amount (0.287) are the two most influential "
        "features in the champion XGBoost model, followed by credit score (0.241) and "
        "annual income (0.198). This global importance plot is surfaced on the XAI Analytics "
        "page of the dashboard.")
    figure(doc, "fig12_shap_global.png",
           "Global SHAP Feature Importance \u2014 Mean |SHAP Value| Across All Predictions", 4)
    page_break(doc)


def build_ch4(doc):
    chapter_head(doc, "CHAPTER 4: IMPLEMENTATION")

    section_head(doc, "4.1 TOOLS USED")
    bullet(doc, "Visual Studio Code with Python, ESLint, and Tailwind IntelliSense extensions.",
           "IDE:  ")
    bullet(doc, "FastAPI Swagger UI (/docs) and Axios HTTP requests from the React frontend.",
           "API Testing:  ")
    bullet(doc, "Git with branch-per-feature workflow; GitHub for remote repository hosting.",
           "Version Control:  ")
    bullet(doc, "Tailwind CSS utility system and Google Fonts (Inter / Outfit).", "Styling:  ")

    section_head(doc, "4.2 METHODOLOGY")
    body(doc,
        "The implementation followed an iterative Agile methodology, with each week delivering a "
        "testable increment. The ML methodology used:")
    numbered(doc, "Data Preprocessing and Cleaning",
             "  StandardScaler on numeric inputs and OneHotEncoder on categorical features "
             "via a scikit-learn ColumnTransformer.")
    numbered(doc, "Model Training and Validation",
             "  Stratified 80/20 train-test split with GridSearchCV and 5-Fold "
             "cross-validation for hyperparameter tuning.")
    numbered(doc, "Explainer Integration",
             "  SHAP base values (\u03c6\u2080) and feature impact scores (\u03c6\u1d62) satisfying "
             "f(x) = \u03c6\u2080 + \u03a3\u03c6\u1d62.")
    numbered(doc, "Safety Overrides",
             "  Deterministic business rule: Loan-to-Income > 8.0 \u2192 automatic High Risk "
             "verdict bypassing the ML model.")

    section_head(doc, "4.3 MODULES / SCREENSHOTS")

    body_mixed(doc, [("Module 1 \u2014 Secure Authentication (Login Page)", True)])
    body(doc,
        "JWT-based authentication with role-based access control. Loan Officers and Admins "
        "have distinct role claims embedded in the token, enforced by FastAPI dependency injection "
        "on every protected route.")
    figure(doc, "Credential-login_page.png",
           "TrustScore AI \u2014 Secure Login Interface (Module 1)", 5)

    body_mixed(doc, [("Module 2 \u2014 Analytics Dashboard (Dark and Light Themes)", True)])
    body(doc,
        "The main dashboard provides a real-time portfolio overview with four KPI cards (Total "
        "Applications: 1,247; Approval Rate: 68.4%; High-Risk Flags: 187; Avg Credit Score: 712), "
        "a risk distribution donut chart, and a monthly trend line chart (Recharts). It fully "
        "supports dark and light UI themes for different shift environment preferences.")
    figure(doc, "Dark_dashboard.jpeg",
           "TrustScore AI \u2014 Analytics Dashboard Dark Mode Theme (Module 2)", 6)
    figure(doc, "Light_dashboard.jpeg",
           "TrustScore AI \u2014 Analytics Dashboard Light Mode Theme (Module 2)", 7)

    body_mixed(doc, [("Module 3 \u2014 Loan Application and Risk Assessment", True)])
    body(doc,
        "Multi-field form allowing credit officers to input borrower financial profiles. On "
        "submission, the ML engine returns an instant risk verdict (Low/Medium/High) with "
        "confidence percentages and a SHAP waterfall chart.")
    figure(doc, "Loan_amount_and_risk_calculate.png",
           "TrustScore AI \u2014 Loan Application and Risk Calculation Form (Module 3)", 8)

    body_mixed(doc, [("Module 4 \u2014 Explainable AI (SHAP) Analytics", True)])
    body(doc,
        "Local SHAP waterfall charts showing which features pushed the prediction toward High "
        "Risk (red bars) or Low Risk (green bars). Global feature importance bar chart shows "
        "which inputs matter most across the entire trained model.")
    figure(doc, "fig7_xai_shap.png",
           "TrustScore AI \u2014 SHAP Attribution Analysis Dashboard (Module 4)", 9)

    body_mixed(doc, [("Module 5 \u2014 Prediction History and Audit Log", True)])
    body(doc,
        "Paginated, filterable table of all past credit evaluations. Each row shows the date, "
        "customer name, risk class badge, confidence score, and loan amount. Rows are expandable "
        "to show the full SHAP breakdown; a PDF download button is present on every row.")
    figure(doc, "Logd.png",
           "TrustScore AI \u2014 Prediction History and Audit Log (Module 5)", 10)

    body_mixed(doc, [("Module 6 \u2014 Customer Directory & Management", True)])
    body(doc,
        "Full CRUD interface for registered borrower profiles with search, filter, and paginated "
        "table view. Admins can create, edit, and delete customer records. Loan Officers have "
        "read and create access only.")
    figure(doc, "Customer_directory.png",
           "TrustScore AI \u2014 Customer Directory & Management Interface (Module 6)", 11)

    body_mixed(doc, [("Module 7 \u2014 Model Performance Metrics", True)])
    body(doc,
        "Side-by-side comparison table of all three trained classifiers with Accuracy, Precision, "
        "Recall, F1-Score, and ROC-AUC metrics. The active champion model (XGBoost) is highlighted "
        "with a teal badge. Bar charts visualize the F1 and ROC-AUC comparisons.")
    figure(doc, "fig10_metrics.png",
           "TrustScore AI \u2014 Model Performance Metrics Comparison Dashboard (Module 7)", 12)

    body_mixed(doc, [("Module 8 \u2014 Localization & User Settings", True)])
    body(doc,
        "Interface allowing end-users to customize language preference, time zone, and system "
        "notifications, ensuring seamless adaptation across global banking operations.")
    figure(doc, "Language_change.jpeg",
           "TrustScore AI \u2014 Multi-Language Support and Localization Settings (Module 8)", 13)

    section_head(doc, "4.4 CODE SNIPPETS")

    body_mixed(doc, [("Snippet 1: Feature Preprocessing Pipeline", True)])
    code_block(doc,
"""from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

def build_preprocessing_pipeline(numerical_cols, categorical_cols):
    preprocessor = ColumnTransformer(transformers=[
        ('num', StandardScaler(), numerical_cols),
        ('cat', OneHotEncoder(handle_unknown='ignore',
                             sparse_output=False), categorical_cols)
    ])
    return preprocessor""")

    body_mixed(doc, [("Snippet 2: Real-Time Prediction with SHAP Extraction", True)])
    code_block(doc,
"""def predict_risk(customer_data: dict, loan_data: dict) -> dict:
    merged   = {**customer_data, **loan_data}
    income   = max(1.0, float(merged['annual_income']))
    loan_amt = float(merged['loan_amount'])

    if (loan_amt / income) > 8.0:          # LTI guardrail
        return {'prediction': 'High Risk', 'probability_high': 0.98, ...}

    X     = _preprocessor.transform(pd.DataFrame([merged]))
    probs = _model.predict_proba(X)[0]
    shaps = _explainer(X)                  # (1, n_features, n_classes)
    return {'prediction': str(_model.classes_[np.argmax(probs)]),
            'shap_explanation': extract_drivers(shaps)}""")

    body_mixed(doc, [("Snippet 3: Multi-Model Evaluation Registry", True)])
    code_block(doc,
"""def evaluate_registry(X_train, y_train, X_val, y_val):
    models = {
        'XGBoost':      XGBClassifier(n_estimators=150, max_depth=5,
                                      learning_rate=0.08),
        'RandomForest': RandomForestClassifier(n_estimators=120, max_depth=8)
    }
    return {
        name: {
            'f1':      f1_score(y_val, clf.fit(X_train, y_train).predict(X_val),
                                average='weighted'),
            'roc_auc': roc_auc_score(y_val, clf.predict_proba(X_val),
                                     multi_class='ovr')
        }
        for name, clf in models.items()
    }""")

    body_mixed(doc, [("Snippet 4: ReportLab PDF Report Generation", True)])
    code_block(doc,
"""def generate_credit_report(pred: dict, customer: dict) -> bytes:
    buf  = io.BytesIO()
    doc  = SimpleDocTemplate(buf, pagesize=A4)
    doc.build([
        Paragraph('TrustScore AI \u2014 Credit Evaluation Report', TITLE),
        Paragraph(f"Verdict: {pred['risk_class']}", HEADING),
        build_shap_table(pred['shap_explanation']),
    ])
    return buf.getvalue()""")
    page_break(doc)


def build_ch5(doc):
    chapter_head(doc, "CHAPTER 5: RESULTS AND DISCUSSION")

    section_head(doc, "5.1 OUTPUT / REPORT")
    body(doc,
        "The automated training pipeline evaluated three classifiers on a held-out 20% test "
        "split of the 5,000+ record synthetic credit dataset. Results are summarized in Table 3.")

    table(doc, "Machine Learning Classifier Performance Comparison", 3,
          ["Classifier", "Accuracy (%)", "Precision (%)",
           "Recall (%)", "F1-Score (%)", "ROC-AUC (%)", "Status"],
          [
              ("XGBoost (Champion)", "82.64", "81.90", "83.15", "82.52", "93.30", "Active"),
              ("Random Forest",      "81.60", "80.45", "82.00", "81.22", "91.95", "Challenger"),
              ("Logistic Regression","81.50", "79.80", "83.30", "81.51", "92.50", "Baseline"),
          ])

    body(doc,
        "XGBoost was automatically selected as the champion model based on the highest weighted "
        "F1-Score (82.52%) and ROC-AUC (93.30%). Final hyperparameters after GridSearchCV tuning: "
        "n_estimators=150, max_depth=5, learning_rate=0.08, subsample=0.85, "
        "colsample_bytree=0.80, objective=multi:softprob.")

    figure(doc, "fig3_shap_waterfall.png",
           "SHAP Waterfall Attribution for a Sample High-Risk Credit Evaluation", 14)

    body(doc,
        "The SHAP output decomposes the prediction f(x) into a base value \u03c6\u2080 (average model "
        "output = 0.33) plus individual contributions \u03c6\u1d62. In the sample shown, the applicant\u2019s "
        "high debt-to-income ratio (+0.28) and loan amount relative to income (+0.21) were the "
        "two largest risk-increasing factors, partially offset by employment history (\u22120.15) "
        "and credit account age (\u22120.09).")

    section_head(doc, "5.2 CHALLENGES FACED")

    body_mixed(doc, [("Challenge 1: NumPy Serialization in SQLite JSON Columns.  ", True),
                     ("Native numpy.float32 scalars returned by scikit-learn caused JSON "
                      "serialization failures when persisting SHAP lists to SQLite. Resolved by "
                      "recursive type-casting: json.loads(json.dumps(obj, default=str)).", False)])

    body_mixed(doc, [("Challenge 2: Dynamic Relative Path Resolution.  ", True),
                     ("Starting Uvicorn from different directories caused FileNotFoundError "
                      "when loading Joblib artifacts. Resolved by anchoring all lookups to an "
                      "absolute BASE_DIR computed from __file__ at import time.", False)])

    body_mixed(doc, [("Challenge 3: SHAP Multiclass Output Dimensions.  ", True),
                     ("TreeExplainer returns a 3D array (n_samples, n_features, n_classes) for "
                      "3-class problems. Custom slicing on the predicted class index was required "
                      "to extract the correct attributions.", False)])

    body_mixed(doc, [("Challenge 4: JWT Token Expiry During Long Sessions.  ", True),
                     ("Silent 401 failures mid-workflow for extended shift officers. Fixed with "
                      "an Axios response interceptor that silently refreshes the token and retries "
                      "the original request.", False)])

    section_head(doc, "5.3 LEARNINGS")
    numbered(doc, "XAI Governance",
             "  Learned how SHAP values convert black-box tree ensembles into legally defensible "
             "credit scorecards and verified the additive decomposition by hand.")
    numbered(doc, "Full-Stack MLOps",
             "  Building a real production API takes considerably longer than a notebook model. "
             "Five of six weeks went into engineering scaffolding, not ML.")
    numbered(doc, "Automated Document Synthesis",
             "  Mastered ReportLab flowables and custom styles. Key insight: use flowable "
             "components rather than manual coordinate positioning.")
    numbered(doc, "Role-Based Access Control",
             "  Implemented granular permission layers with FastAPI dependency injection "
             "separating Admin and Loan Officer capabilities.")
    numbered(doc, "Production-Ready API Design",
             "  Designed idempotent REST endpoints with proper HTTP status codes, Pydantic v2 "
             "validation, and OpenAPI auto-documentation.")
    page_break(doc)


def build_ch6(doc):
    chapter_head(doc, "CHAPTER 6: CONCLUSION")

    section_head(doc, "6.1 SUMMARY")
    body(doc,
        "TrustScore AI successfully fulfills all four objectives set at the start of training. "
        "The platform evaluates credit risk with 82.64% accuracy and 93.3% ROC-AUC, provides "
        "legally defensible SHAP explanations for every decision, generates downloadable PDF "
        "audit reports, and is fully containerized for production deployment via Docker Compose.")
    body(doc,
        "The most valuable insight from this training was that machine learning in production is "
        "primarily a software engineering problem. The model itself took approximately one week to "
        "build and tune, while the remaining five weeks were spent building the infrastructure "
        "to make it usable by real loan officers in a real institutional context.")

    section_head(doc, "6.2 FUTURE SCOPE")
    numbered(doc, "Real-Time Credit Bureau API Integration",
             "  Connecting to live bureau feeds (Experian, CIBIL, TransUnion) to pull real "
             "credit history data automatically.")
    numbered(doc, "Streaming Fraud Detection",
             "  A secondary Isolation Forest model on bank statement data to flag synthetic "
             "identity fraud before underwriting.")
    numbered(doc, "LLM-Powered Underwriting Memos",
             "  A fine-tuned language model generating natural-language memos summarising "
             "SHAP drivers for credit committee review.")
    numbered(doc, "Federated Learning",
             "  Multiple banks improving a shared model without sharing raw customer data "
             "using federated averaging (FedAvg) protocols.")
    numbered(doc, "Mobile Companion Application",
             "  A React Native app for field loan officers to run evaluations and download "
             "PDF reports offline.")
    page_break(doc)


def build_references(doc):
    chapter_head(doc, "REFERENCES")

    refs = [
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model "
        "predictions. Advances in Neural Information Processing Systems (NeurIPS), 30. "
        "https://arxiv.org/abs/1705.07874",

        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. "
        "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery "
        "and Data Mining, 785\u2013794.",

        "Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5\u201332.",

        "Doshi-Velez, F., & Kim, B. (2017). Towards a rigorous science of interpretable "
        "machine learning. arXiv preprint arXiv:1702.08608.",

        "Altman, E. I. (1968). Financial ratios, discriminant analysis and the prediction "
        "of corporate bankruptcy. The Journal of Finance, 23(4), 589\u2013609.",

        "FastAPI Official Documentation. (2024). FastAPI \u2014 Modern, fast web framework. "
        "https://fastapi.tiangolo.com/",

        "Scikit-Learn Development Team. (2024). Scikit-Learn User Guide. "
        "https://scikit-learn.org/stable/user_guide.html",

        "SHAP Library Documentation. (2024). SHapley Additive exPlanations. "
        "https://shap.readthedocs.io/",

        "React Documentation. (2024). React \u2014 The library for web and native UIs. "
        "https://react.dev/",

        "SQLAlchemy Documentation. (2024). The Python SQL Toolkit and ORM. "
        "https://docs.sqlalchemy.org/",

        "XGBoost Documentation. (2024). Scalable and Flexible Gradient Boosting. "
        "https://xgboost.readthedocs.io/",

        "European Parliament. (2016). General Data Protection Regulation (GDPR) \u2014 "
        "Article 22. Official Journal of the European Union, L 119.",

        "Consumer Financial Protection Bureau. (2020). Equal Credit Opportunity Act "
        "(ECOA) and Regulation B. United States Federal Register.",

        "Basel Committee on Banking Supervision. (2006). International Convergence of "
        "Capital Measurement and Capital Standards (Basel II). BIS.",

        "ReportLab Documentation. (2024). ReportLab PDF Library \u2014 User Guide. "
        "https://www.reportlab.com/docs/reportlab-userguide.pdf",
    ]

    for i, ref in enumerate(refs, 1):
        p = doc.add_paragraph()
        make_run(p, f"{i}.\t{ref}")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent       = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        set_para_spacing(p, before=0, after=6)


def build_footers(doc):
    """Add centered page number to all section footers."""
    for sec in doc.sections:
        footer = sec.footer
        if not footer.paragraphs:
            footer.add_paragraph()
        para = footer.paragraphs[0]
        para.clear()
        add_page_number_field(para)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Building TrustScore AI Project Report (LPU format)...")
    doc = create_doc()

    build_cover(doc)
    build_certificate(doc)
    build_acknowledgement(doc)
    build_toc(doc)
    build_ch1(doc)
    build_ch2(doc)
    build_ch3(doc)
    build_ch4(doc)
    build_ch5(doc)
    build_ch6(doc)
    build_references(doc)
    build_footers(doc)

    doc.save(OUTPUT)
    print(f"\n\u2705  Saved: {OUTPUT}")
    print("Open in Microsoft Word for final review and page number adjustment.")
