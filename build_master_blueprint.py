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
            if disp_h > 4.6 * inch:
                disp_h = 4.6 * inch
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
        "Microsoft Z3. First, our own NumPy 3-Layer Neural Network (trained on 1,170 clauses across 9 banking categories) classifies each sentence "
        "and converts English into math formulas. Second, our Pure-Python Simplex Math Solver checks every possible number using exact fractions "
        "in under 15 milliseconds.\"<br/><br/>"
        "<b>4. Show the Payoff (15 sec):</b> \"When two rules clash, our system pinpoints the exact breaking numbers and writes the "
        "corrected legal sentence (Redline). When we apply that fix live, the solver re-checks and proves 0 violations!\""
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
            ("EBITDA", "Fancy banking word for a company's pure operating profit."),
            ("Leverage Ratio", "How many times bigger your loan is than your profit (Debt / Profit)."),
            ("Acquisition", "When one company buys another business."),
            ("Proviso", "An 'except when...' sentence starting with 'provided, however, that'."),
            ("Step-Up", "A temporary permission to borrow a higher multiple (e.g. 3.5x -> 4.0x)."),
            ("Redline", "Suggested corrected wording to fix a broken contract clause."),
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
        [Paragraph("File Path", s_th), Paragraph("Simple Role", s_th), Paragraph("What It Actually Does (In Simple Words)", s_th)],
        [Paragraph("<code>data/<br/>build_dataset.py</code>", s_tcb), Paragraph("Training Data Builder", s_tc), Paragraph("Creates 1,170 labeled bank-loan example sentences across 9 rule types (936 for study, 234 for final testing).", s_tc)],
        [Paragraph("<code>data/<br/>legal_clauses_dataset.json</code>", s_tcb), Paragraph("Stored Study &amp; Exam Data", s_tc), Paragraph("Holds the 936 training sentences and 234 unseen test sentences used to measure neural network accuracy.", s_tc)],
        [Paragraph("<code>data/<br/>financial_lexicon.json</code>", s_tcb), Paragraph("Banking Dictionary", s_tc), Paragraph("Translates 80+ legal phrases (e.g. <i>'Aggregate Indebtedness'</i>) into simple variable names like <code>total_debt</code>.", s_tc)],
        [Paragraph("<code>core/<br/>custom_neural_net.py</code>", s_tcb), Paragraph("Clause-Reader Neural Net", s_tc), Paragraph("Reads a legal sentence and predicts which of the 9 rule categories it belongs to (built with 3 layers in pure NumPy).", s_tc)],
        [Paragraph("<code>core/<br/>custom_translator.py</code>", s_tcb), Paragraph("English-to-Math Translator", s_tc), Paragraph("Splits contract sections &amp; exceptions, pulls out exact dollar/day numbers, and automatically creates cross-clause safety checks.", s_tc)],
        [Paragraph("<code>core/<br/>dsl_schema.py</code>", s_tcb), Paragraph("Strict Blueprint Formats", s_tc), Paragraph("Makes sure every extracted variable, formula, and safety rule uses clean, error-free data types (money, days, Yes/No).", s_tc)],
        [Paragraph("<code>core/<br/>custom_smt_solver.py</code>", s_tcb), Paragraph("Math Logic Prover", s_tc), Paragraph("Solves all equations using exact fractions (zero rounding errors) to prove whether rules are 100% safe or clash at exact numbers.", s_tc)],
        [Paragraph("<code>core/<br/>explainer.py</code>", s_tcb), Paragraph("Plain-English Fix Writer", s_tc), Paragraph("Turns raw solver proof numbers into a human explanation and writes a suggested replacement clause (Redline) to fix the contract.", s_tc)],
        [Paragraph("<code>core/<br/>parser.py</code>", s_tcb), Paragraph("PDF &amp; Text Reader", s_tc), Paragraph("Opens uploaded contract files (.pdf or .txt) and pulls out the raw text pages cleanly.", s_tc)],
        [Paragraph("<code>app.py</code>", s_tcb), Paragraph("Web Dashboard", s_tc), Paragraph("The Streamlit website you open in your browser with the 4-step proof cards, live editing box, and training loss chart.", s_tc)],
        [Paragraph("<code>tests/<br/>test_verifier.py</code>", s_tcb), Paragraph("Auto Self-Check Tests", s_tc), Paragraph("Runs 6 end-to-end automated tests confirming the neural net, math solver, and redline fixes all pass.", s_tc)],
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
        "Real corporate bank loan contracts are private deals, and no public Kaggle dataset labels legal covenants into SMT "
        "mathematical formula classes. Therefore, we built <code>data/build_dataset.py</code> from scratch using standard "
        "Loan Market Association (LMA) and SEC EDGAR credit agreement clause templates.<br/><br/>"
        "<b>How <code>build_dataset.py</code> constructs 1,170 clauses:</b><br/>"
        "Every legal sentence is assembled like LEGO blocks from interchangeable subjects (<i>'The Borrower'</i>, <i>'Each Loan Party'</i>), "
        "legal verbs (<i>'shall not permit'</i>, <i>'at no time may'</i>), financial metrics, and thresholds. Generating 130 varied "
        "sentences for each of the <b>9 covenant categories</b> produces <b>1,170 total clauses</b>, split strictly 80/20 into "
        "<b>936 Training</b> (study set) and <b>234 Held-Out Test</b> (unseen final exam).",
        s_body
    ))

    story.append(Paragraph("2.1 Real Training Records + Plain-English Meaning &amp; What to Say (Pitch Guide)", s_h2))
    sample_rows = [[Paragraph("Category &amp; Simple Name", s_th), Paragraph("Real Clause Text + Plain Meaning + Pitch Line", s_th)]]
    for s in real_samples:
        lbl = s["label"]
        nice_lbl, simple_exp, pitch_line = LABEL_NOTES.get(lbl, (lbl, "", ""))
        right_cell = (
            f"<b>Real Dataset Clause:</b> {html.escape(s['text'])}<br/>"
            f"<b>Plain Meaning:</b> {simple_exp}<br/>"
            f"<font color='#1d4ed8'><b>Pitch Line to Tell Professor:</b> \"{pitch_line}\"</font>"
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

    story.append(Paragraph("2.2 Real Excerpt From data/financial_lexicon.json", s_h2))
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
        "Figure 2: Internal Data Flow of our 3-Layer NumPy MLP Classifier & Legal TF-IDF Vectorizer."
    )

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
        "Microsoft Z3. First, our own NumPy 3-Layer Neural Network (trained on 1,170 clauses across 9 banking categories) classifies each sentence "
        "and converts English into math formulas. Second, our Pure-Python Simplex Math Solver checks every possible number using exact fractions "
        "in under 15 milliseconds.\"<br/><br/>"
        "<b>4. Show the Payoff (15 sec):</b> \"When two rules clash, our system pinpoints the exact breaking numbers and writes the "
        "corrected legal sentence (Redline). When we apply that fix live, the solver re-checks and proves 0 violations!\""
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
        "<b>3.1 Semantic Normalization &amp; TF-IDF Vectorizer:</b><br/>"
        "Before feeding a sentence to our neural network, we replace any dollar figure (like <code>$30</code> or <code>$30,000,000</code>) "
        "with the tag <code>__usd_amount__</code> and any ratio (<code>4.0x</code>) with <code>__ratio_val__</code>. That way, the model learns "
        "the <i>sentence pattern</i> of a debt limit without memorizing specific numbers! Then it counts 1-word and 2-word pairs to turn the sentence into 1,121 numbers.",
        [
            ("Lexicon", "Our dictionary mapping 80+ banking phrases to variable names."),
            ("Unigram / Bigram", "Single words ('exceed') and 2-word pairs ('not_exceed')."),
            ("TF-IDF", "Turns words into importance scores so rare legal keywords stand out."),
            ("MLP", "Multi-Layer Perceptron — layers of connected math neurons."),
            ("ReLU & Softmax", "ReLU zeroes negative signals; Softmax turns scores into % probabilities."),
            ("Epoch / Backprop", "1 Epoch = 1 study pass over all 936 clauses; Backprop fixes weight errors."),
        ]
    )
    add_code_box(story, """
# From core/custom_neural_net.py (LegalTfidfVectorizer)
s = re.sub(r"\\$\\s*\\d[\\d,]*(?:\\.\\d+)?", " __usd_amount__ ", text.lower())
s = re.sub(r"\\b\\d+\\.\\d+\\s*(?:to\\s*1\\.00|times|x)\\b", " __ratio_val__ ", s)
tokens = re.findall(r"[a-z_]+", s)
bigrams = [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
# IDF Weighting: idf(t) = ln((1 + N_docs) / (1 + doc_freq(t))) + 1.0, followed by L2 normalization
""")

    story.append(Paragraph("3.2 3-Layer MLP Forward Pass, Analytical Backpropagation & Custom Adam Optimizer", s_h2))
    story.append(Paragraph(
        "<b>How to understand this code:</b> Our neural network has three weight matrices (<code>W1: 1121x128</code>, "
        "<code>W2: 128x64</code>, <code>W3: 64x9</code>) initialized with He scaling. During training, it computes Softmax "
        "probabilities, measures Cross-Entropy + L2 loss, computes exact matrix derivatives via the Chain Rule (<code>dz3 -> dz2 -> dz1</code>), "
        "and updates weights using first and second momentum estimates (<code>m_hat</code>, <code>v_hat</code>) in Adam:",
        s_body
    ))
    add_code_box(story, """
# Forward Pass (core/custom_neural_net.py)
z1 = X @ self.W1 + self.b1;   a1 = np.maximum(0.0, z1)   # Layer 1 + ReLU
z2 = a1 @ self.W2 + self.b2;  a2 = np.maximum(0.0, z2)   # Layer 2 + ReLU
z3 = a2 @ self.W3 + self.b3;  probs = softmax(z3)        # Output Layer (9 classes)

# Analytical Backpropagation (Chain Rule)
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
    story.append(Paragraph("Chapter 4: Code Blueprint — Legal-to-AST Compiler & Invariant Synthesizer (core/custom_translator.py)", s_ch))
    story.append(Paragraph(
        "Once the neural network classifies each clause segment, <code>CustomLegalTranslator</code> turns English words into "
        "symbolic math and automatically discovers cross-clause safety invariants:",
        s_body
    ))
    story.append(Paragraph(
        "• <b>Step A — Proviso Splitting (<code>_segment_sections</code>):</b> Legal clauses frequently hide exceptions after "
        "<code>; provided, however, that</code>. Our segmenter automatically splits Section 6.01 into <code>Section 6.01</code> "
        "(normal state: <code>is_acquisition == False</code>) and <code>Section 6.01(Step-Up)</code> (acquisition state: <code>is_acquisition == True</code>).<br/>"
        "• <b>Step B — Longest-Match Synonym Linking (<code>_detect_variables_in_span</code>):</b> Sorts all 80+ lexicon phrases by "
        "descending length so <i>'Consolidated Senior Indebtedness'</i> binds to <code>senior_debt</code> before <i>'Indebtedness'</i>.<br/>"
        "• <b>Step C — Automatic Cross-Clause Invariant Synthesis (<code>_synthesize_invariants</code>):</b> Scans all compiled clauses "
        "for 4 interaction patterns: (1) Leverage/Step-Up Capacity vs. Hard Debt Cap, (2) Cure Grace Days vs. Acceleration Trigger Days, "
        "(3) Minimum Liquidity Floor vs. Maximum Cash Retention Cap, and (4) Non-Negative Domain Solvency.",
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

    # ---------------- CHAPTER 5: PURE-PYTHON DPLL(T) + RATIONAL SIMPLEX ----------------
    story.append(Paragraph("Chapter 5: Code Blueprint — Pure-Python DPLL(T) & Rational Simplex Solver (core/custom_smt_solver.py)", s_ch))
    add_img(
        story,
        "assets/images/diagram_3_simplex_inside.png",
        "Figure 4: Step-by-Step Mathematical Proof Execution inside core/custom_smt_solver.py."
    )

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
        "Microsoft Z3. First, our own NumPy 3-Layer Neural Network (trained on 1,170 clauses across 9 banking categories) classifies each sentence "
        "and converts English into math formulas. Second, our Pure-Python Simplex Math Solver checks every possible number using exact fractions "
        "in under 15 milliseconds.\"<br/><br/>"
        "<b>4. Show the Payoff (15 sec):</b> \"When two rules clash, our system pinpoints the exact breaking numbers and writes the "
        "corrected legal sentence (Redline). When we apply that fix live, the solver re-checks and proves 0 violations!\""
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
        "<b>How the 5 Solver Steps Work Together (With Simple Numbers):</b><br/>"
        "1. <b>Exact Fractions (<code>fractions.Fraction</code>):</b> Stores <code>1/3</code> as exact integer <code>1</code> over <code>3</code> instead of <code>0.3333333</code> so rounding errors never happen.<br/>"
        "2. <b>Tseitin CNF &amp; DPLL:</b> Handles <code>True/False</code> logic switches (like setting <code>is_acquisition = True</code>).<br/>"
        "3. <b>Strict Gap Trick (<code>delta &gt; 0</code>):</b> To solve strict <code>&lt;</code> (like <code>profit &lt; 10</code> and <code>4*profit &gt; 30</code>), it writes <code>profit + delta &lt;= 10</code> and maximizes the gap <code>delta</code>!<br/>"
        "4. <b>Two-Phase Simplex + Bland's Rule:</b> Walks corner-to-corner across the equations without ever looping infinitely.<br/>"
        "5. <b>Non-Vacuity + Refutation:</b> First checks clauses aren't a direct Catch-22 (e.g. Cash &gt;= ₹15 and Cash &lt;= ₹10), then searches for a counterexample!",
        [
            ("AST", "Abstract Syntax Tree — clean math skeleton of the contract."),
            ("Invariant", "A safety rule that must NEVER break under any valid numbers."),
            ("Non-Vacuity", "Checking that two rules don't create an impossible Catch-22 deadlock."),
            ("Refutation", "Proving a rule is safe by trying to find numbers that break it."),
            ("DPLL(T)", "DPLL solves True/False switches; (T) = Theory solver (Simplex) solves numbers."),
            ("SAT vs UNSAT", "SAT = Bug Found (gives proof numbers)! UNSAT = 100% Proved Safe!"),
            ("Counterexample", "The exact numbers (e.g. Profit = ₹8) proving two rules clash."),
        ]
    )
    story.append(PageBreak())

    # ---------------- CHAPTER 6: LIVE UI SCREENSHOTS & STUDY GUIDE ----------------
    story.append(Paragraph("Chapter 6: Live Application Walkthrough & 30-Minute Study Roadmap", s_ch))
    add_img(
        story,
        "assets/images/live_01_verifier_dashboard.png",
        "Figure 5: Live Dashboard Header, Sidebar Engine Status (100% Test Acc / Macro F1), and Contract 1 Execution Metrics."
    )
    add_img(
        story,
        "assets/images/live_02_conflict_and_redline.png",
        "Figure 6: Live 4-Step Verification Analysis — Side-by-Side Clauses, Exact Rational Counterexample ($7,562,500), Diagnosis & Redline."
    )

    story.append(Paragraph("How You Can Master & Explain This Entire Project in 30 Minutes:", s_h2))
    study_steps = (
        "1. <b>First 5 mins — Read the Data (<code>data/financial_lexicon.json</code> & <code>data/legal_clauses_dataset.json</code>):</b> "
        "See the 9 clause labels and how banking synonyms map to variable names like <code>total_debt</code> and <code>ebitda</code>.<br/>"
        "2. <b>Next 8 mins — Read the Neural Net (<code>core/custom_neural_net.py</code>):</b> Look at <code>forward()</code> (3 matrix multiplications "
        "with ReLU and Softmax) and <code>fit()</code> (Cross-Entropy backprop + Adam update).<br/>"
        "3. <b>Next 7 mins — Read the Compiler (<code>core/custom_translator.py</code>):</b> Look at <code>extract_ast()</code> to see how neural "
        "predictions combine with extracted dollar/ratio numbers, and <code>_synthesize_invariants()</code> to see how safety rules are auto-built.<br/>"
        "4. <b>Final 10 mins — Read the Solver (<code>core/custom_smt_solver.py</code>):</b> Follow <code>verify_contract()</code> -> Stage A Non-Vacuity "
        "-> Stage B Refutation (<code>NotNode(inv_node)</code>) -> <code>dpll()</code> -> <code>ExactRationalSimplex.solve_constraints()</code>!"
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
        pitch_rows_html.append(
            f"<tr><td><span class='badge'>{html.escape(lbl)}</span><br/><small style='color:#94a3b8'>{simple_exp}</small></td>"
            f"<td>{html.escape(s['text'])}<br/><div style='margin-top:6px;color:#38bdf8;'><b>Pitch Line:</b> \"{pitch_line}\"</div></td></tr>"
        )
    sample_rows_html = "\n".join(pitch_rows_html)

    with open("core/custom_neural_net.py", "r", encoding="utf-8") as f:
        code_nn = html.escape(f.read())
    with open("core/custom_translator.py", "r", encoding="utf-8") as f:
        code_tr = html.escape(f.read())
    with open("core/custom_smt_solver.py", "r", encoding="utf-8") as f:
        code_smt = html.escape(f.read())
    with open("core/explainer.py", "r", encoding="utf-8") as f:
        code_exp = html.escape(f.read())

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
</style>
</head>
<body>
<nav>
  <h2>⚖️ Master Project Blueprint</h2>
  <a href="#ch1">1. System Architecture & File Map</a>
  <a href="#ch2">2. Real Data & Banking Lexicon</a>
  <a href="#ch3">3. Custom NumPy Neural Network</a>
  <a href="#ch4">4. Legal Compiler & Invariants</a>
  <a href="#ch5">5. Pure-Python DPLL(T) & Simplex</a>
  <a href="#ch6">6. Live App Screenshots</a>
  <a href="#ch7">7. Full Source Code Explorer</a>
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
          <li><b>Proviso:</b> An "except when..." rule starting with <i>"provided, however, that"</i>.</li>
          <li><b>Step-Up:</b> Temporary jump in borrowing limit (3&times; &rarr; 4&times;).</li>
          <li><b>Redline:</b> Suggested legal edit that fixes a broken clause.</li>
        </ul>
      </aside>
    </div>
  </section>

  <section id="ch1">
    <h2>1. Complete System Architecture & File Map</h2>
    <p>Every time a user selects or uploads a financial contract PDF/TXT, data flows sequentially through 6 self-built Python stages:</p>
    <img class="diagram" src="{d1}" alt="System Architecture Diagram">
    <div class="card">
      <h3>How All Files Fit Together</h3>
      <ul>
        <li><code>data/build_dataset.py</code> &rarr; Generates the <b>1,170-clause FinCov corpus</b> (<code>data/legal_clauses_dataset.json</code>, 936 train / 234 unseen test).</li>
        <li><code>data/financial_lexicon.json</code> &rarr; Maps 80+ real banking synonyms, ratio definitions, and word numbers to canonical variables.</li>
        <li><code>core/custom_neural_net.py</code> &rarr; Your from-scratch <b>NumPy 3-Layer MLP Neural Network + Unigram/Bigram TF-IDF Vectorizer + Adam Optimizer</b>.</li>
        <li><code>core/custom_translator.py</code> &rarr; Splits contract sections &amp; provisos, invokes your trained neural net, extracts numbers/ratios/days, and <b>automatically synthesizes cross-clause Legal Invariants</b>.</li>
        <li><code>core/custom_smt_solver.py</code> &rarr; Your from-scratch <b>Pure-Python DPLL(T) + Two-Phase Exact Rational Dictionary Simplex SMT Solver</b> (<code>fractions.Fraction</code>).</li>
        <li><code>core/explainer.py</code> &amp; <code>app.py</code> &rarr; Translates exact counterexamples into plain-English legal diagnoses, priority-subordination redlines, and interactive visual proof cards.</li>
      </ul>
    </div>
  </section>

  <section id="ch2">
    <h2>2. Real Data Blueprint — Where Your Training Data Comes From</h2>
    <p>Below are <b>9 real training records</b> pulled directly from your <code>data/legal_clauses_dataset.json</code> corpus (1 example from each of the 9 covenant classes):</p>
    <table>
      <thead><tr><th>Covenant Class (9 Classes)</th><th>Real Legal Clause Sample From Dataset</th></tr></thead>
      <tbody>{sample_rows_html}</tbody>
    </table>
    <div class="card">
      <h3>Why Longest-Match Synonym Linking Matters (<code>data/financial_lexicon.json</code>)</h3>
      <p>In legal contracts, <i>"Consolidated Senior Indebtedness"</i> and <i>"Consolidated Total Indebtedness"</i> share the word <i>"Indebtedness"</i>. Our entity linker sorts all 80+ lexicon synonyms by descending character length so specific multi-word phrases bind first without collision.</p>
    </div>
  </section>

  <section id="ch3">
    <h2>3. Inside Module 1: From-Scratch NumPy 3-Layer Neural Classifier</h2>
    <img class="diagram" src="{d2}" alt="Inside Neural Network Diagram">
    <div class="card">
      <h3>Key Engineering Ideas You Can Explain to Your Professor</h3>
      <ol>
        <li><b>Semantic Token Normalization:</b> Before vectorizing, dollar amounts like <code>$30,000,000</code> become <code>__usd_amount__</code> and ratios like <code>3.50 to 1.00</code> become <code>__ratio_val__</code>. That way, the neural network learns the <i>grammatical structure</i> of a covenant rather than memorizing specific numbers!</li>
        <li><b>3-Layer MLP Architecture:</b> <code>Input(1121 TF-IDF unigrams+bigrams) &rarr; Dense(128, ReLU) &rarr; Dense(64, ReLU) &rarr; Dense(9, Softmax)</code> initialized with He scaling.</li>
        <li><b>Analytical Backpropagation &amp; Custom Adam:</b> Trained for 45 epochs (batch size 32, learning rate 0.003, L2 weight decay <code>1e-4</code>), converging from Cross-Entropy loss <b>{metrics['loss_history'][0]}</b> down to <b>{metrics['loss_history'][-1]}</b> in <b>{metrics['training_time_sec']}s</b> with <b>{metrics['test_accuracy_pct']}% Held-Out Test Accuracy</b>.</li>
      </ol>
    </div>
    <img class="diagram" src="{s3}" alt="Live Neural Network Training Loss Curve and Test Evaluation">
  </section>

  <section id="ch4">
    <h2>4. Inside Module 2: Legal-to-AST Compiler &amp; Automatic Invariant Synthesizer</h2>
    <div class="card">
      <h3>Real Compilation Trace on Contract 1 (Apex Industrial)</h3>
      <pre>{html.escape(c1_txt)}</pre>
      <p><b>What <code>CustomLegalTranslator.extract_ast()</code> produces automatically from the raw English above:</b></p>
      <pre>Clause 1 [Section 6.01]          : (is_acquisition == False) =&gt; (total_debt &lt;= 3.5 * ebitda)
Clause 2 [Section 6.01(Step-Up)] : (is_acquisition == True)  =&gt; (total_debt &lt;= 4.0 * ebitda)
Clause 3 [Section 6.02]          : (ebitda &lt; 8000000)        =&gt; (total_debt &lt;= 30000000)
Clause 4 [Section 6.03]          : ebitda &gt;= 2.5 * interest_expense

Auto-Synthesized Invariant INV-001 (Normal 3.5x vs Cap):
  (ebitda &gt; 0 and ebitda &lt; 8000000) =&gt; (3.5 * ebitda &lt;= 30000000)  --&gt; PROVED VALID (3.5 * 8M = $28M &lt;= $30M)

Auto-Synthesized Invariant INV-002 (Step-Up 4.0x vs Cap):
  (is_acquisition == True and ebitda &lt; 8000000 and ebitda &gt; 0) =&gt; (4.0 * ebitda &lt;= 30000000)  --&gt; VIOLATION PROVED!</pre>
    </div>
  </section>

  <section id="ch5">
    <h2>5. Inside Module 3: Pure-Python DPLL(T) &amp; Exact Rational Simplex SMT Solver</h2>
    <img class="diagram" src="{d3}" alt="Inside DPLL(T) and Rational Simplex Solver">
    <div class="card">
      <h3>Why Every Algorithm Inside <code>core/custom_smt_solver.py</code> Is Essential</h3>
      <ul>
        <li><b>Exact Rational Arithmetic (<code>fractions.Fraction</code>):</b> Prevents floating-point rounding mistakes during Simplex matrix pivots.</li>
        <li><b>Tseitin CNF + DPLL Unit Propagation:</b> Handles arbitrary boolean combinations (<code>IMPLIES</code>, <code>AND</code>, <code>OR</code>, <code>NOT</code>, <code>IF-THEN-ELSE</code>) and prunes impossible branches early.</li>
        <li><b>Two-Phase Dictionary Simplex + Bland's Anti-Cycling Rule:</b> Phase I eliminates negative right-hand-side bounds using auxiliary variable <code>x_aux</code>; Phase II maximizes strict-inequality slack <code>__strict_delta__</code> so strict bounds like <code>ebitda &lt; 8,000,000</code> and <code>4*ebitda &gt; 30,000,000</code> yield clean interior witnesses (<code>ebitda = $7,562,500</code>).</li>
        <li><b>Two-Stage Non-Vacuity &amp; Refutation:</b> Checks <code>Phi &amp; Guard</code> before <code>Phi &amp; NOT(Invariant)</code> so directly contradictory Catch-22 contracts (like Contract 4: Cash &ge; $15M and Cash &le; $10M) never slip through via the Principle of Explosion.</li>
      </ul>
    </div>
  </section>

  <section id="ch6">
    <h2>6. Live Application Walkthrough (Real Captured Screenshots)</h2>
    <h3>6.1 Top Verifier Dashboard &amp; Live Contract Sandbox</h3>
    <img class="diagram" src="{s1}" alt="Live Verifier Dashboard">
    <h3>6.2 4-Step Conflict Breakdown, Exact Rational Counterexample &amp; Automated Legal Redline</h3>
    <img class="diagram" src="{s2}" alt="Live 4-Step Verification Report">
  </section>

  <section id="ch7">
    <h2>7. Interactive Full Source Code Explorer (Click to Expand Any Module)</h2>
    <p>Click any module below to read the exact Python code running in your project:</p>
    <details>
      <summary>📂 core/custom_neural_net.py — From-Scratch NumPy 3-Layer MLP, TF-IDF Vectorizer &amp; Adam Optimizer</summary>
      <pre>{code_nn}</pre>
    </details>
    <details>
      <summary>📂 core/custom_translator.py — Section/Proviso Splitter, Lexicon Linker &amp; Automatic Invariant Synthesizer</summary>
      <pre>{code_tr}</pre>
    </details>
    <details>
      <summary>📂 core/custom_smt_solver.py — Pure-Python Formula AST, Tseitin CNF, DPLL(T) &amp; Two-Phase Exact Rational Simplex</summary>
      <pre>{code_smt}</pre>
    </details>
    <details>
      <summary>📂 core/explainer.py — Counterexample Interpreter &amp; Automated Legal Redline Generator</summary>
      <pre>{code_exp}</pre>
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
