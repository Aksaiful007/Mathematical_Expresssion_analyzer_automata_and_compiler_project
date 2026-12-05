
"""
Mathematical Expression Analyzer

Module: lexer.py
Purpose:
    Perform lexical analysis on mathematical expressions.
    Recognize numbers, operators, and parentheses.
    Report invalid characters and malformed numbers.
"""

from automata.regex_engine import RegexEngine

from compiler.token_types import TokenType
from compiler.token import Token, LexicalError, LexerResult


class Lexer:

    SINGLE_CHARACTER_TOKENS = {
        "+": TokenType.PLUS,
        "-": TokenType.MINUS,
        "*": TokenType.MULTIPLY,
        "/": TokenType.DIVIDE,
        "^": TokenType.POWER,
        "(": TokenType.LEFT_PAREN,
        ")": TokenType.RIGHT_PAREN,
    }

    def __init__(self):

        self.number_recognizer = RegexEngine()

        self.source = ""
        self.position = 0
        self.line = 1
        self.column = 1

        self.tokens = []
        self.errors = []

    def _peek(self, offset=0):
        """
        Return the character at the current position
        plus an optional offset.
        """

        index = self.position + offset

        if index >= len(self.source):
            return None

        return self.source[index]

    def _advance(self):
        """
        Consume one character and update line/column.
        """

        if self.position >= len(self.source):
            return None

        char = self.source[self.position]
        self.position += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    def _add_token(
        self,
        token_type,
        lexeme,
        position,
        line,
        column
    ):

        self.tokens.append(
            Token(
                token_type=token_type,
                lexeme=lexeme,
                position=position,
                line=line,
                column=column
            )
        )

    def _add_error(
        self,
        message,
        lexeme,
        position,
        line,
        column
    ):

        self.errors.append(
            LexicalError(
                message=message,
                lexeme=lexeme,
                position=position,
                line=line,
                column=column
            )
        )

    def _scan_number(self):
        """
        Recognize an integer or decimal number.

        Valid examples:
            12
            123.45
            0.75

        Invalid examples:
            12.
            12.3.4
        """

        start_position = self.position
        start_line = self.line
        start_column = self.column

        # Consume the integer portion.
        while (
            self._peek() is not None
            and self._peek().isdigit()
        ):
            self._advance()

        # Check for a decimal point.
        if self._peek() == ".":
            self._advance()

            # A decimal point must be followed by digits.
            if (
                self._peek() is None
                or not self._peek().isdigit()
            ):

                while (
                    self._peek() is not None
                    and (
                        self._peek().isdigit()
                        or self._peek() == "."
                    )
                ):
                    self._advance()

                malformed = self.source[
                    start_position:self.position
                ]

                self._add_error(
                    message=(
                        "A decimal point must be followed "
                        "by at least one digit."
                    ),
                    lexeme=malformed,
                    position=start_position,
                    line=start_line,
                    column=start_column
                )
                return

            # Consume the fractional portion.
            while (
                self._peek() is not None
                and self._peek().isdigit()
            ):
                self._advance()

            # Detect additional decimal points.
            if self._peek() == ".":
                while (
                    self._peek() is not None
                    and (
                        self._peek().isdigit()
                        or self._peek() == "."
                    )
                ):
                    self._advance()

                malformed = self.source[
                    start_position:self.position
                ]

                self._add_error(
                    message=(
                        "A numeric literal cannot contain "
                        "multiple decimal points."
                    ),
                    lexeme=malformed,
                    position=start_position,
                    line=start_line,
                    column=start_column
                )
                return

        lexeme = self.source[start_position:self.position]

        # Validate the complete number using our regex engine.
        if not self.number_recognizer.recognize(lexeme):
            self._add_error(
                message="Invalid numeric literal.",
                lexeme=lexeme,
                position=start_position,
                line=start_line,
                column=start_column
            )
            return

        self._add_token(
            token_type=TokenType.NUMBER,
            lexeme=lexeme,
            position=start_position,
            line=start_line,
            column=start_column
        )

    def _scan_character(self):
        """
        Recognize a single-character operator or parenthesis.
        """

        start_position = self.position
        start_line = self.line
        start_column = self.column

        char = self._advance()

        token_type = self.SINGLE_CHARACTER_TOKENS.get(char)

        if token_type is not None:
            self._add_token(
                token_type=token_type,
                lexeme=char,
                position=start_position,
                line=start_line,
                column=start_column
            )
        else:
            self._add_error(
                message=f"Invalid character '{char}'.",
                lexeme=char,
                position=start_position,
                line=start_line,
                column=start_column
            )

    def tokenize(self, source):
        """
        Tokenize a mathematical expression.

        Returns a LexerResult containing tokens and errors.
        """

        if not isinstance(source, str):
            raise TypeError("Lexer input must be a string.")

        # Reset state for every new expression.
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1

        self.tokens = []
        self.errors = []

        while self.position < len(self.source):

            char = self._peek()

            # Ignore whitespace.
            if char.isspace():
                self._advance()
                continue

            # Scan numeric literals.
            if char.isdigit():
                self._scan_number()
                continue

            # Scan operators, parentheses, and invalid symbols.
            self._scan_character()

        # Add the end-of-input token.
        self._add_token(
            token_type=TokenType.EOF,
            lexeme="",
            position=self.position,
            line=self.line,
            column=self.column
        )

        return LexerResult(
            tokens=self.tokens.copy(),
            errors=self.errors.copy()
        )
