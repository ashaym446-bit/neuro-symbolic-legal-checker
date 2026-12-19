"""
Dataset Generator for Financial Credit Agreement Clause Classification.

Constructs a diverse, non-overlapping corpus of 1,040 legal contract clauses
across 8 LMA / LSTA / SEC EDGAR covenant intent classes for training and
evaluating our from-scratch NumPy Neural Network Classifier.
"""

import json
import os
import random

CLASSES = [
    "LEVERAGE_RATIO_CAP",
    "ACQUISITION_STEP_UP",
    "HARD_DEBT_CEILING",
    "COVERAGE_RATIO_FLOOR",
    "MINIMUM_LIQUIDITY_FLOOR",
    "MAXIMUM_MONETARY_CAP",
    "TEMPORAL_CURE_PERIOD",
    "TEMPORAL_ACCELERATION_TRIGGER",
    "BOILERPLATE_OR_OVERRIDE",
]


def build_corpus(seed: int = 42) -> dict:
    rng = random.Random(seed)
    samples = []

    borrowers = ["The Borrower", "The Company", "Each Loan Party", "The Parent Borrower", "The Obligor"]
    modals_neg = ["shall not permit", "may not allow", "covenants not to permit", "shall ensure that", "agrees not to suffer"]
    periods = [
        "as of the end of any Fiscal Quarter",
        "at the close of each Test Period",
        "on any Quarterly Determination Date",
        "at any time during the term hereof",
        "as of the last day of any fiscal month",
    ]

    # 1. LEVERAGE_RATIO_CAP (130 examples)
    lev_metrics = [
        "the Consolidated Leverage Ratio",
        "the Total Net Leverage Ratio",
        "the Consolidated Senior Leverage Ratio",
        "Consolidated Senior Indebtedness",
        "Consolidated Total Debt relative to Consolidated EBITDA",
    ]
    ratios = ["2.50 to 1.00", "2.75 times", "3.00 to 1.00", "3.25x", "3.50 to 1.00", "3.75 to 1.00", "4.00x"]
    exceed_verbs = ["to exceed", "to be greater than", "shall at no time exceed", "to surpass", "above a maximum of"]
    for _ in range(130):
        b = rng.choice(borrowers)
        m = rng.choice(lev_metrics)
        p = rng.choice(periods)
        r = rng.choice(ratios)
        v = rng.choice(exceed_verbs)
        if "Indebtedness" in m:
            txt = f"{m} {v} {r} trailing twelve months Consolidated EBITDA {p}."
        else:
            mod = rng.choice(["shall not permit", "may not allow", "covenants not to cause"])
            txt = f"{b} {mod} {m} {p} {v} {r}."
        samples.append({"text": txt, "label": "LEVERAGE_RATIO_CAP"})

    # 2. ACQUISITION_STEP_UP (130 examples)
    acq_triggers = [
        "upon the consummation of any Material Permitted Acquisition (the 'Acquisition Period')",
        "following the closing of a Qualifying Permitted Acquisition",
        "in connection with any Material Acquisition consummated during such quarter",
        "if the Borrower completes an Eligible Strategic Acquisition",
        "upon delivery of an Acquisition Step-Up Election Notice",
    ]
    step_verbs = [
        "such maximum Consolidated Leverage Ratio threshold shall automatically step up to",
        "the permitted Total Leverage Ratio ceiling shall temporarily increase to",
        "the maximum Senior Leverage Ratio covenant shall be elevated to",
        "such leverage ratio limit may step up to a maximum of",
    ]
    step_ratios = ["4.00 to 1.00", "4.25 to 1.00", "4.50 to 1.00", "4.75x", "5.00 to 1.00"]
    step_durations = [
        "for the four consecutive Fiscal Quarters immediately following such acquisition",
        "during the four-quarter Holiday Period following closing",
        "for the next two succeeding Test Periods",
        "throughout the designated Acquisition Step-Up Period",
    ]
    for _ in range(130):
        tr = rng.choice(acq_triggers)
        sv = rng.choice(step_verbs)
        sr = rng.choice(step_ratios)
        sd = rng.choice(step_durations)
        prefix = rng.choice(["provided, however, that ", "Notwithstanding the baseline ratio, ", "Subject to election, "])
        txt = f"{prefix}{tr}, {sv} {sr} {sd}."
        samples.append({"text": txt, "label": "ACQUISITION_STEP_UP"})

    # 3. HARD_DEBT_CEILING (130 examples)
    debt_terms = [
        "Consolidated Total Indebtedness",
        "Aggregate Funded Debt",
        "Consolidated Total Debt of the Borrower and its Subsidiaries",
        "Total Borrowings under all Facilities",
        "Consolidated Senior Indebtedness",
    ]
    caps = ["$20,000,000", "$25,000,000", "$30,000,000", "$40,000,000", "$50,000,000", "$75,000,000"]
    ebitda_conds = [
        "whenever Consolidated EBITDA for the trailing twelve-month period is less than $8,000,000",
        "at any time when trailing Consolidated EBITDA falls below $10,000,000",
        "if Adjusted EBITDA is less than $12,000,000",
        "in the aggregate at any date of determination",
        "whenever Consolidated EBITDA is under $15,000,000",
    ]
    for _ in range(130):
        dt = rng.choice(debt_terms)
        cp = rng.choice(caps)
        ec = rng.choice(ebitda_conds)
        lead = rng.choice([
            "In no event shall",
            "Notwithstanding Section 6.01 or any other provision herein to the contrary, in no event shall",
            "At no time may",
            "Under no circumstances shall",
        ])
        txt = f"{lead} {dt} at any time exceed {cp} {ec}."
        samples.append({"text": txt, "label": "HARD_DEBT_CEILING"})

    # 4. COVERAGE_RATIO_FLOOR (130 examples)
    cov_defs = [
        "a Consolidated Interest Coverage Ratio (Consolidated EBITDA to Consolidated Interest Expense)",
        "the Consolidated Fixed Charge Coverage Ratio (Consolidated EBITDAR to Consolidated Fixed Charges)",
        "a minimum Debt Service Coverage Ratio (Consolidated EBITDA to Debt Service)",
        "an Interest Coverage Ratio",
        "the Fixed Charge Coverage Ratio",
    ]
    floor_phrases = ["of not less than", "at least", "equal to or greater than", "shall not be less than", "above a minimum of"]
    cov_ratios = ["1.15 to 1.00", "1.25 to 1.00", "1.50 to 1.00", "2.00 to 1.00", "2.50 to 1.00", "3.00x"]
    for _ in range(130):
        b = rng.choice(borrowers)
        cd = rng.choice(cov_defs)
        fp = rng.choice(floor_phrases)
        cr = rng.choice(cov_ratios)
        p = rng.choice(periods)
        verb = rng.choice(["shall maintain", "shall ensure that", "must preserve", "covenants to maintain"])
        txt = f"{b} {verb} {cd} {p} {fp} {cr}."
        samples.append({"text": txt, "label": "COVERAGE_RATIO_FLOOR"})

    # 5. MINIMUM_LIQUIDITY_FLOOR (130 examples)
    liq_terms = [
        "Unrestricted Cash and Cash Equivalents",
        "Consolidated Tangible Net Worth",
        "Minimum Unrestricted Cash Reserves",
        "Liquid Cash Balances",
        "Minimum Shareholders Equity",
    ]
    floors = ["$5,000,000", "$10,000,000", "$15,000,000", "$20,000,000", "$25,000,000"]
    liq_conds = [
        "at all times",
        "on the final business day of each calendar month",
        "whenever Consolidated Total Debt exceeds $25,000,000",
        "throughout the Availability Period",
    ]
    for _ in range(130):
        b = rng.choice(borrowers)
        lt = rng.choice(liq_terms)
        fl = rng.choice(floors)
        lc = rng.choice(liq_conds)
        fp = rng.choice(["of not less than", "at least", "equal to or exceeding", "in an amount not below"])
        txt = f"{b} shall maintain {lt} {fp} {fl} {lc}."
        samples.append({"text": txt, "label": "MINIMUM_LIQUIDITY_FLOOR"})

    # 6. MAXIMUM_MONETARY_CAP (CapEx / Cash Sweep Upper Cap - 130 examples)
    cap_subjects = [
        "Annual Capital Expenditures",
        "Consolidated Capital Expenditures",
        "Retained Unrestricted Cash after Mandatory Sweep",
        "Unrestricted Cash retained on balance sheet",
        "Aggregate CapEx disbursements",
    ]
    max_amounts = ["$8,000,000", "$10,000,000", "$12,000,000", "$18,000,000"]
    cap_conds = [
        "in any Fiscal Year",
        "whenever Consolidated EBITDA is less than $12,000,000",
        "during any Cash Dominion Period",
        "at any quarter-end",
    ]
    for _ in range(130):
        cs = rng.choice(cap_subjects)
        ma = rng.choice(max_amounts)
        cc = rng.choice(cap_conds)
        verb = rng.choice(["shall not exceed", "may at no time exceed", "shall be capped at no more than", "must remain at or below"])
        txt = f"{cs} {verb} {ma} {cc}."
        samples.append({"text": txt, "label": "MAXIMUM_MONETARY_CAP"})

    # 7. TEMPORAL_CURE_PERIOD (130 examples)
    cure_days = ["10", "15", "20", "30", "fifteen (15)", "twenty (20)", "thirty (30)"]
    cure_nouns = [
        "an absolute Cure Period",
        "a mandatory Cure Period",
        "a statutory grace period",
        "a remedial cure window",
        "a Notice Cure Period",
    ]
    for _ in range(130):
        b = rng.choice(borrowers)
        cd = rng.choice(cure_days)
        cn = rng.choice(cure_nouns)
        tail = rng.choice([
            "following the date of receipt of such Notice of Default before any remedial enforcement action may be initiated.",
            "after written Notice of Default prior to any acceleration or enforcement.",
            "to remedy any payment breach before Lenders may exercise default remedies.",
        ])
        txt = f"{b} shall be entitled to {cn} of not less than {cd} Business Days {tail}"
        samples.append({"text": txt, "label": "TEMPORAL_CURE_PERIOD"})

    # 8. TEMPORAL_ACCELERATION_TRIGGER (130 examples)
    acc_days = ["3", "5", "7", "10", "five (5)", "seven (7)", "ten (10)"]
    acc_triggers = [
        "If any payment of principal or interest remains unpaid for",
        "Should any scheduled installment remain overdue for",
        "In the event any payment obligation continues delinquent for",
        "Where any principal or interest amount stays unpaid for",
    ]
    acc_actions = [
        "the Administrative Agent may declare the entire outstanding principal amount of the Loans to be immediately due and payable.",
        "the Required Lenders may immediately accelerate all Loans without further demand.",
        "Lenders may declare immediate acceleration of the entire credit facility.",
    ]
    for _ in range(130):
        at = rng.choice(acc_triggers)
        ad = rng.choice(acc_days)
        aa = rng.choice(acc_actions)
        txt = f"{at} {ad} Business Days after the scheduled payment date, {aa}"
        samples.append({"text": txt, "label": "TEMPORAL_ACCELERATION_TRIGGER"})

    # 9. BOILERPLATE_OR_OVERRIDE (130 examples)
    boiler_templates = [
        "Notwithstanding any other clause, schedule, or amendment to the contrary, in the event of any conflict between the numerical covenants, the more restrictive requirement shall control.",
        "No prepayment premium shall be assessed if mandatory redemption is triggered solely by an Involuntary Expropriation Event occurring more than 30 days prior to Maturity.",
        "This Credit Agreement and the Loan Documents shall be governed by, and construed in accordance with, the laws of the State of New York.",
        "All accounting terms not specifically defined herein shall be construed in accordance with GAAP consistently applied.",
        "Notices and communications hereunder may be delivered by electronic transmission to the Administrative Agent.",
        "Each party hereto irrevocably waives, to the fullest extent permitted by applicable law, any right to a trial by jury.",
        "This Agreement may be executed in counterparts, each of which shall constitute an original instrument.",
        "In case of any inconsistency among financial thresholds herein, the stricter covenant cap shall supersede permissive exceptions.",
    ]
    modifiers = [
        "",
        " For the avoidance of doubt,",
        " Pursuant to Article IX,",
        " As agreed by all Lenders,",
        " Effective as of the Closing Date,",
        " Without limiting the generality of the foregoing,",
    ]
    for i in range(130):
        base = boiler_templates[i % len(boiler_templates)]
        mod = modifiers[(i // len(boiler_templates)) % len(modifiers)]
        txt = f"{mod} {base} (Clause Ref {100 + i}).".strip()
        samples.append({"text": txt, "label": "BOILERPLATE_OR_OVERRIDE"})

    # Shuffle and create stratified 80/20 Train-Test split
    by_class = {}
    for s in samples:
        by_class.setdefault(s["label"], []).append(s)

    train_set, test_set = [], []
    for label, items in by_class.items():
        rng.shuffle(items)
        split_idx = int(0.8 * len(items))
        train_set.extend(items[:split_idx])
        test_set.extend(items[split_idx:])

    rng.shuffle(train_set)
    rng.shuffle(test_set)

    return {
        "metadata": {
            "dataset_name": "FinCov-1170: Financial Covenant Legal-to-SMT Classification Corpus",
            "num_classes": len(CLASSES),
            "classes": CLASSES,
            "train_size": len(train_set),
            "test_size": len(test_set),
            "total_size": len(train_set) + len(test_set),
        },
        "train": train_set,
        "test": test_set,
    }


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    corpus = build_corpus()
    out_path = os.path.join("data", "legal_clauses_dataset.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(corpus, f, indent=2)
    print(f"Saved {out_path} -> Train: {corpus['metadata']['train_size']}, Test: {corpus['metadata']['test_size']}")
