
"""
Integration tests for the Automata Engine.
"""

import unittest

from automata.engine import AutomataEngine


class TestAutomataEngine(unittest.TestCase):

    def setUp(self):
        self.engine = AutomataEngine()

    def test_engine_initialization(self):
        self.assertIsNotNone(self.engine.regex_engine)
        self.assertIsNotNone(self.engine.nfa)
        self.assertIsNotNone(self.engine.dfa)

    def test_accept_integer(self):
        result = self.engine.analyze("123")

        self.assertTrue(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )

    def test_accept_decimal(self):
        result = self.engine.analyze("123.45")

        self.assertTrue(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )

    def test_reject_incomplete_decimal(self):
        result = self.engine.analyze("12.")

        self.assertFalse(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )

    def test_reject_multiple_decimal_points(self):
        result = self.engine.analyze("12.3.4")

        self.assertFalse(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )

    def test_reject_alphabetic_input(self):
        result = self.engine.analyze("12AB")

        self.assertFalse(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )

    def test_reject_whitespace(self):
        result = self.engine.analyze("12 3")

        self.assertFalse(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )

    def test_all_three_recognizers_are_present(self):
        result = self.engine.analyze("25.75")

        recognizers = result["recognizers"]

        self.assertIn("regex", recognizers)
        self.assertIn("nfa", recognizers)
        self.assertIn("dfa", recognizers)

    def test_equivalence_report_is_present(self):
        result = self.engine.analyze("25.75")

        self.assertTrue(result["equivalence"]["equivalent"])
        self.assertEqual(
            result["equivalence"]["status"],
            "EQUIVALENT"
        )

    def test_recognition_reports_are_present(self):
        result = self.engine.analyze("25.75")

        self.assertIn(
            "report",
            result["recognizers"]["nfa"]
        )

        self.assertIn(
            "report",
            result["recognizers"]["dfa"]
        )

    def test_automata_information(self):
        info = self.engine.get_automata_info()

        self.assertIn("nfa", info)
        self.assertIn("dfa", info)
        self.assertIn("subset_construction", info)

        self.assertEqual(
            info["dfa"]["start_state"],
            "A"
        )

    def test_dfa_transition_table_is_available(self):
        info = self.engine.get_automata_info()

        table = info["dfa"]["transition_table"]

        self.assertIn("A", table)
        self.assertIn("DIGIT", table["A"])
        self.assertIn("DECIMAL_POINT", table["A"])

    def test_formatted_analysis_report(self):
        report = self.engine.format_analysis_report("123.45")

        self.assertIn("AUTOMATA ANALYSIS REPORT", report)
        self.assertIn("Regular Expression: ACCEPTED", report)
        self.assertIn("NFA:                ACCEPTED", report)
        self.assertIn("DFA:                ACCEPTED", report)
        self.assertIn("CONSISTENT", report)

    def test_invalid_input_type(self):
        with self.assertRaises(TypeError):
            self.engine.analyze(123)

    def test_empty_input(self):
        result = self.engine.analyze("")

        self.assertFalse(result["accepted"])
        self.assertTrue(
            result["consistency"]["all_recognizers_agree"]
        )


if __name__ == "__main__":
    unittest.main()
