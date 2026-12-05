
"""
Mathematical Expression Analyzer

Module: nfa.py
Purpose: Generic Nondeterministic Finite Automaton.
"""

from collections import deque

from models.automata_models import (
    AutomataStep,
    RecognitionResult,
)

from automata.alphabet import Alphabet


class NFA:

    EPSILON = "EPSILON"

    def __init__(
        self,
        states,
        alphabet,
        transitions,
        start_state,
        accepting_states
    ):

        self.states = set(states)

        self.alphabet = set(alphabet)

        self.transitions = {}

        self.start_state = start_state

        self.accepting_states = set(
            accepting_states
        )

        for key, destinations in transitions.items():

            state, symbol = key

            self.transitions[key] = set(
                destinations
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

        for (state, symbol), destinations in (
            self.transitions.items()
        ):

            if state not in self.states:
                raise ValueError(
                    f"Unknown transition state: {state}"
                )

            if (
                symbol != self.EPSILON
                and symbol not in self.alphabet
            ):
                raise ValueError(
                    f"Unknown alphabet symbol: {symbol}"
                )

            if not destinations.issubset(
                self.states
            ):
                raise ValueError(
                    "Transition points to an unknown state."
                )

    def get_transitions(self, state, symbol):

        return self.transitions.get(
            (state, symbol),
            set()
        ).copy()

    def epsilon_closure(self, states):

        closure = set(states)

        pending = deque(states)

        while pending:

            current = pending.popleft()

            destinations = self.get_transitions(
                current,
                self.EPSILON
            )

            for destination in destinations:

                if destination not in closure:

                    closure.add(destination)

                    pending.append(destination)

        return closure

    def move(self, states, symbol):

        result = set()

        for state in states:

            result.update(
                self.get_transitions(
                    state,
                    symbol
                )
            )

        return result

    def recognize(self, input_string):

        if not isinstance(input_string, str):
            raise TypeError(
                "NFA input must be a string."
            )

        current_states = self.epsilon_closure(
            {self.start_state}
        )

        history = []

        rejection_reason = None

        for position, symbol in enumerate(
            input_string
        ):

            symbol_class = Alphabet.classify(
                symbol
            )

            

            if symbol_class == Alphabet.INVALID:

                history.append(
                    AutomataStep(
                        position=position,
                        symbol=symbol,
                        symbol_class=symbol_class,
                        current_state=current_states.copy(),
                        next_state=set(),
                        accepted_transition=False
                    )
                )

                rejection_reason = (
                    f"Invalid alphabet symbol "
                    f"'{symbol}' at position {position}."
                )

                current_states = set()

                break

            if symbol_class not in self.alphabet:

                history.append(
                    AutomataStep(
                        position=position,
                        symbol=symbol,
                        symbol_class=symbol_class,
                        current_state=current_states.copy(),
                        next_state=set(),
                        accepted_transition=False
                    )
                )

                rejection_reason = (
                    f"Unsupported symbol class "
                    f"'{symbol_class}'."
                )

                current_states = set()

                break

            next_states = self.epsilon_closure(
                self.move(
                    current_states,
                    symbol_class
                )
            )

            history.append(
                AutomataStep(
                    position=position,
                    symbol=symbol,
                    symbol_class=symbol_class,
                    current_state=current_states.copy(),
                    next_state=next_states.copy(),
                    accepted_transition=bool(next_states)
                )
            )

            current_states = next_states

            if not current_states:

                rejection_reason = (
                    f"No valid transition for "
                    f"'{symbol}' at position {position}."
                )

                break

        accepted = bool(
            current_states
            & self.accepting_states
        )

        if not accepted and rejection_reason is None:

            rejection_reason = (
                "Input ended in a non-accepting state."
            )

        return RecognitionResult(
            input_string=input_string,
            accepted=accepted,
            automata_type="NFA",
            initial_state=self.start_state,
            final_state=current_states,
            accepting_states=sorted(
                self.accepting_states
            ),
            transition_history=history,
            rejection_reason=rejection_reason
        )
