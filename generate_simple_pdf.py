import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def build_simple_pdf():
    pdf_filename = "SIMPLE_PROJECT_EXPLANATION_GUIDE.pdf"
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        rightMargin=40, leftMargin=40,
        topMargin=40, bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'MainTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1e40af'),
        alignment=1,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        'SubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor('#64748b'),
        alignment=1,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=12,
        spaceAfter=6
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#2563eb'),
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'Bullet',
        parent=body_style,
        leftIndent=12,
        spaceAfter=3
    )

    highlight_box_style = ParagraphStyle(
        'Highlight',
        parent=body_style,
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1e3a8a')
    )

    table_cell_style = ParagraphStyle(
        'TC',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#0f172a')
    )

    table_bold_style = ParagraphStyle(
        'TCB',
        parent=table_cell_style,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#1d4ed8')
    )

    story = []

    # Title
    story.append(Paragraph("Neuro-Symbolic Legal Invariant Checker", title_style))
    story.append(Paragraph("Complete Plain-English Project Guide: Story, Dictionary, Pipeline & Professor Viva Prep", subtitle_style))

    # Section 1: Summary
    story.append(Paragraph("1. The Entire Project in ONE Simple Sentence", h1_style))
    quote_data = [[
        Paragraph(
            "<b>\"This project is an automated bug-checker for multi-million dollar bank loan contracts — "
            "it finds mathematical contradictions that human lawyers accidentally wrote.\"</b><br/><br/>"
            "<i>Think of it like Grammarly, but instead of checking spelling mistakes, it checks whether "
            "the contract's financial math rules clash with each other.</i>",
            highlight_box_style
        )
    ]]
    t_quote = Table(quote_data, colWidths=[7.3 * inch])
    t_quote.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#eff6ff')),
        ('BOX', (0,0), (-1,-1), 1.5, colors.HexColor('#3b82f6')),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_quote)
    story.append(Spacer(1, 8))

    # Section 2: Financial Terms Dictionary
    story.append(Paragraph("2. Plain-English Dictionary: Financial Words", h1_style))
    fin_terms = [
        ["Word", "What It Actually Means", "Real-Life Example"],
        [
            Paragraph("Contract / Agreement", table_bold_style),
            Paragraph("A legal deal signed between a Bank and a Company.", table_cell_style),
            Paragraph("The bank says: 'Here is $50M, but follow our rules.'", table_cell_style)
        ],
        [
            Paragraph("Borrower vs. Lender", table_bold_style),
            Paragraph("Borrower = Company taking money.<br/>Lender = Bank giving money.", table_cell_style),
            Paragraph("If you take a loan from SBI, you are Borrower, SBI is Lender.", table_cell_style)
        ],
        [
            Paragraph("Covenant", table_bold_style),
            Paragraph("A strict promise / rule in the contract.", table_cell_style),
            Paragraph("'Rule 1: Keep your total debt under a safe ceiling.'", table_cell_style)
        ],
        [
            Paragraph("EBITDA", table_bold_style),
            Paragraph("<b>Pure Profit</b> from running the business.<br/>(Earnings Before Interest, Taxes, Depreciation)", table_cell_style),
            Paragraph("If you sell $100 of burgers and spent $60 on ingredients, your EBITDA is $40.", table_cell_style)
        ],
        [
            Paragraph("Total Debt", table_bold_style),
            Paragraph("Total borrowed loan money owed to banks.", table_cell_style),
            Paragraph("Loans from Bank A ($10M) + Bank B ($20M) = $30M Total Debt.", table_cell_style)
        ],
        [
            Paragraph("Leverage Ratio", table_bold_style),
            Paragraph("How many times bigger your debt is compared to profit (Debt / EBITDA).", table_cell_style),
            Paragraph("Debt of $30M divided by Profit of $10M = 3.0x Leverage Ratio.", table_cell_style)
        ],
        [
            Paragraph("Interest Expense", table_bold_style),
            Paragraph("The fee/interest you pay the bank for borrowing.", table_cell_style),
            Paragraph("Paying 5% annual interest on your loan.", table_cell_style)
        ],
        [
            Paragraph("Grace Period", table_bold_style),
            Paragraph("Extra days given to pay if you miss a due date.", table_cell_style),
            Paragraph("'15-day cure window before the bank can take legal action.'", table_cell_style)
        ],
        [
            Paragraph("Acceleration", table_bold_style),
            Paragraph("The bank demanding ALL the loan money back TODAY.", table_cell_style),
            Paragraph("Instead of monthly installments, the bank says: 'Pay all $50M right now!'", table_cell_style)
        ],
        [
            Paragraph("Redline", table_bold_style),
            Paragraph("The corrected replacement clause written to fix the bug.", table_cell_style),
            Paragraph("Striking through bad contract text and inserting the fix.", table_cell_style)
        ]
    ]
    t_fin = Table(fin_terms, colWidths=[1.7*inch, 2.8*inch, 2.8*inch])
    t_fin.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')])
    ]))
    story.append(t_fin)
    story.append(Spacer(1, 8))

    # Section 3: Technical Terms Dictionary
    story.append(Paragraph("3. Plain-English Dictionary: AI & Computer Science Words", h1_style))
    tech_terms = [
        ["Word", "What It Actually Means", "Real-Life Example"],
        [
            Paragraph("Invariant", table_bold_style),
            Paragraph("A golden safety rule that must NEVER, EVER be broken.", table_cell_style),
            Paragraph("In a car: 'Speed must never exceed 200 km/h.'<br/>In a loan: 'Debt must never exceed the cap.'", table_cell_style)
        ],
        [
            Paragraph("Custom DPLL(T) + Simplex SMT Solver", table_bold_style),
            Paragraph("Our pure-Python mathematical theorem prover built from scratch using DPLL Boolean search and Two-Phase Exact Rational Simplex.", table_cell_style),
            Paragraph("Checks the entire infinite rational number space using fractions.Fraction in <15ms with zero external Z3 libraries.", table_cell_style)
        ],
        [
            Paragraph("SAT (Satisfiable)", table_bold_style),
            Paragraph("<b>'I found a bug!'</b><br/>The solver found numbers that break the contract.", table_cell_style),
            Paragraph("'When Profit = $7.8M, Rule A allows $31.2M, but Rule B caps at $30M. SAT!'", table_cell_style)
        ],
        [
            Paragraph("UNSAT (Unsatisfiable)", table_bold_style),
            Paragraph("<b>'100% Safe!'</b><br/>It is mathematically impossible to break the rule.", table_cell_style),
            Paragraph("The solver proves zero loopholes exist under any scenario.", table_cell_style)
        ],
        [
            Paragraph("Counterexample", table_bold_style),
            Paragraph("The exact mathematical numbers that trigger the loophole.", table_cell_style),
            Paragraph("Proof values: [Total Debt = $31.2M, EBITDA = $7.8M].", table_cell_style)
        ],
        [
            Paragraph("Neuro-Symbolic", table_bold_style),
            Paragraph("Combining a <b>Self-Trained Reader</b> (NumPy Neural Net) with a <b>Self-Built Calculator</b> (Simplex SMT).", table_cell_style),
            Paragraph("Our NumPy MLP classifies legal prose -> Our Rational Simplex Solver proves the math.", table_cell_style)
        ],
        [
            Paragraph("AST / DSL", table_bold_style),
            Paragraph("Turning messy English prose into clean mathematical formulas.", table_cell_style),
            Paragraph("Translating 'Debt cannot exceed twice profit' into debt <= 2 * profit.", table_cell_style)
        ]
    ]
    t_tech = Table(tech_terms, colWidths=[1.7*inch, 2.8*inch, 2.8*inch])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')])
    ]))
    story.append(t_tech)
    story.append(Spacer(1, 8))

    # Section 4: The Real-Life Story
    story.append(Paragraph("4. The Real-Life Story: Where Does the Bug Come From?", h1_style))
    story.append(Paragraph(
        "A 100-page loan contract is written by multiple lawyers across different teams. Contradictions happen naturally:",
        body_style
    ))
    story.append(Paragraph("• <b>Lawyer 1 (Section 6.01, Page 10):</b> <i>'During an acquisition, you can borrow up to 4.0 times your profit.'</i>", bullet_style))
    story.append(Paragraph("• <b>Lawyer 2 (Section 6.02, Page 60):</b> <i>'Under no circumstances can total debt exceed $30,000,000 if profit is under $8,000,000.'</i>", bullet_style))
    story.append(Paragraph(
        "<b>What happens in real life if the company makes $7.8 Million in profit?</b><br/>"
        "1. Lawyer 1's rule says the company can legally borrow: 4.0 * $7.8M = <b>$31.2 Million</b>.<br/>"
        "2. Lawyer 2's rule says debt is strictly capped at: <b>$30.0 Million</b>.<br/>"
        "The company borrows $31M thinking they followed the rules, but the bank claims they breached the contract! "
        "This leads to lawsuits worth millions of dollars. Our software catches this in 19 milliseconds.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # Section 5: The Pipeline (Deep Dive)
    story.append(Paragraph("5. The Pipeline: How Data Moves From Start to Finish (Step-by-Step)", h1_style))
    story.append(Paragraph(
        "Here is the complete journey of how a contract moves through your system, explained simply:",
        body_style
    ))

    pipeline_steps = [
        ["Stage", "What Happens (In Plain English)", "Code Component"],
        [
            Paragraph("<b>Stage 1: Document Ingestion</b>", table_bold_style),
            Paragraph("The user selects or uploads a contract (PDF or TXT). The system reads the pages and extracts the raw legal text into memory.", table_cell_style),
            Paragraph("<code>core/parser.py</code><br/>Uses PyPDF", table_cell_style)
        ],
        [
            Paragraph("<b>Stage 2: Custom Neural Classification</b>", table_bold_style),
            Paragraph("Our 3-layer NumPy Neural Network (trained from scratch on 1,170 clauses) classifies each clause intent, and our domain compiler parses entities into math formulas.", table_cell_style),
            Paragraph("<code>core/custom_neural_net.py</code><br/><code>core/custom_translator.py</code>", table_cell_style)
        ],
        [
            Paragraph("<b>Stage 3: The Intermediate Blueprint (AST)</b>", table_bold_style),
            Paragraph("The equations and auto-synthesized invariants are stored in strict typed models: Real numbers for money, Integers for days, and Booleans for yes/no states.", table_cell_style),
            Paragraph("<code>core/dsl_schema.py</code><br/>Pydantic v2 AST", table_cell_style)
        ],
        [
            Paragraph("<b>Stage 4: Pure-Python DPLL(T) + Simplex SMT</b>", table_bold_style),
            Paragraph("Our from-scratch Tseitin CNF + DPLL Boolean engine + Two-Phase Exact Rational Simplex solver (fractions.Fraction) proves non-vacuity and refutation in <15ms.", table_cell_style),
            Paragraph("<code>core/custom_smt_solver.py</code><br/>Zero Z3 / Pure Python", table_cell_style)
        ],
        [
            Paragraph("<b>Stage 5: Legal Diagnosis & Redline</b>", table_bold_style),
            Paragraph("If our Simplex solver finds a bug, it outputs exact rational proof numbers. The local explainer translates them into plain English and writes a legal redline fix.", table_cell_style),
            Paragraph("<code>core/explainer.py</code><br/>Local Redliner", table_cell_style)
        ],
        [
            Paragraph("<b>Stage 6: Interactive Dashboard</b>", table_bold_style),
            Paragraph("The user sees green/red status badges, solver execution times, metrics, and suggested amendments on a clean web page. Includes an offline mode for zero-internet college demos.", table_cell_style),
            Paragraph("<code>app.py</code><br/>Streamlit Web UI", table_cell_style)
        ]
    ]

    t_pipe = Table(pipeline_steps, colWidths=[1.8*inch, 3.8*inch, 1.7*inch])
    t_pipe.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1d4ed8')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')])
    ]))
    story.append(t_pipe)
    story.append(Spacer(1, 8))

    # Section 6: Professor Defense Cheat Sheet (Challenging Viva Questions)
    story.append(Paragraph("6. Professor Defense / Viva Voce Cheat Sheet (100% Self-Built Architecture)", h1_style))
    viva_qa = [
        ("Q1: What is your project about?",
         "\"Sir, commercial financial credit agreements span hundreds of pages and frequently contain contradictory borrowing caps or deadline deadlocks. I built a 100% self-contained Neuro-Symbolic Legal Invariant Checker from scratch: a custom NumPy 3-Layer Neural Network and domain compiler that translates legal English into formal AST equations, paired with a pure-Python DPLL(T) and Exact Rational Simplex SMT Solver that mathematically proves whether any contradiction exists.\""),
        
        ("Q2: Did you just build an API wrapper around ChatGPT/Gemini or Microsoft Z3?",
         "\"No, Sir — ZERO external AI APIs and ZERO external solver libraries! Every core algorithm is built from scratch in Python. For NLP translation, I built my own Unigram+Bigram TF-IDF Vectorizer, 3-layer MLP Neural Network, analytical backpropagation, and Adam optimizer in pure NumPy, trained on our 1,170-clause FinCov corpus (achieving 100% test F1). For formal verification, I wrote my own Tseitin CNF encoder, DPLL Boolean SAT engine, and Two-Phase Exact Rational Dictionary Simplex Solver using Python's fractions.Fraction with Bland's Anti-Cycling Rule.\""),

        ("Q3: Why can't a bank just prompt ChatGPT-4: 'Find all contradictions in this contract'?",
         "\"First, banks cannot upload confidential ₹500-Crore credit agreements to external cloud APIs due to strict financial data privacy. Second, LLMs predict words probabilistically (P(w_t | context)) and suffer high false-positive hallucination rates while missing continuous boundary edge cases (such as $7.56M EBITDA vs an $8M threshold). Our exact rational Simplex solver runs 100% offline and guarantees 100% mathematical soundness.\""),

        ("Q4: How does your custom Pure-Python SMT Solver work internally?",
         "\"It implements the DPLL(T) architecture for Quantifier-Free Linear Integer/Real Arithmetic (QF_LIRA): 1) Formulas are normalized into Negation Normal Form and Tseitin CNF; 2) DPLL with unit propagation searches boolean truth assignments; 3) Active linear inequalities are solved via a Two-Phase Dictionary Simplex algorithm using exact fractions.Fraction (eliminating floating-point rounding bugs), strict-inequality slack maximization (delta > 0), and Branch-and-Bound for integer day counts.\""),

        ("Q5: What is Non-Vacuity Verification and why did you add it?",
         "\"In classical logic, if two clauses directly contradict each other (e.g., Cash >= $15M and Cash <= $10M), the baseline premise Phi is False, so Phi AND NOT Invariant becomes trivially UNSAT by the Principle of Explosion! Our solver runs a Two-Stage check: Stage A verifies Non-Vacuity (that Phi AND Guard is feasible), catching impossible Catch-22 compliance deadlocks, before Stage B proves Refutation (Phi AND NOT Invariant).\""),

        ("Q6: How was your Neural Network trained and evaluated?",
         "\"We constructed the FinCov-1170 dataset covering 9 banking covenant classes across 936 training and 234 held-out test clauses. Our 3-layer MLP (Input -> 128 ReLU -> 64 ReLU -> 9 Softmax) trains from random He-initialized weights in 23 seconds on laptop CPU using Cross-Entropy + L2 regularization and Adam, converging from loss 1.077 to 0.010 with 100% held-out test macro-F1.\""),

        ("Q7: What happens if we edit a contract live during the demo?",
         "\"Our Streamlit dashboard includes a Live Legal Text Sandbox. If you paste our suggested redline ('Subject to the maximum debt ceiling in Section 6.02...') directly into Contract 1 and click Verify, our compiler recognizes the priority subordination and proves the amended contract 100% sound in under 15 milliseconds!\"")
    ]
    for q, a in viva_qa:
        story.append(Paragraph(f"<b>{q}</b>", h2_style))
        story.append(Paragraph(a, body_style))

    doc.build(story)
    print(f"Generated: {pdf_filename} ({os.path.getsize(pdf_filename)} bytes)")

if __name__ == '__main__':
    build_simple_pdf()
