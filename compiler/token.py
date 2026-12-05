
"""
Mathematical Expression Analyzer

Module: token.py
Purpose:
    Define Token, LexicalError, and LexerResult models.
"""

from dataclasses import dataclass
from compiler.token_types import TokenType


@dataclass(frozen=True)
class Token:
    token_type: TokenType
    lexeme: str
    position: int
    line: int
    column: int

    def to_dict(self):
        return {
            "type": self.token_type.value,
            "lexeme": self.lexeme,
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass(frozen=True)
class LexicalError:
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
class LexerResult:
    tokens: list
    errors: list

    @property
    def success(self):
        return len(self.errors) == 0

    @property
    def token_count(self):
        return sum(
            1 for token in self.tokens
            if token.token_type != TokenType.EOF
        )

    def to_dict(self):
        return {
            "success": self.success,
            "token_count": self.token_count,
            "tokens": [
                token.to_dict() for token in self.tokens
            ],
            "errors": [
                error.to_dict() for error in self.errors
            ],
        }
