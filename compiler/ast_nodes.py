
"""
Mathematical Expression Analyzer

Module: ast_nodes.py
Purpose:
    Define the Abstract Syntax Tree node structures.
"""

from dataclasses import dataclass


@dataclass
class NumberNode:
    value: str
    position: int
    line: int
    column: int

    def to_dict(self):
        return {
            "node_type": "Number",
            "value": self.value,
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class UnaryOpNode:
    operator: str
    operand: object
    position: int
    line: int
    column: int

    def to_dict(self):
        return {
            "node_type": "UnaryOperation",
            "operator": self.operator,
            "operand": self.operand.to_dict(),
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class BinaryOpNode:
    left: object
    operator: str
    right: object
    position: int
    line: int
    column: int

    def to_dict(self):
        return {
            "node_type": "BinaryOperation",
            "operator": self.operator,
            "left": self.left.to_dict(),
            "right": self.right.to_dict(),
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }
