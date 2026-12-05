
"""
Mathematical Expression Analyzer

Module: regex_engine.py
Purpose: Validate number patterns using regular expressions.
"""

import re

from config import NUMBER_PATTERN


class RegexEngine:

    def __init__(self, pattern=NUMBER_PATTERN):

        self.pattern = pattern

        self.compiled_pattern = re.compile(
            self.pattern
        )

    def recognize(self, value: str) -> bool:

        if not isinstance(value, str):
            return False

        if not value:
            return False

        return (
            self.compiled_pattern.fullmatch(value)
            is not None
        )

    def get_pattern(self):

        return self.pattern

    def explain(self):

        return {
            "pattern": self.pattern,
            "description": (
                "One or more digits, optionally followed "
                "by a decimal point and one or more digits."
            )
        }
