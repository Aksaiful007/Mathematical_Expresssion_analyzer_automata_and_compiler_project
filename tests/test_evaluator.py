
"""
Unit tests for the Expression Evaluator.
"""

import unittest
from decimal import Decimal

from compiler.ast_nodes import (
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)

from compiler.evaluator import ExpressionEvaluator


class TestExpressionEvaluator(unittest.TestCase):

    def setUp(self):
        self.evaluator = ExpressionEvaluator()

    def number(self, value):
        return NumberNode(str(value), 0, 1, 1)

    def unary(self, operator, operand):
        return UnaryOpNode(operator, operand, 0, 1, 1)

    def binary(self, left, operator, right):
        return BinaryOpNode(left, operator, right, 0, 1, 1)

    def evaluate(self, ast):
        return self.evaluator.evaluate(ast)

    def test_integer_number(self):
        result = self.evaluate(self.number("25"))
        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("25"))

    def test_decimal_number(self):
        result = self.evaluate(self.number("12.75"))
        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("12.75"))

    def test_addition(self):
        ast = self.binary(self.number("5"), "+", self.number("3"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("8"))

    def test_subtraction(self):
        ast = self.binary(self.number("9"), "-", self.number("4"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("5"))

    def test_multiplication(self):
        ast = self.binary(self.number("6"), "*", self.number("7"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("42"))

    def test_division(self):
        ast = self.binary(self.number("10"), "/", self.number("2"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("5"))

    def test_integer_exponentiation(self):
        ast = self.binary(self.number("2"), "^", self.number("3"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("8"))

    def test_unary_plus(self):
        ast = self.unary("+", self.number("5"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("5"))

    def test_unary_minus(self):
        ast = self.unary("-", self.number("5"))
        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("-5"))

    def test_operator_precedence_structure(self):
        multiplication = self.binary(
            self.number("3"), "*", self.number("2")
        )
        ast = self.binary(self.number("5"), "+", multiplication)

        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("11"))

    def test_parenthesized_expression_structure(self):
        addition = self.binary(
            self.number("5"), "+", self.number("3")
        )
        ast = self.binary(addition, "*", self.number("2"))

        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("16"))

    def test_right_associative_exponentiation(self):
        inner = self.binary(
            self.number("3"), "^", self.number("2")
        )
        ast = self.binary(self.number("2"), "^", inner)

        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("512"))

    def test_negative_exponent(self):
        ast = self.binary(self.number("2"), "^", self.number("-3"))
        result = self.evaluate(ast)

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("0.125"))

    def test_fractional_exponent(self):
        ast = self.binary(self.number("4"), "^", self.number("0.5"))
        result = self.evaluate(ast)

        self.assertTrue(result.success)
        self.assertEqual(result.value, Decimal("2"))

    def test_left_associative_subtraction(self):
        first = self.binary(
            self.number("10"), "-", self.number("3")
        )
        ast = self.binary(first, "-", self.number("2"))

        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("5"))

    def test_decimal_division_precision(self):
        ast = self.binary(self.number("1"), "/", self.number("3"))
        result = self.evaluate(ast)

        self.assertTrue(result.success)
        self.assertEqual(
            result.formatted_value,
            "0.3333333333333333333333333333"
        )

    def test_division_by_zero(self):
        ast = self.binary(self.number("10"), "/", self.number("0"))
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.value)
        self.assertTrue(result.errors)

    def test_zero_to_zero(self):
        ast = self.binary(self.number("0"), "^", self.number("0"))
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.value)

    def test_zero_to_negative_power(self):
        ast = self.binary(self.number("0"), "^", self.number("-2"))
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.value)

    def test_negative_base_fractional_power(self):
        ast = self.binary(self.number("-4"), "^", self.number("0.5"))
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.value)

    def test_invalid_numeric_value(self):
        result = self.evaluate(self.number("1.2.3"))

        self.assertFalse(result.success)
        self.assertIsNone(result.value)

    def test_unsupported_unary_operator(self):
        ast = self.unary("!", self.number("5"))
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertTrue(result.errors)

    def test_unsupported_binary_operator(self):
        ast = self.binary(self.number("5"), "%", self.number("2"))
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertTrue(result.errors)

    def test_empty_ast(self):
        result = self.evaluate(None)

        self.assertFalse(result.success)
        self.assertIsNone(result.value)

    def test_unknown_ast_node(self):
        result = self.evaluate(object())

        self.assertFalse(result.success)
        self.assertTrue(result.errors)

    def test_evaluator_reuse_after_error(self):
        invalid_ast = self.binary(
            self.number("5"), "/", self.number("0")
        )
        first_result = self.evaluate(invalid_ast)

        valid_ast = self.binary(
            self.number("5"), "+", self.number("5")
        )
        second_result = self.evaluate(valid_ast)

        self.assertFalse(first_result.success)
        self.assertTrue(second_result.success)
        self.assertEqual(second_result.value, Decimal("10"))

    def test_error_contains_source_position(self):
        ast = BinaryOpNode(
            self.number("10"),
            "/",
            self.number("0"),
            7,
            2,
            4
        )

        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].position, 7)
        self.assertEqual(result.errors[0].line, 2)
        self.assertEqual(result.errors[0].column, 4)

    def test_exponent_limit(self):
        ast = self.binary(
            self.number("2"), "^", self.number("10001")
        )
        result = self.evaluate(ast)

        self.assertFalse(result.success)
        self.assertTrue(result.errors)

    def test_nested_unary_operators(self):
        ast = self.unary(
            "-",
            self.unary("-", self.number("8"))
        )

        result = self.evaluate(ast)
        self.assertEqual(result.value, Decimal("8"))

    def test_non_finite_numeric_value(self):
        result = self.evaluate(self.number("Infinity"))

        self.assertFalse(result.success)
        self.assertIsNone(result.value)

    def test_result_serialization(self):
        ast = self.binary(
            self.number("2"), "*", self.number("4")
        )
        result = self.evaluate(ast)
        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["value"], "8")
        self.assertEqual(data["formatted_value"], "8")
        self.assertEqual(data["errors"], [])

    def test_formatted_decimal_result(self):
        ast = self.binary(
            self.number("1.20"), "+", self.number("2.30")
        )
        result = self.evaluate(ast)

        self.assertEqual(result.formatted_value, "3.5")


if __name__ == "__main__":
    unittest.main()
