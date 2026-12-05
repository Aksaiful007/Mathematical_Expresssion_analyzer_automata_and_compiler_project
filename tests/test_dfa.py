
"""
Tests for the Deterministic Finite Automaton.
"""

import unittest

from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction


class TestDFA(unittest.TestCase):

    def setUp(self):

        nfa = build_number_nfa()

        converter = SubsetConstruction(nfa)

        self.dfa = converter.convert()

    def test_initial_state(self):

        self.assertEqual(
            self.dfa.start_state,
            "A"
        )

    def test_accept_integer(self):

        result = self.dfa.recognize("123")

        self.assertTrue(result.accepted)

    def test_accept_decimal(self):

        result = self.dfa.recognize("123.45")

        self.assertTrue(result.accepted)

    def test_reject_invalid_decimal(self):

        result = self.dfa.recognize("12.")

        self.assertFalse(result.accepted)

    def test_reject_multiple_decimal_points(self):

        result = self.dfa.recognize("5..6")

        self.assertFalse(result.accepted)

    def test_reject_invalid_characters(self):

        result = self.dfa.recognize("12AB")

        self.assertFalse(result.accepted)

    def test_deterministic_transition(self):

        next_state = self.dfa.get_transition(
            self.dfa.start_state,
            "DIGIT"
        )

        self.assertIsInstance(
            next_state,
            str
        )

    def test_complete_transition_table(self):

        for state in self.dfa.states:

            for symbol in self.dfa.alphabet:

                self.assertIn(
                    (state, symbol),
                    self.dfa.transitions
                )

    def test_transition_history(self):

        result = self.dfa.recognize("123")

        self.assertEqual(
            len(result.transition_history),
            3
        )

        for step in result.transition_history:

            self.assertIsInstance(
                step.next_state,
                str
            )

    def test_whitespace_rejected(self):

        result = self.dfa.recognize("12 3")

        self.assertFalse(result.accepted)

    def test_invalid_input_type(self):

        with self.assertRaises(TypeError):

            self.dfa.recognize(123)


if __name__ == "__main__":
    unittest.main()
