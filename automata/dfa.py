
"""
Mathematical Expression Analyzer

Module: dfa.py
Purpose: Generic Deterministic Finite Automaton.
"""

from models.automata_models import (
    AutomataStep,
    RecognitionResult,
)

from automata.alphabet import Alphabet


class DFA:

    def __init__(
        self,
        states,
        alphabet,
        transitions,
        start_state,
        accepting_states,
        state_subsets=None
    ):

        self.states = set(states)

        self.alphabet = set(alphabet)

        self.transitions = dict(transitions)

        self.start_state = start_state

        self.accepting_states = set(
            accepting_states
        )

        self.state_subsets = (
            state_subsets or {}
        )

        self._validate_automaton()

    def _validate_automaton(self):

        if self.start_state not in self.states:

            raise ValueError(
                "Initial state does not exist."
            )

        if not self.accepting_states.issubset(
            self.states
        ):

            raise ValueError(
                "Invalid accepting state."
            )

        for (state, symbol), destination in (
            self.transitions.items()
        ):

            if state not in self.states:

                raise ValueError(
                    f"Unknown transition state: {state}"
                )

            if symbol not in self.alphabet:

                raise ValueError(
                    f"Unknown alphabet symbol: {symbol}"
                )

            if destination not in self.states:

                raise ValueError(
                    "Transition points to an unknown state."
                )

        # A complete DFA must have exactly one
        # transition for every state-symbol pair.

        for state in self.states:

            for symbol in self.alphabet:

                if (state, symbol) not in self.transitions:

                    raise ValueError(
                        f"Missing transition from "
                        f"{state} on {symbol}."
                    )

    def get_transition(self, state, symbol):

        return self.transitions[
            (state, symbol)
        ]

    def recognize(self, input_string):

        if not isinstance(input_string, str):

            raise TypeError(
                "DFA input must be a string."
            )

        current_state = self.start_state

        history = []

        rejection_reason = None

        for position, symbol in enumerate(
            input_string
        ):

            symbol_class = Alphabet.classify(
                symbol
            )

            if symbol_class not in self.alphabet:

                history.append(
                    AutomataStep(
                        position=position,
                        symbol=symbol,
                        symbol_class=symbol_class,
                        current_state=current_state,
                        next_state=None,
                        accepted_transition=False
                    )
                )

                if symbol_class == Alphabet.WHITESPACE:

                    rejection_reason = (
                        f"Whitespace is not allowed "
                        f"at position {position}."
                    )

                else:

                    rejection_reason = (
                        f"Invalid or unsupported symbol "
                        f"'{symbol}' at position {position}."
                    )

                break

            next_state = self.get_transition(
                current_state,
                symbol_class
            )

            history.append(
                AutomataStep(
                    position=position,
                    symbol=symbol,
                    symbol_class=symbol_class,
                    current_state=current_state,
                    next_state=next_state,
                    accepted_transition=True
                )
            )

            current_state = next_state

        accepted = (
            rejection_reason is None
            and current_state in self.accepting_states
        )

        if not accepted and rejection_reason is None:

            rejection_reason = (
                "Input ended in a non-accepting state."
            )

        return RecognitionResult(
            input_string=input_string,
            accepted=accepted,
            automata_type="DFA",
            initial_state=self.start_state,
            final_state=current_state,
            accepting_states=sorted(
                self.accepting_states
            ),
            transition_history=history,
            rejection_reason=rejection_reason
        )

    def get_transition_table(self):

        table = {}

        for state in sorted(self.states):

            table[state] = {}

            for symbol in sorted(self.alphabet):

                table[state][symbol] = (
                    self.get_transition(
                        state,
                        symbol
                    )
                )

        return table

    def get_state_subset(self, state):

        return self.state_subsets.get(
            state,
            frozenset()
        )
