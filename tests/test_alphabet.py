
import unittest

from automata.alphabet import Alphabet


class TestAlphabet(unittest.TestCase):

    def test_digit_classification(self):

        self.assertEqual(
            Alphabet.classify("5"),
            Alphabet.DIGIT
        )

    def test_decimal_classification(self):

        self.assertEqual(
            Alphabet.classify("."),
            Alphabet.DECIMAL_POINT
        )

    def test_whitespace_classification(self):

        self.assertEqual(
            Alphabet.classify(" "),
            Alphabet.WHITESPACE
        )

    def test_invalid_symbol(self):

        self.assertEqual(
            Alphabet.classify("@"),
            Alphabet.INVALID
        )

    def test_invalid_multiple_characters(self):

        self.assertEqual(
            Alphabet.classify("12"),
            Alphabet.INVALID
        )


if __name__ == "__main__":
    unittest.main()
