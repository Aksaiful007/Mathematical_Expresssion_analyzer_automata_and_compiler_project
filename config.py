
"""
Mathematical Expression Analyzer

Module: config.py
Purpose: Central configuration for the entire application.
"""

APP_NAME = "Mathematical Expression Analyzer"

APP_VERSION = "1.0.0"

APP_DESCRIPTION = (
    "A mathematical expression analyzer "
    "using Automata Theory and Compiler Design."
)


# ==========================================================
# AUTOMATA CONFIGURATION
# ==========================================================

DIGIT_PATTERN = r"[0-9]"

NUMBER_PATTERN = r"[0-9]+(\.[0-9]+)?"

DIGITS = "0123456789"

AUTOMATA_SYMBOLS = {
    "DIGIT": DIGITS,
    "DECIMAL_POINT": ".",
}


# ==========================================================
# EXPRESSION LANGUAGE CONFIGURATION
# ==========================================================

ARITHMETIC_OPERATORS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "MULTIPLY",
    "/": "DIVIDE",
}

PARENTHESES = {
    "(": "LPAREN",
    ")": "RPAREN",
}

WHITESPACE = " \t\r\n"

ALLOWED_SYMBOLS = (
    DIGITS
    + "."
    + "+-*/"
    + "()"
    + WHITESPACE
)


# ==========================================================
# COMPILER CONFIGURATION
# ==========================================================

MAX_EXPRESSION_LENGTH = 10000

INITIAL_TEMP_PREFIX = "t"

START_TEMP_NUMBER = 1


# ==========================================================
# APPLICATION CONFIGURATION
# ==========================================================

HISTORY_FILENAME = "analysis_history.json"

WINDOW_MIN_WIDTH = 1100

WINDOW_MIN_HEIGHT = 700
