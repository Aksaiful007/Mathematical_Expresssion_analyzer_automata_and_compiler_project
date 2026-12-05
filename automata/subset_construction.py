
"""
Mathematical Expression Analyzer

Module: subset_construction.py
Purpose: Convert an NFA into an equivalent DFA
using the Subset Construction Algorithm.
"""

from collections import deque

from automata.dfa import DFA
from automata.nfa import NFA


class SubsetConstruction:

    STATE_LABELS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    def __init__(self, nfa):

        if not isinstance(nfa, NFA):

            raise TypeError(
                "Subset construction requires an NFA instance."
            )

        self.nfa = nfa

        self.state_subsets = {}

        self.subset_labels = {}

        self.dfa_transitions = {}

        self.accepting_states = set()

        self.discovery_order = []

    def _get_state_label(self, subset):

        if subset not in self.subset_labels:

            index = len(self.subset_labels)

            if index >= len(self.STATE_LABELS):

                raise ValueError(
                    "Too many DFA states for the current label scheme."
                )

            label = self.STATE_LABELS[index]

            self.subset_labels[subset] = label

            self.state_subsets[label] = subset

            self.discovery_order.append(label)

        return self.subset_labels[subset]

    def convert(self):

        self.state_subsets = {}

        self.subset_labels = {}

        self.dfa_transitions = {}

        self.accepting_states = set()

        self.discovery_order = []

        # Step 1: Find the epsilon closure of
        # the NFA initial state.

        initial_subset = frozenset(
            self.nfa.epsilon_closure(
                {self.nfa.start_state}
            )
        )

        initial_label = self._get_state_label(
            initial_subset
        )

        pending = deque([
            initial_subset
        ])

        processed = set()

        # Step 2: Process each discovered subset.

        while pending:

            current_subset = pending.popleft()

            if current_subset in processed:
                continue

            processed.add(current_subset)

            current_label = self._get_state_label(
                current_subset
            )

            # Step 3: A DFA state is accepting if
            # its NFA subset contains an accepting state.

            if (
                current_subset
                & self.nfa.accepting_states
            ):

                self.accepting_states.add(
                    current_label
                )

            # Step 4: Calculate transitions for
            # every symbol in the NFA alphabet.
            symbol_order = {
               "DIGIT": 0,
               "DECIMAL_POINT": 1,
           }

            for symbol in sorted(self.nfa.alphabet,
                key=lambda item: symbol_order.get(item, 999)
                ):

                destinations = self.nfa.move(
                    current_subset,
                    symbol
                )

                closure = self.nfa.epsilon_closure(
                    destinations
                )

                next_subset = frozenset(
                    closure
                )

                next_label = self._get_state_label(
                    next_subset
                )

                self.dfa_transitions[
                    (current_label, symbol)
                ] = next_label

                if next_subset not in processed:

                    pending.append(
                        next_subset
                    )

        # Step 5: Build the complete DFA.

        return DFA(
            states=set(self.state_subsets.keys()),
            alphabet=self.nfa.alphabet,
            transitions=self.dfa_transitions,
            start_state=initial_label,
            accepting_states=self.accepting_states,
            state_subsets=self.state_subsets
        )

    def get_conversion_report(self):

        report = []

        for label in self.discovery_order:

            report.append({

                "dfa_state": label,

                "nfa_states": sorted(
                    self.state_subsets[label]
                ),

                "is_accepting": (
                    label in self.accepting_states
                ),

            })

        return report
