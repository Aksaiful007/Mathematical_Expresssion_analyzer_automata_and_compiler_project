
"""
Tests for the Three-Address Code Optimizer.
"""

import unittest

from compiler import (
    Lexer,
    Parser,
    SemanticAnalyzer,
    IntermediateCodeGenerator,
    CodeOptimizer,
    ThreeAddressInstruction,
)


class TestCodeOptimizer(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()
        self.parser = Parser()
        self.semantic = SemanticAnalyzer()
        self.generator = IntermediateCodeGenerator()
        self.optimizer = CodeOptimizer()

    def generate_expression(self, expression):
        lex_result = self.lexer.tokenize(expression)
        self.assertTrue(lex_result.success)

        parse_result = self.parser.parse(lex_result.tokens)
        self.assertTrue(parse_result.success)

        semantic_result = self.semantic.analyze(
            parse_result.ast
        )
        self.assertTrue(semantic_result.success)

        return self.generator.generate(parse_result.ast)

    def optimize_expression(self, expression):
        code = self.generate_expression(expression)

        return self.optimizer.optimize(
            code.instructions,
            code.final_result,
        )

    # --------------------------------------------------
    # Constant folding
    # --------------------------------------------------

    def test_fold_addition(self):
        result = self.optimize_expression("5 + 3")

        self.assertTrue(result.success)
        self.assertEqual(result.instructions, [])
        self.assertEqual(result.final_result, "8")

    def test_fold_subtraction(self):
        result = self.optimize_expression("9 - 4")

        self.assertEqual(result.final_result, "5")

    def test_fold_multiplication(self):
        result = self.optimize_expression("5 * 3")

        self.assertEqual(result.final_result, "15")

    def test_fold_division(self):
        result = self.optimize_expression("10 / 2")

        self.assertEqual(result.final_result, "5")

    def test_fold_power(self):
        result = self.optimize_expression("2 ^ 3")

        self.assertEqual(result.final_result, "8")

    def test_fold_decimal(self):
        result = self.optimize_expression("1.5 + 2.5")

        self.assertEqual(result.final_result, "4")

    def test_fold_unary_minus(self):
        result = self.optimize_expression("-5")

        self.assertEqual(result.final_result, "-5")

    def test_fold_unary_plus(self):
        result = self.optimize_expression("+5")

        self.assertEqual(result.final_result, "5")

    # --------------------------------------------------
    # Constant propagation
    # --------------------------------------------------

    def test_constant_propagation(self):
        result = self.optimize_expression("5 + 3 * 2")

        self.assertTrue(result.success)
        self.assertEqual(result.instructions, [])
        self.assertEqual(result.final_result, "11")

    def test_constant_propagation_nested(self):
        result = self.optimize_expression(
            "(2 + 3) * (4 + 1)"
        )

        self.assertEqual(result.final_result, "25")

    # --------------------------------------------------
    # Algebraic simplification
    # --------------------------------------------------

    def test_add_zero(self):
        result = self.optimize_expression("5 + 0")

        self.assertEqual(result.final_result, "5")

    def test_zero_plus_number(self):
        result = self.optimize_expression("0 + 5")

        self.assertEqual(result.final_result, "5")

    def test_subtract_zero(self):
        result = self.optimize_expression("5 - 0")

        self.assertEqual(result.final_result, "5")

    def test_multiply_one(self):
        result = self.optimize_expression("5 * 1")

        self.assertEqual(result.final_result, "5")

    def test_one_multiply_number(self):
        result = self.optimize_expression("1 * 5")

        self.assertEqual(result.final_result, "5")

    def test_divide_by_one(self):
        result = self.optimize_expression("5 / 1")

        self.assertEqual(result.final_result, "5")

    def test_power_one(self):
        result = self.optimize_expression("5 ^ 1")

        self.assertEqual(result.final_result, "5")

    def test_power_zero(self):
        result = self.optimize_expression("5 ^ 0")

        self.assertEqual(result.final_result, "1")

    # --------------------------------------------------
    # Safety tests
    # --------------------------------------------------

    def test_division_by_zero_is_not_folded(self):
        result = self.optimize_expression("10 / 0")

        self.assertTrue(result.success)
        self.assertEqual(result.instruction_count, 1)
        self.assertEqual(
            result.get_code(),
            "t1 = 10 / 0",
        )

    def test_non_integer_power_is_not_folded(self):
        result = self.optimize_expression("4 ^ 0.5")

        self.assertTrue(result.success)
        self.assertEqual(result.instruction_count, 1)

    def test_zero_to_zero_is_not_simplified(self):
        result = self.optimize_expression("0 ^ 0")

        self.assertTrue(result.success)
        self.assertEqual(result.instruction_count, 1)

    # --------------------------------------------------
    # Instruction and result tests
    # --------------------------------------------------

    def test_instruction_count(self):
        result = self.optimize_expression("5 + 3 * 2")

        self.assertEqual(result.original_instruction_count, 2)
        self.assertEqual(result.optimized_instruction_count, 0)
        self.assertEqual(result.instructions_removed, 2)

    def test_non_constant_expression(self):
        instructions = [
            ThreeAddressInstruction(
                result="t1",
                operator="+",
                operand1="x",
                operand2="y",
            )
        ]

        result = self.optimizer.optimize(
            instructions,
            "t1",
        )

        self.assertTrue(result.success)
        self.assertEqual(
            result.get_code(),
            "t1 = x + y",
        )
        self.assertEqual(result.final_result, "t1")

    def test_propagation_into_non_constant_expression(self):
        instructions = [
            ThreeAddressInstruction(
                "t1", "+", "2", "3"
            ),
            ThreeAddressInstruction(
                "t2", "*", "t1", "x"
            ),
        ]

        result = self.optimizer.optimize(
            instructions,
            "t2",
        )

        self.assertEqual(
            result.get_code(),
            "t2 = 5 * x",
        )

    def test_result_to_dict(self):
        result = self.optimize_expression("5 + 3")
        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["final_result"], "8")
        self.assertEqual(data["optimized_instruction_count"], 0)

    def test_optimizer_can_be_reused(self):
        first = self.optimize_expression("5 + 3")
        second = self.optimize_expression("8 * 2")

        self.assertEqual(first.final_result, "8")
        self.assertEqual(second.final_result, "16")

    # --------------------------------------------------
    # Invalid input tests
    # --------------------------------------------------

    def test_reject_non_list_input(self):
        with self.assertRaises(TypeError):
            self.optimizer.optimize("invalid")

    def test_reject_invalid_instruction(self):
        result = self.optimizer.optimize(
            ["invalid instruction"],
            "t1",
        )

        self.assertFalse(result.success)
        self.assertIsNone(result.final_result)

    def test_reject_unsupported_operator(self):
        instructions = [
            ThreeAddressInstruction(
                "t1", "%", "5", "2"
            )
        ]

        result = self.optimizer.optimize(
            instructions,
            "t1",
        )

        self.assertFalse(result.success)

    def test_reject_invalid_final_result(self):
        with self.assertRaises(TypeError):
            self.optimizer.optimize([], 123)


if __name__ == "__main__":
    unittest.main()
