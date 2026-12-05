
"""
Mathematical Expression Analyzer

Module: evaluator.py
Purpose: Evaluates an Abstract Syntax Tree using Decimal arithmetic.
"""

from dataclasses import dataclass
from decimal import (
    Decimal,
    DecimalException,
    InvalidOperation,
    localcontext,
)


from compiler.ast_nodes import (
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


DECIMAL_PRECISION = 28
MAX_INTEGER_EXPONENT = 10000


@dataclass
class EvaluationError:
    message: str
    position: int = None
    line: int = None
    column: int = None

    def to_dict(self):
        return {
            "message": self.message,
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class EvaluationResult:
    ast: object
    value: Decimal = None
    errors: list = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []

    @property
    def success(self):
        return self.value is not None and not self.errors

    @property
    def formatted_value(self):
        if self.value is None:
            return None

        formatted = format(self.value, "f")

        if "." in formatted:
            formatted = formatted.rstrip("0").rstrip(".")

        if formatted in ("", "-0"):
            formatted = "0"

        return formatted

    def to_dict(self):
        return {
            "success": self.success,
            "value": str(self.value) if self.value is not None else None,
            "formatted_value": self.formatted_value,
            "errors": [error.to_dict() for error in self.errors],
        }


class ExpressionEvaluator:
    """
    Recursively evaluates the project's AST.

    Supported operators:
        Unary: +, -
        Binary: +, -, *, /, ^
    """

    def __init__(self):
        self.errors = []

    def _add_error(self, message, node=None):
        self.errors.append(
            EvaluationError(
                message=message,
                position=getattr(node, "position", None),
                line=getattr(node, "line", None),
                column=getattr(node, "column", None),
            )
        )

    def _evaluate_number(self, node):
        try:
            value = Decimal(node.value)

            if not value.is_finite():
                raise InvalidOperation

            return value

        except (DecimalException, TypeError, ValueError):
            self._add_error(
                f"Invalid numeric value: {node.value}",
                node
            )
            return None

    def _evaluate_unary(self, node):
        operand = self._evaluate_node(node.operand)

        if operand is None:
            return None

        if node.operator == "+":
            return +operand

        if node.operator == "-":
            return -operand

        self._add_error(
            f"Unsupported unary operator: {node.operator}",
            node
        )
        return None

    def _evaluate_power(self, base, exponent, node):
        if base == 0 and exponent == 0:
            self._add_error(
                "Zero raised to the power of zero is undefined.",
                node
            )
            return None

        if base == 0 and exponent < 0:
            self._add_error(
                "Zero cannot be raised to a negative power.",
                node
            )
            return None

        if exponent == exponent.to_integral_value():
            integer_exponent = int(exponent)

            if abs(integer_exponent) > MAX_INTEGER_EXPONENT:
                self._add_error(
                    "Integer exponent exceeds the supported limit.",
                    node
                )
                return None

        elif base < 0:
            self._add_error(
                "A negative base cannot have a fractional exponent "
                "in this evaluator.",
                node
            )
            return None

        return base ** exponent

    def _evaluate_binary(self, node):
        left = self._evaluate_node(node.left)

        if left is None:
            return None

        right = self._evaluate_node(node.right)

        if right is None:
            return None

        operator = node.operator

        if operator == "+":
            return left + right

        if operator == "-":
            return left - right

        if operator == "*":
            return left * right

        if operator == "/":
            if right == 0:
                self._add_error(
                    "Division by zero is not allowed.",
                    node
                )
                return None

            return left / right

        if operator == "^":
            return self._evaluate_power(left, right, node)

        self._add_error(
            f"Unsupported binary operator: {operator}",
            node
        )
        return None

    def _evaluate_node(self, node):
        if isinstance(node, NumberNode):
            return self._evaluate_number(node)

        if isinstance(node, UnaryOpNode):
            return self._evaluate_unary(node)

        if isinstance(node, BinaryOpNode):
            return self._evaluate_binary(node)

        self._add_error(
            f"Unsupported AST node: {type(node).__name__}",
            node
        )
        return None

    def evaluate(self, ast):
        """
        Evaluate an AST and return an EvaluationResult.

        The evaluator can be reused for multiple expressions.
        """

        self.errors = []

        if ast is None:
            self._add_error("Cannot evaluate an empty AST.")
            return EvaluationResult(
                ast=None,
                value=None,
                errors=self.errors.copy()
            )

        try:
            with localcontext() as context:
                context.prec = DECIMAL_PRECISION

                value = self._evaluate_node(ast)

                if value is not None and not value.is_finite():
                    self._add_error(
                        "The expression produced a non-finite result."
                    )
                    value = None

                return EvaluationResult(
                    ast=ast,
                    value=value,
                    errors=self.errors.copy()
                )

        except (
            DecimalException,
            ArithmeticError,
            ValueError,
            OverflowError,
        ) as error:
            self._add_error(
                f"Arithmetic evaluation failed: {error}"
            )

            return EvaluationResult(
                ast=ast,
                value=None,
                errors=self.errors.copy()
            )
