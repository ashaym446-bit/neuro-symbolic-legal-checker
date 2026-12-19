"""
Builds PROJECT_PRESENTATION_FOR_PROFESSOR.pptx matching the exact RAIT / D. Y. Patil
LaTeX Beamer (Warsaw/Whale) college presentation template cleanly in 4:3 format.
"""

import os
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


def generate_beamer_icons():
    """Creates crisp 3D blue Beamer sphere bullet and reference paper icon PNGs."""
    os.makedirs("assets/images", exist_ok=True)

    # 1. 3D Shaded Navy/Blue Beamer Sphere Bullet (64x64 RGBA)
    sz = 64
    ball = Image.new("RGBA", (sz, sz), (255, 255, 255, 0))
    px = ball.load()
    cx, cy, r = 32.0, 32.0, 24.0
    hx, hy = 23.0, 22.0  # Specular highlight center
    for y in range(sz):
        for x in range(sz):
            dx, dy = x - cx, y - cy
            dist = (dx * dx + dy * dy) ** 0.5
            if dist <= r:
                # Distance from highlight for 3D radial shading
                hdist = ((x - hx) ** 2 + (y - hy) ** 2) ** 0.5 / (1.8 * r)
                t = min(1.0, max(0.0, hdist))
                red = int(215 * (1 - t) ** 2.2 + 22 * t)
                grn = int(225 * (1 - t) ** 2.2 + 28 * t)
                blu = int(255 * (1 - t) ** 1.4 + 105 * t)
                alpha = 255 if dist <= r - 1.2 else int(255 * max(0.0, (r - dist) / 1.2))
                px[x, y] = (red, grn, blu, alpha)
    ball_path = "assets/images/beamer_ball_bullet.png"
    ball.save(ball_path)

    # 2. Small Academic Reference Paper Icon matching Beamer's bibliography icon
    doc_img = Image.new("RGBA", (48, 56), (255, 255, 255, 0))
    d = ImageDraw.Draw(doc_img)
    d.rectangle([4, 4, 42, 52], fill="#faf8e8", outline="#334155", width=3)
    d.line([11, 16, 35, 16], fill="#64748b", width=3)
    d.line([11, 24, 35, 24], fill="#64748b", width=3)
    d.line([11, 32, 35, 32], fill="#64748b", width=3)
    d.rectangle([11, 39, 25, 45], fill="#8b5cf6")
    d.rectangle([27, 39, 35, 45], fill="#d97706")
    doc_path = "assets/images/beamer_doc_icon.png"
    doc_img.save(doc_path)

    return ball_path, doc_path


def create_rait_college_deck():
    ball_icon, doc_icon = generate_beamer_icons()

    prs = Presentation()
    # Classic Beamer 4:3 Slide Dimensions (10 x 7.5 in)
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(7.5)

    # Exact College Beamer Color Palette
    C_DARK_NAVY = RGBColor(25, 25, 89)    # #191959
    C_ROYAL_BLUE = RGBColor(51, 51, 178)  # #3333B2
    C_BLACK = RGBColor(15, 23, 42)        # Clean dark text
    C_WHITE = RGBColor(255, 255, 255)
    C_REF_BLUE = RGBColor(46, 48, 146)    # Citation text blue

    FONT_UI = "Calibri"
    SHORT_TITLE = "Neuro-Symbolic Legal Invariant Checker"
    FOOTER_DATE = "December 19, 2026"
    TOTAL_SLIDES = 12
    blank_layout = prs.slide_layouts[6]

    def add_beamer_chrome(slide, slide_num: int, header_title: str = None):
        # Pure white background
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_WHITE
        bg.line.fill.background()

        # Top split progress bar (50% Dark Navy, 50% Royal Blue)
        top_l = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(5.0), Inches(0.28))
        top_l.fill.solid()
        top_l.fill.fore_color.rgb = C_DARK_NAVY
        top_l.line.fill.background()

        top_r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.0), 0, Inches(5.0), Inches(0.28))
        top_r.fill.solid()
        top_r.fill.fore_color.rgb = C_ROYAL_BLUE
        top_r.line.fill.background()

        # Header Bar on content slides
        if header_title:
            hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(0.28), Inches(10.0), Inches(0.86))
            hdr.fill.solid()
            hdr.fill.fore_color.rgb = C_ROYAL_BLUE
            hdr.line.fill.background()

            tb = slide.shapes.add_textbox(Inches(0.32), Inches(0.38), Inches(9.3), Inches(0.68))
            p = tb.text_frame.paragraphs[0]
            p.text = header_title
            p.font.name = FONT_UI
            p.font.size = Pt(24)
            p.font.color.rgb = C_WHITE

        # Bottom 3-Column Beamer Footer Bar
        foot_y = Inches(7.17)
        foot_h = Inches(0.33)

        f1 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, foot_y, Inches(3.333), foot_h)
        f1.fill.solid()
        f1.fill.fore_color.rgb = C_DARK_NAVY
        f1.line.fill.background()

        f2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.333), foot_y, Inches(3.334), foot_h)
        f2.fill.solid()
        f2.fill.fore_color.rgb = C_ROYAL_BLUE
        f2.line.fill.background()
        tf2 = f2.text_frame
        tf2.margin_top = Pt(2)
        tf2.margin_bottom = Pt(2)
        p2 = tf2.paragraphs[0]
        p2.alignment = PP_ALIGN.CENTER
        p2.text = SHORT_TITLE
        p2.font.name = FONT_UI
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = C_WHITE

        f3 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.667), foot_y, Inches(3.333), foot_h)
        f3.fill.solid()
        f3.fill.fore_color.rgb = C_DARK_NAVY
        f3.line.fill.background()
        tf3 = f3.text_frame
        tf3.margin_top = Pt(2)
        tf3.margin_bottom = Pt(2)
        tf3.margin_right = Pt(12)
        p3 = tf3.paragraphs[0]
        p3.alignment = PP_ALIGN.RIGHT
        p3.text = f"{FOOTER_DATE}        {slide_num} / {TOTAL_SLIDES}"
        p3.font.name = FONT_UI
        p3.font.size = Pt(11.5)
        p3.font.color.rgb = C_WHITE

    def add_bullet_items(slide, items, top_in=1.55, left_in=0.65, width_in=8.8, font_pt=17.5, gap_in=0.22):
        cur_y = top_in
        for item in items:
            # Draw Beamer 3D sphere bullet icon
            slide.shapes.add_picture(ball_icon, Inches(left_in), Inches(cur_y + 0.08), width=Inches(0.18), height=Inches(0.18))

            tb = slide.shapes.add_textbox(Inches(left_in + 0.30), Inches(cur_y), Inches(width_in - 0.30), Inches(0.95))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_top = 0
            p = tf.paragraphs[0]

            if isinstance(item, tuple):
                lead, body = item
                r1 = p.add_run()
                r1.text = lead + " "
                r1.font.name = FONT_UI
                r1.font.size = Pt(font_pt)
                r1.font.bold = True
                r1.font.color.rgb = C_BLACK

                r2 = p.add_run()
                r2.text = body
                r2.font.name = FONT_UI
                r2.font.size = Pt(font_pt)
                r2.font.color.rgb = C_BLACK
                char_len = len(lead) + len(body) + 1
            else:
                p.text = item
                p.font.name = FONT_UI
                p.font.size = Pt(font_pt)
                p.font.color.rgb = C_BLACK
                char_len = len(item)

            est_lines = max(1, (char_len // 66) + 1)
            cur_y += est_lines * (font_pt / 44.0) + gap_in
        return cur_y

    # ---------------- SLIDE 1: TITLE SLIDE ----------------
    s1 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s1, 1)

    tbox = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.22), Inches(0.95), Inches(9.56), Inches(1.48))
    tbox.adjustments[0] = 0.06
    tbox.fill.solid()
    tbox.fill.fore_color.rgb = C_ROYAL_BLUE
    tbox.line.fill.background()

    tf_t = tbox.text_frame
    tf_t.word_wrap = True
    tf_t.margin_top = Pt(18)
    p = tf_t.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.text = "Neuro-Symbolic Legal Invariant Checker"
    p.font.name = FONT_UI
    p.font.size = Pt(28)
    p.font.color.rgb = C_WHITE

    p_sub = tf_t.add_paragraph()
    p_sub.alignment = PP_ALIGN.CENTER
    p_sub.space_before = Pt(10)
    p_sub.text = "Major Project Topic Presentation"
    p_sub.font.name = FONT_UI
    p_sub.font.size = Pt(19)
    p_sub.font.color.rgb = C_WHITE

    meta_tb = s1.shapes.add_textbox(Inches(0.6), Inches(2.75), Inches(8.8), Inches(4.1))
    mtf = meta_tb.text_frame
    mtf.word_wrap = True

    meta_lines = [
        ("By", False, 16, 4),
        ("Shailesh Modak, Atharva More, Ashay Macharla", True, 17, 10),
        ("supervisor", False, 15, 6),
        ("Dr. Deepali Patil", True, 17, 12),
        ("Department of Information Technology", False, 16, 6),
        ("Ramrao Adik Institute of Technology", False, 16, 6),
        ("D. Y. Patil Deemed to be University, Nerul, Navi Mumbai", False, 16, 14),
        ("December 2026", False, 16, 4),
    ]
    for idx, (txt, is_b, sz_pt, sp) in enumerate(meta_lines):
        mp = mtf.paragraphs[0] if idx == 0 else mtf.add_paragraph()
        mp.alignment = PP_ALIGN.CENTER
        mp.space_before = Pt(sp)
        mp.text = txt
        mp.font.name = FONT_UI
        mp.font.size = Pt(sz_pt)
        mp.font.bold = is_b
        mp.font.color.rgb = C_BLACK

    # ---------------- SLIDE 2: CONTENTS ----------------
    s2 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s2, 2, "Contents")
    add_bullet_items(s2, [
        "Introduction",
        "Detailed Literature Survey",
        "Problem Statement",
        "Gaps Observed",
        "Objectives",
        "Proposed System Architecture",
        "Implementation & Verification Results",
        "Expected Outcomes & Conclusion",
        "References",
    ], top_in=1.6, font_pt=18, gap_in=0.14)

    # ---------------- SLIDE 3: INTRODUCTION ----------------
    s3 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s3, 3, "Introduction")
    add_bullet_items(s3, [
        ("Neuro-Symbolic Legal Invariant Checker", "automatically detects mathematical and deadline conflicts inside commercial financial contracts."),
        "Our custom 3-layer NumPy Neural Network (1,170 clauses) and compiler convert legal English into structured math rules (ASTs).",
        ("Custom Python SMT Solver (DPLL(T) + Exact Simplex):", "DPLL handles logical conditions (AND, OR, NOT), while Exact Rational Simplex (fractions.Fraction) checks if all number limits hold together with zero rounding errors."),
        ("Local Proof & Redline Fix:", "If one clause caps borrowing at <= 30 crore while another requires >= 40 crore, it proves the clash locally on CPU in milliseconds (no external SMT engine) and writes a fix."),
    ], top_in=1.50, font_pt=16.0, gap_in=0.20)

    # ---------------- SLIDE 4: DETAILED LITERATURE SURVEY ----------------
    s4 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s4, 4, "Detailed Literature Survey")
    add_bullet_items(s4, [
        ("AI Language Models (Brown et al., 2020):", "Models like GPT can read contract text well, but they only guess word patterns — so they often make mistakes on exact numbers and limits."),
        ("Math Logic Solvers (de Moura & Bjorner, 2008):", "SMT proof tools verify equations with 100% accuracy, but they cannot read plain English — someone must write every math rule by hand."),
        ("Combining Both — Neuro-Symbolic AI (Garcez & Lamb, 2023):", "Pairing a neural reader (understands English) with a math solver (proves numbers) gives both easy reading and exact proof."),
    ], top_in=1.65, font_pt=17.5, gap_in=0.30)

    # ---------------- SLIDE 5: PROBLEM STATEMENT ----------------
    s5 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s5, 5, "Problem Statement")
    end_y = add_bullet_items(s5, [
        "Large corporate credit agreements (100+ pages) drafted across legal teams often contain conflicting debt covenants.",
        "Standalone LLM reviewers fail to prove continuous boundary contradictions (e.g. 4.0x acquisition step-up vs $30M debt ceiling).",
        "Uploading confidential credit contracts to external cloud APIs compromises financial data privacy.",
    ], top_in=1.55, font_pt=17, gap_in=0.18)

    ps_tb = s5.shapes.add_textbox(Inches(0.65), Inches(max(end_y + 0.15, 4.45)), Inches(8.8), Inches(2.2))
    pstf = ps_tb.text_frame
    pstf.word_wrap = True
    p_h = pstf.paragraphs[0]
    p_h.text = "Problem Statement"
    p_h.font.name = FONT_UI
    p_h.font.size = Pt(19)
    p_h.font.bold = True
    p_h.font.color.rgb = C_BLACK

    p_b = pstf.add_paragraph()
    p_b.space_before = Pt(8)
    p_b.text = "Design and develop a self-contained Neuro-Symbolic Legal Invariant Checker capable of classifying financial covenants locally, compiling typed AST safety invariants, proving contradictions via exact rational SMT solving, and generating automated redline fixes."
    p_b.font.name = FONT_UI
    p_b.font.size = Pt(16.5)
    p_b.font.color.rgb = C_BLACK

    # ---------------- SLIDE 6: GAPS OBSERVED ----------------
    s6 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s6, 6, "Gaps Observed")
    end_y6 = add_bullet_items(s6, [
        ("Probabilistic Uncertainty:", "Standalone language models predict text instead of mathematically proving boundary compliance."),
        ("Arithmetic & Temporal Blindness:", "Overlapping numerical thresholds and cure-vs-acceleration deadlocks go unnoticed manually."),
        ("Vacuity / Catch-22 Trap:", "Naive refutation provers suffer from the Principle of Explosion when rules contradict directly."),
        ("External Black-Box Dependency:", "Relying on cloud APIs or external solver binaries compromises banking privacy and transparency."),
    ], top_in=1.45, font_pt=16, gap_in=0.14)

    gp_tb = s6.shapes.add_textbox(Inches(0.65), Inches(max(end_y6 + 0.12, 4.8)), Inches(8.8), Inches(2.0))
    gtf = gp_tb.text_frame
    gtf.word_wrap = True
    pg_h = gtf.paragraphs[0]
    pg_h.text = "Identified Gap"
    pg_h.font.name = FONT_UI
    pg_h.font.size = Pt(19)
    pg_h.font.bold = True
    pg_h.font.color.rgb = C_BLACK

    pg_b = gtf.add_paragraph()
    pg_b.space_before = Pt(6)
    pg_b.text = "A local, privacy-preserving Neuro-Symbolic engine combining a custom neural covenant compiler, exact rational Simplex proving, non-vacuity checking, and automated redlining remains essential."
    pg_b.font.name = FONT_UI
    pg_b.font.size = Pt(16)
    pg_b.font.color.rgb = C_BLACK

    # ---------------- SLIDE 7: OBJECTIVES ----------------
    s7 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s7, 7, "Objectives")
    add_bullet_items(s7, [
        ("FinCov-1170 Dataset:", "Build the 1,170-clause loan-rule dataset (9 classes, 936 train / 234 test) and an 80+ word banking dictionary (financial lexicon)."),
        ("Custom Neural Network:", "Train a 3-Layer NumPy MLP Neural Network from scratch (TF-IDF normalization, analytical backpropagation, Adam) to sort clauses automatically."),
        ("Legal-to-AST Compiler:", "Split contract sections and exceptions (provisos) into math rules and auto-create cross-clause safety checks (invariants)."),
        ("Exact Python SMT Solver:", "Build a Pure-Python DPLL(T) + Two-Phase Exact Rational Simplex SMT Solver (fractions.Fraction, Bland's Rule, Non-Vacuity) with zero rounding errors."),
        ("Streamlit Dashboard:", "Provide live contract editing showing exact breaking-number proofs (counterexamples) and suggested clause fixes (redlines)."),
    ], top_in=1.45, font_pt=15.5, gap_in=0.14)

    # ---------------- SLIDE 8: PROPOSED SYSTEM ARCHITECTURE ----------------
    s8 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s8, 8, "Proposed System Architecture")
    if os.path.exists("assets/images/diagram_1_full_architecture.png"):
        s8.shapes.add_picture("assets/images/diagram_1_full_architecture.png", Inches(1.1), Inches(1.32), width=Inches(7.8), height=Inches(4.38))
    add_bullet_items(s8, [
        ("Stage 1–3 (Neural Compiler):", "custom_neural_net.py and custom_translator.py map raw clauses into typed Pydantic AST formulas."),
        ("Stage 4–6 (Symbolic Prover & UI):", "custom_smt_solver.py and explainer.py prove Non-Vacuity & Refutation in <15 ms."),
    ], top_in=5.82, left_in=0.55, width_in=8.9, font_pt=14, gap_in=0.06)

    # ---------------- SLIDE 9: IMPLEMENTATION & RESULTS ----------------
    s9 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s9, 9, "Implementation & Verification Results")

    tbl_shape = s9.shapes.add_table(5, 4, Inches(0.65), Inches(1.42), Inches(8.7), Inches(2.5))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.05)
    tbl.columns[1].width = Inches(2.75)
    tbl.columns[2].width = Inches(2.75)
    tbl.columns[3].width = Inches(1.15)

    rows_data = [
        ["Contract Suite", "Covenant Conflict Tested", "Simplex Proof Result", "Time"],
        ["Apex Industrial", "4.0x Step-Up vs $30M Cap", "SAT (EBITDA=$7.56M)", "11.3 ms"],
        ["Pacific Infra", "15-Day Cure vs 5-Day Accel", "SAT (Deadlock Day 6–15)", "3.3 ms"],
        ["Sovereign Energy", "2.75x Cap + Priority Override", "UNSAT (Certified Sound)", "1.1 ms"],
        ["Horizon Logistics", "$15M Min Cash vs $10M Cap", "Vacuity (Catch-22 Found)", "2.8 ms"],
    ]
    for r_i, row_vals in enumerate(rows_data):
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_ROYAL_BLUE if r_i == 0 else (RGBColor(244, 246, 252) if r_i % 2 == 0 else C_WHITE)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_UI
            p.font.size = Pt(13 if r_i == 0 else 12)
            p.font.bold = (r_i == 0 or c_i == 0)
            p.font.color.rgb = C_WHITE if r_i == 0 else C_BLACK

    add_bullet_items(s9, [
        ("Neural Classifier Evaluation:", "Trained on 936 clauses, achieving 100.0% Test Accuracy & Macro-F1 across 234 unseen clauses."),
        ("Redline Verification:", "Applying the generated subordination redline to Contract 1 re-verifies at 0 violations (UNSAT)."),
        ("Automated Test Suite:", "All 6 end-to-end tests (tests/test_verifier.py) pass in 0.41 seconds on CPU."),
    ], top_in=4.35, font_pt=15.5, gap_in=0.16)

    # ---------------- SLIDE 10: EXPECTED OUTCOMES & CONCLUSION ----------------
    s10 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s10, 10, "Expected Outcomes & Conclusion")
    add_bullet_items(s10, [
        ("Expected Outcomes:", "Eliminates undetected financial covenant contradictions and temporal deadlocks prior to contract signing with zero GPU hardware or external cloud API costs."),
        ("Zero-Hallucination Soundness:", "Separating neural intent classification from exact rational Simplex solving guarantees mathematically verifiable audit proofs."),
        ("Actionable Legal Workflow:", "Pinpoints exact rational failure values and generates legal redline amendments verified live in an interactive workbench."),
        ("Future Enhancements:", "Support for multi-currency conversion covenants and automated multi-article cross-default graph checking."),
    ], top_in=1.6, font_pt=17, gap_in=0.24)

    # ---------------- SLIDE 11: REFERENCES ----------------
    s11 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s11, 11, "References")
    refs = [
        "G. B. Dantzig, Linear Programming and Extensions, Princeton University Press, 1963.",
        "L. de Moura and N. Bjorner, \"Z3: An Efficient SMT Solver,\" TACAS, Springer, 2008.",
        "D. P. Kingma and J. Ba, \"Adam: A Method for Stochastic Optimization,\" ICLR, 2015.",
        "T. Brown et al., \"Language Models are Few-Shot Learners,\" NeurIPS, 2020.",
        "A. d'Avila Garcez and L. C. Lamb, \"Neurosymbolic AI: The 3rd Wave,\" Artificial Intelligence Review, Springer, 2023.",
        "D. Jurafsky and J. H. Martin, Speech and Language Processing, Pearson / Stanford Draft, 2023.",
    ]
    ry = 1.55
    for ref in refs:
        s11.shapes.add_picture(doc_icon, Inches(0.62), Inches(ry + 0.04), width=Inches(0.24), height=Inches(0.28))
        tb = s11.shapes.add_textbox(Inches(1.02), Inches(ry), Inches(8.35), Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_top = 0
        p = tf.paragraphs[0]
        p.text = ref
        p.font.name = FONT_UI
        p.font.size = Pt(15.5)
        p.font.color.rgb = C_REF_BLUE
        ry += 0.86 if len(ref) > 76 else 0.72

    # ---------------- SLIDE 12: THANK YOU ----------------
    s12 = prs.slides.add_slide(blank_layout)
    add_beamer_chrome(s12, 12)
    ty = s12.shapes.add_textbox(Inches(1.0), Inches(3.15), Inches(8.0), Inches(1.2))
    pt = ty.text_frame.paragraphs[0]
    pt.alignment = PP_ALIGN.CENTER
    pt.text = "Thank You"
    pt.font.name = FONT_UI
    pt.font.size = Pt(44)
    pt.font.color.rgb = C_BLACK

    out_pptx = "PROJECT_PRESENTATION_FOR_PROFESSOR.pptx"
    prs.save(out_pptx)
    print(f"Built Exact RAIT College Template PPTX: {out_pptx} ({os.path.getsize(out_pptx)} bytes)")


if __name__ == "__main__":
    create_rait_college_deck()
