
"""
Mathematical Expression Analyzer

Module: optimizer.py
Purpose: Optimize Three-Address Code using safe compiler optimizations.
"""

from dataclasses import dataclass
from decimal import (
    Decimal,
    InvalidOperation,
    DivisionByZero,
    DecimalException,
    localcontext,
)

from compiler.intermediate_code import ThreeAddressInstruction


@dataclass(frozen=True)
class OptimizationError:
    message: str
    instruction_index: int

    def to_dict(self):
        return {
            "message": self.message,
            "instruction_index": self.instruction_index,
        }


@dataclass
class OptimizationResult:
    instructions: list
    final_result: str
    errors: list
    original_instruction_count: int

    @property
    def success(self):
        return len(self.errors) == 0

    @property
    def optimized_instruction_count(self):
        return len(self.instructions)
    @property
    def instruction_count(self):
        """Number of instructions remaining after optimization."""
        return len(self.instructions)
    @property
    def instructions_removed(self):
        return (
            self.original_instruction_count
            - self.optimized_instruction_count
        )

    def get_code(self):
        return "\n".join(
            instruction.format()
            for instruction in self.instructions
        )

    def to_dict(self):
        return {
            "success": self.success,
            "original_instruction_count": (
                self.original_instruction_count
            ),
            "optimized_instruction_count": (
                self.optimized_instruction_count
            ),
            "instructions_removed": self.instructions_removed,
            "final_result": self.final_result,
            "optimized_code": self.get_code(),
            "instructions": [
                instruction.to_dict()
                for instruction in self.instructions
            ],
            "errors": [
                error.to_dict()
                for error in self.errors
            ],
        }


class CodeOptimizer:
    """
    Optimizes Three-Address Code.

    Supported optimizations:
        - Constant folding
        - Constant propagation
        - Algebraic simplification
        - Temporary elimination

    Unsafe or unsupported arithmetic operations are preserved
    rather than evaluated during optimization.
    """

    UNARY_OPERATORS = {"+", "-"}

    BINARY_OPERATORS = {
        "+",
        "-",
        "*",
        "/",
        "^",
    }

    def __init__(self):
        self.constants = {}
        self.aliases = {}
        self.optimized_instructions = []
        self.errors = []

    # --------------------------------------------------
    # Utility methods
    # --------------------------------------------------

    @staticmethod
    def _is_number(value):
        if not isinstance(value, str) or not value:
            return False

        try:
            number = Decimal(value)
            return number.is_finite()

        except (InvalidOperation, ValueError, TypeError):
            return False

    @staticmethod
    def _format_decimal(value):
        if value == 0:
            return "0"

        formatted = format(value, "f")

        if "." in formatted:
            formatted = formatted.rstrip("0").rstrip(".")

        return formatted

    def _resolve(self, operand):
        """
        Resolve temporary aliases and known constants.
        """

        visited = set()

        while operand in self.aliases:
            if operand in visited:
                break

            visited.add(operand)
            operand = self.aliases[operand]

        if operand in self.constants:
            return self.constants[operand]

        return operand

    def _add_error(self, message, index):
        self.errors.append(
            OptimizationError(
                message=message,
                instruction_index=index,
            )
        )

    # --------------------------------------------------
    # Arithmetic operations
    # --------------------------------------------------

    def _calculate_unary(self, operator, operand):
        value = Decimal(operand)

        if operator == "+":
            return value

        if operator == "-":
            return -value

        raise ValueError(
            f"Unsupported unary operator: {operator}"
        )

    def _calculate_binary(self, operator, left, right):
        left_value = Decimal(left)
        right_value = Decimal(right)

        if operator == "+":
            return left_value + right_value

        if operator == "-":
            return left_value - right_value

        if operator == "*":
            return left_value * right_value

        if operator == "/":
            if right_value == 0:
                raise DivisionByZero

            return left_value / right_value

        if operator == "^":
            # Only integer powers are folded.
            # Fractional powers may require approximation.
            if right_value != right_value.to_integral_value():
                raise ValueError(
                    "Non-integer exponent is not folded."
                )

            exponent = int(right_value)

            if abs(exponent) > 10000:
                raise ValueError(
                    "Exponent is too large for constant folding."
                )

            if left_value == 0 and exponent < 0:
                raise DivisionByZero

            return left_value ** exponent

        raise ValueError(
            f"Unsupported binary operator: {operator}"
        )

    # --------------------------------------------------
    # Instruction management
    # --------------------------------------------------

    def _append_instruction(
        self,
        result,
        operator,
        operand1,
        operand2=None,
    ):
        instruction = ThreeAddressInstruction(
            result=result,
            operator=operator,
            operand1=operand1,
            operand2=operand2,
        )

        self.optimized_instructions.append(instruction)

    # --------------------------------------------------
    # Unary instruction optimization
    # --------------------------------------------------

    def _optimize_unary(self, result, operator, operand, index):
        if operator not in self.UNARY_OPERATORS:
            self._add_error(
                f"Unsupported unary operator: {operator}",
                index,
            )
            return

        if self._is_number(operand):
            try:
                with localcontext() as context:
                    context.prec = 28

                    value = self._calculate_unary(
                        operator,
                        operand,
                    )

                if value.is_finite():
                    self.constants[result] = (
                        self._format_decimal(value)
                    )
                    return

            except (DecimalException, ValueError):
                pass

        # Unary plus does not change the operand.
        if operator == "+":
            self.aliases[result] = operand
            return

        # Preserve unary minus when its operand is unknown.
        self._append_instruction(
            result,
            operator,
            operand,
        )

    # --------------------------------------------------
    # Binary instruction optimization
    # --------------------------------------------------

    def _optimize_binary(
        self,
        result,
        operator,
        left,
        right,
        index,
    ):
        if operator not in self.BINARY_OPERATORS:
            self._add_error(
                f"Unsupported binary operator: {operator}",
                index,
            )
            return

        left_is_number = self._is_number(left)
        right_is_number = self._is_number(right)

        # --------------------------------------------------
        # 1. Constant folding
        # --------------------------------------------------

        if left_is_number and right_is_number:

            # Do not assign a meaning to 0 ^ 0.
            zero_to_zero = (
                operator == "^"
                and Decimal(left) == 0
                and Decimal(right) == 0
            )

            if not zero_to_zero:
                try:
                    with localcontext() as context:
                        context.prec = 28

                        value = self._calculate_binary(
                            operator,
                            left,
                            right,
                        )

                    if value.is_finite():
                        self.constants[result] = (
                            self._format_decimal(value)
                        )
                        return

                except (
                    DecimalException,
                    InvalidOperation,
                    DivisionByZero,
                    ZeroDivisionError,
                    OverflowError,
                    ValueError,
                ):
                    # Keep unsafe operations as instructions.
                    pass

        # --------------------------------------------------
        # 2. Algebraic simplification
        # --------------------------------------------------

        if operator == "+":

            # x + 0 = x
            if right_is_number and Decimal(right) == 0:
                self.aliases[result] = left
                return

            # 0 + x = x
            if left_is_number and Decimal(left) == 0:
                self.aliases[result] = right
                return

        elif operator == "-":

            # x - 0 = x
            if right_is_number and Decimal(right) == 0:
                self.aliases[result] = left
                return

        elif operator == "*":

            # x * 1 = x
            if right_is_number and Decimal(right) == 1:
                self.aliases[result] = left
                return

            # 1 * x = x
            if left_is_number and Decimal(left) == 1:
                self.aliases[result] = right
                return

        elif operator == "/":

            # x / 1 = x
            if right_is_number and Decimal(right) == 1:
                self.aliases[result] = left
                return

        elif operator == "^":

            # x ^ 1 = x
            if right_is_number and Decimal(right) == 1:
                self.aliases[result] = left
                return

            # x ^ 0 is only simplified when x is a known,
            # nonzero numeric constant. The constant-folding
            # stage already handles that case.
            #
            # Unknown x and 0 ^ 0 are preserved.

        # --------------------------------------------------
        # 3. Preserve the instruction if it cannot be
        #    safely simplified.
        # --------------------------------------------------

        self._append_instruction(
            result,
            operator,
            left,
            right,
        )

    # --------------------------------------------------
    # Main instruction optimizer
    # --------------------------------------------------

    def _optimize_instruction(self, instruction, index):

        if not isinstance(
            instruction,
            ThreeAddressInstruction,
        ):
            self._add_error(
                "Invalid instruction object.",
                index,
            )
            return

        result = instruction.result
        operator = instruction.operator
        operand1 = instruction.operand1
        operand2 = instruction.operand2

        # Validate result variable.
        if not isinstance(result, str) or not result:
            self._add_error(
                "Invalid result variable.",
                index,
            )
            return

        # Validate first operand.
        if not isinstance(operand1, str) or not operand1:
            self._add_error(
                "Invalid first operand.",
                index,
            )
            return

        # Validate second operand if present.
        if operand2 is not None:
            if not isinstance(operand2, str) or not operand2:
                self._add_error(
                    "Invalid second operand.",
                    index,
                )
                return

        # Resolve known constants and aliases.
        operand1 = self._resolve(operand1)

        if operand2 is not None:
            operand2 = self._resolve(operand2)

        # Unary instruction.
        if operand2 is None:
            self._optimize_unary(
                result,
                operator,
                operand1,
                index,
            )
            return

        # Binary instruction.
        self._optimize_binary(
            result,
            operator,
            operand1,
            operand2,
            index,
        )

    # --------------------------------------------------
    # Public optimization method
    # --------------------------------------------------

    def optimize(self, instructions, final_result=None):
        """
        Optimize a list of ThreeAddressInstruction objects.

        The method resets its internal state on every call,
        allowing the optimizer to be reused safely.

        Parameters:
            instructions:
                List of ThreeAddressInstruction objects.

            final_result:
                Final temporary variable or numeric value.

        Returns:
            OptimizationResult
        """

        # Reset optimizer state.
        self.constants = {}
        self.aliases = {}
        self.optimized_instructions = []
        self.errors = []

        if not isinstance(instructions, list):
            raise TypeError(
                "Optimizer input must be an instruction list."
            )

        if final_result is not None:
            if not isinstance(final_result, str) or not final_result:
                raise TypeError(
                        "Final result must be a non-empty string or None."
                   )

        original_count = len(instructions)

        # Optimize instructions in execution order.
        for index, instruction in enumerate(instructions):
            self._optimize_instruction(
                instruction,
                index,
            )

        # Do not return partially optimized code on errors.
        if self.errors:
            return OptimizationResult(
                instructions=[],
                final_result=None,
                errors=self.errors.copy(),
                original_instruction_count=original_count,
            )

        # Resolve the final result.
        if final_result is not None:

            if not isinstance(final_result, str) or not final_result:
                self._add_error(
                    "Invalid final result reference.",
                    original_count,
                )

                return OptimizationResult(
                    instructions=[],
                    final_result=None,
                    errors=self.errors.copy(),
                    original_instruction_count=original_count,
                )

            final_result = self._resolve(final_result)

        return OptimizationResult(
            instructions=self.optimized_instructions.copy(),
            final_result=final_result,
            errors=[],
            original_instruction_count=original_count,
        )
