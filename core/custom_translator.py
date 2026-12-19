"""
Custom Legal-to-AST Compiler & Automatic Invariant Synthesizer.

Replaces Google Gemini API completely with a 100% self-contained, local,
zero-API Neuro-Symbolic NLP Compiler:
1. Contract Preamble & Section/Proviso Segmenter
2. Trained From-Scratch NumPy Neural Network Clause Intent Classifier
3. Financial Lexicon Entity Linker & Numerical/Ratio/Temporal Parser
4. Formal Formula Emitter & Cross-Clause Legal Invariant Synthesizer
"""

import json
import os
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from core.custom_neural_net import TrainedLegalClausePipeline
from core.dsl_schema import (
    ContractAST,
    ContractClause,
    ContractVariable,
    InvariantType,
    LegalInvariant,
    VariableType,
)


@dataclass
class CompiledClauseMeta:
    clause: ContractClause
    intent: str
    confidence: float
    primary_var: Optional[str] = None
    secondary_var: Optional[str] = None
    bound_kind: Optional[str] = None  # "RATIO_MAX", "RATIO_STEP_UP", "ABS_MAX", "RATIO_MIN", "ABS_MIN", "CURE_DAYS", "ACCEL_DAYS"
    numeric_val: Optional[float] = None
    cond_var: Optional[str] = None
    cond_op: Optional[str] = None
    cond_val: Optional[float] = None
    is_subordinated: bool = False


class CustomLegalTranslator:
    """
    Compiles unstructured natural-language financial contracts (.pdf / .txt)
    into a formal ContractAST using our trained NumPy Neural Network and
    custom domain grammar compiler.
    """

    def __init__(
        self,
        lexicon_path: str = "data/financial_lexicon.json",
        model_dir: str = "data",
    ):
        with open(lexicon_path, "r", encoding="utf-8") as f:
            self.lexicon = json.load(f)

        self.nn_pipeline = TrainedLegalClausePipeline(model_dir=model_dir)
        self.nn_pipeline.load()

    # -----------------------------------------------------------------
    # 1. HEADER & SECTION SEGMENTATION
    # -----------------------------------------------------------------

    def _parse_header_metadata(self, text: str) -> Tuple[str, str, str]:
        lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("--- Page")]
        title = lines[0].title() if lines else "Commercial Credit Facility Agreement"

        borrower = "Corporate Borrower"
        m_bor = re.search(r"among\s+([A-Z0-9][A-Za-z0-9\s,\.&'-]+?),\s+as\s+Borrower", text, re.IGNORECASE)
        if m_bor:
            borrower = m_bor.group(1).strip()

        lender = "Syndicate Administrative Agent"
        m_len = re.search(r"and\s+([A-Z0-9][A-Za-z0-9\s,\.&'-]+?),\s+as\s+(?:Administrative\s+Agent|Lender)", text, re.IGNORECASE)
        if m_len:
            lender = m_len.group(1).strip()

        return title, borrower, lender

    def _segment_sections(self, text: str) -> List[Tuple[str, str, str]]:
        """
        Extracts (clause_id, title, clause_body) tuples from legal text,
        automatically splitting multi-rule provisos ('; provided, however, that').
        """
        cleaned = re.sub(r"---\s*Page\s*\d+\s*---", "", text)
        pattern = re.compile(
            r"(Section\s+\d+(?:\.\d+)?(?:\([a-zA-Z0-9]+\))?)\.?\s*([^\n\.]+)\.\s*(.*?)(?=\n\s*(?:Section\s+\d+|ARTICLE\s+[IVXLC]+)|\Z)",
            re.IGNORECASE | re.DOTALL,
        )
        matches = list(pattern.finditer(cleaned))
        segments: List[Tuple[str, str, str]] = []

        if not matches:
            # Fallback paragraph splitter for unstructured free-text clauses
            paras = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if len(p.strip()) > 25]
            for idx, p in enumerate(paras, start=1):
                if p.upper().startswith("ARTICLE ") or "AGREEMENT" in p.splitlines()[0].upper() and len(p.splitlines()) > 2 and "Section" not in p:
                    if idx == 1 and len(paras) > 1:
                        continue
                segments.append((f"Clause {idx}.0", f"Covenant Provision {idx}", re.sub(r"\s+", " ", p)))
            return segments

        for m in matches:
            sec_id = re.sub(r"\s+", " ", m.group(1).strip())
            sec_title = re.sub(r"\s+", " ", m.group(2).strip())
            body = re.sub(r"\s+", " ", m.group(3).strip())

            # Check for proviso split (e.g., '; provided, however, that ...')
            proviso_split = re.split(r";\s*(?=provided,?\s*(?:however,?)?\s*that\b)", body, maxsplit=1, flags=re.IGNORECASE)
            if len(proviso_split) == 2:
                base_body, prov_body = proviso_split[0].strip(), proviso_split[1].strip()
                segments.append((sec_id, sec_title, base_body))
                segments.append((f"{sec_id}(Step-Up)", f"{sec_title} (Proviso / Exception)", prov_body))
            else:
                segments.append((sec_id, sec_title, body))

        return segments

    # -----------------------------------------------------------------
    # 2. LEXICAL & NUMERICAL ENTITY EXTRACTION
    # -----------------------------------------------------------------

    def _extract_usd_amounts(self, text: str) -> List[float]:
        amounts: List[float] = []
        # Match $30,000,000 or $15.5 million
        for m in re.finditer(r"\$\s*(\d[\d,]*(?:\.\d+)?)\s*(million|billion)?", text, re.IGNORECASE):
            val = float(m.group(1).replace(",", ""))
            mult_word = (m.group(2) or "").lower()
            if mult_word == "million":
                val *= 1_000_000
            elif mult_word == "billion":
                val *= 1_000_000_000
            amounts.append(val)
        return amounts

    def _extract_ratio_value(self, text: str) -> Optional[float]:
        m = re.search(r"(\d+(?:\.\d+)?)\s*(?:to\s*1\.00|times\b|x\b)", text, re.IGNORECASE)
        if m:
            return float(m.group(1))
        return None

    def _extract_days_value(self, text: str) -> Optional[int]:
        # Match 'five (5) Business Days' or '15 Business Days' or 'twenty calendar days'
        m_paren = re.search(r"\((\d+)\)\s*(?:business|calendar|banking)?\s*days", text, re.IGNORECASE)
        if m_paren:
            return int(m_paren.group(1))
        m_num = re.search(r"\b(\d+)\s*(?:business|calendar|banking)?\s*days", text, re.IGNORECASE)
        if m_num:
            return int(m_num.group(1))
        low = text.lower()
        for word, num in self.lexicon.get("number_words", {}).items():
            if re.search(rf"\b{re.escape(word)}\b\s*(?:\(\d+\)\s*)?(?:business|calendar)?\s*days", low):
                return int(num)
        return None

    def _detect_variables_in_span(self, span_text: str) -> List[str]:
        low = span_text.lower()
        found: List[Tuple[int, int, str]] = []  # (pos, -syn_len, var_name)
        occupied: List[Tuple[int, int]] = []

        # Match longest synonyms first so 'consolidated senior indebtedness' beats 'indebtedness'
        candidates = []
        for vname, meta in self.lexicon["variables"].items():
            for syn in meta["synonyms"]:
                candidates.append((len(syn), syn.lower(), vname))
        candidates.sort(reverse=True)

        for _, syn, vname in candidates:
            for m in re.finditer(rf"\b{re.escape(syn)}\b", low):
                s_idx, e_idx = m.start(), m.end()
                if any(not (e_idx <= os_ or s_idx >= oe) for os_, oe in occupied):
                    continue
                occupied.append((s_idx, e_idx))
                found.append((s_idx, vname))

        found.sort(key=lambda x: x[0])
        ordered_unique = []
        for _, v in found:
            if v not in ordered_unique:
                ordered_unique.append(v)
        return ordered_unique

    def _resolve_ratio_pair(self, text: str, default_num: str, default_den: str) -> Tuple[str, str]:
        low = text.lower()
        # Check explicit parenthetical definition e.g. "(Consolidated EBITDAR to Consolidated Fixed Charges)"
        m_paren = re.search(r"\(([^)]+?)\s+to\s+([^)]+?)\)", text, re.IGNORECASE)
        if m_paren:
            v1 = self._detect_variables_in_span(m_paren.group(1))
            v2 = self._detect_variables_in_span(m_paren.group(2))
            if v1 and v2:
                return v1[0], v2[0]

        # Check named ratio definitions in lexicon
        for r_phrase, pair in sorted(self.lexicon["ratio_definitions"].items(), key=lambda x: -len(x[0])):
            if r_phrase in low:
                return pair[0], pair[1]

        detected = self._detect_variables_in_span(text)
        if len(detected) >= 2:
            return detected[0], detected[1]
        return default_num, default_den

    def _extract_conditional_trigger(self, text: str) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[float]]:
        """
        Detects conditional triggers like:
          'whenever Consolidated EBITDA ... is less than $8,000,000'
          'when trailing EBITDA falls below $10,000,000'
          'whenever Total Debt exceeds $25,000,000'
        Returns (main_span, cond_var, cond_op, cond_val).
        """
        m = re.search(r"\b(whenever|at any time when|if|where)\b\s+(.*)$", text, re.IGNORECASE)
        if not m:
            return None, None, None, None

        main_part = text[: m.start()].strip()
        cond_part = m.group(2).strip()
        cond_amounts = self._extract_usd_amounts(cond_part)
        cond_vars = self._detect_variables_in_span(cond_part)
        if not cond_amounts or not cond_vars:
            return None, None, None, None

        c_var = cond_vars[0]
        c_val = cond_amounts[0]
        low_c = cond_part.lower()
        if any(p in low_c for p in ["less than", "falls below", "under", "below"]):
            c_op = "<"
        elif any(p in low_c for p in ["at most", "not exceed", "or less"]):
            c_op = "<="
        elif any(p in low_c for p in ["exceeds", "greater than", "above", "more than"]):
            c_op = ">"
        else:
            c_op = ">="

        return main_part, c_var, c_op, c_val

    # -----------------------------------------------------------------
    # 3. FULL CONTRACT AST COMPILATION & INVARIANT SYNTHESIS
    # -----------------------------------------------------------------

    def extract_ast(self, contract_text: str) -> ContractAST:
        title, borrower, lender = self._parse_header_metadata(contract_text)
        raw_segments = self._segment_sections(contract_text)

        # First pass: run Neural Classifier on every segment
        classified_segments = []
        has_global_restrictive_override = False
        has_acquisition_step_up = False
        base_leverage_pair: Tuple[str, str] = ("total_debt", "ebitda")

        for sec_id, sec_title, body in raw_segments:
            intent, conf = self.nn_pipeline.classify_clause(body)
            low_body = body.lower()

            # Check if contract contains a global conflict-resolution safeguard (like Contract 3 Section 5.03)
            if intent == "BOILERPLATE_OR_OVERRIDE" and any(
                kw in low_body
                for kw in [
                    "more restrictive requirement shall control",
                    "stricter covenant cap shall supersede",
                    "more restrictive provision shall govern",
                ]
            ):
                has_global_restrictive_override = True

            if intent == "ACQUISITION_STEP_UP":
                has_acquisition_step_up = True

            if intent == "LEVERAGE_RATIO_CAP":
                base_leverage_pair = self._resolve_ratio_pair(body, "total_debt", "ebitda")

            classified_segments.append((sec_id, sec_title, body, intent, conf))

        used_vars: Dict[str, ContractVariable] = {}

        def register_var(vname: str) -> None:
            if vname in used_vars:
                return
            if vname == "is_acquisition":
                used_vars[vname] = ContractVariable(
                    name="is_acquisition",
                    var_type=VariableType.BOOLEAN,
                    description="Whether borrower is within a Material Permitted Acquisition Period",
                    unit="Boolean",
                )
                return
            vmeta = self.lexicon["variables"].get(vname, {})
            used_vars[vname] = ContractVariable(
                name=vname,
                var_type=VariableType(vmeta.get("var_type", "real")),
                description=vmeta.get("description", vname.replace("_", " ").title()),
                unit=vmeta.get("unit", "USD"),
            )

        compiled_metas: List[CompiledClauseMeta] = []

        for sec_id, sec_title, body, intent, conf in classified_segments:
            low_body = body.lower()
            is_subordinated = any(
                p in low_body
                for p in ["subject to section", "subject to the maximum debt ceiling", "subject to the cap in"]
            )

            if intent == "LEVERAGE_RATIO_CAP":
                debt_v, earn_v = self._resolve_ratio_pair(body, "total_debt", "ebitda")
                ratio = self._extract_ratio_value(body) or 3.5
                register_var(debt_v)
                register_var(earn_v)
                ref_vars = [debt_v, earn_v]

                # Check if paired with an acquisition step-up in the same contract
                if has_acquisition_step_up and debt_v == base_leverage_pair[0]:
                    register_var("is_acquisition")
                    ref_vars.append("is_acquisition")
                    formula = f"(is_acquisition == False) => ({debt_v} <= {ratio} * {earn_v})"
                else:
                    formula = f"{debt_v} <= {ratio} * {earn_v}"

                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=formula,
                    condition="True",
                    referenced_variables=ref_vars,
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=debt_v, secondary_var=earn_v,
                    bound_kind="RATIO_MAX", numeric_val=ratio,
                    is_subordinated=is_subordinated,
                ))

            elif intent == "ACQUISITION_STEP_UP":
                debt_v, earn_v = self._resolve_ratio_pair(body, base_leverage_pair[0], base_leverage_pair[1])
                ratio = self._extract_ratio_value(body) or 4.0
                register_var(debt_v)
                register_var(earn_v)
                register_var("is_acquisition")

                formula = f"(is_acquisition == True) => ({debt_v} <= {ratio} * {earn_v})"
                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=formula,
                    condition="True",
                    referenced_variables=[debt_v, earn_v, "is_acquisition"],
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=debt_v, secondary_var=earn_v,
                    bound_kind="RATIO_STEP_UP", numeric_val=ratio,
                    is_subordinated=is_subordinated,
                ))

            elif intent in ("HARD_DEBT_CEILING", "MAXIMUM_MONETARY_CAP"):
                main_span, c_var, c_op, c_val = self._extract_conditional_trigger(body)
                target_span = main_span if main_span else body
                span_vars = self._detect_variables_in_span(target_span)
                default_v = "total_debt" if intent == "HARD_DEBT_CEILING" else "capex"
                subj_v = span_vars[0] if span_vars else default_v
                amounts = self._extract_usd_amounts(target_span) or self._extract_usd_amounts(body)
                cap_val = amounts[0] if amounts else 30_000_000.0

                register_var(subj_v)
                ref_vars = [subj_v]
                if c_var and c_op and c_val is not None:
                    register_var(c_var)
                    if c_var not in ref_vars:
                        ref_vars.append(c_var)
                    formula = f"({c_var} {c_op} {int(c_val)}) => ({subj_v} <= {int(cap_val)})"
                else:
                    formula = f"{subj_v} <= {int(cap_val)}"

                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=formula,
                    condition="True",
                    referenced_variables=ref_vars,
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=subj_v, bound_kind="ABS_MAX", numeric_val=cap_val,
                    cond_var=c_var, cond_op=c_op, cond_val=c_val,
                    is_subordinated=is_subordinated,
                ))

            elif intent == "COVERAGE_RATIO_FLOOR":
                num_v, den_v = self._resolve_ratio_pair(body, "ebitda", "interest_expense")
                ratio = self._extract_ratio_value(body) or 2.0
                register_var(num_v)
                register_var(den_v)

                formula = f"{num_v} >= {ratio} * {den_v}"
                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=formula,
                    condition="True",
                    referenced_variables=[num_v, den_v],
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=num_v, secondary_var=den_v,
                    bound_kind="RATIO_MIN", numeric_val=ratio,
                ))

            elif intent == "MINIMUM_LIQUIDITY_FLOOR":
                main_span, c_var, c_op, c_val = self._extract_conditional_trigger(body)
                target_span = main_span if main_span else body
                span_vars = self._detect_variables_in_span(target_span)
                subj_v = span_vars[0] if span_vars else "unrestricted_cash"
                amounts = self._extract_usd_amounts(target_span) or self._extract_usd_amounts(body)
                floor_val = amounts[0] if amounts else 10_000_000.0

                register_var(subj_v)
                ref_vars = [subj_v]
                if c_var and c_op and c_val is not None:
                    register_var(c_var)
                    if c_var not in ref_vars:
                        ref_vars.append(c_var)
                    formula = f"({c_var} {c_op} {int(c_val)}) => ({subj_v} >= {int(floor_val)})"
                else:
                    formula = f"{subj_v} >= {int(floor_val)}"

                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=formula,
                    condition="True",
                    referenced_variables=ref_vars,
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=subj_v, bound_kind="ABS_MIN", numeric_val=floor_val,
                    cond_var=c_var, cond_op=c_op, cond_val=c_val,
                ))

            elif intent == "TEMPORAL_CURE_PERIOD":
                days = self._extract_days_value(body) or 15
                vname = "mandatory_grace_period_days"
                register_var(vname)
                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=f"{vname} == {days}",
                    condition="True",
                    referenced_variables=[vname],
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=vname, bound_kind="CURE_DAYS", numeric_val=float(days),
                ))

            elif intent == "TEMPORAL_ACCELERATION_TRIGGER":
                days = self._extract_days_value(body) or 5
                vname = "acceleration_threshold_days"
                register_var(vname)
                cl = ContractClause(
                    clause_id=sec_id,
                    title=f"{sec_title} [NN: {intent} {int(conf*100)}%]",
                    original_text=body,
                    formula=f"{vname} == {days}",
                    condition="True",
                    referenced_variables=[vname],
                )
                compiled_metas.append(CompiledClauseMeta(
                    clause=cl, intent=intent, confidence=conf,
                    primary_var=vname, bound_kind="ACCEL_DAYS", numeric_val=float(days),
                ))

            # BOILERPLATE_OR_OVERRIDE clauses are non-quantitative administrative provisions
            # and are purposefully excluded from mathematical constraint axioms.

        invariants = self._synthesize_invariants(
            compiled_metas,
            used_vars,
            has_global_restrictive_override,
        )

        return ContractAST(
            contract_title=title,
            borrower=borrower,
            lender=lender,
            variables=list(used_vars.values()),
            clauses=[m.clause for m in compiled_metas],
            invariants=invariants,
        )

    # -----------------------------------------------------------------
    # 4. AUTOMATIC CROSS-CLAUSE INVARIANT SYNTHESIZER
    # -----------------------------------------------------------------

    def _synthesize_invariants(
        self,
        metas: List[CompiledClauseMeta],
        used_vars: Dict[str, ContractVariable],
        has_global_override: bool,
    ) -> List[LegalInvariant]:
        invariants: List[LegalInvariant] = []

        # Rule Pattern 1: Acquisition Step-Up / Leverage Ratio Capacity vs. Hard Debt Ceiling
        ratio_clauses = [m for m in metas if m.bound_kind in ("RATIO_STEP_UP", "RATIO_MAX")]
        cap_clauses = [m for m in metas if m.bound_kind == "ABS_MAX"]

        for rc in ratio_clauses:
            for cc in cap_clauses:
                if rc.primary_var == cc.primary_var and not rc.is_subordinated and not has_global_override:
                    # Only flag step-up vs hard cap, or baseline leverage vs conditional hard cap
                    if rc.bound_kind == "RATIO_STEP_UP" or cc.cond_var is not None:
                        earn_v = rc.secondary_var or "ebitda"
                        ratio_v = rc.numeric_val or 4.0
                        cap_v = int(cc.numeric_val or 30_000_000)

                        guards = [f"{earn_v} > 0"]
                        if rc.bound_kind == "RATIO_STEP_UP":
                            guards.insert(0, "is_acquisition == True")
                        if cc.cond_var and cc.cond_op and cc.cond_val is not None:
                            guards.insert(1, f"{cc.cond_var} {cc.cond_op} {int(cc.cond_val)}")

                        guard_str = " and ".join(guards)
                        inv_id = "INV-001" if not invariants else f"INV-00{len(invariants) + 1}"
                        invariants.append(LegalInvariant(
                            invariant_id=inv_id,
                            name="Acquisition Step-Up Compatibility with Hard Debt Ceiling"
                            if rc.bound_kind == "RATIO_STEP_UP"
                            else f"Leverage Capacity Compatibility with {cc.clause.clause_id} Cap",
                            invariant_type=InvariantType.QUANTITATIVE_CONSISTENCY,
                            description=(
                                f"Permitted borrowing capacity ({ratio_v}x {earn_v}) under {rc.clause.clause_id} "
                                f"must not exceed the ${cap_v:,} hard debt cap in {cc.clause.clause_id}."
                            ),
                            formal_condition=f"({guard_str}) => ({ratio_v} * {earn_v} <= {cap_v})",
                            target_clause_ids=[rc.clause.clause_id, cc.clause.clause_id],
                        ))

        # Rule Pattern 2: Temporal Cure Window vs. Acceleration Remedy Trigger
        cure_clauses = [m for m in metas if m.bound_kind == "CURE_DAYS"]
        accel_clauses = [m for m in metas if m.bound_kind == "ACCEL_DAYS"]
        for c_cl in cure_clauses:
            for a_cl in accel_clauses:
                invariants.append(LegalInvariant(
                    invariant_id="INV-TEMP-001",
                    name="Temporal Precedence: Cure Window Exceeds Acceleration Trigger",
                    invariant_type=InvariantType.TEMPORAL_PRECEDENCE,
                    description=(
                        f"Remedial loan acceleration in {a_cl.clause.clause_id} cannot trigger before "
                        f"the mandatory grace period in {c_cl.clause.clause_id} expires."
                    ),
                    formal_condition="acceleration_threshold_days >= mandatory_grace_period_days",
                    target_clause_ids=[c_cl.clause.clause_id, a_cl.clause.clause_id],
                ))

        # Rule Pattern 3: Minimum Reserve Floor vs. Maximum Cap on Same Variable
        min_clauses = [m for m in metas if m.bound_kind == "ABS_MIN"]
        for mn in min_clauses:
            for mx in cap_clauses:
                if mn.primary_var == mx.primary_var and not has_global_override:
                    f_val = int(mn.numeric_val or 0)
                    c_val = int(mx.numeric_val or 0)
                    guards = []
                    if mn.cond_var and mn.cond_op and mn.cond_val is not None:
                        guards.append(f"{mn.cond_var} {mn.cond_op} {int(mn.cond_val)}")
                    if mx.cond_var and mx.cond_op and mx.cond_val is not None:
                        guards.append(f"{mx.cond_var} {mx.cond_op} {int(mx.cond_val)}")
                    cond_prefix = f"({' and '.join(guards)}) => " if guards else ""
                    invariants.append(LegalInvariant(
                        invariant_id=f"INV-LIQ-00{len(invariants) + 1}",
                        name=f"Liquidity Floor vs. Maximum Cap Consistency ({mn.primary_var})",
                        invariant_type=InvariantType.MUTUAL_EXCLUSION,
                        description=(
                            f"Minimum required {mn.primary_var} (${f_val:,}) in {mn.clause.clause_id} "
                            f"must be Simultaneously Satisfiable with the ${c_val:,} ceiling in {mx.clause.clause_id}."
                        ),
                        formal_condition=f"{cond_prefix}({f_val} <= {c_val})",
                        target_clause_ids=[mn.clause.clause_id, mx.clause.clause_id],
                    ))

        # Rule Pattern 4: Soundness & Structural Solvency Invariants
        # Ensure every contract verifies baseline covenant soundness and non-negative solvency
        for m in metas:
            if m.bound_kind == "RATIO_MAX" and not any(m.clause.clause_id in inv.target_clause_ids for inv in invariants):
                invariants.append(LegalInvariant(
                    invariant_id=f"INV-SOUND-00{len(invariants) + 1}",
                    name=f"Permitted Indebtedness Bound ({m.clause.clause_id})",
                    invariant_type=InvariantType.QUANTITATIVE_CONSISTENCY,
                    description=f"Indebtedness variable {m.primary_var} strictly respects {m.numeric_val}x {m.secondary_var}.",
                    formal_condition=m.clause.formula,
                    target_clause_ids=[m.clause.clause_id],
                ))

        numeric_var_names = [
            v.name for v in used_vars.values() if v.var_type in (VariableType.REAL, VariableType.INTEGER)
        ]
        if len(numeric_var_names) >= 2:
            v_a, v_b = numeric_var_names[0], numeric_var_names[1]
            target_ids = [m.clause.clause_id for m in metas[:2]]
            invariants.append(LegalInvariant(
                invariant_id=f"INV-SOLV-00{len(invariants) + 1}",
                name="Non-Negative Financial Domain Solvency Invariant",
                invariant_type=InvariantType.QUANTITATIVE_CONSISTENCY,
                description=f"Core metrics ({v_a}, {v_b}) remain non-negative across all valid states.",
                formal_condition=f"{v_a} >= 0 and {v_b} >= 0",
                target_clause_ids=target_ids,
            ))

        return invariants
