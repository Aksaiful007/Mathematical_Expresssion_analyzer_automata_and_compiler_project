
"""
Mathematical Expression Analyzer

Module: semantic.py
Purpose: Performs semantic validation on the Abstract Syntax Tree.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from compiler.ast_nodes import (
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


@dataclass(frozen=True)
class SemanticError:
    message: str
    position: int
    line: int
    column: int

    def to_dict(self):
        return {
            "message": self.message,
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class SemanticResult:
    errors: list
    node_count: int
    number_count: int
    operator_count: int
    inferred_type: str = None

    @property
    def success(self):
        return len(self.errors) == 0

    def to_dict(self):
        return {
            "success": self.success,
            "inferred_type": self.inferred_type,
            "node_count": self.node_count,
            "number_count": self.number_count,
            "operator_count": self.operator_count,
            "errors": [error.to_dict() for error in self.errors],
        }


class SemanticAnalyzer:

    UNARY_OPERATORS = {"+", "-"}
    BINARY_OPERATORS = {"+", "-", "*", "/", "^"}

    def __init__(self):
        self.errors = []
        self.node_count = 0
        self.number_count = 0
        self.operator_count = 0

    def _add_error(self, message, node=None):
        if node is None:
            position = 0
            line = 1
            column = 1
        else:
            position = getattr(node, "position", 0)
            line = getattr(node, "line", 1)
            column = getattr(node, "column", 1)

        self.errors.append(
            SemanticError(
                message=message,
                position=position,
                line=line,
                column=column,
            )
        )

    def _is_valid_number(self, value):
        try:
            number = Decimal(str(value))
            return number.is_finite()

        except (InvalidOperation, ValueError, TypeError):
            return False

    def _analyze_node(self, node):

        self.node_count += 1

        # NUMBER NODE
        if isinstance(node, NumberNode):
            self.number_count += 1

            if not self._is_valid_number(node.value):
                self._add_error(
                    f"Invalid numeric literal: {node.value!r}.",
                    node,
                )

            return

        # UNARY OPERATION NODE
        if isinstance(node, UnaryOpNode):
            self.operator_count += 1

            if node.operator not in self.UNARY_OPERATORS:
                self._add_error(
                    f"Unsupported unary operator: {node.operator!r}.",
                    node,
                )

            if not isinstance(
                node.operand,
                (NumberNode, UnaryOpNode, BinaryOpNode),
            ):
                self._add_error(
                    "Unary operator has an invalid operand.",
                    node,
                )
                return

            self._analyze_node(node.operand)
            return

        # BINARY OPERATION NODE
        if isinstance(node, BinaryOpNode):
            self.operator_count += 1

            if node.operator not in self.BINARY_OPERATORS:
                self._add_error(
                    f"Unsupported binary operator: {node.operator!r}.",
                    node,
                )

            valid_node_types = (
                NumberNode,
                UnaryOpNode,
                BinaryOpNode,
            )

            if not isinstance(node.left, valid_node_types):
                self._add_error(
                    "Binary operator has an invalid left operand.",
                    node,
                )
            else:
                self._analyze_node(node.left)

            if not isinstance(node.right, valid_node_types):
                self._add_error(
                    "Binary operator has an invalid right operand.",
                    node,
                )
            else:
                self._analyze_node(node.right)

            # Division by zero is intentionally NOT checked here.
            # It is an arithmetic evaluation error and belongs
            # to ExpressionEvaluator.

            return

        # UNSUPPORTED AST NODE
        self._add_error(
            f"Unsupported AST node type: {type(node).__name__}.",
            node if hasattr(node, "position") else None,
        )

    def analyze(self, ast):
        """
        Validate an AST without performing arithmetic evaluation.

        Checks:
            - AST node validity
            - Supported operators
            - Numeric literal validity
            - Operand structure

        Runtime arithmetic errors, such as division by zero,
        are handled by ExpressionEvaluator.
        """

        # Reset internal state so the analyzer can be reused.
        self.errors = []
        self.node_count = 0
        self.number_count = 0
        self.operator_count = 0

        if ast is None:
            self._add_error("Cannot analyze an empty AST.")

        else:
            self._analyze_node(ast)

        return SemanticResult(
            errors=self.errors.copy(),
            node_count=self.node_count,
            number_count=self.number_count,
            operator_count=self.operator_count,
            inferred_type="NUMBER" if not self.errors else None,
        )
