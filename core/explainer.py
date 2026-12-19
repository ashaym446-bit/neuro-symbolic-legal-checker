"""
Deterministic Neuro-Symbolic Reconciliation & Legal Redlining Engine.

100% self-contained local engine (zero external LLM APIs).
Translates mathematical counterexamples produced by our Custom Rational
Simplex SMT Solver into plain-English legal diagnoses and actionable
contract redline amendments.
"""

from typing import List
from core.dsl_schema import ContractClause, InvariantCheckResult


class LegalExplainer:
    """Explains formal SMT counterexamples and synthesizes contract redline amendments locally."""

    def explain_counterexample(
        self,
        result: InvariantCheckResult,
        clauses: List[ContractClause],
    ) -> InvariantCheckResult:
        """Enriches an InvariantCheckResult with a plain-English diagnosis and redline fix."""
        if not result.counterexample:
            return result

        ce = result.counterexample
        inv_name_low = result.invariant_name.lower()
        clause_list_str = ", ".join(result.involved_clauses) if result.involved_clauses else "the referenced clauses"
        first_clause = result.involved_clauses[0] if result.involved_clauses else "Primary Clause"
        second_clause = result.involved_clauses[1] if len(result.involved_clauses) > 1 else "Conflicting Clause"

        # Case 1: Acquisition Step-Up / Leverage Capacity vs. Hard Debt Ceiling
        if "step-up" in inv_name_low or "debt ceiling" in inv_name_low or "leverage capacity" in inv_name_low:
            ebitda_val = ce.get("ebitda", 7_562_500.0)
            is_acq = ce.get("is_acquisition", True)
            acq_phrase = "during an active Material Acquisition period " if is_acq else ""
            result.explanation = (
                f"{first_clause} grants the borrower expanded leverage borrowing capacity {acq_phrase}"
                f"(e.g., 4.0x EBITDA = ${4.0 * float(ebitda_val):,.2f} when EBITDA is ${float(ebitda_val):,.2f}). "
                f"However, {second_clause} imposes a strict hard debt ceiling when EBITDA is below its threshold. "
                f"At EBITDA = ${float(ebitda_val):,.2f}, {first_clause} explicitly permits debt levels that "
                f"{second_clause} simultaneously declares an illegal Event of Default!"
            )
            result.suggested_redline = (
                f"Amend {first_clause} by inserting an explicit priority subordination proviso: "
                f"\"Subject at all times to the maximum aggregate indebtedness ceiling set forth in {second_clause}, "
                f"such maximum Consolidated Leverage Ratio threshold shall step up...\""
            )

        # Case 2: Temporal Cure Window vs. Immediate Acceleration Deadlock
        elif "temporal" in inv_name_low or "cure" in inv_name_low or "acceleration" in inv_name_low:
            grace_d = ce.get("mandatory_grace_period_days", 15)
            accel_d = ce.get("acceleration_threshold_days", 5)
            result.explanation = (
                f"{first_clause} guarantees the borrower an absolute {grace_d}-Business-Day Cure Period to remedy "
                f"a missed payment before any enforcement action may begin. However, {second_clause} empowers the "
                f"Lender to accelerate the entire loan immediately after just {accel_d} Business Days of non-payment. "
                f"Between Day {int(accel_d) + 1} and Day {grace_d}, the contract is in procedural deadlock!"
            )
            result.suggested_redline = (
                f"Amend {second_clause} to synchronize timelines: \"If any payment remains unpaid following the "
                f"expiration of the mandatory {grace_d}-Business-Day Cure Period guaranteed under {first_clause}, "
                f"the Administrative Agent may declare the Loans immediately due and payable.\""
            )

        # Case 3: Minimum Liquidity / Reserve Floor vs. Maximum Cap
        elif "liquidity" in inv_name_low or "floor vs. maximum cap" in inv_name_low:
            ce_summary = ", ".join(
                f"{k} = ${v:,.2f}" if isinstance(v, (int, float)) and v >= 1000 else f"{k} = {v}"
                for k, v in ce.items()
            )
            result.explanation = (
                f"Impossible Catch-22 reserve requirement between {first_clause} and {second_clause}! "
                f"Under financial state [{ce_summary}], {first_clause} mandates maintaining a minimum balance "
                f"strictly higher than the maximum retention cap enforced by {second_clause}. "
                f"No dollar balance can satisfy both rules at the same time."
            )
            result.suggested_redline = (
                f"Amend {second_clause} by carving out minimum statutory liquidity reserves: "
                f"\"Notwithstanding the sweep retention cap herein, Borrower shall at all times be permitted "
                f"to retain the minimum liquidity reserve required under {first_clause}.\""
            )

        # Case 4: General Formal Contradiction
        else:
            ce_summary = ", ".join(f"{k} = {v}" for k, v in ce.items())
            result.explanation = (
                f"Mathematical contradiction proved across {clause_list_str} on rule '{result.invariant_name}'. "
                f"Under counterexample state [{ce_summary}], the active contract clauses breach '{result.invariant_id}'."
            )
            result.suggested_redline = (
                f"Insert an explicit priority override clause into {clause_list_str}: "
                f"\"In the event of any numerical conflict among these provisions, the more restrictive covenant shall govern.\""
            )

        return result
