
"""
Tests for Three-Address Code generation.
"""

import unittest

from compiler import (
    Lexer,
    Parser,
    IntermediateCodeGenerator,
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


class TestIntermediateCodeGenerator(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()
        self.parser = Parser()
        self.generator = IntermediateCodeGenerator()

    def parse_expression(self, expression):
        lex_result = self.lexer.tokenize(expression)
        self.assertTrue(lex_result.success)

        parse_result = self.parser.parse(lex_result.tokens)
        self.assertTrue(parse_result.success)

        return parse_result.ast

    def generate_expression(self, expression):
        ast = self.parse_expression(expression)
        return self.generator.generate(ast)

    # --------------------------------------------------
    # Basic expression tests
    # --------------------------------------------------

    def test_single_number(self):
        result = self.generate_expression("25")

        self.assertTrue(result.success)
        self.assertEqual(result.instruction_count, 0)
        self.assertEqual(result.final_result, "25")

    def test_decimal_number(self):
        result = self.generate_expression("12.50")

        self.assertTrue(result.success)
        self.assertEqual(result.final_result, "12.50")

    def test_simple_addition(self):
        result = self.generate_expression("5 + 3")

        self.assertTrue(result.success)
        self.assertEqual(result.instruction_count, 1)
        self.assertEqual(
            result.get_code(),
            "t1 = 5 + 3",
        )

    def test_simple_subtraction(self):
        result = self.generate_expression("9 - 4")

        self.assertEqual(
            result.get_code(),
            "t1 = 9 - 4",
        )

    def test_simple_multiplication(self):
        result = self.generate_expression("5 * 3")

        self.assertEqual(
            result.get_code(),
            "t1 = 5 * 3",
        )

    def test_simple_division(self):
        result = self.generate_expression("10 / 2")

        self.assertEqual(
            result.get_code(),
            "t1 = 10 / 2",
        )

    def test_simple_power(self):
        result = self.generate_expression("2 ^ 3")

        self.assertEqual(
            result.get_code(),
            "t1 = 2 ^ 3",
        )

    # --------------------------------------------------
    # Precedence and order tests
    # --------------------------------------------------

    def test_multiplication_precedence(self):
        result = self.generate_expression("5 + 3 * 2")

        self.assertEqual(
            result.get_code(),
            "t1 = 3 * 2\n"
            "t2 = 5 + t1",
        )

    def test_parentheses_precedence(self):
        result = self.generate_expression("(5 + 3) * 2")

        self.assertEqual(
            result.get_code(),
            "t1 = 5 + 3\n"
            "t2 = t1 * 2",
        )

    def test_power_precedence(self):
        result = self.generate_expression("2 + 3 ^ 2")

        self.assertEqual(
            result.get_code(),
            "t1 = 3 ^ 2\n"
            "t2 = 2 + t1",
        )

    def test_nested_expression(self):
        result = self.generate_expression(
            "5 + 3 * (2 ^ 3)"
        )

        self.assertEqual(
            result.get_code(),
            "t1 = 2 ^ 3\n"
            "t2 = 3 * t1\n"
            "t3 = 5 + t2",
        )

    def test_multiple_operations(self):
        result = self.generate_expression(
            "10 + 5 - 2 * 3"
        )

        self.assertEqual(
            result.get_code(),
            "t1 = 2 * 3\n"
            "t2 = 10 + 5\n"
            "t3 = t2 - t1",
        )

    def test_left_associative_expression(self):
        result = self.generate_expression("10 - 5 - 2")

        self.assertEqual(
            result.get_code(),
            "t1 = 10 - 5\n"
            "t2 = t1 - 2",
        )

    def test_right_associative_power(self):
        result = self.generate_expression("2 ^ 3 ^ 2")

        self.assertEqual(
            result.get_code(),
            "t1 = 3 ^ 2\n"
            "t2 = 2 ^ t1",
        )

    # --------------------------------------------------
    # Unary operator tests
    # --------------------------------------------------

    def test_unary_minus(self):
        result = self.generate_expression("-5")

        self.assertEqual(
            result.get_code(),
            "t1 = -5",
        )

    def test_unary_plus(self):
        result = self.generate_expression("+5")

        self.assertEqual(
            result.get_code(),
            "t1 = +5",
        )

    def test_unary_expression_with_binary(self):
        result = self.generate_expression("-5 + 3")

        self.assertEqual(
            result.get_code(),
            "t1 = -5\n"
            "t2 = t1 + 3",
        )

    def test_negative_exponent(self):
        result = self.generate_expression("2 ^ -3")

        self.assertEqual(
            result.get_code(),
            "t1 = -3\n"
            "t2 = 2 ^ t1",
        )

    # --------------------------------------------------
    # Result structure tests
    # --------------------------------------------------

    def test_final_result_is_last_temporary(self):
        result = self.generate_expression("5 + 3 * 2")

        self.assertEqual(result.final_result, "t2")

    def test_instruction_count(self):
        result = self.generate_expression("5 + 3 * 2")

        self.assertEqual(result.instruction_count, 2)

    def test_instruction_to_dict(self):
        result = self.generate_expression("5 + 3")

        instruction = result.instructions[0].to_dict()

        self.assertEqual(instruction["result"], "t1")
        self.assertEqual(instruction["operator"], "+")
        self.assertEqual(instruction["operand1"], "5")
        self.assertEqual(instruction["operand2"], "3")

    def test_result_to_dict(self):
        result = self.generate_expression("5 + 3")

        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["instruction_count"], 1)
        self.assertEqual(data["final_result"], "t1")
        self.assertEqual(len(data["instructions"]), 1)

    def test_generator_reuses_temporary_names(self):
        first = self.generate_expression("5 + 3")
        second = self.generate_expression("8 * 2")

        self.assertEqual(first.final_result, "t1")
        self.assertEqual(second.final_result, "t1")

    # --------------------------------------------------
    # Invalid AST tests
    # --------------------------------------------------

    def test_reject_missing_ast(self):
        result = self.generator.generate(None)

        self.assertFalse(result.success)
        self.assertEqual(result.instructions, [])
        self.assertIsNone(result.final_result)

    def test_reject_unsupported_node(self):
        result = self.generator.generate("invalid AST")

        self.assertFalse(result.success)
        self.assertEqual(result.instructions, [])

    def test_reject_unsupported_binary_operator(self):
        ast = BinaryOpNode(
            left=NumberNode("5", 0, 1, 1),
            operator="%",
            right=NumberNode("3", 4, 1, 5),
            position=2,
            line=1,
            column=3,
        )

        result = self.generator.generate(ast)

        self.assertFalse(result.success)
        self.assertEqual(result.instructions, [])

    def test_reject_unsupported_unary_operator(self):
        ast = UnaryOpNode(
            operator="*",
            operand=NumberNode("5", 1, 1, 2),
            position=0,
            line=1,
            column=1,
        )

        result = self.generator.generate(ast)

        self.assertFalse(result.success)

    def test_reject_invalid_binary_operand(self):
        ast = BinaryOpNode(
            left=None,
            operator="+",
            right=NumberNode("5", 4, 1, 5),
            position=2,
            line=1,
            column=3,
        )

        result = self.generator.generate(ast)

        self.assertFalse(result.success)

    def test_reject_invalid_number(self):
        ast = NumberNode(
            value="",
            position=0,
            line=1,
            column=1,
        )

        result = self.generator.generate(ast)

        self.assertFalse(result.success)

    def test_error_to_dict(self):
        ast = BinaryOpNode(
            left=NumberNode("5", 0, 1, 1),
            operator="%",
            right=NumberNode("3", 4, 1, 5),
            position=2,
            line=1,
            column=3,
        )

        result = self.generator.generate(ast)
        error = result.errors[0].to_dict()

        self.assertEqual(error["position"], 2)
        self.assertEqual(error["node_type"], "BinaryOpNode")


if __name__ == "__main__":
    unittest.main()
