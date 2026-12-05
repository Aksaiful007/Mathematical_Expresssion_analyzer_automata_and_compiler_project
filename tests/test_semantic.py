
"""
Tests for the Semantic Analyzer.

Semantic analysis validates AST structure, operators, and numeric
literals. Runtime arithmetic errors, including division by zero,
are handled by the evaluator.
"""

import unittest

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer

from compiler.ast_nodes import (
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


class TestSemanticAnalyzer(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()
        self.parser = Parser()
        self.analyzer = SemanticAnalyzer()

    def parse_ast(self, expression):
        lexer_result = self.lexer.tokenize(expression)

        self.assertTrue(
            lexer_result.success,
            f"Lexing failed: {lexer_result.errors}",
        )

        parser_result = self.parser.parse(lexer_result.tokens)

        self.assertTrue(
            parser_result.success,
            f"Parsing failed: {parser_result.errors}",
        )

        return parser_result.ast

    def analyze_expression(self, expression):
        ast = self.parse_ast(expression)
        return self.analyzer.analyze(ast)

    # --------------------------------------------------------
    # VALID EXPRESSIONS
    # --------------------------------------------------------

    def test_valid_number(self):
        result = self.analyze_expression("25")
        self.assertTrue(result.success)

    def test_valid_decimal(self):
        result = self.analyze_expression("12.75")
        self.assertTrue(result.success)

    def test_valid_addition(self):
        result = self.analyze_expression("5 + 3")
        self.assertTrue(result.success)

    def test_valid_subtraction(self):
        result = self.analyze_expression("10 - 4")
        self.assertTrue(result.success)

    def test_valid_multiplication(self):
        result = self.analyze_expression("5 * 3")
        self.assertTrue(result.success)

    def test_valid_division(self):
        result = self.analyze_expression("10 / 2")
        self.assertTrue(result.success)

    def test_valid_exponentiation(self):
        result = self.analyze_expression("2 ^ 3")
        self.assertTrue(result.success)

    def test_valid_unary_operators(self):
        result = self.analyze_expression("-5 + +3")
        self.assertTrue(result.success)

    def test_valid_parentheses(self):
        result = self.analyze_expression("(5 + 3) * 2")
        self.assertTrue(result.success)

    def test_valid_complex_expression(self):
        result = self.analyze_expression(
            "-(12.5 + 3) * 2 ^ 3 / 4"
        )
        self.assertTrue(result.success)

    # --------------------------------------------------------
    # DIVISION BY ZERO RESPONSIBILITY
    # --------------------------------------------------------

    def test_semantic_analyzer_accepts_zero_divisor(self):
        result = self.analyze_expression("5 / 0")

        # Division by zero is an evaluation-stage error.
        self.assertTrue(result.success)
        self.assertEqual(result.errors, [])

    def test_semantic_analyzer_accepts_negative_zero_divisor(self):
        result = self.analyze_expression("5 / -0")

        self.assertTrue(result.success)
        self.assertEqual(result.errors, [])

    def test_semantic_analyzer_accepts_positive_zero_divisor(self):
        result = self.analyze_expression("5 / +0")

        self.assertTrue(result.success)
        self.assertEqual(result.errors, [])

    def test_does_not_evaluate_computed_zero_divisor(self):
        result = self.analyze_expression("5 / (3 - 3)")

        # Computed zero is also deferred to evaluation.
        self.assertTrue(result.success)
        self.assertEqual(result.errors, [])

    # --------------------------------------------------------
    # INVALID NUMERIC LITERALS
    # --------------------------------------------------------

    def test_reject_invalid_numeric_literal(self):
        ast = NumberNode(
            value="not-a-number",
            position=0,
            line=1,
            column=1,
        )

        result = self.analyzer.analyze(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)

    def test_reject_non_finite_numeric_literal(self):
        ast = NumberNode(
            value="Infinity",
            position=0,
            line=1,
            column=1,
        )

        result = self.analyzer.analyze(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)

    # --------------------------------------------------------
    # INVALID OPERATORS AND AST STRUCTURE
    # --------------------------------------------------------

    def test_reject_unsupported_unary_operator(self):
        ast = UnaryOpNode(
            operator="!",
            operand=NumberNode("5", 1, 1, 2),
            position=0,
            line=1,
            column=1,
        )

        result = self.analyzer.analyze(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)

    def test_reject_unsupported_binary_operator(self):
        ast = BinaryOpNode(
            left=NumberNode("5", 0, 1, 1),
            operator="%",
            right=NumberNode("2", 2, 1, 3),
            position=1,
            line=1,
            column=2,
        )

        result = self.analyzer.analyze(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)

    def test_reject_invalid_ast_node(self):
        result = self.analyzer.analyze(object())

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)

    def test_reject_empty_ast(self):
        result = self.analyzer.analyze(None)

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)

    # --------------------------------------------------------
    # AST STATISTICS
    # --------------------------------------------------------

    def test_count_ast_nodes(self):
        result = self.analyze_expression("5 + 3 * 2")

        self.assertEqual(result.node_count, 5)
        self.assertEqual(result.number_count, 3)
        self.assertEqual(result.operator_count, 2)

    def test_inferred_type(self):
        result = self.analyze_expression("5 + 3")

        self.assertEqual(result.inferred_type, "NUMBER")

    def test_invalid_result_has_no_inferred_type(self):
        ast = BinaryOpNode(
            left=NumberNode("5", 0, 1, 1),
            operator="%",
            right=NumberNode("2", 4, 1, 5),
            position=2,
            line=1,
            column=3,
    )

        result = self.analyzer.analyze(ast)

        self.assertFalse(result.success)
        self.assertIsNone(result.inferred_type)
    # --------------------------------------------------------
    # RESULT SERIALIZATION
    # --------------------------------------------------------

    def test_result_to_dict(self):
        result = self.analyze_expression("5 + 3")
        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["inferred_type"], "NUMBER")
        self.assertEqual(data["number_count"], 2)
        self.assertEqual(data["operator_count"], 1)
        self.assertEqual(data["errors"], [])

    # --------------------------------------------------------
    # ERROR SOURCE POSITION
    # --------------------------------------------------------

    def test_error_contains_source_position(self):
        # An unsupported operator produces a genuine semantic error.
        ast = BinaryOpNode(
            left=NumberNode("5", 0, 1, 1),
            operator="%",
            right=NumberNode("2", 4, 1, 5),
            position=2,
            line=1,
            column=3,
        )

        result = self.analyzer.analyze(ast)

        self.assertFalse(result.success)
        self.assertTrue(result.errors)

        error = result.errors[0]

        self.assertEqual(error.position, 2)
        self.assertEqual(error.line, 1)
        self.assertEqual(error.column, 3)

    # --------------------------------------------------------
    # ANALYZER REUSABILITY
    # --------------------------------------------------------

    def test_analyzer_can_be_reused(self):
        # First expression contains an invalid semantic operator.
        invalid_ast = BinaryOpNode(
            left=NumberNode("5", 0, 1, 1),
            operator="%",
            right=NumberNode("2", 4, 1, 5),
            position=2,
            line=1,
            column=3,
        )

        first = self.analyzer.analyze(invalid_ast)

        self.assertFalse(first.success)

        # Second expression should work without old errors.
        second = self.analyze_expression("5 + 3")

        self.assertTrue(second.success)
        self.assertEqual(second.operator_count, 1)
        self.assertEqual(second.number_count, 2)
        self.assertEqual(second.errors, [])


if __name__ == "__main__":
    unittest.main()
