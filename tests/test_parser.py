
"""
Tests for the Mathematical Expression Parser.
"""

import unittest

from compiler import (
    Lexer,
    Parser,
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


class TestParser(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()
        self.parser = Parser()

    def parse_expression(self, expression):
        lexer_result = self.lexer.tokenize(expression)

        self.assertTrue(
            lexer_result.success,
            "Test expression should contain valid tokens."
        )

        return self.parser.parse(lexer_result.tokens)

    def test_parse_single_number(self):
        result = self.parse_expression("25")

        self.assertTrue(result.success)
        self.assertIsInstance(result.ast, NumberNode)
        self.assertEqual(result.ast.value, "25")

    def test_parse_decimal_number(self):
        result = self.parse_expression("25.75")

        self.assertTrue(result.success)
        self.assertEqual(result.ast.value, "25.75")

    def test_parse_addition(self):
        result = self.parse_expression("5 + 3")

        self.assertTrue(result.success)
        self.assertIsInstance(result.ast, BinaryOpNode)
        self.assertEqual(result.ast.operator, "+")

    def test_parse_subtraction(self):
        result = self.parse_expression("5 - 3")

        self.assertTrue(result.success)
        self.assertEqual(result.ast.operator, "-")

    def test_parse_multiplication(self):
        result = self.parse_expression("5 * 3")

        self.assertTrue(result.success)
        self.assertEqual(result.ast.operator, "*")

    def test_parse_division(self):
        result = self.parse_expression("5 / 3")

        self.assertTrue(result.success)
        self.assertEqual(result.ast.operator, "/")

    def test_parse_exponentiation(self):
        result = self.parse_expression("2 ^ 3")

        self.assertTrue(result.success)
        self.assertEqual(result.ast.operator, "^")

    def test_operator_precedence(self):
        result = self.parse_expression("5 + 3 * 2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertEqual(root.operator, "+")
        self.assertEqual(root.left.value, "5")
        self.assertEqual(root.right.operator, "*")

    def test_parentheses_override_precedence(self):
        result = self.parse_expression("(5 + 3) * 2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertEqual(root.operator, "*")
        self.assertEqual(root.left.operator, "+")

    def test_left_associative_subtraction(self):
        result = self.parse_expression("10 - 5 - 2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertEqual(root.operator, "-")
        self.assertIsInstance(root.left, BinaryOpNode)
        self.assertEqual(root.left.operator, "-")

    def test_left_associative_division(self):
        result = self.parse_expression("20 / 5 / 2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertEqual(root.operator, "/")
        self.assertIsInstance(root.left, BinaryOpNode)
        self.assertEqual(root.left.operator, "/")

    def test_right_associative_exponentiation(self):
        result = self.parse_expression("2 ^ 3 ^ 2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertEqual(root.operator, "^")
        self.assertEqual(root.right.operator, "^")

    def test_unary_minus(self):
        result = self.parse_expression("-5")

        self.assertTrue(result.success)
        self.assertIsInstance(result.ast, UnaryOpNode)
        self.assertEqual(result.ast.operator, "-")

    def test_unary_plus(self):
        result = self.parse_expression("+5")

        self.assertTrue(result.success)
        self.assertIsInstance(result.ast, UnaryOpNode)
        self.assertEqual(result.ast.operator, "+")

    def test_unary_minus_and_exponent_precedence(self):
        result = self.parse_expression("-2 ^ 2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertIsInstance(root, UnaryOpNode)
        self.assertEqual(root.operator, "-")
        self.assertEqual(root.operand.operator, "^")

    def test_negative_exponent(self):
        result = self.parse_expression("2 ^ -2")

        self.assertTrue(result.success)

        root = result.ast

        self.assertEqual(root.operator, "^")
        self.assertIsInstance(root.right, UnaryOpNode)

    def test_nested_parentheses(self):
        result = self.parse_expression(
            "((5 + 3) * (2 - 1))"
        )

        self.assertTrue(result.success)
        self.assertEqual(result.ast.operator, "*")

    def test_complex_expression(self):
        result = self.parse_expression(
            "(25.5 + 10) * 3 - 8 / 2"
        )

        self.assertTrue(result.success)
        self.assertEqual(result.ast.operator, "-")

    def test_reject_consecutive_operators(self):
        result = self.parse_expression("5 + * 3")

        self.assertFalse(result.success)
        self.assertIsNone(result.ast)
        self.assertGreater(len(result.errors), 0)

    def test_reject_missing_operand(self):
        result = self.parse_expression("5 +")

        self.assertFalse(result.success)

    def test_reject_unclosed_parenthesis(self):
        result = self.parse_expression("(5 + 3")

        self.assertFalse(result.success)

        self.assertIn(
            "Expected ')' after the expression.",
            result.errors[0].message
        )

    def test_reject_extra_closing_parenthesis(self):
        result = self.parse_expression("5 + 3)")

        self.assertFalse(result.success)

    def test_reject_adjacent_numbers(self):
        result = self.parse_expression("5 3 +")

        self.assertFalse(result.success)

    def test_reject_empty_expression(self):
        result = self.parse_expression("")

        self.assertFalse(result.success)
        self.assertIn(
            "Expression cannot be empty.",
            result.errors[0].message
        )

    def test_error_contains_source_position(self):
        result = self.parse_expression("5 + * 3")

        error = result.errors[0]

        self.assertEqual(error.lexeme, "*")
        self.assertEqual(error.line, 1)
        self.assertEqual(error.column, 5)

    def test_ast_to_dictionary(self):
        result = self.parse_expression("5 + 3")

        ast_data = result.ast.to_dict()

        self.assertEqual(
            ast_data["node_type"],
            "BinaryOperation"
        )

        self.assertEqual(ast_data["operator"], "+")

    def test_parse_result_to_dictionary(self):
        result = self.parse_expression("5 + 3")

        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertIsNotNone(data["ast"])
        self.assertEqual(data["errors"], [])

    def test_parser_can_be_reused(self):
        first = self.parse_expression("5 + 3")
        second = self.parse_expression("10 * 2")

        self.assertTrue(first.success)
        self.assertTrue(second.success)
        self.assertEqual(second.ast.operator, "*")

    def test_invalid_token_input_type(self):
        with self.assertRaises(TypeError):
            self.parser.parse("5 + 3")

    def test_missing_eof_token(self):
        tokens = self.lexer.tokenize("5 + 3").tokens[:-1]

        with self.assertRaises(ValueError):
            self.parser.parse(tokens)


if __name__ == "__main__":
    unittest.main()
