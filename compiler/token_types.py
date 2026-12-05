
"""
Mathematical Expression Analyzer

Module: token_types.py
Purpose: Define the token categories used by the lexer.
"""

from enum import Enum


class TokenType(Enum):

    NUMBER = "NUMBER"

    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    POWER = "POWER"

    LEFT_PAREN = "LEFT_PAREN"
    RIGHT_PAREN = "RIGHT_PAREN"

    EOF = "EOF"
