
"""
Mathematical Expression Analyzer

Module: parser.py
Purpose:
    Perform recursive-descent syntax analysis
    and construct an Abstract Syntax Tree.
"""

from dataclasses import dataclass

from compiler.token_types import TokenType
from compiler.ast_nodes import (
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


@dataclass(frozen=True)
class ParserError:
    message: str
    lexeme: str
    position: int
    line: int
    column: int

    def to_dict(self):
        return {
            "message": self.message,
            "lexeme": self.lexeme,
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class ParseResult:
    ast: object
    errors: list

    @property
    def success(self):
        return self.ast is not None and len(self.errors) == 0

    def to_dict(self):
        return {
            "success": self.success,
            "ast": self.ast.to_dict() if self.ast else None,
            "errors": [
                error.to_dict() for error in self.errors
            ],
        }


class _ParseFailure(Exception):
    """Internal exception used to stop parsing after an error."""


class Parser:

    def __init__(self):
        self.tokens = []
        self.position = 0
        self.errors = []

    def _current(self):
        if self.position >= len(self.tokens):
            return self.tokens[-1]

        return self.tokens[self.position]

    def _advance(self):
        token = self._current()

        if token.token_type != TokenType.EOF:
            self.position += 1

        return token

    def _check(self, token_type):
        return self._current().token_type == token_type

    def _match(self, *token_types):
        if self._current().token_type in token_types:
            return self._advance()

        return None

    def _raise_error(self, message):
        token = self._current()

        error = ParserError(
            message=message,
            lexeme=token.lexeme,
            position=token.position,
            line=token.line,
            column=token.column,
        )

        self.errors.append(error)
        raise _ParseFailure(message)

    def _consume(self, token_type, message):
        if self._check(token_type):
            return self._advance()

        self._raise_error(message)

    def _parse_expression(self):
        """
        expression → term (("+" | "-") term)*
        """

        node = self._parse_term()

        while True:
            operator = self._match(
                TokenType.PLUS,
                TokenType.MINUS
            )

            if operator is None:
                break

            right = self._parse_term()

            node = BinaryOpNode(
                left=node,
                operator=operator.lexeme,
                right=right,
                position=operator.position,
                line=operator.line,
                column=operator.column,
            )

        return node

    def _parse_term(self):
        """
        term → unary (("*" | "/") unary)*
        """

        node = self._parse_unary()

        while True:
            operator = self._match(
                TokenType.MULTIPLY,
                TokenType.DIVIDE
            )

            if operator is None:
                break

            right = self._parse_unary()

            node = BinaryOpNode(
                left=node,
                operator=operator.lexeme,
                right=right,
                position=operator.position,
                line=operator.line,
                column=operator.column,
            )

        return node

    def _parse_unary(self):
        """
        unary → ("+" | "-") unary
              | power
        """

        operator = self._match(
            TokenType.PLUS,
            TokenType.MINUS
        )

        if operator is not None:
            operand = self._parse_unary()

            return UnaryOpNode(
                operator=operator.lexeme,
                operand=operand,
                position=operator.position,
                line=operator.line,
                column=operator.column,
            )

        return self._parse_power()

    def _parse_power(self):
        """
        power → primary ("^" unary)?

        This structure makes exponentiation right-associative
        and gives it higher precedence than unary signs.
        """

        node = self._parse_primary()

        operator = self._match(TokenType.POWER)

        if operator is not None:
            right = self._parse_unary()

            node = BinaryOpNode(
                left=node,
                operator=operator.lexeme,
                right=right,
                position=operator.position,
                line=operator.line,
                column=operator.column,
            )

        return node

    def _parse_primary(self):
        """
        primary → NUMBER
                | "(" expression ")"
        """

        number = self._match(TokenType.NUMBER)

        if number is not None:
            return NumberNode(
                value=number.lexeme,
                position=number.position,
                line=number.line,
                column=number.column,
            )

        if self._match(TokenType.LEFT_PAREN):
            expression = self._parse_expression()

            self._consume(
                TokenType.RIGHT_PAREN,
                "Expected ')' after the expression."
            )

            return expression

        self._raise_error(
            "Expected a number or an opening parenthesis."
        )

    
    def parse(self, tokens):
        """
        Parse a list of lexer tokens.

        Returns a ParseResult containing the AST or
        a syntax error.
        """

        if not isinstance(tokens, list):
            raise TypeError("Parser input must be a token list.")

        if not tokens:
            raise ValueError("Parser received an empty token list.")

        if tokens[-1].token_type != TokenType.EOF:
            raise ValueError(
                "Token list must end with an EOF token."
            )

        self.tokens = tokens
        self.position = 0
        self.errors = []

        try:
            if self._check(TokenType.EOF):
                self._raise_error("Expression cannot be empty.")

            ast = self._parse_expression()

            if not self._check(TokenType.EOF):
                self._raise_error(
                    "Unexpected token after the expression."
                )

            return ParseResult(
                ast=ast,
                errors=[]
            )

        except _ParseFailure:
            return ParseResult(
                ast=None,
                errors=self.errors.copy()
            )
