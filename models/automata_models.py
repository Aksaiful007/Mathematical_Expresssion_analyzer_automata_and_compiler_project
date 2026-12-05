
"""
Mathematical Expression Analyzer

Module: automata_models.py
Purpose: Data models for automata execution and recognition.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AutomataStep:

    position: int

    symbol: str

    symbol_class: str

    current_state: object

    next_state: object

    accepted_transition: bool


@dataclass
class RecognitionResult:

    input_string: str

    accepted: bool

    automata_type: str

    initial_state: object

    final_state: object

    accepting_states: list = field(
        default_factory=list
    )

    transition_history: list = field(
        default_factory=list
    )

    rejection_reason: Optional[str] = None

    def summary(self):

        return {
            "input": self.input_string,
            "accepted": self.accepted,
            "automata_type": self.automata_type,
            "initial_state": self.initial_state,
            "final_state": self.final_state,
            "accepting_states": self.accepting_states,
            "steps": len(self.transition_history),
            "rejection_reason": self.rejection_reason,
        }
