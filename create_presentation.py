import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE


def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette
    C_BG = RGBColor(15, 23, 42)          # Deep Navy Slate #0f172a
    C_CARD = RGBColor(30, 41, 59)        # Card Slate #1e293b
    C_CARD_BORDER = RGBColor(51, 65, 85) # Slate 700 #334155
    C_BLUE = RGBColor(37, 99, 235)       # Royal Blue #2563eb
    C_CYAN = RGBColor(56, 189, 248)      # Cyan Accent #38bdf8
    C_GREEN = RGBColor(34, 197, 94)      # Emerald Green #22c55e
    C_RED = RGBColor(239, 68, 68)        # Coral Red #ef4444
    C_TEXT = RGBColor(248, 250, 252)     # Off-white
    C_MUTED = RGBColor(148, 163, 184)    # Light Slate

    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_BG
        bg.line.fill.background()

    def add_header(slide, title_text, category_text="FINAL YEAR PROJECT PRESENTATION"):
        tb_cat = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.5), Inches(0.4))
        p_cat = tb_cat.text_frame.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = C_CYAN

        tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.5), Inches(0.8))
        p_title = tb_title.text_frame.paragraphs[0]
        p_title.text = title_text
        p_title.font.size = Pt(24)
        p_title.font.bold = True
        p_title.font.color.rgb = C_TEXT

    # -------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    acc = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.8), Inches(0.15), Inches(3.2))
    acc.fill.solid()
    acc.fill.fore_color.rgb = C_BLUE
    acc.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(1.7), Inches(11.0), Inches(3.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "NEURO-SYMBOLIC LEGAL INVARIANT CHECKER"
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = C_TEXT

    p2 = tf1.add_paragraph()
    p2.text = "Automated Formal Verification & Redlining of Commercial Financial Contracts"
    p2.font.size = Pt(18)
    p2.font.color.rgb = C_CYAN
    p2.space_before = Pt(12)

    p3 = tf1.add_paragraph()
    p3.text = "Custom NumPy 3-Layer Neural Compiler + Pure-Python DPLL(T) & Exact Rational Simplex SMT Solver"
    p3.font.size = Pt(14)
    p3.font.color.rgb = C_MUTED
    p3.space_before = Pt(10)

    info_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(5.4), Inches(11.7), Inches(1.3))
    info_card.fill.solid()
    info_card.fill.fore_color.rgb = C_CARD
    info_card.line.color.rgb = C_CARD_BORDER

    tb_info = s1.shapes.add_textbox(Inches(1.1), Inches(5.6), Inches(11.1), Inches(1.0))
    p_info = tb_info.text_frame.paragraphs[0]
    p_info.text = "🎓 Final Year Capstone Defense  |  Computer Science & Engineering\n⚡ 9-Class Covenant Neural Classifier • Exact Rational Simplex Prover • Automated Legal Redlining"
    p_info.font.size = Pt(13)
    p_info.font.color.rgb = C_TEXT

    # -------------------------------------------------------------
    # SLIDE 2: THE PROBLEM (WHY LOAN CONTRACTS FAIL)
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "The Real-World Problem: Hidden Contradictions in Loan Contracts")

    card_w = Inches(3.64)
    card_h = Inches(4.8)
    card_y = Inches(1.7)

    c1 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, card_w, card_h)
    c1.fill.solid()
    c1.fill.fore_color.rgb = C_CARD
    c1.line.color.rgb = C_CARD_BORDER

    tb_c1 = s2.shapes.add_textbox(Inches(1.0), card_y + Inches(0.2), card_w - Inches(0.4), card_h - Inches(0.4))
    tf_c1 = tb_c1.text_frame
    tf_c1.word_wrap = True
    p = tf_c1.paragraphs[0]
    p.text = "📄 100+ Page Contracts"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_TEXT

    p = tf_c1.add_paragraph()
    p.text = "\n• Commercial credit agreements (₹500+ Cr) contain hundreds of interrelated financial covenants.\n• Separate legal teams draft different articles, introducing hidden boundary contradictions.\n• Manual sequential reading cannot verify multi-variable mathematical combinations."
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(8)

    c2 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.84), card_y, card_w, card_h)
    c2.fill.solid()
    c2.fill.fore_color.rgb = C_CARD
    c2.line.color.rgb = C_RED

    tb_c2 = s2.shapes.add_textbox(Inches(5.04), card_y + Inches(0.2), card_w - Inches(0.4), card_h - Inches(0.4))
    tf_c2 = tb_c2.text_frame
    tf_c2.word_wrap = True
    p = tf_c2.paragraphs[0]
    p.text = "⚠️ Real Drafting Bug"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_RED

    p = tf_c2.add_paragraph()
    p.text = "\n• Section 6.01: Steps up permitted debt to 4.0x EBITDA during an acquisition.\n• Section 6.02: Strictly caps total debt at $30M whenever EBITDA < $8M.\n• Conflict: At EBITDA = $7.56M, Section 6.01 permits $30.25M debt, while Section 6.02 declares it an illegal default!"
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(8)

    c3 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.88), card_y, card_w, card_h)
    c3.fill.solid()
    c3.fill.fore_color.rgb = C_CARD
    c3.line.color.rgb = C_CARD_BORDER

    tb_c3 = s2.shapes.add_textbox(Inches(9.08), card_y + Inches(0.2), card_w - Inches(0.4), card_h - Inches(0.4))
    tf_c3 = tb_c3.text_frame
    tf_c3.word_wrap = True
    p = tf_c3.paragraphs[0]
    p.text = "💥 Multi-Crore Impact"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_TEXT

    p = tf_c3.add_paragraph()
    p.text = "\n• The borrower draws acquisition funds believing Section 6.01 grants legal permission.\n• The lender's syndicate triggers an immediate Event of Default under Section 6.02.\n• Causes frozen credit lines, court injunctions, and severe financial litigation."
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 3: WHAT OUR MODEL & ENGINE CAN DO (CAPABILITIES)
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "What Our Model Can Do: End-to-End Capabilities")

    col_w = Inches(5.6)
    col_h = Inches(4.8)

    # Left: Neural NLP & Compilation Capabilities
    cl = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.7), col_w, col_h)
    cl.fill.solid()
    cl.fill.fore_color.rgb = C_CARD
    cl.line.color.rgb = C_BLUE

    tb_l = s3.shapes.add_textbox(Inches(1.1), Inches(1.9), col_w - Inches(0.6), col_h - Inches(0.4))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True
    p = tf_l.paragraphs[0]
    p.text = "🧠 Legal Language Understanding & Compilation"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_CYAN

    bullets_left = [
        "Reads Raw PDF & TXT Contracts: Segments articles, sections, and nested provisos ('; provided, however, that') automatically.",
        "9-Class Neural Covenant Classification: Classifies Leverage Caps, Step-Ups, Hard Debt Ceilings, Coverage Floors, Liquidity Reserves, Cure Periods & Acceleration Triggers.",
        "Domain Entity & Formula Extraction: Parses dollar thresholds, financial ratios (e.g. 4.00 to 1.00), business-day windows, and conditional triggers into typed AST equations.",
        "Automatic Invariant Synthesis: Detects cross-clause interactions constraining shared financial variables or timelines."
    ]
    for b in bullets_left:
        p = tf_l.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(12.5)
        p.font.color.rgb = C_MUTED
        p.space_before = Pt(10)

    # Right: Formal Verification & Redlining Capabilities
    cr = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(1.7), col_w, col_h)
    cr.fill.solid()
    cr.fill.fore_color.rgb = C_CARD
    cr.line.color.rgb = C_GREEN

    tb_r = s3.shapes.add_textbox(Inches(7.2), Inches(1.9), col_w - Inches(0.6), col_h - Inches(0.4))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True
    p = tf_r.paragraphs[0]
    p.text = "⚙️ Formal Mathematical Proof & Legal Redlining"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_GREEN

    bullets_right = [
        "Catches Quantitative Debt Conflicts: Proves boundary clashes between leverage step-ups and conditional hard debt caps.",
        "Catches Temporal Deadlocks: Detects procedural clashes where loan acceleration triggers before a guaranteed cure period expires.",
        "Catches Catch-22 Liquidity Traps: Identifies mutually exclusive minimum cash reserve floors vs. cash-sweep retention caps via Non-Vacuity checking.",
        "Generates Counterexamples & Redlines: Computes exact dollar/day failure states and writes legal amendment clauses to fix the bug."
    ]
    for b in bullets_right:
        p = tf_r.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(12.5)
        p.font.color.rgb = C_MUTED
        p.space_before = Pt(10)

    # -------------------------------------------------------------
    # SLIDE 4: THE NEURO-SYMBOLIC PIPELINE (OUR ARCHITECTURE)
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "System Architecture: 3-Stage Neuro-Symbolic Pipeline")

    p_w = Inches(3.64)
    p_h = Inches(4.8)

    p1 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.7), p_w, p_h)
    p1.fill.solid()
    p1.fill.fore_color.rgb = C_CARD
    p1.line.color.rgb = C_BLUE

    tb = s4.shapes.add_textbox(Inches(1.0), Inches(1.9), p_w - Inches(0.4), p_h - Inches(0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Phase 1: Custom Neural Net\n(NumPy MLP + Compiler)"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    p = tf.add_paragraph()
    p.text = "\n• 3-Layer MLP Classifier: Unigram+Bigram TF-IDF features -> 128 ReLU -> 64 ReLU -> 9 Softmax trained with Adam.\n• Entity Linker: Maps 80+ banking synonyms to typed variables.\n• Invariant Synthesizer: Emits formal cross-clause safety properties."
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(10)

    p2 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.84), Inches(1.7), p_w, p_h)
    p2.fill.solid()
    p2.fill.fore_color.rgb = C_CARD
    p2.line.color.rgb = C_GREEN

    tb = s4.shapes.add_textbox(Inches(5.04), Inches(1.9), p_w - Inches(0.4), p_h - Inches(0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Phase 2: Custom SMT Solver\n(DPLL(T) + Rational Simplex)"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = C_GREEN

    p = tf.add_paragraph()
    p.text = "\n• Tseitin CNF & DPLL: Boolean SAT search with unit propagation & early theory pruning.\n• Two-Phase Rational Simplex: Exact fractions.Fraction solver with Bland's Anti-Cycling Rule & Integer B&B.\n• Non-Vacuity + Refutation: Proves UNSAT (100% Sound) or SAT (Bug Found)."
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(10)

    p3 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.88), Inches(1.7), p_w, p_h)
    p3.fill.solid()
    p3.fill.fore_color.rgb = C_CARD
    p3.line.color.rgb = C_CYAN

    tb = s4.shapes.add_textbox(Inches(9.08), Inches(1.9), p_w - Inches(0.4), p_h - Inches(0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Phase 3: Legal Redliner\n(Diagnosis & Amendment)"
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = C_CYAN

    p = tf.add_paragraph()
    p.text = "\n• Counterexample Witness: Extracts exact rational dollar and day values causing the breach.\n• Plain-English Diagnosis: Explains how the two clauses collide.\n• Automated Redline Fix: Drafts priority-subordination text that cures the conflict."
    p.font.size = Pt(13)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(10)

    # -------------------------------------------------------------
    # SLIDE 5: VERIFICATION RESULTS ACROSS ALL 4 TEST CONTRACTS
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "Verification Results & Model Performance")

    rows = 5
    cols = 5
    left = Inches(0.8)
    top = Inches(1.6)
    width = Inches(11.7)
    height = Inches(2.7)

    table_shape = s5.shapes.add_table(rows, cols, left, top, width, height)
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.3)
    tbl.columns[1].width = Inches(2.6)
    tbl.columns[2].width = Inches(2.8)
    tbl.columns[3].width = Inches(2.2)
    tbl.columns[4].width = Inches(1.8)

    headers = ["Contract Document", "Covenant Interaction Tested", "Simplex Mathematical Proof", "Verification Result", "Solver Time"]
    for i, h in enumerate(headers):
        cell = tbl.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_BLUE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = C_TEXT

    data = [
        ["Contract 1: Apex Industrial", "4.0x Step-Up vs $30M Debt Cap", "SAT (EBITDA = $7,562,500)", "🔴 Violation Found", "11.3 ms"],
        ["Contract 2: Pacific Infra", "15-Day Cure vs 5-Day Acceleration", "SAT (Grace=15d, Accel=5d)", "🔴 Deadlock Found", "3.3 ms"],
        ["Contract 3: Sovereign Energy", "2.75x Senior Cap + Priority Safeguard", "UNSAT (0 Counterexamples)", "🟢 Certified Sound", "1.1 ms"],
        ["Contract 4: Horizon Logistics", "$15M Min Cash vs $10M Sweep Cap", "Vacuity UNSAT (Catch-22)", "🔴 Catch-22 Found", "2.8 ms"],
    ]

    for r_idx, row in enumerate(data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_CARD
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(11)
            p.font.color.rgb = C_GREEN if "Certified" in val else (C_RED if "Found" in val else C_TEXT)

    b_card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(4.6), Inches(11.7), Inches(2.1))
    b_card.fill.solid()
    b_card.fill.fore_color.rgb = C_CARD
    b_card.line.color.rgb = C_CARD_BORDER

    tb_b = s5.shapes.add_textbox(Inches(1.1), Inches(4.75), Inches(11.1), Inches(1.8))
    tf_b = tb_b.text_frame
    tf_b.word_wrap = True

    p = tf_b.paragraphs[0]
    p.text = "📊 Training & Verification Metrics Summary"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = C_CYAN

    p = tf_b.add_paragraph()
    p.text = "• Neural Classifier Training: Trained on FinCov-1170 dataset (936 train / 234 held-out test clauses), converging from loss 1.077 to 0.010 with 100% Test Macro-F1.\n• Exact Rational Precision: Two-Phase Dictionary Simplex over fractions.Fraction eliminates floating-point rounding errors.\n• Live Redline Verification: Amending Contract 1 with the suggested redline immediately re-verifies as 100% Certified Sound."
    p.font.size = Pt(12.5)
    p.font.color.rgb = C_TEXT
    p.space_before = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 6: TECHNICAL STACK & ARCHITECTURAL CONTRIBUTIONS
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Core Modules Engineered From Scratch")

    q_w = Inches(5.6)
    q_h = Inches(2.2)

    quads = [
        ("1. Pure-Python DPLL(T) & Simplex Solver", "core/custom_smt_solver.py: Tseitin CNF transformation, DPLL unit propagation, Two-Phase fractions.Fraction Dictionary Simplex with Bland's Rule, and Integer Branch-and-Bound.", Inches(0.8), Inches(1.7), C_GREEN),
        ("2. From-Scratch NumPy 3-Layer MLP", "core/custom_neural_net.py: Unigram+Bigram Legal TF-IDF Vectorizer, He initialization, ReLU/Softmax layers, analytical backpropagation, and custom Adam optimizer.", Inches(6.9), Inches(1.7), C_BLUE),
        ("3. Legal Compiler & Invariant Synthesizer", "core/custom_translator.py: Segments contract sections & provisos, links 80+ banking synonyms, and automatically synthesizes quantitative, temporal, and liquidity invariants.", Inches(0.8), Inches(4.2), C_CYAN),
        ("4. Live Sandbox Verification UI", "app.py & core/explainer.py: Interactive dashboard with real-time contract editing, 4-step conflict visualizers, neural training loss curves, and automated legal redlines.", Inches(6.9), Inches(4.2), C_TEXT),
    ]

    for title, desc, q_x, q_y, border_color in quads:
        box = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, q_x, q_y, q_w, q_h)
        box.fill.solid()
        box.fill.fore_color.rgb = C_CARD
        box.line.color.rgb = border_color

        tb = s6.shapes.add_textbox(q_x + Inches(0.2), q_y + Inches(0.15), q_w - Inches(0.4), q_h - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = border_color

        p = tf.add_paragraph()
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = C_MUTED
        p.space_before = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 7: CONCLUSION & SUMMARY
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Conclusion & Key Achievements")

    sum_card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.7), Inches(11.7), Inches(4.9))
    sum_card.fill.solid()
    sum_card.fill.fore_color.rgb = C_CARD
    sum_card.line.color.rgb = C_BLUE

    tb_s = s7.shapes.add_textbox(Inches(1.2), Inches(2.0), Inches(10.9), Inches(4.3))
    tf_s = tb_s.text_frame
    tf_s.word_wrap = True

    p = tf_s.paragraphs[0]
    p.text = "🎯 Summary of Project Outcomes"
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = C_CYAN

    points = [
        "Built an end-to-end Neuro-Symbolic Legal Invariant Checker for commercial financial credit agreements.",
        "Trained a custom 3-layer NumPy MLP Neural Classifier on 1,170 legal covenant clauses with 100% held-out test F1.",
        "Implemented a pure-Python DPLL(T) and Two-Phase Exact Rational Simplex SMT Solver verifying contracts in <15ms.",
        "Detects quantitative debt conflicts, temporal cure deadlocks, and liquidity Catch-22s with exact rational counterexamples.",
        "Provides automated legal redline amendments and a live interactive sandbox to verify contract fixes in real time."
    ]

    for pt in points:
        p = tf_s.add_paragraph()
        p.text = "✔ " + pt
        p.font.size = Pt(14)
        p.font.color.rgb = C_TEXT
        p.space_before = Pt(12)

    ppt_path = "PROJECT_PRESENTATION_FOR_PROFESSOR.pptx"
    prs.save(ppt_path)
    print(f"Presentation generated successfully: {ppt_path} ({os.path.getsize(ppt_path)} bytes)")


if __name__ == "__main__":
    create_deck()
