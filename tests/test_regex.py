
import unittest

from automata.regex_engine import RegexEngine


class TestRegexEngine(unittest.TestCase):

    def setUp(self):

        self.engine = RegexEngine()

    def test_valid_integers(self):

        values = [
            "0",
            "1",
            "123",
            "999999",
        ]

        for value in values:

            with self.subTest(value=value):

                self.assertTrue(
                    self.engine.recognize(value)
                )

    def test_valid_decimals(self):

        values = [
            "0.1",
            "12.5",
            "45.67",
            "1000.001",
        ]

        for value in values:

            with self.subTest(value=value):

                self.assertTrue(
                    self.engine.recognize(value)
                )

    def test_invalid_numbers(self):

        values = [
            "",
            ".25",
            "12.",
            "12AB",
            "5..6",
            "-5",
            "1 2",
            "abc",
        ]

        for value in values:

            with self.subTest(value=value):

                self.assertFalse(
                    self.engine.recognize(value)
                )


if __name__ == "__main__":
    unittest.main()
