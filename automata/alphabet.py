
"""
Mathematical Expression Analyzer

Module: alphabet.py
Purpose: Define and classify the input alphabet.
"""

from config import DIGITS, WHITESPACE


class Alphabet:

    DIGIT = "DIGIT"
    DECIMAL_POINT = "DECIMAL_POINT"
    WHITESPACE = "WHITESPACE"
    INVALID = "INVALID"

    SYMBOL_CLASSES = {
        DIGIT,
        DECIMAL_POINT,
        WHITESPACE,
    }

    @staticmethod
    def classify(symbol: str) -> str:

        if not symbol or len(symbol) != 1:
            return Alphabet.INVALID

        if symbol in DIGITS:
            return Alphabet.DIGIT

        if symbol == ".":
            return Alphabet.DECIMAL_POINT

        if symbol in WHITESPACE:
            return Alphabet.WHITESPACE

        return Alphabet.INVALID

    @staticmethod
    def is_valid_symbol(symbol: str) -> bool:

        return (
            Alphabet.classify(symbol)
            != Alphabet.INVALID
        )

    @staticmethod
    def get_alphabet():

        return {
            "DIGIT": DIGITS,
            "DECIMAL_POINT": ".",
            "WHITESPACE": WHITESPACE,
        }
