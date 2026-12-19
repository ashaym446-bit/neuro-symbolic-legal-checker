"""
Generates high-resolution technical architecture & algorithm diagrams (PNG)
and copies the clean live app screenshots into assets/images/.
"""

import os
import shutil
from PIL import Image, ImageDraw, ImageFont


def get_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def get_mono_font(size: int):
    for path in ["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/consola.ttf"]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return get_font(size)


def draw_box(draw, xy, fill, outline, radius=14, width=3):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_arrow_right(draw, x1, y, x2, color="#38bdf8", width=4):
    draw.line([(x1, y), (x2 - 10, y)], fill=color, width=width)
    draw.polygon([(x2, y), (x2 - 14, y - 8), (x2 - 14, y + 8)], fill=color)


def draw_arrow_down(draw, x, y1, y2, color="#38bdf8", width=4):
    draw.line([(x, y1), (x, y2 - 10)], fill=color, width=width)
    draw.polygon([(x, y2), (x - 8, y2 - 14), (x + 8, y2 - 14)], fill=color)


def draw_elbow_z(draw, top_x, top_y, bot_x, bot_y, color="#38bdf8", width=5):
    mid_y = (top_y + bot_y) // 2
    draw.line([(top_x, top_y), (top_x, mid_y), (bot_x, mid_y), (bot_x, bot_y - 10)], fill=color, width=width)
    draw.polygon([(bot_x, bot_y), (bot_x - 9, bot_y - 15), (bot_x + 9, bot_y - 15)], fill=color)


def draw_footer(draw, x, y, right_x, bot_y, text, color, font):
    draw_box(draw, (x, y, right_x, bot_y), "#020617", "#334155", radius=10, width=2)
    max_w = right_x - x - 36
    w = draw.textlength(text, font=font)
    if w > max_w:
        raise ValueError(f"Footer text overflows ({w:.0f} > {max_w:.0f}): {text}")
    draw.text((x + 18, y + 16), text, fill=color, font=font)


def draw_lines(draw, x, y_start, lines, box_right, line_h, f_body, f_mono, default_color="#f1f5f9"):
    for idx, item in enumerate(lines):
        if isinstance(item, tuple):
            txt, kind, col = item
        else:
            txt, kind, col = item, "b", default_color
        font = f_mono if kind == "m" else f_body
        w = draw.textlength(txt, font=font)
        max_w = box_right - x - 14
        if w > max_w:
            raise ValueError(f"Line overflows box ({w:.0f} > {max_w:.0f}): {txt}")
        draw.text((x, y_start + idx * line_h), txt, fill=col, font=font)


def build_diagram_1_architecture(out_path: str):
    W, H = 1440, 810
    img = Image.new("RGB", (W, H), "#0b1220")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, bold=True)
    f_sub = get_font(20, bold=False)
    f_box_t = get_font(23, bold=True)
    f_box_b = get_font(21, bold=False)
    f_mono = get_mono_font(18)

    d.text((34, 22), "COMPLETE SYSTEM ARCHITECTURE & FILE BLUEPRINT", fill="#f8fafc", font=f_title)
    d.text((34, 65), "6-Stage Neuro-Symbolic Pipeline (Input PDF -> Neural Compiler -> Rational Simplex -> Legal Redline)", fill="#38bdf8", font=f_sub)

    top_y, bh, bw = 112, 275, 434
    xs = [34, 503, 972]

    # Stage 1
    draw_box(d, (xs[0], top_y, xs[0] + bw, top_y + bh), "#162032", "#3b82f6")
    d.text((xs[0] + 18, top_y + 16), "1. Document & Section Parser", fill="#60a5fa", font=f_box_t)
    d.text((xs[0] + 18, top_y + 48), "parser.py + custom_translator.py", fill="#fbbf24", font=f_mono)
    draw_lines(d, xs[0] + 18, top_y + 84, [
        ("• Reads raw PDF (PyPDF) or TXT upload", "b", "#e2e8f0"),
        ("• Extracts Title, Borrower & Lender", "b", "#e2e8f0"),
        ("• Splits Section X.XX headings (L82-119)", "b", "#e2e8f0"),
        ("• Splits provisos '; provided, however,'", "b", "#e2e8f0"),
        ("  into base & exception sub-clauses", "b", "#cbd5e1"),
    ], xs[0] + bw, 35, f_box_b, f_mono)

    draw_arrow_right(d, xs[0] + bw + 6, top_y + bh // 2, xs[1] - 6)

    # Stage 2
    draw_box(d, (xs[1], top_y, xs[1] + bw, top_y + bh), "#162032", "#06b6d4")
    d.text((xs[1] + 18, top_y + 16), "2. Custom NumPy Neural Net", fill="#22d3ee", font=f_box_t)
    d.text((xs[1] + 18, top_y + 48), "custom_neural_net.py + data/*.json", fill="#fbbf24", font=f_mono)
    draw_lines(d, xs[1] + 18, top_y + 84, [
        ("• FinCov-1170 (936 Train / 234 Test)", "b", "#e2e8f0"),
        ("• Legal TF-IDF: 1,121 n-gram features", "b", "#e2e8f0"),
        ("• MLP: 1121 -> 128 ReLU -> 64 ReLU -> 9", "b", "#e2e8f0"),
        ("• Analytical Backprop + Adam (45 ep)", "b", "#e2e8f0"),
        ("• 100.0% Test Accuracy & Macro-F1", "b", "#4ade80"),
    ], xs[1] + bw, 35, f_box_b, f_mono)

    draw_arrow_right(d, xs[1] + bw + 6, top_y + bh // 2, xs[2] - 6)

    # Stage 3
    draw_box(d, (xs[2], top_y, xs[2] + bw, top_y + bh), "#162032", "#8b5cf6")
    d.text((xs[2] + 18, top_y + 16), "3. Entity & AST Synthesizer", fill="#a78bfa", font=f_box_t)
    d.text((xs[2] + 18, top_y + 48), "dsl_schema.py + lexicon.json", fill="#fbbf24", font=f_mono)
    draw_lines(d, xs[2] + 18, top_y + 84, [
        ("• Longest-match binds 80+ synonyms", "b", "#e2e8f0"),
        ("• Extracts $USD caps, ratios & days", "b", "#e2e8f0"),
        ("• Builds typed Pydantic ContractAST", "b", "#e2e8f0"),
        ("• Synthesizes 4 Invariant families", "b", "#e2e8f0"),
        ("  (Leverage, Temporal, Sweep, Solvency)", "b", "#cbd5e1"),
    ], xs[2] + bw, 35, f_box_b, f_mono)

    bot_y, bh2 = 442, 275
    draw_arrow_down(d, xs[2] + bw // 2, top_y + bh + 6, bot_y - 6)

    # Stage 4 (Bottom Right)
    draw_box(d, (xs[2], bot_y, xs[2] + bw, bot_y + bh2), "#162032", "#22c55e")
    d.text((xs[2] + 18, bot_y + 16), "4. DPLL(T) + Rational Simplex", fill="#4ade80", font=f_box_t)
    d.text((xs[2] + 18, bot_y + 48), "custom_smt_solver.py (L36-917)", fill="#fbbf24", font=f_mono)
    draw_lines(d, xs[2] + 18, bot_y + 84, [
        ("• NNF + Tseitin CNF + DPLL SAT search", "b", "#e2e8f0"),
        ("• Two-Phase fractions.Fraction Simplex", "b", "#e2e8f0"),
        ("• Bland's Rule + Strict Delta Slack", "b", "#e2e8f0"),
        ("• Stage A: Non-Vacuity (Phi & Guard)", "b", "#e2e8f0"),
        ("• Stage B: Refutation (Phi & NOT Inv)", "b", "#4ade80"),
    ], xs[2] + bw, 35, f_box_b, f_mono)

    d.line([(xs[2] - 6, bot_y + bh2 // 2), (xs[1] + bw + 16, bot_y + bh2 // 2)], fill="#22c55e", width=4)
    d.polygon([(xs[1] + bw + 6, bot_y + bh2 // 2), (xs[1] + bw + 20, bot_y + bh2 // 2 - 8), (xs[1] + bw + 20, bot_y + bh2 // 2 + 8)], fill="#22c55e")

    # Stage 5 (Bottom Middle)
    draw_box(d, (xs[1], bot_y, xs[1] + bw, bot_y + bh2), "#162032", "#f59e0b")
    d.text((xs[1] + 18, bot_y + 16), "5. Diagnosis & Legal Redliner", fill="#fbbf24", font=f_box_t)
    d.text((xs[1] + 18, bot_y + 48), "core/explainer.py (L17-96)", fill="#fbbf24", font=f_mono)
    draw_lines(d, xs[1] + 18, bot_y + 84, [
        ("• Reads rational Counterexample witness", "b", "#e2e8f0"),
        ("  e.g. ebitda=$7,562,500, is_acq=True", "b", "#fca5a5"),
        ("• Explains breach in plain legal English", "b", "#e2e8f0"),
        ("• Drafts Priority-Subordination Redline", "b", "#e2e8f0"),
        ("  that cures conflict when re-verified", "b", "#cbd5e1"),
    ], xs[1] + bw, 35, f_box_b, f_mono)

    d.line([(xs[1] - 6, bot_y + bh2 // 2), (xs[0] + bw + 16, bot_y + bh2 // 2)], fill="#f59e0b", width=4)
    d.polygon([(xs[0] + bw + 6, bot_y + bh2 // 2), (xs[0] + bw + 20, bot_y + bh2 // 2 - 8), (xs[0] + bw + 20, bot_y + bh2 // 2 + 8)], fill="#f59e0b")

    # Stage 6 (Bottom Left)
    draw_box(d, (xs[0], bot_y, xs[0] + bw, bot_y + bh2), "#162032", "#ec4899")
    d.text((xs[0] + 18, bot_y + 16), "6. Interactive Live Sandbox UI", fill="#f472b6", font=f_box_t)
    d.text((xs[0] + 18, bot_y + 48), "app.py (Streamlit Dashboard)", fill="#fbbf24", font=f_mono)
    draw_lines(d, xs[0] + 18, bot_y + 84, [
        ("• 4 Benchmark Suites + PDF/TXT Upload", "b", "#e2e8f0"),
        ("• Live Edit Sandbox (<15 ms re-proof)", "b", "#e2e8f0"),
        ("• 4-Step Proof Cards & Soundness Seal", "b", "#e2e8f0"),
        ("• Live Neural Retrain & 45-Epoch Plot", "b", "#e2e8f0"),
        ("• 6/6 End-to-End Automated Tests Pass", "b", "#4ade80"),
    ], xs[0] + bw, 35, f_box_b, f_mono)

    draw_footer(d, 34, 738, W - 34, 794, "GUARANTEE: 100% Self-Built & Offline  |  Exact Rational Math (fractions.Fraction)  |  0 External LLM/Z3 APIs", "#94a3b8", get_font(20, bold=True))

    img.save(out_path)


def build_diagram_2_neural_inside(out_path: str):
    W, H = 1280, 920
    img = Image.new("RGB", (W, H), "#0b1220")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, bold=True)
    f_sub = get_font(21, bold=False)
    f_h = get_font(27, bold=True)
    f_b = get_font(23, bold=False)
    f_mono = get_mono_font(20)

    d.text((36, 22), "MODULE 1: FROM-SCRATCH NUMPY 3-LAYER NEURAL CLASSIFIER", fill="#f8fafc", font=f_title)
    d.text((36, 65), "How core/custom_neural_net.py (Lines 23-345) Turns Legal Clauses into 9 Classes", fill="#38bdf8", font=f_sub)

    bw, bh = 574, 330
    xL, xR = 36, 670
    yT, yB = 112, 492

    # Box 1 (Top Left)
    draw_box(d, (xL, yT, xL + bw, yT + bh), "#162032", "#3b82f6")
    d.text((xL + 22, yT + 18), "1. Raw Input & Semantic Tagging", fill="#60a5fa", font=f_h)
    draw_lines(d, xL + 22, yT + 64, [
        ("Example Clauses Read:", "b", "#fbbf24"),
        ("\"Total Indebtedness shall not exceed", "b", "#e2e8f0"),
        (" $30,000,000 if EBITDA < $8,000,000.\"", "b", "#e2e8f0"),
        ("preprocess_and_tokenize() (L31-42):", "b", "#fbbf24"),
        ("  $30,000,000 -> __usd_amount__", "m", "#cbd5e1"),
        ("  3.50 to 1.00 -> __ratio_val__", "m", "#cbd5e1"),
        ("  15 Days -> __business_days__", "m", "#cbd5e1"),
    ], xL + bw, 36, f_b, f_mono)

    draw_arrow_right(d, xL + bw + 6, yT + bh // 2, xR - 6)

    # Box 2 (Top Right)
    draw_box(d, (xR, yT, xR + bw, yT + bh), "#162032", "#06b6d4")
    d.text((xR + 22, yT + 18), "2. Unigram + Bigram TF-IDF", fill="#22d3ee", font=f_h)
    draw_lines(d, xR + 22, yT + 64, [
        ("LegalTfidfVectorizer (L23-86):", "b", "#fbbf24"),
        ("• Extracts 1-word & 2-word pairs:", "b", "#e2e8f0"),
        ("  'in_no', 'no_event', 'less_than'", "m", "#cbd5e1"),
        ("• Vocabulary Size: V = 1,121 features", "b", "#e2e8f0"),
        ("• IDF Weight Formula (L44-65):", "b", "#fbbf24"),
        ("  idf(t) = ln((1+N)/(1+df)) + 1", "m", "#38bdf8"),
        ("• L2 Norm (L67-86): x = v / ||v||_2", "m", "#cbd5e1"),
    ], xR + bw, 36, f_b, f_mono)

    # Connector Step 2 -> Step 3
    draw_elbow_z(d, xR + bw // 2, yT + bh + 4, xL + bw // 2, yB - 4, color="#38bdf8", width=5)

    # Box 3 (Bottom Left)
    draw_box(d, (xL, yB, xL + bw, yB + bh), "#162032", "#8b5cf6")
    d.text((xL + 22, yB + 18), "3. 3-Layer NumPy MLP + Adam", fill="#a78bfa", font=f_h)
    draw_lines(d, xL + 22, yB + 64, [
        ("Forward Pass & He Init (L96-133):", "b", "#fbbf24"),
        ("  Z1 = X @ W1 + b1   (1121 -> 128) ReLU", "m", "#e2e8f0"),
        ("  Z2 = A1 @ W2 + b2  (128 -> 64)   ReLU", "m", "#e2e8f0"),
        ("  Z3 = A2 @ W3 + b3  (64 -> 9)  Softmax", "m", "#e2e8f0"),
        ("Training (fit() L135-209, 45 Epochs):", "b", "#fbbf24"),
        ("• Cross-Entropy Loss + L2 Decay (1e-4)", "b", "#e2e8f0"),
        ("• Exact Chain Rule + Adam (lr = 0.003)", "b", "#e2e8f0"),
    ], xL + bw, 36, f_b, f_mono)

    draw_arrow_right(d, xL + bw + 6, yB + bh // 2, xR - 6)

    # Box 4 (Bottom Right)
    draw_box(d, (xR, yB, xR + bw, yB + bh), "#162032", "#22c55e")
    d.text((xR + 22, yB + 18), "4. 9 Predicted Rule Classes", fill="#4ade80", font=f_h)
    draw_lines(d, xR + 22, yB + 62, [
        ("• LEVERAGE_RATIO_CAP / ACQ_STEP_UP", "m", "#cbd5e1"),
        ("• HARD_DEBT_CEILING     <-- 99.9% Prob", "m", "#4ade80"),
        ("• COVERAGE_RATIO_FLOOR", "m", "#cbd5e1"),
        ("• MIN_LIQUIDITY_FLOOR / MAX_CAP", "m", "#cbd5e1"),
        ("• TEMPORAL_CURE / ACCELERATION", "m", "#cbd5e1"),
        ("• BOILERPLATE_OR_OVERRIDE", "m", "#cbd5e1"),
        ("Held-Out Test (234): 100% Acc | 100% F1", "b", "#4ade80"),
    ], xR + bw, 36, f_b, f_mono)

    draw_footer(d, 36, 842, W - 36, 902, "CONVERGENCE (training_metrics.json): Epoch 1 Loss = 1.07773  ->  Epoch 45 Loss = 0.01046  (23.2s CPU)", "#38bdf8", get_font(21, bold=True))

    img.save(out_path)


def build_diagram_3_simplex_inside(out_path: str):
    W, H = 1280, 920
    img = Image.new("RGB", (W, H), "#0b1220")
    d = ImageDraw.Draw(img)

    f_title = get_font(34, bold=True)
    f_sub = get_font(21, bold=False)
    f_h = get_font(27, bold=True)
    f_b = get_font(23, bold=False)
    f_mono = get_mono_font(20)

    d.text((36, 22), "MODULE 2: PURE-PYTHON DPLL(T) & RATIONAL SIMPLEX SOLVER", fill="#f8fafc", font=f_title)
    d.text((36, 65), "Step-by-Step Proof Trace on Contract 1 inside core/custom_smt_solver.py (Lines 36-917)", fill="#4ade80", font=f_sub)

    bw, bh = 574, 330
    xL, xR = 36, 670
    yT, yB = 112, 492

    # Box 1 (Top Left)
    draw_box(d, (xL, yT, xL + bw, yT + bh), "#162032", "#3b82f6")
    d.text((xL + 22, yT + 18), "1. Non-Vacuity & Refutation Setup", fill="#60a5fa", font=f_h)
    draw_lines(d, xL + 22, yT + 64, [
        ("Compiled Clauses (Phi):", "b", "#fbbf24"),
        ("  is_acq => debt <= 4.0 * ebitda", "m", "#e2e8f0"),
        ("  ebitda < 8M => debt <= 30M", "m", "#e2e8f0"),
        ("Stage A: Non-Vacuity (L852-873):", "b", "#fbbf24"),
        ("• Proves (Phi & Guard) can be SAT", "b", "#e2e8f0"),
        ("Stage B: Refutation (L875-899):", "b", "#fbbf24"),
        ("• Searches for Phi AND NOT(Invariant)", "b", "#fca5a5"),
    ], xL + bw, 36, f_b, f_mono)

    draw_arrow_right(d, xL + bw + 6, yT + bh // 2, xR - 6)

    # Box 2 (Top Right)
    draw_box(d, (xR, yT, xR + bw, yT + bh), "#162032", "#06b6d4")
    d.text((xR + 22, yT + 18), "2. Tseitin CNF & DPLL Search", fill="#22d3ee", font=f_h)
    draw_lines(d, xR + 22, yT + 64, [
        ("Negated Invariant NOT(I) Goals:", "b", "#fbbf24"),
        ("  is_acq == True   &   0 < ebitda < 8M", "m", "#e2e8f0"),
        ("  4.0 * ebitda > 30M (-4*ebitda < -30M)", "m", "#e2e8f0"),
        ("CustomDPLLTVerifier (L549-811):", "b", "#fbbf24"),
        ("• _to_nnf & Tseitin encode (L570-679)", "b", "#e2e8f0"),
        ("• unit_propagate() locks is_acq = True", "b", "#e2e8f0"),
        ("• dpll() hands atoms to Simplex (L747-792)", "b", "#e2e8f0"),
    ], xR + bw, 36, f_b, f_mono)

    draw_elbow_z(d, xR + bw // 2, yT + bh + 4, xL + bw // 2, yB - 4, color="#38bdf8", width=5)

    # Box 3 (Bottom Left)
    draw_box(d, (xL, yB, xL + bw, yB + bh), "#162032", "#f59e0b")
    d.text((xL + 22, yB + 18), "3. Two-Phase Rational Simplex", fill="#fbbf24", font=f_h)
    draw_lines(d, xL + 22, yB + 64, [
        ("Exact fractions.Fraction LP (L333-542):", "b", "#fbbf24"),
        ("  ebitda + delta <= 8,000,000", "m", "#e2e8f0"),
        ("  -4*ebitda + delta <= -30,000,000", "m", "#e2e8f0"),
        ("• Strict < uses __strict_delta__ (L355-389)", "b", "#e2e8f0"),
        ("• Phase I: minimizes x_aux -> 0 (L488-518)", "b", "#e2e8f0"),
        ("• Phase II: maximizes delta* (L520-533)", "b", "#e2e8f0"),
        ("• Bland's Rule prevents cycling (L454-486)", "b", "#e2e8f0"),
    ], xL + bw, 36, f_b, f_mono)

    draw_arrow_right(d, xL + bw + 6, yB + bh // 2, xR - 6)

    # Box 4 (Bottom Right)
    draw_box(d, (xR, yB, xR + bw, yB + bh), "#162032", "#ef4444")
    d.text((xR + 22, yB + 18), "4. Proof Witness & Certification", fill="#f87171", font=f_h)
    draw_lines(d, xR + 22, yB + 64, [
        ("Result: SAT (Conflict Proved in ~11 ms)", "b", "#fca5a5"),
        ("  ebitda = $7,562,500 | is_acq = True", "m", "#fca5a5"),
        ("  4.0x Step-Up = $30,250,000 (Violates!)", "m", "#e2e8f0"),
        ("  Section 6.02 Hard Cap = $30,000,000", "m", "#e2e8f0"),
        ("When Applied Redline Cures Conflict:", "b", "#4ade80"),
        ("• delta* <= 0 across all DPLL branches", "b", "#e2e8f0"),
        ("--> Returns UNSAT (Certified 100% Safe)", "m", "#4ade80"),
    ], xR + bw, 36, f_b, f_mono)

    draw_footer(d, 36, 842, W - 36, 902, "EXACT RATIONALS: float 0.1+0.2 = 0.30000000000000004  vs  Fraction(1,10) + Fraction(2,10) == Fraction(3,10)", "#4ade80", get_font(20, bold=True))

    img.save(out_path)


if __name__ == "__main__":
    img_dir = os.path.join("assets", "images")
    os.makedirs(img_dir, exist_ok=True)

    # Remove only outdated generated diagram PNGs (preserve beamer_*.png and live_*.png)
    for old_f in os.listdir(img_dir):
        if old_f.startswith("diagram_") and old_f.endswith(".png"):
            os.remove(os.path.join(img_dir, old_f))

    # Copy live app screenshots only if source files are present
    src_map = {
        r"C:\Users\dell\.gemini\antigravity\brain\dba7299b-e7a1-43bd-954e-cc92d912c4f2\.system_generated\steps\40\media_0.png": "live_01_verifier_dashboard.png",
        r"C:\Users\dell\.gemini\antigravity\brain\dba7299b-e7a1-43bd-954e-cc92d912c4f2\.system_generated\steps\55\media_0.png": "live_02_conflict_and_redline.png",
        r"C:\Users\dell\.gemini\antigravity\brain\dba7299b-e7a1-43bd-954e-cc92d912c4f2\.system_generated\steps\67\media_0.png": "live_03_neural_training_metrics.png",
    }
    for src, dst_name in src_map.items():
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(img_dir, dst_name))

    build_diagram_1_architecture(os.path.join(img_dir, "diagram_1_full_architecture.png"))
    build_diagram_2_neural_inside(os.path.join(img_dir, "diagram_2_neural_inside.png"))
    build_diagram_3_simplex_inside(os.path.join(img_dir, "diagram_3_simplex_inside.png"))
    print("Generated 3 large-font technical diagrams to assets/images/!")
