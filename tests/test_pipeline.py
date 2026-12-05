
"""
Integration tests for the Compiler Pipeline.
"""

import unittest
from decimal import Decimal

from compiler.pipeline import CompilerPipeline


class TestCompilerPipeline(unittest.TestCase):

    def setUp(self):
        self.pipeline = CompilerPipeline()

    def test_simple_addition(self):
        result = self.pipeline.compile("5 + 3")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("8"))

    def test_simple_subtraction(self):
        result = self.pipeline.compile("9 - 4")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("5"))

    def test_simple_multiplication(self):
        result = self.pipeline.compile("6 * 7")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("42"))

    def test_simple_division(self):
        result = self.pipeline.compile("10 / 2")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("5"))

    def test_exponentiation(self):
        result = self.pipeline.compile("2 ^ 3")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("8"))

    def test_operator_precedence(self):
        result = self.pipeline.compile("5 + 3 * 2")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("11"))

    def test_parentheses(self):
        result = self.pipeline.compile("(5 + 3) * 2")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("16"))

    def test_nested_parentheses(self):
        result = self.pipeline.compile("((2 + 3) * (4 + 1))")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("25"))

    def test_complex_expression(self):
        result = self.pipeline.compile("5 + 3 * (2 ^ 3)")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("29"))

    def test_right_associative_exponentiation(self):
        result = self.pipeline.compile("2 ^ 3 ^ 2")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("512"))

    def test_unary_minus(self):
        result = self.pipeline.compile("-5 + 3")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("-2"))

    def test_unary_precedence(self):
        result = self.pipeline.compile("-2 ^ 2")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("-4"))

    def test_negative_exponent(self):
        result = self.pipeline.compile("2 ^ -2")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("0.25"))

    def test_decimal_expression(self):
        result = self.pipeline.compile("1.5 + 2.25")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("3.75"))

    def test_expression_with_whitespace(self):
        result = self.pipeline.compile("  10   +   5  ")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("15"))

    def test_division_by_zero(self):
        result = self.pipeline.compile("10 / 0")

        self.assertFalse(result.success)
        self.assertIsNone(result.value)
        self.assertTrue(result.errors)
        self.assertEqual(result.errors[0].stage, "evaluation")

    def test_zero_to_zero(self):
        result = self.pipeline.compile("0 ^ 0")

        self.assertFalse(result.success)
        self.assertTrue(result.errors)
        self.assertEqual(result.errors[0].stage, "evaluation")

    def test_invalid_character(self):
        result = self.pipeline.compile("5 + @")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "lexer")

    def test_malformed_decimal(self):
        result = self.pipeline.compile("12.3.4 + 5")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "lexer")

    def test_missing_operand(self):
        result = self.pipeline.compile("5 +")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "parser")

    def test_invalid_operator_sequence(self):
        result = self.pipeline.compile("5 + * 2")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "parser")

    def test_unmatched_parenthesis(self):
        result = self.pipeline.compile("(5 + 3")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "parser")

    def test_empty_expression(self):
        result = self.pipeline.compile("")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "input")

    def test_whitespace_only_expression(self):
        result = self.pipeline.compile("     ")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "input")

    def test_non_string_input(self):
        result = self.pipeline.compile(123)

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].stage, "input")

    def test_all_stages_are_executed(self):
        result = self.pipeline.compile("5 + 3")

        self.assertTrue(result.success)
        self.assertIsNotNone(result.lexical_result)
        self.assertIsNotNone(result.parse_result)
        self.assertIsNotNone(result.semantic_result)
        self.assertIsNotNone(result.code_generation_result)
        self.assertIsNotNone(result.optimization_result)
        self.assertIsNotNone(result.evaluation_result)

    def test_optimization_result_available(self):
        result = self.pipeline.compile("5 + 3 * 2")

        self.assertTrue(result.success)
        self.assertIsNotNone(result.optimization_result)
        self.assertTrue(result.optimization_result.success)

    def test_formatted_result(self):
        result = self.pipeline.compile("1.20 + 2.30")

        self.assertTrue(result.success)
        self.assertEqual(result.formatted_value, "3.5")

    def test_result_serialization(self):
        result = self.pipeline.compile("5 + 3")
        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["final_result"], "8")
        self.assertIn("lexer", data["stages"])
        self.assertIn("parser", data["stages"])
        self.assertIn("semantic", data["stages"])
        self.assertIn("code_generation", data["stages"])
        self.assertIn("optimization", data["stages"])
        self.assertIn("evaluation", data["stages"])

    def test_pipeline_reuse(self):
        first = self.pipeline.compile("5 + 5")
        second = self.pipeline.compile("10 * 2")

        self.assertTrue(first.success)
        self.assertTrue(second.success)
        self.assertEqual(first.formatted_value, "10")
        self.assertEqual(second.formatted_value, "20")

    def test_analyze_alias(self):
        result = self.pipeline.analyze("4 * 5")

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("20"))


if __name__ == "__main__":
    unittest.main()
