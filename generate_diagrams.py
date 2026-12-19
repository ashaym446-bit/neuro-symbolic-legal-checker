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


def build_diagram_1_architecture(out_path: str):
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), "#0f172a")
    d = ImageDraw.Draw(img)

    f_title = get_font(30, bold=True)
    f_sub = get_font(17, bold=False)
    f_box_t = get_font(19, bold=True)
    f_box_b = get_font(14, bold=False)
    f_mono = get_mono_font(14)

    d.text((50, 32), "COMPLETE SYSTEM ARCHITECTURE & FILE BLUEPRINT", fill="#f8fafc", font=f_title)
    d.text((50, 72), "End-to-End Execution Flow Across All Self-Built Python Modules (Input PDF -> Neural Compiler -> Rational Simplex -> Redline)", fill="#38bdf8", font=f_sub)

    # Top Row: Stages 1 -> 2 -> 3
    top_y = 140
    bh = 250
    bw = 450

    # Stage 1
    draw_box(d, (50, top_y, 50 + bw, top_y + bh), "#1e293b", "#3b82f6")
    d.text((72, top_y + 18), "STAGE 1: Document & Section Parser", fill="#60a5fa", font=f_box_t)
    d.text((72, top_y + 48), "core/parser.py  +  core/custom_translator.py", fill="#fbbf24", font=f_mono)
    s1_lines = [
        "• Reads raw binary PDF pages via PyPDF or TXT",
        "• Extracts Contract Title, Borrower & Lender",
        "• Regex section splitter isolates Section X.XX",
        "• Splits nested provisos ('; provided, however,')",
        "  into linked base & exception sub-clauses"
    ]
    for idx, ln in enumerate(s1_lines):
        d.text((72, top_y + 84 + idx * 28), ln, fill="#e2e8f0", font=f_box_b)

    draw_arrow_right(d, 50 + bw + 8, top_y + bh // 2, 575 - 8)

    # Stage 2
    draw_box(d, (575, top_y, 575 + bw, top_y + bh), "#1e293b", "#06b6d4")
    d.text((597, top_y + 18), "STAGE 2: Custom NumPy Neural Net", fill="#22d3ee", font=f_box_t)
    d.text((597, top_y + 48), "core/custom_neural_net.py  +  data/*.json", fill="#fbbf24", font=f_mono)
    s2_lines = [
        "• Trained on FinCov-1170 (936 Train / 234 Test)",
        "• Unigram + Bigram Legal TF-IDF (1,121 features)",
        "• 3-Layer MLP: 1121 -> 128 ReLU -> 64 ReLU -> 9",
        "• Trained with Analytical Backprop & Adam",
        "• Predicts 1 of 9 Covenant Intents (100% Test F1)"
    ]
    for idx, ln in enumerate(s2_lines):
        d.text((597, top_y + 84 + idx * 28), ln, fill="#e2e8f0", font=f_box_b)

    draw_arrow_right(d, 575 + bw + 8, top_y + bh // 2, 1100 - 8)

    # Stage 3
    draw_box(d, (1100, top_y, 1100 + bw, top_y + bh), "#1e293b", "#8b5cf6")
    d.text((1122, top_y + 18), "STAGE 3: Entity & AST Synthesizer", fill="#a78bfa", font=f_box_t)
    d.text((1122, top_y + 48), "core/dsl_schema.py  +  financial_lexicon.json", fill="#fbbf24", font=f_mono)
    s3_lines = [
        "• Longest-match links 80+ banking synonyms",
        "• Extracts $USD caps, ratios (4.0x) & days (15)",
        "• Builds typed Pydantic ContractAST equations",
        "• Auto-synthesizes Cross-Clause Invariants:",
        "  Quantitative, Temporal & Liquidity Catch-22s"
    ]
    for idx, ln in enumerate(s3_lines):
        d.text((1122, top_y + 84 + idx * 28), ln, fill="#e2e8f0", font=f_box_b)

    draw_arrow_down(d, 1100 + bw // 2, top_y + bh + 10, 480 - 10)

    # Bottom Row (Right to Left: Stage 4 -> Stage 5 -> Stage 6)
    bot_y = 480
    bh2 = 270

    # Stage 4 (Bottom Right)
    draw_box(d, (1100, bot_y, 1100 + bw, bot_y + bh2), "#1e293b", "#22c55e")
    d.text((1122, bot_y + 18), "STAGE 4: DPLL(T) + Rational Simplex", fill="#4ade80", font=f_box_t)
    d.text((1122, bot_y + 48), "core/custom_smt_solver.py", fill="#fbbf24", font=f_mono)
    s4_lines = [
        "• NNF + Tseitin CNF transformation",
        "• DPLL Boolean SAT + Unit Propagation",
        "• Two-Phase Exact fractions.Fraction Simplex",
        "• Bland's Anti-Cycling + Strict Delta Slack",
        "• Stage A: Non-Vacuity Check (Phi & Guard)",
        "• Stage B: Refutation Proof (Phi & NOT Inv)"
    ]
    for idx, ln in enumerate(s4_lines):
        d.text((1122, bot_y + 84 + idx * 28), ln, fill="#e2e8f0", font=f_box_b)

    # Arrow Left from Stage 4 to Stage 5
    d.line([(1100 - 8, bot_y + bh2 // 2), (575 + bw + 18, bot_y + bh2 // 2)], fill="#22c55e", width=4)
    d.polygon([(575 + bw + 6, bot_y + bh2 // 2), (575 + bw + 20, bot_y + bh2 // 2 - 8), (575 + bw + 20, bot_y + bh2 // 2 + 8)], fill="#22c55e")

    # Stage 5 (Bottom Middle)
    draw_box(d, (575, bot_y, 575 + bw, bot_y + bh2), "#1e293b", "#f59e0b")
    d.text((597, bot_y + 18), "STAGE 5: Diagnosis & Legal Redliner", fill="#fbbf24", font=f_box_t)
    d.text((597, bot_y + 48), "core/explainer.py", fill="#fbbf24", font=f_mono)
    s5_lines = [
        "• Reads exact rational Counterexample model",
        "  e.g. [ebitda = $7,562,500, is_acq = True]",
        "• Translates math failure into plain-English",
        "  banking legal explanation",
        "• Drafts Priority-Subordination Redline clause",
        "  that mathematically eliminates the conflict"
    ]
    for idx, ln in enumerate(s5_lines):
        d.text((597, bot_y + 84 + idx * 28), ln, fill="#e2e8f0", font=f_box_b)

    # Arrow Left from Stage 5 to Stage 6
    d.line([(575 - 8, bot_y + bh2 // 2), (50 + bw + 18, bot_y + bh2 // 2)], fill="#f59e0b", width=4)
    d.polygon([(50 + bw + 6, bot_y + bh2 // 2), (50 + bw + 20, bot_y + bh2 // 2 - 8), (50 + bw + 20, bot_y + bh2 // 2 + 8)], fill="#f59e0b")

    # Stage 6 (Bottom Left)
    draw_box(d, (50, bot_y, 50 + bw, bot_y + bh2), "#1e293b", "#ec4899")
    d.text((72, bot_y + 18), "STAGE 6: Interactive Live Sandbox UI", fill="#f472b6", font=f_box_t)
    d.text((72, bot_y + 48), "app.py  (Streamlit Web Dashboard)", fill="#fbbf24", font=f_mono)
    s6_lines = [
        "• 4 Built-in Test Suites + Custom PDF/TXT Upload",
        "• Live Legal Text Sandbox (edit numbers/redlines",
        "  live and re-verify in <15 milliseconds)",
        "• 4-Step Visual Proof Cards & Soundness Badges",
        "• Live Neural Retraining & 45-Epoch Loss Plot"
    ]
    for idx, ln in enumerate(s6_lines):
        d.text((72, bot_y + 84 + idx * 28), ln, fill="#e2e8f0", font=f_box_b)

    # Footer bar
    draw_box(d, (50, 790, 1550, 865), "#020617", "#334155", radius=10, width=2)
    d.text((75, 815), "KEY DESIGN GUARANTEE:  100% Deterministic & Offline  |  Exact Rational Arithmetic (fractions.Fraction)  |  6/6 End-to-End Unit Tests Passing (tests/test_verifier.py)", fill="#94a3b8", font=f_box_b)

    img.save(out_path)


def build_diagram_2_neural_inside(out_path: str):
    W, H = 1600, 720
    img = Image.new("RGB", (W, H), "#0f172a")
    d = ImageDraw.Draw(img)

    f_title = get_font(28, bold=True)
    f_sub = get_font(16, bold=False)
    f_h = get_font(18, bold=True)
    f_b = get_font(14, bold=False)
    f_mono = get_mono_font(13)

    d.text((50, 28), "INSIDE MODULE 1: FROM-SCRATCH NUMPY 3-LAYER NEURAL CLASSIFIER", fill="#f8fafc", font=f_title)
    d.text((50, 66), "How core/custom_neural_net.py Transforms Raw English Sentences into 9 Covenant Classes", fill="#38bdf8", font=f_sub)

    y = 130
    h = 430

    # Box 1: Raw Sentence
    draw_box(d, (40, y, 360, y + h), "#1e293b", "#3b82f6")
    d.text((58, y + 18), "1. Raw Legal Input", fill="#60a5fa", font=f_h)
    raw_ex = [
        "Input Sentence:",
        "\"In no event shall",
        "Consolidated Total",
        "Indebtedness exceed",
        "$30,000,000 whenever",
        "Consolidated EBITDA is",
        "less than $8,000,000.\"",
        "",
        "Semantic Normalization:",
        "$30,000,000 -> __usd_amount__",
        "3.50 to 1.00 -> __ratio_val__",
        "15 Days -> __business_days__"
    ]
    for i, ln in enumerate(raw_ex):
        d.text((58, y + 58 + i * 27), ln, fill="#cbd5e1" if i not in (0, 8) else "#fbbf24", font=f_mono if i > 8 else f_b)

    draw_arrow_right(d, 366, y + h // 2, 404)

    # Box 2: TF-IDF Vectorizer
    draw_box(d, (410, y, 730, y + h), "#1e293b", "#06b6d4")
    d.text((428, y + 18), "2. Unigram+Bigram TF-IDF", fill="#22d3ee", font=f_h)
    tf_lines = [
        "LegalTfidfVectorizer:",
        "• Extracts words + 2-word",
        "  phrases (e.g. 'in_no',",
        "  'no_event', 'less_than')",
        "• Vocabulary: V = 1,121",
        "",
        "IDF Formula:",
        "idf(t) = ln((1+N)/(1+df)) + 1",
        "",
        "L2 Normalization:",
        "x = v / ||v||_2",
        "Output shape: (1, 1121)"
    ]
    for i, ln in enumerate(tf_lines):
        d.text((428, y + 58 + i * 27), ln, fill="#e2e8f0", font=f_mono if "idf(" in ln or "x =" in ln else f_b)

    draw_arrow_right(d, 736, y + h // 2, 774)

    # Box 3: 3-Layer MLP Forward & Backprop
    draw_box(d, (780, y, 1170, y + h), "#1e293b", "#8b5cf6")
    d.text((798, y + 18), "3. 3-Layer NumPy MLP + Adam", fill="#a78bfa", font=f_h)
    mlp_lines = [
        "Forward Pass (He Init):",
        "Z1 = X @ W1 + b1   (1121 -> 128)",
        "A1 = max(0, Z1)    [ReLU]",
        "Z2 = A1 @ W2 + b2  (128 -> 64)",
        "A2 = max(0, Z2)    [ReLU]",
        "Z3 = A2 @ W3 + b3  (64 -> 9)",
        "P  = Softmax(Z3)",
        "",
        "Training (45 Epochs, Batch=32):",
        "• Cross-Entropy + L2 (1e-4)",
        "• Analytical Backprop (dZ3..dW1)",
        "• Custom Adam (lr = 0.003)"
    ]
    for i, ln in enumerate(mlp_lines):
        d.text((798, y + 56 + i * 27), ln, fill="#e2e8f0", font=f_mono if "@" in ln or "A1" in ln or "A2" in ln or "P " in ln else f_b)

    draw_arrow_right(d, 1176, y + h // 2, 1214)

    # Box 4: 9 Output Classes
    draw_box(d, (1220, y, 1560, y + h), "#1e293b", "#22c55e")
    d.text((1238, y + 18), "4. Predicted Intent (9)", fill="#4ade80", font=f_h)
    cls_lines = [
        "1. LEVERAGE_RATIO_CAP",
        "2. ACQUISITION_STEP_UP",
        "3. HARD_DEBT_CEILING  <-- 99.9%",
        "4. COVERAGE_RATIO_FLOOR",
        "5. MINIMUM_LIQUIDITY_FLOOR",
        "6. MAXIMUM_MONETARY_CAP",
        "7. TEMPORAL_CURE_PERIOD",
        "8. TEMPORAL_ACCELERATION",
        "9. BOILERPLATE_OR_OVERRIDE",
        "",
        "Held-Out Test Set (234):",
        "Accuracy: 100% | Macro-F1: 100%"
    ]
    for i, ln in enumerate(cls_lines):
        col = "#4ade80" if "<--" in ln or "100%" in ln else "#cbd5e1"
        d.text((1238, y + 56 + i * 27), ln, fill=col, font=f_mono if i < 9 else f_b)

    draw_box(d, (40, 595, 1560, 680), "#020617", "#334155", radius=10, width=2)
    d.text((65, 622), "TRAINING CONVERGENCE (data/training_metrics.json):   Epoch 1 Loss = 1.07773   --->   Epoch 15 Loss = 0.01540   --->   Epoch 45 Loss = 0.01046   (23.2s on Laptop CPU)", fill="#38bdf8", font=f_h)

    img.save(out_path)


def build_diagram_3_simplex_inside(out_path: str):
    W, H = 1600, 720
    img = Image.new("RGB", (W, H), "#0f172a")
    d = ImageDraw.Draw(img)

    f_title = get_font(28, bold=True)
    f_sub = get_font(16, bold=False)
    f_h = get_font(18, bold=True)
    f_b = get_font(14, bold=False)
    f_mono = get_mono_font(13)

    d.text((50, 28), "INSIDE MODULE 2: PURE-PYTHON DPLL(T) & EXACT RATIONAL SIMPLEX SOLVER", fill="#f8fafc", font=f_title)
    d.text((50, 66), "Step-by-Step Mathematical Proof Trace on Contract 1 (core/custom_smt_solver.py)", fill="#4ade80", font=f_sub)

    y = 130
    h = 440

    # Box 1
    draw_box(d, (40, y, 400, y + h), "#1e293b", "#3b82f6")
    d.text((58, y + 18), "1. Non-Vacuity & Refutation", fill="#60a5fa", font=f_h)
    b1 = [
        "Clauses (Phi):",
        "• is_acq => debt <= 4.0*ebitda",
        "• ebitda < 8M => debt <= 30M",
        "",
        "Synthesized Invariant (I):",
        "(is_acq & 0 < ebitda < 8M)",
        "   => (4.0 * ebitda <= 30M)",
        "",
        "Stage A (Non-Vacuity):",
        "Check (Phi & Guard) is SAT",
        "",
        "Stage B (Refutation):",
        "Assert Phi AND NOT(I)!"
    ]
    for i, ln in enumerate(b1):
        d.text((58, y + 56 + i * 27), ln, fill="#e2e8f0", font=f_mono if "=>" in ln or "Check" in ln or "Assert" in ln else f_b)

    draw_arrow_right(d, 406, y + h // 2, 444)

    # Box 2
    draw_box(d, (450, y, 800, y + h), "#1e293b", "#06b6d4")
    d.text((468, y + 18), "2. Tseitin CNF & DPLL Search", fill="#22d3ee", font=f_h)
    b2 = [
        "Negated Invariant NOT(I):",
        "• is_acquisition == True",
        "• ebitda > 0",
        "• ebitda < 8,000,000",
        "• 4.0 * ebitda > 30,000,000",
        "  (i.e. -4*ebitda < -30,000,000)",
        "",
        "DPLL Boolean Engine:",
        "• Encodes logic gates to CNF",
        "• Unit propagation sets",
        "  is_acquisition = True",
        "• Sends active inequalities",
        "  to Rational Simplex T-Solver"
    ]
    for i, ln in enumerate(b2):
        d.text((468, y + 56 + i * 27), ln, fill="#e2e8f0", font=f_b)

    draw_arrow_right(d, 806, y + h // 2, 844)

    # Box 3
    draw_box(d, (850, y, 1210, y + h), "#1e293b", "#f59e0b")
    d.text((868, y + 18), "3. Two-Phase Rational Simplex", fill="#fbbf24", font=f_h)
    b3 = [
        "Exact fractions.Fraction LP:",
        "Strict (<) adds slack delta > 0:",
        "• ebitda + delta <= 8,000,000",
        "• -4*ebitda + delta <= -30,000,000",
        "• 0 <= delta <= 250,000",
        "",
        "Phase I (Feasibility):",
        "• Minimizes auxiliary x_aux -> 0",
        "• Bland's Rule prevents cycling",
        "",
        "Phase II (Maximize delta):",
        "• Pivots to delta* = 250,000 > 0",
        "• Exact rational optimum found!"
    ]
    for i, ln in enumerate(b3):
        d.text((868, y + 56 + i * 27), ln, fill="#e2e8f0", font=f_b)

    draw_arrow_right(d, 1216, y + h // 2, 1254)

    # Box 4
    draw_box(d, (1260, y, 1560, y + h), "#1e293b", "#ef4444")
    d.text((1278, y + 18), "4. Proof Witness Output", fill="#f87171", font=f_h)
    b4 = [
        "Result: SAT (Violation!)",
        "Time  : ~11.3 ms on CPU",
        "",
        "Exact Counterexample:",
        "• is_acquisition = True",
        "• ebitda = $7,562,500",
        "• Step-up 4x = $30,250,000",
        "• Cap 6.02   = $30,000,000",
        "",
        "If delta* <= 0 or x_aux > 0",
        "across all DPLL branches:",
        "--> Returns UNSAT",
        "--> Certified 100% Sound!"
    ]
    for i, ln in enumerate(b4):
        col = "#4ade80" if "UNSAT" in ln or "Sound" in ln else ("#fca5a5" if "SAT" in ln or "7,562,500" in ln else "#e2e8f0")
        d.text((1278, y + 56 + i * 27), ln, fill=col, font=f_b)

    draw_box(d, (40, 600, 1560, 680), "#020617", "#334155", radius=10, width=2)
    d.text((65, 627), "WHY EXACT FRACTIONS MATTER:  Python float 0.1 + 0.2 = 0.30000000000000004 (unsafe for proofs).  fractions.Fraction(1,10) + Fraction(2,10) == Fraction(3,10) (100% exact!).", fill="#4ade80", font=f_b)

    img.save(out_path)


if __name__ == "__main__":
    img_dir = os.path.join("assets", "images")
    os.makedirs(img_dir, exist_ok=True)

    # Remove outdated screenshots from 3 months ago
    for old_f in os.listdir(img_dir):
        if old_f.endswith(".png"):
            os.remove(os.path.join(img_dir, old_f))

    # Copy the 3 clean live app screenshots captured today
    src_map = {
        r"C:\Users\dell\.gemini\antigravity\brain\dba7299b-e7a1-43bd-954e-cc92d912c4f2\.system_generated\steps\40\media_0.png": "live_01_verifier_dashboard.png",
        r"C:\Users\dell\.gemini\antigravity\brain\dba7299b-e7a1-43bd-954e-cc92d912c4f2\.system_generated\steps\55\media_0.png": "live_02_conflict_and_redline.png",
        r"C:\Users\dell\.gemini\antigravity\brain\dba7299b-e7a1-43bd-954e-cc92d912c4f2\.system_generated\steps\67\media_0.png": "live_03_neural_training_metrics.png",
    }
    for src, dst_name in src_map.items():
        shutil.copy2(src, os.path.join(img_dir, dst_name))

    # Generate 3 technical diagrams
    build_diagram_1_architecture(os.path.join(img_dir, "diagram_1_full_architecture.png"))
    build_diagram_2_neural_inside(os.path.join(img_dir, "diagram_2_neural_inside.png"))
    build_diagram_3_simplex_inside(os.path.join(img_dir, "diagram_3_simplex_inside.png"))
    print("Generated 3 technical diagrams and copied 3 live screenshots to assets/images/!")
