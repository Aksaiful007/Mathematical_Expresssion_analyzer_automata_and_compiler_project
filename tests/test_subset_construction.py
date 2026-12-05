
"""
Tests for NFA-to-DFA subset construction.
"""

import unittest

from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction


class TestSubsetConstruction(unittest.TestCase):

    def setUp(self):

        self.nfa = build_number_nfa()

        self.converter = SubsetConstruction(
            self.nfa
        )

        self.dfa = self.converter.convert()

    def test_dfa_initial_state(self):

        self.assertEqual(
            self.dfa.start_state,
            "A"
        )

    def test_initial_subset(self):

        self.assertEqual(
            self.dfa.state_subsets["A"],
            frozenset({"q0"})
        )

    def test_integer_subset(self):

        self.assertEqual(
            self.dfa.state_subsets["B"],
            frozenset({"q1", "q2"})
        )

    def test_dead_state_exists(self):

        self.assertEqual(
            self.dfa.state_subsets["C"],
            frozenset()
        )

    def test_accepting_states(self):

        self.assertEqual(
            self.dfa.accepting_states,
            {"B", "E"}
        )

    def test_decimal_state(self):

        self.assertEqual(
            self.dfa.state_subsets["D"],
            frozenset({"q3"})
        )

    def test_fraction_state(self):

        self.assertEqual(
            self.dfa.state_subsets["E"],
            frozenset({"q4"})
        )

    def test_dead_state_loops(self):

        for symbol in self.dfa.alphabet:

            self.assertEqual(
                self.dfa.get_transition("C", symbol),
                "C"
            )

    def test_conversion_report(self):

        report = self.converter.get_conversion_report()

        self.assertEqual(
            len(report),
            5
        )

        self.assertEqual(
            report[0]["dfa_state"],
            "A"
        )

    def test_transition_table(self):

        table = self.dfa.get_transition_table()

        self.assertEqual(
            table["A"]["DIGIT"],
            "B"
        )

        self.assertEqual(
            table["A"]["DECIMAL_POINT"],
            "C"
        )

        self.assertEqual(
            table["B"]["DIGIT"],
            "B"
        )

        self.assertEqual(
            table["B"]["DECIMAL_POINT"],
            "D"
        )

        self.assertEqual(
            table["D"]["DIGIT"],
            "E"
        )


if __name__ == "__main__":
    unittest.main()
