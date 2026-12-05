
"""
Mathematical Expression Analyzer

Module: intermediate_code.py
Purpose: Generate Three-Address Code (TAC) from an AST.
"""

from dataclasses import dataclass

from compiler.ast_nodes import (
    NumberNode,
    UnaryOpNode,
    BinaryOpNode,
)


@dataclass(frozen=True)
class ThreeAddressInstruction:
    result: str
    operator: str
    operand1: str
    operand2: str = None

    def to_dict(self):
        return {
            "result": self.result,
            "operator": self.operator,
            "operand1": self.operand1,
            "operand2": self.operand2,
        }

    def format(self):
        if self.operand2 is None:
            return (
                f"{self.result} = "
                f"{self.operator}{self.operand1}"
            )

        return (
            f"{self.result} = "
            f"{self.operand1} "
            f"{self.operator} "
            f"{self.operand2}"
        )


@dataclass(frozen=True)
class CodeGenerationError:
    message: str
    position: int
    line: int
    column: int
    node_type: str

    def to_dict(self):
        return {
            "message": self.message,
            "position": self.position,
            "line": self.line,
            "column": self.column,
            "node_type": self.node_type,
        }


@dataclass
class IntermediateCodeResult:
    ast: object
    instructions: list
    final_result: str
    errors: list

    @property
    def success(self):
        return len(self.errors) == 0

    @property
    def instruction_count(self):
        return len(self.instructions)

    def get_code(self):
        return "\n".join(
            instruction.format()
            for instruction in self.instructions
        )

    def to_dict(self):
        return {
            "success": self.success,
            "instruction_count": self.instruction_count,
            "final_result": self.final_result,
            "instructions": [
                instruction.to_dict()
                for instruction in self.instructions
            ],
            "formatted_code": self.get_code(),
            "errors": [
                error.to_dict()
                for error in self.errors
            ],
        }


class _CodeGenerationFailure(Exception):
    """Internal exception used to stop invalid code generation."""


class IntermediateCodeGenerator:
    """
    Converts an AST into Three-Address Code.

    Supported operators:
        Unary: +, -
        Binary: +, -, *, /, ^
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
        self.instructions = []
        self.errors = []
        self.temp_counter = 0

    def _new_temp(self):
        self.temp_counter += 1
        return f"t{self.temp_counter}"

    def _add_error(self, message, node):
        self.errors.append(
            CodeGenerationError(
                message=message,
                position=getattr(node, "position", 0),
                line=getattr(node, "line", 1),
                column=getattr(node, "column", 1),
                node_type=type(node).__name__,
            )
        )

    def _fail(self, message, node):
        self._add_error(message, node)
        raise _CodeGenerationFailure(message)
    

    def _subtree_instruction_count(self, node):
        """
        Count the operations required to generate a subtree.

        This helps determine which independent subtree should
        be generated first.
        """

        if isinstance(node, NumberNode):
            return 0

        if isinstance(node, UnaryOpNode):
            return (
                1
                + self._subtree_instruction_count(node.operand)
            )

        if isinstance(node, BinaryOpNode):
            return (
                1
                + self._subtree_instruction_count(node.left)
                + self._subtree_instruction_count(node.right)
            )

        return 0

    
    def _generate_node(self, node):
        if isinstance(node, NumberNode):
            if not isinstance(node.value, str) or not node.value:
                self._fail(
                    "Invalid numeric literal in AST.",
                    node,
                )

            return node.value

        if isinstance(node, UnaryOpNode):
            if node.operator not in self.UNARY_OPERATORS:
                self._fail(
                    f"Unsupported unary operator: {node.operator}",
                    node,
                )

            if not isinstance(
                node.operand,
                (NumberNode, UnaryOpNode, BinaryOpNode),
            ):
                self._fail(
                    "Unary operator has an invalid operand.",
                    node,
                )

            operand = self._generate_node(node.operand)
            result = self._new_temp()

            self.instructions.append(
                ThreeAddressInstruction(
                    result=result,
                    operator=node.operator,
                    operand1=operand,
                )
            )

            return result

        if isinstance(node, BinaryOpNode):
            if node.operator not in self.BINARY_OPERATORS:
                self._fail(
                    f"Unsupported binary operator: {node.operator}",
                    node,
                )

            valid_nodes = (
                NumberNode,
                UnaryOpNode,
                BinaryOpNode,
            )

            if not isinstance(node.left, valid_nodes):
                self._fail(
                    "Binary operator has an invalid left operand.",
                    node,
                )

            if not isinstance(node.right, valid_nodes):
                self._fail(
                    "Binary operator has an invalid right operand.",
                    node,
                )

            left_count = self._subtree_instruction_count(node.left)
            right_count = self._subtree_instruction_count(node.right)

            # Generate the more complex independent subtree first.
            # If both sides require the same number of instructions,
            # generate the right subtree first.
            if right_count >= left_count and right_count > 0:
                right_result = self._generate_node(node.right)
                left_result = self._generate_node(node.left)
            else:
                left_result = self._generate_node(node.left)
                right_result = self._generate_node(node.right)

            result = self._new_temp()

            self.instructions.append(
                ThreeAddressInstruction(
                    result=result,
                    operator=node.operator,
                    operand1=left_result,
                    operand2=right_result,
                )
            )

            return result

        self._fail(
            f"Unsupported AST node: {type(node).__name__}",
            node,
        )

    def generate(self, ast):
        """
        Generate Three-Address Code from an AST.

        Each call resets the temporary counter and previous
        instructions so the generator can be reused safely.
        """

        self.instructions = []
        self.errors = []
        self.temp_counter = 0

        if ast is None:
            self.errors.append(
                CodeGenerationError(
                    message="No syntax tree was provided.",
                    position=0,
                    line=1,
                    column=1,
                    node_type="NoneType",
                )
            )

            return IntermediateCodeResult(
                ast=None,
                instructions=[],
                final_result=None,
                errors=self.errors.copy(),
            )

        try:
            final_result = self._generate_node(ast)

            return IntermediateCodeResult(
                ast=ast,
                instructions=self.instructions.copy(),
                final_result=final_result,
                errors=[],
            )

        except _CodeGenerationFailure:
            return IntermediateCodeResult(
                ast=ast,
                instructions=[],
                final_result=None,
                errors=self.errors.copy(),
            )
