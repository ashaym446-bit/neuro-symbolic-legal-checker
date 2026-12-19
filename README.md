# ⚖️ Self-Built Neuro-Symbolic Legal Invariant Checker

**100% From-Scratch Formal Verification of Commercial Financial Credit Agreements — Zero Cloud LLM APIs, Zero External SMT Solver Libraries.**

---

## 🌟 Why This Project Is Unique (Zero Wrapper Architecture)

Standard legal AI tools suffer from two major criticisms:
1. **Pure LLM wrappers** (`OpenAI` / `Gemini` API calls) hallucinate, require paid API keys, send confidential contracts to external servers, and cannot perform formal mathematical proofs.
2. **Off-the-shelf solver wrappers** (`import z3`) rely on external C++ black boxes.

In this capstone project, **both the Neural Translator and the Symbolic SMT Theorem Prover are engineered from scratch in Python**:

| Subsystem | What We Built From Scratch | Core File |
| :--- | :--- | :--- |
| **1. Neural Clause Classifier** | Custom Unigram+Bigram Legal TF-IDF Vectorizer + **3-Layer Feed-Forward Neural Network (MLP)** written in pure **NumPy** (He initialization, ReLU, Softmax, Cross-Entropy + L2 loss, analytical backpropagation, and custom **Adam optimizer**). Trained on our **1,170-clause `FinCov-1170` corpus** (`100%` held-out test F1). | `core/custom_neural_net.py`<br>`data/build_dataset.py` |
| **2. Legal-to-AST Compiler & Invariant Synthesizer** | Segmenter for contract sections & provisos (`; provided, however, that`), longest-match banking lexicon entity linker, numerical/ratio/day parser, and **Automatic Cross-Clause Invariant Synthesizer**. | `core/custom_translator.py`<br>`data/financial_lexicon.json` |
| **3. Pure-Python DPLL(T) + Rational Simplex SMT Solver** | Recursive formula AST parser, ratio linearizer, Negation Normal Form, **Tseitin CNF encoder**, **DPLL Boolean SAT engine** with unit propagation & early theory pruning, **Two-Phase Exact Rational Dictionary Simplex** (`fractions.Fraction`) with **Bland's Anti-Cycling Rule**, strict-inequality $\delta$-maximization, **Integer Branch-and-Bound**, and **Non-Vacuity Verification**. | `core/custom_smt_solver.py` |
| **4. Automated Legal Redliner** | Deterministic counterexample interpreter that translates exact rational failure states into plain-English legal diagnoses and priority-subordination redline amendments. | `core/explainer.py` |
| **5. Interactive Live Sandbox UI** | Reactive Streamlit dashboard with live contract text editing, 4-step conflict visualization, and live neural network retraining & loss curves. | `app.py` |

---

## 🚀 Quick Start (100% Offline, Zero API Keys)

```powershell
# 1. Activate virtual environment
.\.venv\Scripts\activate

# 2. (Optional) Rebuild dataset & retrain the NumPy Neural Network from scratch
python data/build_dataset.py
python -m core.custom_neural_net

# 3. Run the 6 end-to-end unit tests
python -m unittest tests/test_verifier.py -v

# 4. Launch the interactive web application
streamlit run app.py
```

Open **`http://localhost:8501`** in your browser.

---

## 📂 Benchmark Contracts Included (`sample_contracts/`)

1. **`contract_1_leverage_conflict.pdf` / `.txt`** — *Apex Industrial Holdings*: Catches a quantitative conflict between a `4.0x` Permitted Acquisition leverage step-up (Section 6.01) and a `$30M` hard debt ceiling when `EBITDA < $8M` (Section 6.02).
2. **`contract_2_temporal_deadlock.pdf` / `.txt`** — *Pacific Infrastructure Corp*: Catches a temporal deadlock between a guaranteed `15-Business-Day` Cure Period (Section 8.01) and a `5-Business-Day` Immediate Acceleration trigger (Section 8.02).
3. **`contract_3_clean_facility.pdf` / `.txt`** — *Sovereign Energy Partners*: Well-drafted revolving credit facility with a restrictive conflict-override safeguard — certified `100% Sound (UNSAT)` with zero false positives.
4. **`contract_4_liquidity_sweep_conflict.pdf` / `.txt`** — *Horizon Logistics Corp*: Catches an impossible Catch-22 compliance deadlock (vacuity violation) between a `$15M` minimum liquidity reserve (Section 7.01) and a `$10M` cash-dominion sweep retention cap (Section 7.02).
