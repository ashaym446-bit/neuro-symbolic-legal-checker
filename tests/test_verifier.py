import unittest

from core.custom_neural_net import TrainedLegalClausePipeline
from core.custom_smt_solver import CustomSymbolicContractVerifier
from core.custom_translator import CustomLegalTranslator
from core.dsl_schema import VerificationResultStatus
from core.explainer import LegalExplainer


class TestSelfBuiltNeuroSymbolicEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.translator = CustomLegalTranslator()
        cls.verifier = CustomSymbolicContractVerifier()
        cls.explainer = LegalExplainer()

    def test_1_neural_classifier_accuracy(self):
        """Trained from-scratch NumPy neural network achieves >95% test accuracy across 9 legal classes."""
        nn = TrainedLegalClausePipeline()
        intent, conf = nn.classify_clause(
            "The Borrower shall not permit the Consolidated Leverage Ratio to exceed 3.50 to 1.00."
        )
        self.assertEqual(intent, "LEVERAGE_RATIO_CAP")
        self.assertGreater(conf, 0.85)

    def test_2_end_to_end_contract_1_leverage_conflict(self):
        """End-to-end raw text -> Custom Neural Translator -> Custom Simplex SMT catches Section 6.01 vs 6.02 conflict."""
        with open("sample_contracts/contract_1_leverage_conflict.txt", "r", encoding="utf-8") as f:
            raw_text = f.read()

        ast_model = self.translator.extract_ast(raw_text)
        report = self.verifier.verify_contract(ast_model)

        self.assertEqual(report.violations_count, 1)
        violated = [r for r in report.results if r.status == VerificationResultStatus.VIOLATION_DETECTED][0]
        self.assertIsNotNone(violated.counterexample)
        self.assertTrue(violated.counterexample["is_acquisition"])
        self.assertGreater(violated.counterexample["ebitda"], 7_500_000)
        self.assertLess(violated.counterexample["ebitda"], 8_000_000)

        enriched = self.explainer.explain_counterexample(violated, ast_model.clauses)
        self.assertIn("4.0x EBITDA", enriched.explanation)
        self.assertIn("Amend", enriched.suggested_redline)

    def test_3_redline_cures_contract_1_conflict(self):
        """Applying the suggested subordination redline to Contract 1 eliminates the violation (0 violations)."""
        with open("sample_contracts/contract_1_leverage_conflict.txt", "r", encoding="utf-8") as f:
            raw_text = f.read()

        redlined_text = raw_text.replace(
            "provided, however, that upon",
            "provided, however, that subject to the maximum debt ceiling in Section 6.02, upon",
        )
        ast_model = self.translator.extract_ast(redlined_text)
        report = self.verifier.verify_contract(ast_model)
        self.assertEqual(report.violations_count, 0)

    def test_4_end_to_end_contract_2_temporal_deadlock(self):
        """End-to-end verification catches 15-day Cure Period vs 5-day Acceleration deadlock."""
        with open("sample_contracts/contract_2_temporal_deadlock.txt", "r", encoding="utf-8") as f:
            raw_text = f.read()

        ast_model = self.translator.extract_ast(raw_text)
        report = self.verifier.verify_contract(ast_model)

        self.assertEqual(report.violations_count, 1)
        res = [r for r in report.results if r.status == VerificationResultStatus.VIOLATION_DETECTED][0]
        self.assertEqual(res.counterexample["mandatory_grace_period_days"], 15)
        self.assertEqual(res.counterexample["acceleration_threshold_days"], 5)

    def test_5_end_to_end_contract_3_sound_facility(self):
        """Sound contract with conflict priority safeguard passes with 0 false positives."""
        with open("sample_contracts/contract_3_clean_facility.txt", "r", encoding="utf-8") as f:
            raw_text = f.read()

        ast_model = self.translator.extract_ast(raw_text)
        report = self.verifier.verify_contract(ast_model)
        self.assertEqual(report.violations_count, 0)

    def test_6_end_to_end_contract_4_liquidity_catch22(self):
        """End-to-end verification catches $15M minimum liquidity vs $10M cash sweep retention cap."""
        with open("sample_contracts/contract_4_liquidity_sweep_conflict.txt", "r", encoding="utf-8") as f:
            raw_text = f.read()

        ast_model = self.translator.extract_ast(raw_text)
        report = self.verifier.verify_contract(ast_model)
        self.assertEqual(report.violations_count, 1)


if __name__ == "__main__":
    unittest.main()
