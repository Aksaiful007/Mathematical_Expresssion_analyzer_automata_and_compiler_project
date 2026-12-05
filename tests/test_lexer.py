
"""
Tests for the Mathematical Expression Lexer.
"""

import unittest

from compiler import Lexer, TokenType


class TestLexer(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()

    def test_recognize_integer(self):
        result = self.lexer.tokenize("123")

        self.assertTrue(result.success)
        self.assertEqual(result.tokens[0].token_type, TokenType.NUMBER)
        self.assertEqual(result.tokens[0].lexeme, "123")

    def test_recognize_decimal(self):
        result = self.lexer.tokenize("123.45")

        self.assertTrue(result.success)
        self.assertEqual(result.tokens[0].token_type, TokenType.NUMBER)
        self.assertEqual(result.tokens[0].lexeme, "123.45")

    def test_recognize_zero_decimal(self):
        result = self.lexer.tokenize("0.75")

        self.assertTrue(result.success)
        self.assertEqual(result.tokens[0].lexeme, "0.75")

    def test_recognize_all_operators(self):
        result = self.lexer.tokenize("+ - * / ^")

        expected = [
            TokenType.PLUS,
            TokenType.MINUS,
            TokenType.MULTIPLY,
            TokenType.DIVIDE,
            TokenType.POWER,
        ]

        actual = [
            token.token_type
            for token in result.tokens
            if token.token_type != TokenType.EOF
        ]

        self.assertEqual(actual, expected)

    def test_recognize_parentheses(self):
        result = self.lexer.tokenize("()")

        self.assertEqual(
            result.tokens[0].token_type,
            TokenType.LEFT_PAREN
        )

        self.assertEqual(
            result.tokens[1].token_type,
            TokenType.RIGHT_PAREN
        )

    def test_tokenize_complete_expression(self):
        result = self.lexer.tokenize(
            "(25.5 + 10) * 3 - 8 / 2"
        )

        expected = [
            TokenType.LEFT_PAREN,
            TokenType.NUMBER,
            TokenType.PLUS,
            TokenType.NUMBER,
            TokenType.RIGHT_PAREN,
            TokenType.MULTIPLY,
            TokenType.NUMBER,
            TokenType.MINUS,
            TokenType.NUMBER,
            TokenType.DIVIDE,
            TokenType.NUMBER,
            TokenType.EOF,
        ]

        actual = [
            token.token_type
            for token in result.tokens
        ]

        self.assertEqual(actual, expected)
        self.assertTrue(result.success)

    def test_ignore_whitespace(self):
        result = self.lexer.tokenize("  12   +   5  ")

        self.assertTrue(result.success)
        self.assertEqual(result.token_count, 3)

    def test_empty_expression(self):
        result = self.lexer.tokenize("")

        self.assertTrue(result.success)
        self.assertEqual(result.token_count, 0)
        self.assertEqual(len(result.tokens), 1)
        self.assertEqual(result.tokens[0].token_type, TokenType.EOF)

    def test_eof_token_is_always_present(self):
        result = self.lexer.tokenize("12 + 5")

        self.assertEqual(
            result.tokens[-1].token_type,
            TokenType.EOF
        )

    def test_reject_invalid_character(self):
        result = self.lexer.tokenize("12 @ 5")

        self.assertFalse(result.success)
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(result.errors[0].lexeme, "@")

    def test_reject_incomplete_decimal(self):
        result = self.lexer.tokenize("12.")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].lexeme, "12.")

    def test_reject_multiple_decimal_points(self):
        result = self.lexer.tokenize("12.3.4")

        self.assertFalse(result.success)
        self.assertEqual(result.errors[0].lexeme, "12.3.4")

    def test_recover_after_invalid_character(self):
        result = self.lexer.tokenize("12 @ + 5")

        self.assertFalse(result.success)

        token_types = [
            token.token_type
            for token in result.tokens
        ]

        self.assertEqual(
            token_types,
            [
                TokenType.NUMBER,
                TokenType.PLUS,
                TokenType.NUMBER,
                TokenType.EOF,
            ]
        )

    def test_recover_after_malformed_number(self):
        result = self.lexer.tokenize("12.3.4 + 5")

        self.assertFalse(result.success)

        self.assertEqual(
            result.errors[0].lexeme,
            "12.3.4"
        )

        self.assertEqual(
            result.tokens[0].token_type,
            TokenType.PLUS
        )

    def test_token_position(self):
        result = self.lexer.tokenize("12 + 5")

        first_token = result.tokens[0]
        second_token = result.tokens[1]
        third_token = result.tokens[2]

        self.assertEqual(first_token.position, 0)
        self.assertEqual(first_token.line, 1)
        self.assertEqual(first_token.column, 1)

        self.assertEqual(second_token.position, 3)
        self.assertEqual(second_token.column, 4)

        self.assertEqual(third_token.position, 5)
        self.assertEqual(third_token.column, 6)

    def test_multiline_positions(self):
        result = self.lexer.tokenize("12 +\n5")

        number_token = result.tokens[2]

        self.assertEqual(number_token.lexeme, "5")
        self.assertEqual(number_token.line, 2)
        self.assertEqual(number_token.column, 1)

    def test_token_count_excludes_eof(self):
        result = self.lexer.tokenize("12 + 5")

        self.assertEqual(result.token_count, 3)

    def test_result_to_dictionary(self):
        result = self.lexer.tokenize("12 + 5")

        data = result.to_dict()

        self.assertTrue(data["success"])
        self.assertEqual(data["token_count"], 3)
        self.assertEqual(data["tokens"][0]["type"], "NUMBER")

    def test_lexer_can_be_reused(self):
        first_result = self.lexer.tokenize("12 + 5")
        second_result = self.lexer.tokenize("20 * 3")

        self.assertEqual(first_result.token_count, 3)
        self.assertEqual(second_result.token_count, 3)
        self.assertTrue(second_result.success)

    def test_invalid_input_type(self):
        with self.assertRaises(TypeError):
            self.lexer.tokenize(123)


if __name__ == "__main__":
    unittest.main()
