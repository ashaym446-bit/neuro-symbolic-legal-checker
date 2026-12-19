"""
Generates BOTH:
  1. FULL_CODE_AND_PROJECT_BLUEPRINT.pdf  (Printable Textbook-Style Master Blueprint)
  2. FULL_CODE_AND_PROJECT_BLUEPRINT.html (Interactive Self-Contained HTML Blueprint)

Pulls real records directly from data/legal_clauses_dataset.json,
data/financial_lexicon.json, data/training_metrics.json, sample_contracts/,
and embeds all 3 custom technical diagrams + 3 real live app screenshots.
"""

import base64
import html
import json
import os
import textwrap
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image as RLImage,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def register_editorial_fonts():
    font_map = {
        "EdSerif": "C:/Windows/Fonts/georgia.ttf",
        "EdSerifBold": "C:/Windows/Fonts/georgiab.ttf",
        "EdSerifItalic": "C:/Windows/Fonts/georgiai.ttf",
        "EdSansLight": "C:/Windows/Fonts/segoeuil.ttf",
        "EdSans": "C:/Windows/Fonts/segoeui.ttf",
        "EdSansBold": "C:/Windows/Fonts/segoeuib.ttf",
        "EdSansItalic": "C:/Windows/Fonts/segoeuii.ttf",
        "EdMono": "C:/Windows/Fonts/consola.ttf",
    }
    for name, path in font_map.items():
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily(
        "EdSans", normal="EdSans", bold="EdSansBold", italic="EdSansItalic", boldItalic="EdSansBold"
    )
    pdfmetrics.registerFontFamily(
        "EdSerif", normal="EdSerif", bold="EdSerifBold", italic="EdSerifItalic", boldItalic="EdSerifBold"
    )


GITHUB_REPO_URL = "https://github.com/ashaym446-bit/neuro-symbolic-legal-checker/blob/main"


def gh_url(file_path, l_start=None, l_end=None):
    base = f"{GITHUB_REPO_URL}/{file_path}"
    if l_start is not None and l_end is not None:
        return f"{base}#L{l_start}-L{l_end}"
    if l_start is not None:
        return f"{base}#L{l_start}"
    return base


def gh_link(file_path, l_start=None, l_end=None, label=None):
    if label is None:
        if l_start is not None and l_end is not None:
            label = f"{file_path} (Lines {l_start}-{l_end})"
        elif l_start is not None:
            label = f"{file_path} (Line {l_start})"
        else:
            label = file_path
    url = gh_url(file_path, l_start, l_end)
    return f'<a class="git-link" href="{url}" target="_blank" rel="noopener">{html.escape(label)}</a>'


def git_pdf(file_path, l_start=None, l_end=None, prefix="Git Code"):
    if l_start is not None and l_end is not None:
        txt = f"{file_path} (Lines {l_start}-{l_end})"
    elif l_start is not None:
        txt = f"{file_path} (Line {l_start})"
    else:
        txt = file_path
    url = gh_url(file_path, l_start, l_end)
    return (
        f"<font color='#0f766e'><b>{html.escape(prefix)}:</b> "
        f"<a href='{url}' color='#0f766e'><code>{html.escape(txt)}</code></a></font>"
    )


LABEL_GIT_LINES = {
    "LEVERAGE_RATIO_CAP": ("data/build_dataset.py", 40, 61, "core/custom_translator.py", 305, 333),
    "ACQUISITION_STEP_UP": ("data/build_dataset.py", 63, 91, "core/custom_translator.py", 335, 356),
    "HARD_DEBT_CEILING": ("data/build_dataset.py", 93, 120, "core/custom_translator.py", 358, 390),
    "COVERAGE_RATIO_FLOOR": ("data/build_dataset.py", 122, 140, "core/custom_translator.py", 392, 411),
    "MINIMUM_LIQUIDITY_FLOOR": ("data/build_dataset.py", 142, 164, "core/custom_translator.py", 413, 443),
    "MAXIMUM_MONETARY_CAP": ("data/build_dataset.py", 166, 187, "core/custom_translator.py", 358, 390),
    "TEMPORAL_CURE_PERIOD": ("data/build_dataset.py", 189, 208, "core/custom_translator.py", 445, 460),
    "TEMPORAL_ACCELERATION_TRIGGER": ("data/build_dataset.py", 210, 228, "core/custom_translator.py", 462, 477),
    "BOILERPLATE_OR_OVERRIDE": ("data/build_dataset.py", 230, 253, "core/custom_translator.py", 257, 265),
}


LABEL_NOTES = {
    "LEVERAGE_RATIO_CAP": (
        "LEVERAGE RATIO CAP<br/><i>(Normal Debt Limit)</i>",
        "Max loan allowed relative to profit (e.g., max 3x profit).",
        "Sir, this teaches our AI how banks set a baseline borrowing multiple compared to earnings."
    ),
    "ACQUISITION_STEP_UP": (
        "ACQUISITION STEP-UP<br/><i>(Expansion Limit)</i>",
        "Allows higher debt limit (e.g., 4x profit) when buying a company.",
        "Contracts often allow a temporary step-up during acquisitions, which can clash with fixed dollar caps."
    ),
    "HARD_DEBT_CEILING": (
        "HARD DEBT CEILING<br/><i>(Fixed Money Cap)</i>",
        "Strict dollar ceiling (e.g., max $25M whenever profit drops below $8M).",
        "This represents an absolute money cap that collides with flexible ratio rules."
    ),
    "COVERAGE_RATIO_FLOOR": (
        "COVERAGE RATIO FLOOR<br/><i>(Minimum Profit Cushion)</i>",
        "Profit must stay at least 3x higher than interest payments.",
        "This ensures the borrower always earns enough profit to pay interest on time."
    ),
    "MINIMUM_LIQUIDITY_FLOOR": (
        "MINIMUM LIQUIDITY FLOOR<br/><i>(Emergency Cash Floor)</i>",
        "Minimum ready cash the company must always keep in the bank.",
        "This forces a safety cash reserve that the company cannot fall below."
    ),
    "MAXIMUM_MONETARY_CAP": (
        "MAXIMUM MONETARY CAP<br/><i>(Spending / Sweep Cap)</i>",
        "Upper limit on annual CapEx spending or retained cash after bank sweep.",
        "In Contract 4, this sweep cap fights with Minimum Liquidity to prove an impossible Catch-22 deadlock."
    ),
    "TEMPORAL_CURE_PERIOD": (
        "TEMPORAL CURE PERIOD<br/><i>(Grace Days)</i>",
        "Mandatory days (e.g., 15 or 30 days) given to fix a late payment.",
        "This extracts borrower grace windows so our solver catches deadline contradictions."
    ),
    "TEMPORAL_ACCELERATION_TRIGGER": (
        "TEMPORAL ACCELERATION<br/><i>(Early Loan Recall)</i>",
        "Days unpaid (e.g., 5 days) before bank demands the entire loan back.",
        "If recall days are shorter than grace days, our solver proves a procedural deadlock."
    ),
    "BOILERPLATE_OR_OVERRIDE": (
        "BOILERPLATE / OVERRIDE<br/><i>(Standard / Tie-Breaker)</i>",
        "General legal sentences OR conflict tie-breakers ('stricter rule wins').",
        "Our neural net filters out administrative boilerplate AND detects protective override clauses."
    ),
}


def load_real_project_data():
    with open("data/legal_clauses_dataset.json", "r", encoding="utf-8") as f:
        dataset = json.load(f)
    with open("data/financial_lexicon.json", "r", encoding="utf-8") as f:
        lexicon = json.load(f)
    with open("data/training_metrics.json", "r", encoding="utf-8") as f:
        metrics = json.load(f)
    with open("sample_contracts/contract_1_leverage_conflict.txt", "r", encoding="utf-8") as f:
        c1_txt = f.read()

    # Pick 1 real sample per class from dataset['train']
    real_samples = []
    seen = set()
    for item in dataset["train"]:
        if item["label"] not in seen:
            seen.add(item["label"])
            real_samples.append(item)
        if len(real_samples) == 9:
            break

    return dataset, lexicon, metrics, c1_txt, real_samples


# =====================================================================
# 1. BUILD COMPREHENSIVE PDF MASTER BLUEPRINT
# =====================================================================

def build_pdf_blueprint(dataset, lexicon, metrics, c1_txt, real_samples):
    register_editorial_fonts()
    pdf_path = "FULL_CODE_AND_PROJECT_BLUEPRINT.pdf"
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    # Large, Comfortable Book-Grade Typography: Georgia Serif Headings + Lighter Segoe UI Subheadings & Body
    s_title = ParagraphStyle(
        "BPTitle", parent=styles["Heading1"], fontName="EdSerifBold",
        fontSize=24, leading=30, textColor=colors.HexColor("#111827"), alignment=1, spaceAfter=6
    )
    s_sub = ParagraphStyle(
        "BPSub", parent=styles["Normal"], fontName="EdSansLight",
        fontSize=12.5, leading=17, textColor=colors.HexColor("#475569"), alignment=1, spaceAfter=14
    )
    s_ch = ParagraphStyle(
        "BPCh", parent=styles["Heading1"], fontName="EdSerifBold",
        fontSize=17.5, leading=23, textColor=colors.HexColor("#111827"), spaceBefore=16, spaceAfter=8
    )
    s_h2 = ParagraphStyle(
        "BPH2", parent=styles["Heading2"], fontName="EdSansLight",
        fontSize=13.5, leading=18, textColor=colors.HexColor("#1e293b"), spaceBefore=12, spaceAfter=6
    )
    s_body = ParagraphStyle(
        "BPBody", parent=styles["Normal"], fontName="EdSans",
        fontSize=11.5, leading=17.5, textColor=colors.HexColor("#1e293b"), spaceAfter=8
    )
    s_code = ParagraphStyle(
        "BPCode", parent=styles["Code"], fontName="EdMono",
        fontSize=9.6, leading=13.8, textColor=colors.HexColor("#0f172a"),
        backColor=colors.HexColor("#f8fafc"), borderPadding=6, leftIndent=2, rightIndent=2, spaceAfter=6
    )
    s_th = ParagraphStyle(
        "BPTH", parent=styles["Normal"], fontName="EdSerifBold",
        fontSize=10.8, leading=14.5, textColor=colors.white
    )
    s_tc = ParagraphStyle(
        "BPTC", parent=styles["Normal"], fontName="EdSans",
        fontSize=10.5, leading=15, textColor=colors.HexColor("#0f172a")
    )
    s_tcb = ParagraphStyle(
        "BPTCB", parent=s_tc, fontName="EdSansBold", textColor=colors.HexColor("#1e3a8a")
    )

    def add_img(story, rel_path, caption_text, width_in=7.35):
        if os.path.exists(rel_path):
            from PIL import Image as PILImg
            with PILImg.open(rel_path) as im:
                w, h = im.size
            aspect = h / float(w)
            disp_w = width_in * inch
            disp_h = disp_w * aspect
            if disp_h > 5.8 * inch:
                disp_h = 5.8 * inch
                disp_w = disp_h / aspect
            img_flow = RLImage(rel_path, width=disp_w, height=disp_h)
            img_flow.hAlign = "CENTER"
            story.append(img_flow)
            cap_style = ParagraphStyle("Cap", parent=s_body, fontSize=10, leading=14, textColor=colors.HexColor("#475569"), alignment=1)
            story.append(Paragraph(f"<i>{caption_text}</i>", cap_style))
            story.append(Spacer(1, 10))

    def add_code_box(story, code_text):
        wrapped_lines = []
        for raw_ln in code_text.strip().splitlines():
            if len(raw_ln) <= 78:
                wrapped_lines.append(raw_ln)
            else:
                wrapped_lines.extend(textwrap.wrap(raw_ln, width=78, subsequent_indent="    "))
        t = Table([[Preformatted("\n".join(wrapped_lines), s_code)]], colWidths=[7.4 * inch])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#cbd5e1")),
            ("PADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 10))

    def add_two_col_with_sidenote(story, left_html: str, notes_list: list):
        # Render main explanation in large 11.5pt font, followed immediately by a spacious Side-Note Glossary Card (10.5pt)
        story.append(Paragraph(left_html, s_body))
        note_lines = ["<b>Side-Note Word Meanings (Quick Glossary):</b>"]
        for term, meaning in notes_list:
            note_lines.append(f"• <b>{term}:</b> {meaning}")
        note_style = ParagraphStyle(
            "SideNote", parent=s_body, fontSize=10.5, leading=15.5, textColor=colors.HexColor("#1e293b")
        )
        t = Table(
            [[Paragraph("<br/>".join(note_lines), note_style)]],
            colWidths=[7.4 * inch],
        )
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fefce8")),
            ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#eab308")),
            ("PADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 12))

    story = []

    # ---------------- COVER / HEADER ----------------
    story.append(Paragraph("COMPLETE CODE & ARCHITECTURE BLUEPRINT", s_title))
    story.append(Paragraph("Neuro-Symbolic Legal Invariant Checker • Simple Small-Number Examples, Side-Note Glossary & Full Code Guide", s_sub))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#d4a853"), spaceAfter=8))

    # Dedicated 60-Second Master Pitch Box
    story.append(Paragraph("Ready-to-Speak 60-Second Professor Pitch (No Technical Jargon)", s_h2))
    pitch_box_style = ParagraphStyle(
        "PitchBox", parent=s_body, fontSize=11.0, leading=16.5, textColor=colors.HexColor("#0f172a")
    )
    pitch_html = (
        "<b>1. Start With Why (10 sec):</b> \"Sir, when a company takes a massive corporate loan, different lawyers write "
        "different pages of a 100-page contract. Without realizing it, two rules accidentally contradict each other.\"<br/><br/>"
        "<b>2. Give the Tiny Example (15 sec):</b> \"Think of it simply: Rule A says 'If you buy another shop, you can borrow up "
        "to 4x your profit.' Rule B says 'If your profit is under ₹10, never borrow over ₹30.' If profit is ₹8, Rule A promises ₹32, "
        "but Rule B makes ₹32 illegal! ChatGPT guesses words probabilistically and misses these exact boundary traps.\"<br/><br/>"
        "<b>3. Explain What We Built From Scratch (20 sec):</b> \"We built the entire system ourselves without external AI APIs or "
        f"Microsoft Z3. First, our own NumPy 3-Layer Neural Network ({git_pdf('core/custom_neural_net.py', 89, 216, prefix='MLP')}, trained on "
        f"1,170 clauses from {git_pdf('data/build_dataset.py', 26, 281, prefix='Data')}) classifies each sentence and our compiler "
        f"({git_pdf('core/custom_translator.py', 242, 614, prefix='AST')}) turns English into math formulas. Second, our Pure-Python Simplex Math Solver "
        f"({git_pdf('core/custom_smt_solver.py', 333, 917, prefix='Solver')}) checks every possible number using exact fractions in under 15 ms.\"<br/><br/>"
        f"<b>4. Show the Payoff (15 sec):</b> \"When two rules clash, our explainer ({git_pdf('core/explainer.py', 17, 96, prefix='Redline')}) "
        "pinpoints the exact breaking numbers and writes the corrected legal sentence. When we apply that fix live, the solver re-checks and proves 0 violations!\""
    )
    t_pitch = Table([[Paragraph(pitch_html, pitch_box_style)]], colWidths=[7.4 * inch])
    t_pitch.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ("BOX", (0, 0), (-1, -1), 1.2, colors.HexColor("#2563eb")),
        ("PADDING", (0, 0), (-1, -1), 11),
    ]))
    story.append(t_pitch)
    story.append(Spacer(1, 10))

    add_two_col_with_sidenote(
        story,
        "<b>The Problem Explained With Tiny Numbers (Tea-Shop Example):</b><br/>"
        "Forget millions of dollars — imagine you run a small shop and sign a 50-page bank loan with two rules written by two different lawyers:<br/>"
        "• <b>Rule A (Page 5):</b> <i>'Normally you can borrow up to <b>3x</b> your profit. Provided, however, that if you buy the shop next door (Acquisition), you can borrow up to <b>4x</b> your profit.'</i><br/>"
        "• <b>Rule B (Page 40):</b> <i>'Whenever your profit is <b>under ₹10</b>, your loan can <b>NEVER cross ₹30</b>.'</i><br/><br/>"
        "<b>Look what happens when your profit is ₹8 (which is under ₹10):</b><br/>"
        "• On a normal day (3x): <code>3 x ₹8 = ₹24</code> (Safely under ₹30 — No problem!).<br/>"
        "• When buying the next-door shop (4x): Rule A says you can legally borrow <code>4 x ₹8 = ₹32</code>, "
        "but Rule B says anything over <code>₹30</code> is <b>ILLEGAL</b>!<br/>"
        "<i>(In our app's Contract 1, it is this exact same trap — just scaled to Millions: $30M cap when profit &lt; $8M, breaking at $7.56M x 4 = $30.25M!)</i>",
        [
            ("Covenant", "A strict rule or promise inside a bank loan contract."),
            ("EBITDA", "Pure operating profit (data/financial_lexicon.json Lines 44-57)."),
            ("Leverage Ratio", "Loan divided by Profit (total_debt / ebitda, financial_lexicon.json Lines 151-163)."),
            ("Acquisition", "Buying another business (detected via custom_translator.py Lines 335-356)."),
            ("Proviso", "'Except when...' rule split at '; provided, however, that' (custom_translator.py Lines 111-115)."),
            ("Step-Up", "Temporary borrowing jump (3.5x -> 4.0x) handled at custom_translator.py Lines 335-356."),
            ("Redline", "Suggested legal fix generated by core/explainer.py (Lines 17-96)."),
        ]
    )

    # ---------------- CHAPTER 1: ARCHITECTURE & FILE MAP ----------------
    story.append(Paragraph("Chapter 1: System Architecture & Complete Codebase Map", s_ch))
    add_img(
        story,
        "assets/images/diagram_1_full_architecture.png",
        "Figure 1: Complete 6-Stage Execution Architecture & Module Blueprint across core/, data/, and app.py."
    )

    file_rows = [
        [Paragraph("Git File Path &amp; Lines", s_th), Paragraph("Simple Role", s_th), Paragraph("What It Does &amp; Exact Code Location", s_th)],
        [Paragraph(f"<code>data/<br/>build_dataset.py</code><br/>{git_pdf('data/build_dataset.py', 1, 290, prefix='Full File')}", s_tcb), Paragraph("Training Data Builder", s_tc), Paragraph("Creates 1,170 labeled bank-loan clauses across 9 classes (<code>CLASSES</code> Lines 13-23, <code>build_corpus()</code> Lines 26-281, 80/20 split Lines 255-268, JSON write Lines 284-290).", s_tc)],
        [Paragraph(f"<code>data/<br/>legal_clauses_dataset.json</code><br/>{git_pdf('data/legal_clauses_dataset.json', prefix='Dataset JSON')}", s_tcb), Paragraph("Stored Study &amp; Exam Data", s_tc), Paragraph("Stores 936 training samples and 234 unseen test samples generated by <code>data/build_dataset.py</code> (Lines 284-290).", s_tc)],
        [Paragraph(f"<code>data/<br/>financial_lexicon.json</code><br/>{git_pdf('data/financial_lexicon.json', 1, 185, prefix='Full File')}", s_tcb), Paragraph("Banking Dictionary", s_tc), Paragraph("Maps 80+ legal phrases across 11 variable groups (Lines 2-150), standard ratios (Lines 151-163), and word numbers (Lines 164-185).", s_tc)],
        [Paragraph(f"<code>core/<br/>custom_neural_net.py</code><br/>{git_pdf('core/custom_neural_net.py', 1, 352, prefix='Full File')}", s_tcb), Paragraph("Clause-Reader Neural Net", s_tc), Paragraph("<code>LegalTfidfVectorizer</code> (Lines 23-86), 3-layer <code>FromScratchNeuralClassifier</code> with ReLU/Softmax/Adam (Lines 89-216), and <code>TrainedLegalClausePipeline</code> (Lines 219-345).", s_tc)],
        [Paragraph(f"<code>core/<br/>custom_translator.py</code><br/>{git_pdf('core/custom_translator.py', 1, 614, prefix='Full File')}", s_tcb), Paragraph("English-to-Math Translator", s_tc), Paragraph("Splits sections &amp; provisos (Lines 82-119), links longest-match lexicon entities (Lines 158-183), compiles formulas (Lines 242-495), and synthesizes invariants (Lines 501-614).", s_tc)],
        [Paragraph(f"<code>core/<br/>dsl_schema.py</code><br/>{git_pdf('core/dsl_schema.py', 1, 67, prefix='Full File')}", s_tcb), Paragraph("Strict Blueprint Formats", s_tc), Paragraph("Pydantic v2 models: enums (Lines 5-15), <code>ContractVariable</code> (16-20), <code>ContractClause</code> (22-28), <code>LegalInvariant</code> (30-36), <code>ContractAST</code> (38-44), and report schemas (46-67).", s_tc)],
        [Paragraph(f"<code>core/<br/>custom_smt_solver.py</code><br/>{git_pdf('core/custom_smt_solver.py', 1, 917, prefix='Full File')}", s_tcb), Paragraph("Math Logic Prover", s_tc), Paragraph("<code>LinearExpr</code> &amp; AST (Lines 36-131), <code>CustomFormulaParser</code> (138-326), <code>ExactRationalSimplex</code> (333-542), <code>CustomDPLLTVerifier</code> (549-811), and <code>verify_contract()</code> (818-917).", s_tc)],
        [Paragraph(f"<code>core/<br/>explainer.py</code><br/>{git_pdf('core/explainer.py', 1, 96, prefix='Full File')}", s_tcb), Paragraph("Plain-English Fix Writer", s_tc), Paragraph("<code>LegalExplainer.explain_counterexample()</code> (Lines 17-96) turns rational counterexamples into human diagnoses &amp; redlines across Cases 1-4 (Lines 33-94).", s_tc)],
        [Paragraph(f"<code>core/<br/>parser.py</code><br/>{git_pdf('core/parser.py', 1, 24, prefix='Full File')}", s_tcb), Paragraph("PDF &amp; Text Reader", s_tc), Paragraph("<code>extract_text_from_file()</code> (Lines 4-23) decodes TXT uploads and extracts raw text from PDF pages via <code>pypdf.PdfReader</code>.", s_tc)],
        [Paragraph(f"<code>app.py</code><br/>{git_pdf('app.py', 1, 473, prefix='Full File')}", s_tcb), Paragraph("Web Dashboard", s_tc), Paragraph("Streamlit UI: styling (Lines 23-76), Sidebar (95-141), Live Sandbox (163-218), 4-Step Proof Report (224-357), NN Tab (360-410), Architecture Tab (412-437), Benchmark Tab (440-473).", s_tc)],
        [Paragraph(f"<code>tests/<br/>test_verifier.py</code><br/>{git_pdf('tests/test_verifier.py', 1, 91, prefix='Full File')}", s_tcb), Paragraph("Auto Self-Check Tests", s_tc), Paragraph("Runs 6 automated verification tests (Lines 17-87): NN accuracy check + end-to-end checks on Contracts 1-4 and Redline cure proof.", s_tc)],
    ]
    t_files = Table(file_rows, colWidths=[2.35 * inch, 1.35 * inch, 3.7 * inch])
    t_files.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#cbd5e1")),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t_files)
    story.append(PageBreak())

    # ---------------- CHAPTER 2: REAL DATA BLUEPRINT ----------------
    story.append(Paragraph("Chapter 2: Real Data Blueprint — Where Data Comes From & Real Samples", s_ch))
    story.append(Paragraph(
        "<b>Where did <code>data/build_dataset.py</code> come from?</b><br/>"
        f"{git_pdf('data/build_dataset.py', 13, 290, prefix='Git Generator Code')}<br/>"
        "Real corporate bank loan contracts are private deals, and no public Kaggle dataset labels legal covenants into SMT "
        "mathematical formula classes. Therefore, we built <code>data/build_dataset.py</code> from scratch using standard "
        "Loan Market Association (LMA) and SEC EDGAR credit agreement clause templates.<br/><br/>"
        "<b>How <code>build_corpus(seed=42)</code> (Lines 26-281) constructs 1,170 clauses:</b><br/>"
        "The 9 covenant labels are declared in <code>CLASSES</code> (<b>Lines 13-23</b>). Every legal sentence is assembled from interchangeable subjects, "
        "legal verbs, financial metrics, and thresholds across Lines 40-253 (130 varied sentences per class = <b>1,170 total clauses</b>), "
        "then stratified 80/20 into <b>936 Training</b> and <b>234 Held-Out Test</b> samples (<b>Lines 255-268</b>) and saved to "
        "<code>data/legal_clauses_dataset.json</code> (<b>Lines 284-290</b>).",
        s_body
    ))

    story.append(Paragraph("2.1 Real Training Records + Plain-English Meaning &amp; What to Say (Pitch Guide)", s_h2))
    sample_rows = [[Paragraph("Category &amp; Simple Name", s_th), Paragraph("Real Clause Text + Meaning + Pitch + Exact Git Code", s_th)]]
    for s in real_samples:
        lbl = s["label"]
        nice_lbl, simple_exp, pitch_line = LABEL_NOTES.get(lbl, (lbl, "", ""))
        ds_f, ds_s, ds_e, tr_f, tr_s, tr_e = LABEL_GIT_LINES[lbl]
        right_cell = (
            f"<b>Real Dataset Clause:</b> {html.escape(s['text'])}<br/>"
            f"<b>Plain Meaning:</b> {simple_exp}<br/>"
            f"<font color='#1d4ed8'><b>Pitch Line to Tell Professor:</b> \"{pitch_line}\"</font><br/>"
            f"{git_pdf(ds_f, ds_s, ds_e, prefix='Dataset Generator')} | "
            f"{git_pdf(tr_f, tr_s, tr_e, prefix='Math Compiler')}"
        )
        sample_rows.append([
            Paragraph(f"<b>{nice_lbl}</b>", s_tcb),
            Paragraph(right_cell, s_tc),
        ])
    t_samp = Table(sample_rows, colWidths=[2.1 * inch, 5.3 * inch])
    t_samp.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#cbd5e1")),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(t_samp)
    story.append(Spacer(1, 6))

    story.append(Paragraph("2.2 Real Excerpt From data/financial_lexicon.json (Lines 1-185)", s_h2))
    story.append(Paragraph(
        f"{git_pdf('data/financial_lexicon.json', 1, 185, prefix='Full Lexicon File')}<br/>"
        "• <b>11 Canonical Variable Groups (Lines 2-150):</b> <code>senior_debt</code> (3-15), <code>total_debt</code> (16-32), "
        "<code>ebitdar</code> (33-43), <code>ebitda</code> (44-57), <code>interest_expense</code> (58-70), <code>fixed_charges</code> (71-83), "
        "<code>unrestricted_cash</code> (84-97), <code>net_worth</code> (98-109), <code>capex</code> (110-121), <code>mandatory_grace_period_days</code> (122-136), "
        "and <code>acceleration_threshold_days</code> (137-149).<br/>"
        "• <b>Ratio Definitions (Lines 151-163) &amp; Written Number Words (Lines 164-185):</b> Maps named ratios to numerator/denominator pairs and words like <i>'thirty'</i> to <code>30</code>.",
        s_body
    ))
    lex_excerpt = json.dumps({
        "total_debt": lexicon["variables"]["total_debt"],
        "mandatory_grace_period_days": lexicon["variables"]["mandatory_grace_period_days"],
        "ratio_definitions_sample": {
            "consolidated leverage ratio": ["total_debt", "ebitda"],
            "consolidated fixed charge coverage ratio": ["ebitdar", "fixed_charges"],
        }
    }, indent=2)
    add_code_box(story, lex_excerpt)
    story.append(PageBreak())

    # ---------------- CHAPTER 3: NEURAL NETWORK CODE BLUEPRINT ----------------
    story.append(Paragraph("Chapter 3: Code Blueprint — From-Scratch NumPy Neural Network (core/custom_neural_net.py)", s_ch))
    add_img(
        story,
        "assets/images/diagram_2_neural_inside.png",
        "Figure 2: Internal Data Flow of our 3-Layer NumPy MLP Classifier & Legal TF-IDF Vectorizer (core/custom_neural_net.py Lines 23-345)."
    )

    ch3_index_html = (
        "<b>Exact File &amp; Line Reference Inside the Neural Classifier:</b><br/><br/>"
        f"• <b>TF-IDF Vectorizer &amp; Token Normalizer:</b> <code>preprocess_and_tokenize()</code> (L31-42), <code>fit()</code> (L44-65), <code>transform()</code> (L67-86) &mdash; {git_pdf('core/custom_neural_net.py', 23, 86, prefix='Git')}<br/>"
        f"• <b>3-Layer NumPy MLP &amp; Adam Optimizer:</b> <code>__init__</code> He init (L96-113), <code>_relu</code>/<code>_softmax</code> (L115-123), <code>forward()</code> (L125-133), <code>fit()</code> Backprop + Adam (L135-209), <code>predict_proba()</code> (L211-216) &mdash; {git_pdf('core/custom_neural_net.py', 89, 216, prefix='Git')}<br/>"
        f"• <b>Training &amp; Model Artifact Persistence:</b> <code>train_from_dataset()</code> (L233-314), <code>load()</code> (L316-336), <code>classify_clause()</code> (L338-344) &mdash; {git_pdf('core/custom_neural_net.py', 219, 345, prefix='Git')}"
    )
    t_ch3_idx = Table([[Paragraph(ch3_index_html, ParagraphStyle("Ch3Idx", parent=s_body, fontSize=10.3, leading=15.0))]], colWidths=[7.4 * inch])
    t_ch3_idx.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f0fdf4")),
        ("BOX", (0, 0), (-1, -1), 1.1, colors.HexColor("#15803d")),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(t_ch3_idx)
    story.append(Spacer(1, 8))

    add_two_col_with_sidenote(
        story,
        "<b>3.1 Semantic Normalization &amp; TF-IDF Vectorizer:</b><br/>"
        f"{git_pdf('core/custom_neural_net.py', 23, 86, prefix='Vectorizer Code')}<br/>"
        "In <code>LegalTfidfVectorizer.preprocess_and_tokenize()</code> (<b>Lines 31-42</b>), we replace any dollar figure (<code>$30</code> or <code>$30,000,000</code>) "
        "with <code>__usd_amount__</code>, any ratio (<code>4.0x</code>) with <code>__ratio_val__</code>, and day counts with <code>__business_days__</code>. "
        "Then <code>fit()</code> (<b>Lines 44-65</b>) and <code>transform()</code> (<b>Lines 67-86</b>) compute L2-normalized unigram + bigram scores across 1,121 features.",
        [
            ("Lexicon", "Dictionary mapping 80+ banking phrases (data/financial_lexicon.json L2-150)."),
            ("Unigram / Bigram", "1-word & 2-word tokens built in preprocess_and_tokenize (L31-42)."),
            ("TF-IDF", "Importance weights computed in LegalTfidfVectorizer.fit (L44-65)."),
            ("MLP", "3-Layer Perceptron in FromScratchNeuralClassifier (L89-216)."),
            ("ReLU & Softmax", "Activations implemented at _relu (L115-117) & _softmax (L119-123)."),
            ("Backprop & Adam", "45-epoch Chain Rule & Adam updates inside fit() (L135-209)."),
        ]
    )
    add_code_box(story, """
# Exact snippet from core/custom_neural_net.py — LegalTfidfVectorizer (Lines 31-42, 44-86)
s = re.sub(r"\\$\\s*\\d[\\d,]*(?:\\.\\d+)?", " __usd_amount__ ", text.lower())
s = re.sub(r"\\b\\d+\\.\\d+\\s*(?:to\\s*1\\.00|times|x)\\b", " __ratio_val__ ", s)
tokens = re.findall(r"[a-z_]+", s)
bigrams = [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
# IDF Weighting (Lines 44-65) & L2 norm (Lines 67-86)
""")

    story.append(Paragraph("3.2 3-Layer MLP Forward Pass, Analytical Backpropagation &amp; Adam (Lines 89-216 &amp; 219-345)", s_h2))
    story.append(Paragraph(
        f"{git_pdf('core/custom_neural_net.py', 89, 216, prefix='Classifier Code')} | "
        f"{git_pdf('core/custom_neural_net.py', 233, 344, prefix='Training Pipeline')}<br/>"
        "<b>How to understand this code:</b> <code>FromScratchNeuralClassifier.__init__</code> (<b>Lines 96-113</b>) initializes "
        "three weight matrices (<code>W1: 1121x128</code>, <code>W2: 128x64</code>, <code>W3: 64x9</code>) with He scaling. "
        "<code>forward()</code> (<b>Lines 125-133</b>) runs two ReLU layers + Softmax, while <code>fit()</code> (<b>Lines 135-209</b>) computes "
        "Cross-Entropy + L2 loss and exact Chain Rule backpropagation (<code>dz3 -> dz2 -> dz1</code>) with Adam updates. "
        "<code>TrainedLegalClausePipeline.train_from_dataset()</code> (<b>Lines 233-314</b>) trains on FinCov-1170 and saves <code>data/trained_legal_nn.npz</code> &amp; <code>data/training_metrics.json</code>.",
        s_body
    ))
    add_code_box(story, """
# Forward Pass (core/custom_neural_net.py Lines 125-133)
z1 = X @ self.W1 + self.b1;   a1 = np.maximum(0.0, z1)   # Layer 1 + _relu (L115-117)
z2 = a1 @ self.W2 + self.b2;  a2 = np.maximum(0.0, z2)   # Layer 2 + _relu (L115-117)
z3 = a2 @ self.W3 + self.b3;  probs = softmax(z3)        # Output Layer (_softmax L119-123)

# Analytical Backpropagation & Adam Optimizer (Lines 135-209)
dz3 = probs.copy();  dz3[np.arange(bsz), yb] -= 1.0;  dz3 /= bsz
dW3 = a2.T @ dz3 + l2_reg * self.W3
dz2 = (dz3 @ self.W3.T) * (z2 > 0)
dW2 = a1.T @ dz2 + l2_reg * self.W2
dz1 = (dz2 @ self.W2.T) * (z1 > 0)
dW1 = X.T @ dz1 + l2_reg * self.W1
""")

    add_img(
        story,
        "assets/images/live_03_neural_training_metrics.png",
        "Figure 3: Real Live Screenshot of Tab 2 showing the 45-Epoch Loss Curve (1.077 -> 0.010) and 100% Test F1 across 234 Unseen Clauses."
    )
    story.append(PageBreak())

    # ---------------- CHAPTER 4: COMPILER & INVARIANT SYNTHESIZER ----------------
    story.append(Paragraph("Chapter 4: Code Blueprint — Legal-to-AST Compiler &amp; Invariant Synthesizer", s_ch))
    story.append(Paragraph(
        f"{git_pdf('core/custom_translator.py', 44, 614, prefix='Translator Code')} | "
        f"{git_pdf('core/dsl_schema.py', 5, 44, prefix='AST Schema Code')}<br/>"
        "Once <code>core/neural_extractor.py</code> (Lines 8-12) delegates to <code>CustomLegalTranslator</code>, every sentence "
        "is compiled into typed Pydantic structures in <code>core/dsl_schema.py</code> (<code>ContractVariable</code> L16-20, "
        "<code>ContractClause</code> L22-28, <code>LegalInvariant</code> L30-36, <code>ContractAST</code> L38-44):",
        s_body
    ))
    story.append(Paragraph(
        "• <b>Step A — Header &amp; Proviso Splitting (<code>_parse_header_metadata</code> L66-80, <code>_segment_sections</code> L82-119):</b> "
        "Extracts Borrower/Lender metadata, splits <code>Section X.XX</code> headers, and divides nested provisos at "
        "<code>; provided, however, that</code> (<b>Lines 111-115</b>) into base (<code>is_acquisition == False</code>) and step-up (<code>is_acquisition == True</code>) sub-clauses.<br/>"
        "• <b>Step B — Entity &amp; Longest-Match Lexicon Linking (Lines 125-236):</b> Extracts money (<code>_extract_usd_amounts</code> L125-136), ratios (L138-142), "
        "days (L144-156), conditional triggers (L205-236), and sorts all 80+ lexicon phrases by descending length in <code>_detect_variables_in_span()</code> (<b>Lines 158-183</b>).<br/>"
        "• <b>Step C — NN-Guided Formula Compilation (<code>extract_ast</code> Lines 242-495):</b> Calls <code>TrainedLegalClausePipeline.classify_clause()</code> (L252-273) "
        "and routes to category-specific compilers (L298-477), filtering boilerplate while capturing override clauses (L257-265).<br/>"
        "• <b>Step D — Cross-Clause Invariant Synthesis (<code>_synthesize_invariants</code> Lines 501-614):</b> Auto-builds safety proofs for "
        "(1) Leverage/Step-Up vs Hard Cap (<b>Lines 509-542</b>), (2) Cure Grace vs Acceleration (<b>Lines 544-559</b>), "
        "(3) Liquidity Floor vs Cash Sweep Cap (<b>Lines 561-584</b>), and (4) Domain Solvency (<b>Lines 586-612</b>).",
        s_body
    ))
    add_code_box(story, f"""
# Real Walkthrough on Contract 1 (sample_contracts/contract_1_leverage_conflict.txt):
RAW INPUT:
  Section 6.01: "...not permit Consolidated Leverage Ratio to exceed 3.50 to 1.00; provided, however,
                 that upon Material Permitted Acquisition... step up to 4.00 to 1.00..."
  Section 6.02: "...in no event shall Consolidated Total Indebtedness exceed $30,000,000 whenever
                 Consolidated EBITDA is less than $8,000,000."

COMPILED FORMULAS EMITTED BY core/custom_translator.py:
  Section 6.01          -> (is_acquisition == False) => (total_debt <= 3.5 * ebitda)
  Section 6.01(Step-Up) -> (is_acquisition == True)  => (total_debt <= 4.0 * ebitda)
  Section 6.02          -> (ebitda < 8000000)        => (total_debt <= 30000000)

AUTO-SYNTHESIZED INVARIANTS:
  INV-001 (Normal 3.5x vs Cap)  : (ebitda > 0 and ebitda < 8000000) => (3.5 * ebitda <= 30000000)  [PROVED SAFE!]
  INV-002 (Step-Up 4.0x vs Cap) : (is_acquisition == True and ebitda < 8000000 and ebitda > 0)
                                    => (4.0 * ebitda <= 30000000)                                  [VIOLATION!]
""")
    story.append(PageBreak())

    # ---------------- CHAPTER 5: PURE-PYTHON DPLL(T) + RATIONAL SIMPLEX ----------------
    story.append(Paragraph("Chapter 5: Code Blueprint — Pure-Python DPLL(T), Rational Simplex &amp; Explainer", s_ch))
    story.append(Paragraph(
        f"{git_pdf('core/custom_smt_solver.py', 1, 917, prefix='SMT Solver Code')} | "
        f"{git_pdf('core/symbolic_verifier.py', 8, 23, prefix='Verifier Entrypoint')} | "
        f"{git_pdf('core/explainer.py', 17, 96, prefix='Redline Explainer')}",
        s_body
    ))
    add_img(
        story,
        "assets/images/diagram_3_simplex_inside.png",
        "Figure 4: Step-by-Step Mathematical Proof Execution inside core/custom_smt_solver.py (Lines 36-917)."
    )

    # Chapter 5 Exact Solver Module Index Box
    ch5_index_html = (
        "<b>Exact File &amp; Line Reference Inside the SMT Prover &amp; Explainer:</b><br/><br/>"
        f"• <b>Exact Rationals &amp; Formula AST:</b> <code>LinearExpr</code> (<code>fractions.Fraction</code>, L36-69), AST nodes (L73-128), &amp; <code>CustomFormulaParser</code> ratio linearization (L138-326) &mdash; {git_pdf('core/custom_smt_solver.py', 36, 326, prefix='Git')}<br/>"
        f"• <b>Two-Phase Rational Dictionary Simplex:</b> <code>__strict_delta__</code> (L355-389), <code>pivot()</code> (L406-452), Bland's Anti-Cycling <code>run_simplex_loop()</code> (L454-486), Phase I aux feasibility (L488-518), Phase II delta max (L520-533) &mdash; {git_pdf('core/custom_smt_solver.py', 333, 542, prefix='Git')}<br/>"
        f"• <b>DPLL(T) Boolean-Theory Engine:</b> <code>_to_nnf()</code> (L570-620), Tseitin CNF <code>encode()</code> (L638-679), Integer B&amp;B <code>solve_lira_branch_and_bound()</code> (L684-709), <code>unit_propagate()</code> (L711-736), &amp; <code>dpll()</code> (L747-792) &mdash; {git_pdf('core/custom_smt_solver.py', 549, 811, prefix='Git')}<br/>"
        f"• <b>Two-Stage Non-Vacuity &amp; Refutation:</b> <code>verify_contract()</code> clause encoding (L833-841), Stage A Non-Vacuity (L852-873), &amp; Stage B Refutation <code>Phi &amp; NOT(I)</code> (L875-899) &mdash; {git_pdf('core/custom_smt_solver.py', 818, 917, prefix='Git')}<br/>"
        f"• <b>Diagnosis &amp; Legal Redline Generator:</b> <code>LegalExplainer.explain_counterexample()</code> (Cases 1-4: L33-48 Step-Up, L51-64 Temporal, L67-82 Liquidity, L85-94 General) &mdash; {git_pdf('core/explainer.py', 17, 96, prefix='Git')}"
    )
    t_ch5_idx = Table([[Paragraph(ch5_index_html, ParagraphStyle("Ch5Idx", parent=s_body, fontSize=10.3, leading=15.0))]], colWidths=[7.4 * inch])
    t_ch5_idx.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f0fdf4")),
        ("BOX", (0, 0), (-1, -1), 1.1, colors.HexColor("#15803d")),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(t_ch5_idx)
    story.append(Spacer(1, 8))

    add_two_col_with_sidenote(
        story,
        "<b>How the 5 Solver Steps Work Together (With Simple Numbers &amp; Code Lines):</b><br/>"
        "1. <b>Exact Fractions (<code>LinearExpr</code>, Lines 36-69; <code>CustomFormulaParser</code>, Lines 138-326):</b> Stores <code>1/3</code> as exact integer <code>1</code> over <code>3</code> instead of <code>0.3333333</code> and cross-multiplies ratios (L280-326) so rounding errors never happen.<br/>"
        "2. <b>Tseitin CNF &amp; DPLL (Lines 638-792):</b> Handles <code>True/False</code> logic switches (like setting <code>is_acquisition = True</code>) with fast unit propagation (L711-736) and early Simplex pruning (L747-792).<br/>"
        "3. <b>Strict Gap Trick (<code>__strict_delta__</code>, Lines 355-389):</b> To solve strict <code>&lt;</code> (like <code>profit &lt; 10</code> and <code>4*profit &gt; 30</code>), it adds variable <code>__strict_delta__</code> and maximizes it in Phase II (L520-533)!<br/>"
        "4. <b>Two-Phase Simplex + Bland's Rule (Lines 406-533):</b> <code>run_simplex_loop()</code> (L454-486) chooses smallest variable indices so pivots never cycle.<br/>"
        "5. <b>Stage A Non-Vacuity + Stage B Refutation (Lines 852-899):</b> Stage A (L852-873) catches direct Catch-22s (e.g. Cash &ge; ₹15 and Cash &le; ₹10), then Stage B (L875-899) searches for any breaking witness!",
        [
            ("AST", "ContractAST tree schema defined in core/dsl_schema.py (L38-44)."),
            ("Invariant", "Safety rule synthesized in _synthesize_invariants (translator L501-614)."),
            ("Non-Vacuity", "Stage A guard satisfaction check (smt_solver L852-873)."),
            ("Refutation", "Stage B search checking Phi AND NOT(I) (smt_solver L875-899)."),
            ("DPLL(T)", "dpll() (L747-792) + ExactRationalSimplex (L333-542)."),
            ("SAT vs UNSAT", "SAT = Bug Found! UNSAT = Proved Safe! (smt_solver L890-899)."),
            ("Redline", "Human diagnosis & fix built in core/explainer.py (L17-96)."),
        ]
    )
    story.append(PageBreak())

    # ---------------- CHAPTER 6: LIVE UI SCREENSHOTS & STUDY GUIDE ----------------
    story.append(Paragraph("Chapter 6: Live Application Walkthrough, UI Code &amp; 30-Minute Study Roadmap", s_ch))
    story.append(Paragraph(
        f"{git_pdf('app.py', 1, 473, prefix='Streamlit UI')} | "
        f"{git_pdf('tests/test_verifier.py', 17, 87, prefix='Automated Tests (6/6)')}<br/>"
        "Inside <code>app.py</code>: Editorial CSS styling (<b>Lines 23-76</b>), Sidebar status (<b>Lines 95-141</b>), "
        "Benchmark selector &amp; Live Contract Sandbox (<code>enable_live_edit</code> <b>Lines 163-218</b>), 3-Phase pipeline runner &amp; 4-Step Proof Report "
        "(<b>Lines 224-357</b>), Neural Network Training &amp; Loss Curve tab <code>tab_nn</code> (<b>Lines 360-410</b>), Architecture tab (<b>Lines 412-437</b>), "
        "and Benchmark Suite table <code>tab_benchmark</code> (<b>Lines 440-473</b>).",
        s_body
    ))
    add_img(
        story,
        "assets/images/live_01_verifier_dashboard.png",
        "Figure 5: Live Dashboard Header (app.py Lines 95-255) & Sidebar Engine Status (100% Test Acc / Macro F1).",
        width_in=7.1
    )
    add_img(
        story,
        "assets/images/live_02_conflict_and_redline.png",
        "Figure 6: Live 4-Step Verification Analysis (app.py L286-357 & explainer.py L33-48) — Witness $7,562,500.",
        width_in=6.45
    )

    story.append(Paragraph("How You Can Master &amp; Explain This Entire Project in 30 Minutes (Exact File &amp; Line Tour):", s_h2))
    study_steps = (
        f"1. <b>First 5 mins — Inspect the Data:</b> Open {git_pdf('data/build_dataset.py', 13, 290, prefix='Generator')} "
        f"to see all 9 classes (L13-23) &amp; <code>build_corpus()</code> (L26-281), then open {git_pdf('data/financial_lexicon.json', 2, 185, prefix='Lexicon')} "
        "to see the 11 banking variable groups (L2-150).<br/>"
        f"2. <b>Next 8 mins — Read the Neural Net:</b> Open {git_pdf('core/custom_neural_net.py', 23, 344, prefix='MLP')} &mdash; check "
        "<code>preprocess_and_tokenize()</code> (L31-42), <code>forward()</code> (L125-133), Backprop+Adam <code>fit()</code> (L135-209), and <code>train_from_dataset()</code> (L233-314).<br/>"
        f"3. <b>Next 7 mins — Read the Compiler:</b> Open {git_pdf('core/custom_translator.py', 82, 614, prefix='Compiler')} &mdash; check "
        "proviso splitting <code>_segment_sections()</code> (L82-119, split at L111-115), entity linking (L158-183), <code>extract_ast()</code> (L242-495), and <code>_synthesize_invariants()</code> (L501-614).<br/>"
        f"4. <b>Next 7 mins — Read the Math Solver &amp; Explainer:</b> Open {git_pdf('core/custom_smt_solver.py', 36, 917, prefix='Solver')} &mdash; follow "
        "<code>verify_contract()</code> (L818-917) -> Stage A Non-Vacuity (L852-873) -> Stage B Refutation (L875-899) -> <code>dpll()</code> (L747-792) -> "
        f"<code>ExactRationalSimplex</code> (L333-542), then check {git_pdf('core/explainer.py', 17, 96, prefix='Explainer')}.<br/>"
        f"5. <b>Final 3 mins — Run Automated Self-Checks:</b> Inspect {git_pdf('tests/test_verifier.py', 17, 87, prefix='6 Tests')} "
        "covering <code>test_1_neural_classifier_accuracy</code> (L17-24) through <code>test_6_end_to_end_contract_4_liquidity_catch22</code> (L80-87)."
    )
    story.append(Paragraph(study_steps, s_body))

    doc.build(story)
    print(f"Built PDF Blueprint: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")


# =====================================================================
# 2. BUILD SELF-CONTAINED INTERACTIVE HTML MASTER BLUEPRINT
# =====================================================================

def img_to_b64(path: str) -> str:
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def build_html_blueprint(dataset, lexicon, metrics, c1_txt, real_samples):
    html_path = "FULL_CODE_AND_PROJECT_BLUEPRINT.html"

    d1 = img_to_b64("assets/images/diagram_1_full_architecture.png")
    d2 = img_to_b64("assets/images/diagram_2_neural_inside.png")
    d3 = img_to_b64("assets/images/diagram_3_simplex_inside.png")
    s1 = img_to_b64("assets/images/live_01_verifier_dashboard.png")
    s2 = img_to_b64("assets/images/live_02_conflict_and_redline.png")
    s3 = img_to_b64("assets/images/live_03_neural_training_metrics.png")

    pitch_rows_html = []
    for s in real_samples:
        lbl = s["label"]
        nice_lbl, simple_exp, pitch_line = LABEL_NOTES.get(lbl, (lbl, "", ""))
        ds_f, ds_s, ds_e, tr_f, tr_s, tr_e = LABEL_GIT_LINES[lbl]
        pitch_rows_html.append(
            f"<tr><td><span class='badge'>{html.escape(lbl)}</span><br/><small style='color:#94a3b8'>{simple_exp}</small></td>"
            f"<td>{html.escape(s['text'])}<br/>"
            f"<div style='margin-top:6px;color:#38bdf8;'><b>Pitch Line:</b> \"{pitch_line}\"</div>"
            f"<div style='margin-top:8px;display:flex;gap:8px;flex-wrap:wrap;'>"
            f"{gh_link(ds_f, ds_s, ds_e, label=f'Generator: {ds_f} L{ds_s}-{ds_e}')} "
            f"{gh_link(tr_f, tr_s, tr_e, label=f'Compiler: {tr_f} L{tr_s}-{tr_e}')}"
            f"</div></td></tr>"
        )
    sample_rows_html = "\n".join(pitch_rows_html)

    def read_numbered(path):
        with open(path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
        return "\n".join(f"{i:04d} | {html.escape(line)}" for i, line in enumerate(lines, start=1)), len(lines)

    code_ds, n_ds = read_numbered("data/build_dataset.py")
    code_lex, n_lex = read_numbered("data/financial_lexicon.json")
    code_dsl, n_dsl = read_numbered("core/dsl_schema.py")
    code_nn, n_nn = read_numbered("core/custom_neural_net.py")
    code_tr, n_tr = read_numbered("core/custom_translator.py")
    code_smt, n_smt = read_numbered("core/custom_smt_solver.py")
    code_exp, n_exp = read_numbered("core/explainer.py")
    code_app, n_app = read_numbered("app.py")
    code_tst, n_tst = read_numbered("tests/test_verifier.py")

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Complete Code & Project Master Blueprint — Neuro-Symbolic Legal Invariant Checker</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Libre+Baskerville:wght@400;700&display=swap');
  :root {{
    --bg: #0c1017; --panel: #161d2a; --border: #2c3648;
    --text: #f8fafc; --muted: #94a3b8; --accent: #d4a853; --green: #4ade80; --amber: #e2b96f;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; font-weight: 400;
    background: var(--bg); color: var(--text); display: flex; min-height: 100vh; line-height: 1.65;
  }}
  nav {{
    width: 280px; background: #020617; border-right: 1px solid var(--border);
    padding: 24px 18px; position: fixed; height: 100vh; overflow-y: auto;
  }}
  nav h2 {{ font-family: 'Libre Baskerville', Georgia, serif; font-size: 1.05rem; color: var(--accent); margin-top: 0; border: none; }}
  nav a {{
    display: block; color: #94a3b8; text-decoration: none; padding: 8px 10px;
    border-radius: 6px; font-size: 0.88rem; font-weight: 300; margin-bottom: 4px;
  }}
  nav a:hover {{ background: var(--panel); color: var(--text); }}
  main {{ margin-left: 280px; padding: 36px 48px; max-width: 1200px; width: 100%; }}
  h1, h2 {{ font-family: 'Libre Baskerville', Georgia, 'Times New Roman', serif; letter-spacing: -0.01em; }}
  h1 {{ font-size: 2.15rem; margin-bottom: 6px; color: #fff; }}
  h2 {{ font-size: 1.42rem; color: #f8fafc; border-bottom: 1px solid var(--border); padding-bottom: 8px; margin-top: 42px; }}
  h3 {{ font-family: 'Inter', 'Segoe UI Light', sans-serif; font-weight: 300; letter-spacing: 0.01em; font-size: 1.14rem; color: #cbd5e1; margin-top: 22px; }}
  .two-col {{ display: grid; grid-template-columns: 1.75fr 1fr; gap: 20px; align-items: start; margin: 18px 0; }}
  .sidenote {{
    background: rgba(212, 168, 83, 0.09); border: 1px solid rgba(212, 168, 83, 0.4);
    border-left: 4px solid var(--accent); border-radius: 10px; padding: 14px 16px; font-size: 0.87rem;
  }}
  .sidenote h4 {{ margin: 0 0 8px 0; color: var(--amber); font-size: 0.94rem; font-family: 'Libre Baskerville', Georgia, serif; }}
  .sidenote ul {{ margin: 0; padding-left: 16px; }}
  .sidenote li {{ margin-bottom: 6px; color: #e2e8f0; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; padding: 20px 24px; margin: 18px 0;
  }}
  img.diagram {{
    width: 100%; border-radius: 10px; border: 1px solid var(--border); margin: 12px 0;
  }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 0.9rem; }}
  th, td {{ border: 1px solid var(--border); padding: 10px 12px; text-align: left; vertical-align: top; }}
  th {{ background: #1e3a8a; color: #fff; }}
  tr:nth-child(even) {{ background: rgba(15, 23, 42, 0.45); }}
  .badge {{
    background: rgba(56, 189, 248, 0.15); color: var(--accent);
    padding: 3px 8px; border-radius: 4px; font-family: Consolas, monospace; font-size: 0.82rem;
  }}
  pre {{
    background: #020617; border: 1px solid var(--border); border-radius: 8px;
    padding: 14px; overflow-x: auto; font-family: Consolas, monospace; font-size: 0.83rem; color: #e2e8f0;
  }}
  details {{
    background: #0b1220; border: 1px solid var(--border); border-radius: 8px;
    padding: 12px 16px; margin: 12px 0;
  }}
  summary {{ cursor: pointer; font-weight: 600; color: var(--green); font-size: 0.98rem; }}
  .git-link {{
    display: inline-block; background: rgba(20, 184, 166, 0.14); color: #5eead4;
    border: 1px solid rgba(94, 234, 212, 0.35); border-radius: 5px;
    padding: 2px 7px; font-family: Consolas, monospace; font-size: 0.8rem;
    text-decoration: none; transition: background 0.15s;
  }}
  .git-link:hover {{ background: rgba(20, 184, 166, 0.28); color: #ffffff; }}
  .pitch-box {{
    background: rgba(37, 99, 235, 0.12); border: 1px solid rgba(59, 130, 246, 0.45);
    border-left: 4px solid #60a5fa; border-radius: 10px; padding: 18px 22px; margin: 18px 0;
  }}
</style>
</head>
<body>
<nav>
  <h2>⚖️ Master Project Blueprint</h2>
  <a href="#ch0">0. Tea-Shop Analogy &amp; Pitch</a>
  <a href="#ch1">1. System Architecture &amp; Git Map</a>
  <a href="#ch2">2. Real Data &amp; Banking Lexicon</a>
  <a href="#ch3">3. Custom NumPy Neural Network</a>
  <a href="#ch4">4. Legal Compiler &amp; Invariants</a>
  <a href="#ch5">5. Pure-Python DPLL(T) &amp; Simplex</a>
  <a href="#ch6">6. Live App &amp; Test Suite</a>
  <a href="#ch7">7. Line-Numbered Code Explorer</a>
</nav>
<main>
  <h1>Complete Code & Architecture Master Blueprint</h1>
  <p style="color: var(--muted); font-size: 1.05rem;">
    Step-by-step engineering guide to your 100% self-built <b>Neuro-Symbolic Legal Invariant Checker</b> — including visual architecture diagrams, real dataset records, mathematical proofs, live screenshots, and full source code walkthroughs.
  </p>

  <section id="ch0">
    <h2>0. The Problem Explained With Tiny Numbers (Tea-Shop Analogy)</h2>
    <div class="two-col">
      <div class="card" style="margin:0;">
        <h3>Why Two Contract Rules Accidentally Fight Each Other</h3>
        <p>Forget millions of dollars — imagine you own a small tea shop and sign a 50-page bank loan written by two different lawyers:</p>
        <ul>
          <li><b>Rule A (Page 5):</b> <i>"Normally you can borrow up to <b>3&times;</b> your profit. <b>Provided, however, that</b> if you buy the shop next door (an Acquisition), you can borrow up to <b>4&times;</b> your profit."</i></li>
          <li><b>Rule B (Page 40):</b> <i>"Whenever your profit is <b>under ₹10</b>, your total loan can <b>NEVER cross ₹30</b>."</i></li>
        </ul>
        <p><b>Now test what happens when your profit is ₹8 (which is under ₹10):</b></p>
        <ul>
          <li><b>Normal Day (3&times;):</b> <code>3 &times; ₹8 = ₹24</code> &rarr; Safely under ₹30. No problem!</li>
          <li><b>Buying Next-Door Shop (4&times;):</b>
            <br/>&bull; <b>Rule A promises:</b> You are legally allowed to borrow <code>4 &times; ₹8 = ₹32</code>!
            <br/>&bull; <b>Rule B shouts:</b> Borrowing ₹32 is <b>ILLEGAL</b> because max is <b>₹30</b>!
          </li>
        </ul>
        <p style="color:var(--muted);font-size:0.9rem;"><i>(In Contract 1 of our app, it is this exact same math — just in Millions: $30M cap when EBITDA &lt; $8M, clashing during a 4.0x acquisition at $7.56M &times; 4 = $30.25M!)</i></p>
      </div>
      <aside class="sidenote">
        <h4>📌 Side-Note Word Meanings</h4>
        <ul>
          <li><b>Covenant:</b> A strict rule or promise in a loan contract.</li>
          <li><b>EBITDA:</b> Banking word for pure operating profit.</li>
          <li><b>Leverage Ratio:</b> Loan divided by Profit (e.g., ₹24 loan / ₹8 profit = 3&times;).</li>
          <li><b>Acquisition:</b> Buying another company or shop.</li>
          <li><b>Proviso:</b> An "except when..." rule starting with <i>"provided, however, that"</i> ({gh_link('core/custom_translator.py', 111, 115, label='custom_translator.py L111-115')}).</li>
          <li><b>Step-Up:</b> Temporary jump in borrowing limit (3&times; &rarr; 4&times;).</li>
          <li><b>Redline:</b> Suggested legal edit built in {gh_link('core/explainer.py', 17, 96, label='explainer.py L17-96')}.</li>
        </ul>
      </aside>
    </div>

    <div class="pitch-box" id="pitch">
      <h3 style="margin-top:0;color:#93c5fd;">🗣️ Ready-to-Speak 60-Second Professor Pitch (No Technical Jargon)</h3>
      <p><b>1. Start With Why (10 sec):</b> <i>"Sir, when a company takes a massive corporate loan, different lawyers write different pages of a 100-page contract. Without realizing it, two rules accidentally contradict each other."</i></p>
      <p><b>2. Give the Tiny Example (15 sec):</b> <i>"Rule A says: if you buy another shop, you can borrow up to 4&times; profit. Rule B says: if profit is under ₹10, never borrow over ₹30. At profit = ₹8, Rule A promises ₹32, while Rule B makes ₹32 illegal! ChatGPT guesses probabilistically and misses exact boundary traps."</i></p>
      <p><b>3. Explain What We Built From Scratch (20 sec):</b> <i>"We built everything without external AI APIs or Microsoft Z3: first our NumPy 3-Layer Neural Network ({gh_link('core/custom_neural_net.py', 89, 216, label='L89-216')}) trained on 1,170 clauses ({gh_link('data/build_dataset.py', 26, 281, label='L26-281')}) classifies each clause and builds a math AST ({gh_link('core/custom_translator.py', 242, 614, label='L242-614')}); second our Pure-Python DPLL(T) + Exact Rational Simplex solver ({gh_link('core/custom_smt_solver.py', 333, 917, label='L333-917')}) proves every edge case using exact fractions."</i></p>
      <p style="margin-bottom:0;"><b>4. Show the Payoff (15 sec):</b> <i>"When two rules clash, our system pinpoints exact counterexample numbers and writes a legal Redline ({gh_link('core/explainer.py', 17, 96, label='L17-96')}) that cures the bug when re-verified live."</i></p>
    </div>
  </section>

  <section id="ch1">
    <h2>1. Complete System Architecture &amp; Git File Map (Exact Line Numbers)</h2>
    <p>Every concept in this document maps directly to clickable GitHub lines in <code>ashaym446-bit/neuro-symbolic-legal-checker</code>:</p>
    <img class="diagram" src="{d1}" alt="System Architecture Diagram">
    <div class="card">
      <h3>Complete Git Codebase &amp; Exact Line Index</h3>
      <table>
        <thead><tr><th>Git File &amp; Link</th><th>Core Symbols &amp; Exact Line Numbers</th><th>Plain-English Purpose</th></tr></thead>
        <tbody>
          <tr><td>{gh_link('data/build_dataset.py', 1, 290)}</td><td><code>CLASSES</code> L13-23 &bull; <code>build_corpus()</code> L26-281 &bull; 80/20 split L255-268 &bull; JSON export L284-290</td><td>Generates the 1,170-clause FinCov corpus across 9 banking categories (130 per class).</td></tr>
          <tr><td>{gh_link('data/financial_lexicon.json', 1, 185)}</td><td><code>variables</code> L2-150 &bull; <code>ratio_definitions</code> L151-163 &bull; <code>number_words</code> L164-185</td><td>80+ legal synonym phrases mapped to 11 canonical financial &amp; temporal variables.</td></tr>
          <tr><td>{gh_link('data/legal_clauses_dataset.json', label='data/legal_clauses_dataset.json')}</td><td>936 Train / 234 Held-Out Test records (written by L284-290 above)</td><td>Stored training &amp; unseen exam benchmark used to prove 100.0% Macro-F1.</td></tr>
          <tr><td>{gh_link('core/custom_neural_net.py', 1, 352)}</td><td><code>LegalTfidfVectorizer</code> L23-86 &bull; <code>FromScratchNeuralClassifier</code> L89-216 &bull; <code>TrainedLegalClausePipeline</code> L219-345</td><td>Custom NumPy TF-IDF + 3-Layer MLP (1121&rarr;128&rarr;64&rarr;9), ReLU/Softmax, Chain Rule backprop &amp; Adam.</td></tr>
          <tr><td>{gh_link('core/custom_translator.py', 1, 614)}</td><td><code>_segment_sections()</code> L82-119 &bull; <code>_detect_variables_in_span()</code> L158-183 &bull; <code>extract_ast()</code> L242-495 &bull; <code>_synthesize_invariants()</code> L501-614</td><td>Splits clauses &amp; provisos, binds entities longest-first, compiles equations, synthesizes 4 safety invariant families.</td></tr>
          <tr><td>{gh_link('core/dsl_schema.py', 1, 67)}</td><td>Enums L5-15 &bull; <code>ContractVariable</code> L16-20 &bull; <code>ContractClause</code> L22-28 &bull; <code>LegalInvariant</code> L30-36 &bull; <code>ContractAST</code> L38-44 &bull; Reports L46-67</td><td>Pydantic v2 typed AST &amp; verification report models.</td></tr>
          <tr><td>{gh_link('core/custom_smt_solver.py', 1, 917)}</td><td><code>LinearExpr</code> &amp; AST L36-131 &bull; <code>CustomFormulaParser</code> L138-326 &bull; <code>ExactRationalSimplex</code> L333-542 &bull; <code>CustomDPLLTVerifier</code> L549-811 &bull; <code>verify_contract()</code> L818-917</td><td>Pure-Python DPLL(T) + Two-Phase Exact Rational Simplex solver with Bland's anti-cycling &amp; vacuity check.</td></tr>
          <tr><td>{gh_link('core/explainer.py', 1, 96)}</td><td><code>LegalExplainer.explain_counterexample()</code> L17-96 (Cases 1-4: L33-48, L51-64, L67-82, L85-94)</td><td>Turns raw rational counterexamples into plain-English explanations &amp; legal redline clauses.</td></tr>
          <tr><td>{gh_link('core/parser.py', 1, 24)}</td><td><code>extract_text_from_file()</code> L4-23</td><td>Reads uploaded <code>.pdf</code> (via PyPDF) and <code>.txt</code> contracts cleanly.</td></tr>
          <tr><td>{gh_link('app.py', 1, 473)}</td><td>CSS L23-76 &bull; Sidebar L95-141 &bull; Sandbox L163-218 &bull; 4-Step Report L224-357 &bull; NN Tab L360-410 &bull; Arch/Bench L412-473</td><td>Interactive Streamlit dashboard with live contract editor, training curve &amp; 4-contract suite.</td></tr>
          <tr><td>{gh_link('tests/test_verifier.py', 1, 91)}</td><td>6 automated unit/integration tests L17-87</td><td>Verifies NN accuracy + Contracts 1-4 + Redline cure proof end-to-end.</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  <section id="ch2">
    <h2>2. Real Data Blueprint — Where Your Training Data Comes From</h2>
    <p>Below are <b>9 real training records</b> pulled from <code>data/legal_clauses_dataset.json</code>, linked directly to the exact class template generator lines in {gh_link('data/build_dataset.py', 40, 253)} and formula compiler handlers in {gh_link('core/custom_translator.py', 298, 480)}:</p>
    <table>
      <thead><tr><th>Covenant Class (9 Classes)</th><th>Real Legal Clause + Meaning + Pitch + Exact Git Lines</th></tr></thead>
      <tbody>{sample_rows_html}</tbody>
    </table>
    <div class="card">
      <h3>Why Longest-Match Synonym Linking Matters — {gh_link('data/financial_lexicon.json', 2, 185)} &amp; {gh_link('core/custom_translator.py', 158, 183)}</h3>
      <p>Inside {gh_link('data/financial_lexicon.json', 2, 150)}, all 11 variables live at fixed lines (<code>senior_debt</code> L3-15, <code>total_debt</code> L16-32, <code>ebitdar</code> L33-43, <code>ebitda</code> L44-57, <code>interest_expense</code> L58-70, <code>fixed_charges</code> L71-83, <code>unrestricted_cash</code> L84-97, <code>net_worth</code> L98-109, <code>capex</code> L110-121, <code>mandatory_grace_period_days</code> L122-136, <code>acceleration_threshold_days</code> L137-149), alongside <code>ratio_definitions</code> (L151-163) and <code>number_words</code> (L164-185). In {gh_link('core/custom_translator.py', 158, 183, label='custom_translator.py L158-183')}, <code>_detect_variables_in_span()</code> sorts phrases by descending length so <i>"Consolidated Senior Indebtedness"</i> binds cleanly before <i>"Indebtedness"</i>.</p>
    </div>
  </section>

  <section id="ch3">
    <h2>3. Inside Module 1: From-Scratch NumPy 3-Layer Neural Classifier — {gh_link('core/custom_neural_net.py', 1, 352)}</h2>
    <img class="diagram" src="{d2}" alt="Inside Neural Network Diagram">
    <div class="card">
      <h3>Key Engineering Components &amp; Exact Git Lines</h3>
      <ol>
        <li><b>Semantic Token Normalization &amp; TF-IDF ({gh_link('core/custom_neural_net.py', 23, 86, label='LegalTfidfVectorizer L23-86')}):</b> <code>preprocess_and_tokenize()</code> (L31-42) converts dollar figures into <code>__usd_amount__</code>, ratios into <code>__ratio_val__</code>, and days into <code>__business_days__</code>, then computes unigrams + bigrams. <code>fit()</code> (L44-65) builds IDF weights and <code>transform()</code> (L67-86) produces 1,121 L2-normalized features.</li>
        <li><b>3-Layer MLP &amp; He Init ({gh_link('core/custom_neural_net.py', 89, 133, label='FromScratchNeuralClassifier L89-133')}):</b> <code>__init__</code> (L96-113) builds <code>1121 &rarr; 128 &rarr; 64 &rarr; 9</code> weight matrices; <code>_relu()</code> (L115-117), <code>_softmax()</code> (L119-123), and <code>forward()</code> (L125-133) run inference.</li>
        <li><b>Analytical Backpropagation &amp; Custom Adam ({gh_link('core/custom_neural_net.py', 135, 216, label='fit() Backprop & Adam L135-216')}):</b> Trained for 45 epochs (batch size 32, lr 0.003, L2 <code>1e-4</code>), converging from Cross-Entropy loss <b>{metrics['loss_history'][0]}</b> to <b>{metrics['loss_history'][-1]}</b> in <b>{metrics['training_time_sec']}s</b> with <b>{metrics['test_accuracy_pct']}% Held-Out Test Accuracy</b> via <code>TrainedLegalClausePipeline.train_from_dataset()</code> ({gh_link('core/custom_neural_net.py', 233, 344, label='Pipeline L233-344')}).</li>
      </ol>
    </div>
    <img class="diagram" src="{s3}" alt="Live Neural Network Training Loss Curve and Test Evaluation">
  </section>

  <section id="ch4">
    <h2>4. Inside Module 2: Legal-to-AST Compiler &amp; Automatic Invariant Synthesizer — {gh_link('core/custom_translator.py', 1, 614)}</h2>
    <div class="card">
      <h3>Real Compilation Trace &amp; Exact Compiler Lines</h3>
      <ul>
        <li><b>Header &amp; Proviso Splitting:</b> {gh_link('core/custom_translator.py', 66, 119, label='L66-119')} splits <code>Section X.XX</code> and breaks exceptions at <code>; provided, however, that</code> (L111-115).</li>
        <li><b>Numbers, Ratios &amp; Conditions:</b> {gh_link('core/custom_translator.py', 125, 236, label='L125-236')} extracts USD caps (L125-136), ratios (L138-142), grace days (L144-156), and triggers (L205-236).</li>
        <li><b>AST Compilation &amp; Cross-Clause Invariant Synthesis:</b> <code>extract_ast()</code> ({gh_link('core/custom_translator.py', 242, 495, label='L242-495')}) populates {gh_link('core/dsl_schema.py', 16, 44, label='dsl_schema.py L16-44')}, and <code>_synthesize_invariants()</code> ({gh_link('core/custom_translator.py', 501, 614, label='L501-614')}) checks Rule 1 Leverage vs Cap (L509-542), Rule 2 Temporal Deadlocks (L544-559), Rule 3 Liquidity vs Sweep Cap (L561-584), and Rule 4 Solvency (L586-612).</li>
      </ul>
      <pre>{html.escape(c1_txt)}</pre>
      <p><b>What <code>CustomLegalTranslator.extract_ast()</code> produces automatically from the raw English above:</b></p>
      <pre>Clause 1 [Section 6.01]          : (is_acquisition == False) =&gt; (total_debt &lt;= 3.5 * ebitda)   [L305-333]
Clause 2 [Section 6.01(Step-Up)] : (is_acquisition == True)  =&gt; (total_debt &lt;= 4.0 * ebitda)   [L335-356]
Clause 3 [Section 6.02]          : (ebitda &lt; 8000000)        =&gt; (total_debt &lt;= 30000000)     [L358-390]
Clause 4 [Section 6.03]          : ebitda &gt;= 2.5 * interest_expense                            [L392-411]

Auto-Synthesized Invariant INV-001 (Normal 3.5x vs Cap) [L509-542]:
  (ebitda &gt; 0 and ebitda &lt; 8000000) =&gt; (3.5 * ebitda &lt;= 30000000)  --&gt; PROVED VALID (3.5 * 8M = $28M &lt;= $30M)

Auto-Synthesized Invariant INV-002 (Step-Up 4.0x vs Cap) [L509-542]:
  (is_acquisition == True and ebitda &lt; 8000000 and ebitda &gt; 0) =&gt; (4.0 * ebitda &lt;= 30000000)  --&gt; VIOLATION PROVED!</pre>
    </div>
  </section>

  <section id="ch5">
    <h2>5. Inside Module 3: Pure-Python DPLL(T) &amp; Exact Rational Simplex SMT Solver — {gh_link('core/custom_smt_solver.py', 1, 917)}</h2>
    <img class="diagram" src="{d3}" alt="Inside DPLL(T) and Rational Simplex Solver">
    <div class="card">
      <h3>Why Every Algorithm Inside <code>core/custom_smt_solver.py</code> Is Essential (With Exact Lines)</h3>
      <ul>
        <li><b>Exact Rational Arithmetic ({gh_link('core/custom_smt_solver.py', 36, 131, label='LinearExpr & AST L36-131')} &amp; {gh_link('core/custom_smt_solver.py', 138, 326, label='CustomFormulaParser L138-326')}):</b> Uses Python <code>fractions.Fraction</code> (L36-69) and cross-multiplies ratios in <code>_build_comparison()</code> (L280-326) to eliminate floating-point rounding drift.</li>
        <li><b>Two-Phase Dictionary Simplex + Bland's Anti-Cycling ({gh_link('core/custom_smt_solver.py', 333, 542, label='ExactRationalSimplex L333-542')}):</b> Converts strict inequalities via <code>__strict_delta__</code> (L355-389), runs dictionary <code>pivot()</code> (L406-452) with Bland's smallest-index rule in <code>run_simplex_loop()</code> (L454-486), clears negative RHS via Phase I <code>x_aux</code> (L488-518), and maximizes <code>__strict_delta__</code> in Phase II (L520-533).</li>
        <li><b>Tseitin CNF &amp; DPLL(T) Search ({gh_link('core/custom_smt_solver.py', 549, 811, label='CustomDPLLTVerifier L549-811')}):</b> Transforms formulas via <code>_to_nnf()</code> (L570-620) &amp; Tseitin <code>encode()</code> (L638-679), runs Integer Branch-and-Bound (<code>solve_lira_branch_and_bound()</code> L684-709), unit propagation (<code>unit_propagate()</code> L711-736), and DPLL with early Simplex pruning (<code>dpll()</code> L747-792).</li>
        <li><b>Two-Stage Non-Vacuity &amp; Refutation ({gh_link('core/custom_smt_solver.py', 818, 917, label='verify_contract L818-917')}):</b> Stage A (L852-873) proves guard vacuity deadlocks like Contract 4, while Stage B (L875-899) refutes <code>Phi &amp; NOT(Invariant)</code>. Witnesses pass to {gh_link('core/explainer.py', 17, 96, label='LegalExplainer L17-96')}.</li>
      </ul>
    </div>
  </section>

  <section id="ch6">
    <h2>6. Live Application Walkthrough &amp; Automated Tests — {gh_link('app.py', 1, 473)} &amp; {gh_link('tests/test_verifier.py', 17, 87)}</h2>
    <h3>6.1 Top Verifier Dashboard &amp; Live Contract Sandbox ({gh_link('app.py', 95, 255)})</h3>
    <img class="diagram" src="{s1}" alt="Live Verifier Dashboard">
    <h3>6.2 4-Step Conflict Breakdown &amp; Automated Legal Redline ({gh_link('app.py', 286, 357)} &amp; {gh_link('core/explainer.py', 33, 48)})</h3>
    <img class="diagram" src="{s2}" alt="Live 4-Step Verification Report">
  </section>

  <section id="ch7">
    <h2>7. Line-Numbered Full Source Code Explorer (Matches GitHub Exact Lines)</h2>
    <p>Every block below is line-numbered to match GitHub <code>#L</code> citations verbatim — click any module to inspect it offline, or click its teal badge to jump straight to GitHub:</p>
    <details>
      <summary>📂 data/build_dataset.py ({n_ds} lines) &mdash; FinCov-1170 Generator {gh_link('data/build_dataset.py', 1, n_ds, label='View on GitHub')}</summary>
      <pre>{code_ds}</pre>
    </details>
    <details>
      <summary>📂 data/financial_lexicon.json ({n_lex} lines) &mdash; 11 Variable Groups, Ratios &amp; Number Words {gh_link('data/financial_lexicon.json', 1, n_lex, label='View on GitHub')}</summary>
      <pre>{code_lex}</pre>
    </details>
    <details>
      <summary>📂 core/custom_neural_net.py ({n_nn} lines) &mdash; NumPy TF-IDF, 3-Layer MLP &amp; Adam {gh_link('core/custom_neural_net.py', 1, n_nn, label='View on GitHub')}</summary>
      <pre>{code_nn}</pre>
    </details>
    <details>
      <summary>📂 core/custom_translator.py ({n_tr} lines) &mdash; Splitter, Entity Linker &amp; Invariant Synthesizer {gh_link('core/custom_translator.py', 1, n_tr, label='View on GitHub')}</summary>
      <pre>{code_tr}</pre>
    </details>
    <details>
      <summary>📂 core/dsl_schema.py ({n_dsl} lines) &mdash; Pydantic AST &amp; Report Schemas {gh_link('core/dsl_schema.py', 1, n_dsl, label='View on GitHub')}</summary>
      <pre>{code_dsl}</pre>
    </details>
    <details>
      <summary>📂 core/custom_smt_solver.py ({n_smt} lines) &mdash; Pure-Python DPLL(T) &amp; Rational Simplex {gh_link('core/custom_smt_solver.py', 1, n_smt, label='View on GitHub')}</summary>
      <pre>{code_smt}</pre>
    </details>
    <details>
      <summary>📂 core/explainer.py ({n_exp} lines) &mdash; Counterexample Diagnosis &amp; Redline Generator {gh_link('core/explainer.py', 1, n_exp, label='View on GitHub')}</summary>
      <pre>{code_exp}</pre>
    </details>
    <details>
      <summary>📂 app.py ({n_app} lines) &mdash; Interactive Streamlit Dashboard {gh_link('app.py', 1, n_app, label='View on GitHub')}</summary>
      <pre>{code_app}</pre>
    </details>
    <details>
      <summary>📂 tests/test_verifier.py ({n_tst} lines) &mdash; 6 End-to-End Verification Tests {gh_link('tests/test_verifier.py', 1, n_tst, label='View on GitHub')}</summary>
      <pre>{code_tst}</pre>
    </details>
  </section>
</main>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Built Interactive HTML Blueprint: {html_path} ({os.path.getsize(html_path)} bytes)")


if __name__ == "__main__":
    dataset, lexicon, metrics, c1_txt, real_samples = load_real_project_data()
    build_pdf_blueprint(dataset, lexicon, metrics, c1_txt, real_samples)
    build_html_blueprint(dataset, lexicon, metrics, c1_txt, real_samples)
