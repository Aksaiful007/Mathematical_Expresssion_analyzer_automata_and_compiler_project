
"""
Integration tests for NFA and DFA equivalence.
"""

import unittest

from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction


class TestAutomataEquivalence(unittest.TestCase):

    def setUp(self):

        self.nfa = build_number_nfa()

        converter = SubsetConstruction(
            self.nfa
        )

        self.dfa = converter.convert()

    def test_valid_numbers(self):

        values = [
            "0",
            "1",
            "123",
            "999999",
            "0.1",
            "12.5",
            "45.67",
            "1000.001",
            "00012",
            "123456789.987654321",
        ]

        for value in values:

            with self.subTest(value=value):

                nfa_result = self.nfa.recognize(value)

                dfa_result = self.dfa.recognize(value)

                self.assertTrue(nfa_result.accepted)

                self.assertTrue(dfa_result.accepted)

    def test_invalid_numbers(self):

        values = [
            "",
            ".25",
            "12.",
            "12AB",
            "5..6",
            "1 2",
            "abc",
            "12.3.4",
            "@123",
            "12+3",
        ]

        for value in values:

            with self.subTest(value=value):

                nfa_result = self.nfa.recognize(value)

                dfa_result = self.dfa.recognize(value)

                self.assertFalse(nfa_result.accepted)

                self.assertFalse(dfa_result.accepted)

    def test_nfa_dfa_equivalence(self):

        values = [
            "",
            "0",
            "1",
            "123",
            "12.5",
            ".5",
            "5.",
            "5..6",
            "12AB",
            "100.001",
            "1 2",
            "999999",
            "123456789.123456789",
        ]

        for value in values:

            with self.subTest(value=value):

                nfa_result = self.nfa.recognize(value)

                dfa_result = self.dfa.recognize(value)

                self.assertEqual(
                    nfa_result.accepted,
                    dfa_result.accepted
                )

    def test_dfa_transition_history(self):

        result = self.dfa.recognize("12.5")

        self.assertTrue(result.accepted)

        self.assertEqual(
            len(result.transition_history),
            4
        )

    def test_nfa_and_dfa_types(self):

        self.assertEqual(
            self.nfa.recognize("123").automata_type,
            "NFA"
        )

        self.assertEqual(
            self.dfa.recognize("123").automata_type,
            "DFA"
        )


if __name__ == "__main__":
    unittest.main()
