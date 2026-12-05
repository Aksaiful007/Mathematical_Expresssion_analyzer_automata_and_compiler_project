
"""
Mathematical Expression Analyzer

Module: number_nfa.py
Purpose: Construct the NFA for mathematical number recognition.
"""

from automata.nfa import NFA


def build_number_nfa():

    states = {
        "q0",
        "q1",
        "q2",
        "q3",
        "q4",
    }

    alphabet = {
        "DIGIT",
        "DECIMAL_POINT",
    }

    transitions = {

        # Nondeterministic branching
        ("q0", "DIGIT"): {
            "q1",
            "q2",
        },

        # First branch: integer recognition
        ("q1", "DIGIT"): {
            "q1",
        },

        ("q1", "DECIMAL_POINT"): {
            "q3",
        },

        # Second branch: another integer path
        ("q2", "DIGIT"): {
            "q2",
        },

        ("q2", "DECIMAL_POINT"): {
            "q3",
        },

        # Decimal fraction recognition
        ("q3", "DIGIT"): {
            "q4",
        },

        ("q4", "DIGIT"): {
            "q4",
        },
    }

    start_state = "q0"

    accepting_states = {
        "q1",
        "q2",
        "q4",
    }

    return NFA(
        states=states,
        alphabet=alphabet,
        transitions=transitions,
        start_state=start_state,
        accepting_states=accepting_states
    )
