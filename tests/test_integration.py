
"""
Integration tests for Automata Theory and Compiler Design.
"""

import unittest
from decimal import Decimal

from integration.analyzer import IntegratedAnalyzer


class TestIntegratedAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = IntegratedAnalyzer()

    def test_simple_addition(self):
        result = self.analyzer.analyze("5 + 3")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "8")

    def test_complex_expression(self):
        result = self.analyzer.analyze("5 + 3 * (2 ^ 3)")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "29")

    def test_decimal_expression(self):
        result = self.analyzer.analyze("12.5 + 7.5")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "20")

    def test_numeric_tokens_are_extracted(self):
        result = self.analyzer.analyze("25.5 + 10 * (3 ^ 2)")

        self.assertTrue(result.success)

        lexemes = [
            item.lexeme for item in result.automata_results
        ]

        self.assertEqual(lexemes, ["25.5", "10", "3", "2"])

    def test_single_numeric_token(self):
        result = self.analyzer.analyze("12345")

        self.assertTrue(result.success)
        self.assertEqual(len(result.automata_results), 1)
        self.assertEqual(result.automata_results[0].lexeme, "12345")

    def test_all_numeric_tokens_accepted(self):
        result = self.analyzer.analyze("12 + 34.56 * 78")

        self.assertTrue(result.success)

        for token_result in result.automata_results:
            self.assertTrue(token_result.accepted)

    def test_nfa_dfa_agreement(self):
        result = self.analyzer.analyze("5 + 3.25")

        self.assertTrue(result.success)

        for token_result in result.automata_results:
            self.assertEqual(
                token_result.nfa_accepted,
                token_result.dfa_accepted
            )
            self.assertTrue(token_result.equivalent)

    def test_automata_acceptance_summary(self):
        result = self.analyzer.analyze("10 + 20")

        self.assertTrue(result.automata_accepted)

    def test_automata_equivalence_summary(self):
        result = self.analyzer.analyze("10 + 20")

        self.assertTrue(result.automata_equivalent)

    def test_compiler_result_is_available(self):
        result = self.analyzer.analyze("5 * 4")

        self.assertIsNotNone(result.compiler_result)
        self.assertTrue(result.compiler_success)

    def test_division(self):
        result = self.analyzer.analyze("100 / 4")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "25")

    def test_parentheses(self):
        result = self.analyzer.analyze("(10 + 5) * 2")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "30")

    def test_exponentiation(self):
        result = self.analyzer.analyze("2 ^ 5")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "32")

    def test_right_associative_exponentiation(self):
        result = self.analyzer.analyze("2 ^ 3 ^ 2")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "512")

    def test_unary_expression(self):
        result = self.analyzer.analyze("-5 + 10")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "5")

    def test_division_by_zero(self):
        result = self.analyzer.analyze("10 / 0")

        self.assertFalse(result.success)
        self.assertTrue(result.errors)

        self.assertTrue(
            any(error.stage == "evaluation" for error in result.errors)
        )

    def test_invalid_character(self):
        result = self.analyzer.analyze("5 + @")

        self.assertFalse(result.success)
        self.assertTrue(
            any(error.stage == "lexer" for error in result.errors)
        )

    def test_invalid_syntax(self):
        result = self.analyzer.analyze("5 + * 2")

        self.assertFalse(result.success)
        self.assertTrue(
            any(error.stage == "parser" for error in result.errors)
        )

    def test_empty_expression(self):
        result = self.analyzer.analyze("")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "input")

    def test_whitespace_expression(self):
        result = self.analyzer.analyze("    ")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "input")

    def test_non_string_input(self):
        result = self.analyzer.analyze(123)

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "input")

    def test_report_generation(self):
        result = self.analyzer.analyze("5 + 3")

        self.assertTrue(result.success)

        for token_result in result.automata_results:
            self.assertIsInstance(token_result.report, str)
            self.assertTrue(token_result.report)

    def test_integrated_serialization(self):
        result = self.analyzer.analyze("5 + 3")
        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["final_result"], "8")
        self.assertIn("automata", data)
        self.assertIn("compiler", data)
        self.assertIn("tokens", data["automata"])

    def test_analysis_and_report_method(self):
        data = self.analyzer.analyze_and_report("10 + 5")

        self.assertTrue(data["success"])
        self.assertEqual(data["final_result"], "15")

    def test_analyzer_reuse(self):
        first = self.analyzer.analyze("5 + 5")
        second = self.analyzer.analyze("10 * 2")

        self.assertTrue(first.success)
        self.assertTrue(second.success)

        self.assertEqual(first.final_result, "10")
        self.assertEqual(second.final_result, "20")

    def test_automata_info(self):
        info = self.analyzer.get_automata_info()

        self.assertIsNotNone(info)


if __name__ == "__main__":
    unittest.main()
