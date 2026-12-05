
"""
Project foundation tests.
"""

import unittest

from config import (
    APP_NAME,
    APP_VERSION,
    NUMBER_PATTERN,
    DIGITS,
    ARITHMETIC_OPERATORS,
    PARENTHESES,
    ALLOWED_SYMBOLS,
    MAX_EXPRESSION_LENGTH,
)


class TestProjectFoundation(unittest.TestCase):

    def test_application_name(self):
        self.assertEqual(
            APP_NAME,
            "Mathematical Expression Analyzer"
        )

    def test_application_version(self):
        self.assertEqual(APP_VERSION, "1.0.0")

    def test_number_pattern_exists(self):
        self.assertIsInstance(NUMBER_PATTERN, str)
        self.assertTrue(len(NUMBER_PATTERN) > 0)

    def test_digits_are_correct(self):
        self.assertEqual(DIGITS, "0123456789")

    def test_arithmetic_operators(self):
        self.assertEqual(
            ARITHMETIC_OPERATORS["+"] ,
            "PLUS"
        )

        self.assertEqual(
            ARITHMETIC_OPERATORS["*"],
            "MULTIPLY"
        )

        self.assertEqual(
            ARITHMETIC_OPERATORS["/"],
            "DIVIDE"
        )

    def test_parentheses(self):
        self.assertIn("(", PARENTHESES)
        self.assertIn(")", PARENTHESES)

    def test_allowed_symbols(self):
        for symbol in "0123456789.+-*/()":
            self.assertIn(symbol, ALLOWED_SYMBOLS)

    def test_expression_length_limit(self):
        self.assertEqual(MAX_EXPRESSION_LENGTH, 10000)


if __name__ == "__main__":
    unittest.main()
