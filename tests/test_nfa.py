
import unittest

from automata.number_nfa import build_number_nfa


class TestNumberNFA(unittest.TestCase):

    def setUp(self):

        self.nfa = build_number_nfa()

    def test_nfa_initial_state(self):

        self.assertEqual(
            self.nfa.start_state,
            "q0"
        )

    def test_nfa_accepting_states(self):

        self.assertEqual(
            self.nfa.accepting_states,
            {"q1", "q2", "q4"}
        )

    def test_nondeterministic_transition(self):

        destinations = self.nfa.get_transitions(
            "q0",
            "DIGIT"
        )

        self.assertEqual(
            destinations,
            {"q1", "q2"}
        )

    def test_accept_integers(self):

        values = [
            "0",
            "1",
            "123",
            "999999",
        ]

        for value in values:

            with self.subTest(value=value):

                result = self.nfa.recognize(value)

                self.assertTrue(result.accepted)

    def test_accept_decimals(self):

        values = [
            "0.1",
            "12.5",
            "45.67",
            "1000.001",
        ]

        for value in values:

            with self.subTest(value=value):

                result = self.nfa.recognize(value)

                self.assertTrue(result.accepted)

    def test_reject_invalid_numbers(self):

        values = [
            "",
            ".25",
            "12.",
            "12AB",
            "5..6",
            "1 2",
            "abc",
        ]

        for value in values:

            with self.subTest(value=value):

                result = self.nfa.recognize(value)

                self.assertFalse(result.accepted)

    def test_transition_history(self):

        result = self.nfa.recognize("123")

        self.assertEqual(
            len(result.transition_history),
            3
        )

    def test_rejection_reason(self):

        result = self.nfa.recognize("12.")

        self.assertFalse(result.accepted)

        self.assertIsNotNone(
            result.rejection_reason
        )

    def test_invalid_input_type(self):

        with self.assertRaises(TypeError):

            self.nfa.recognize(123)


if __name__ == "__main__":
    unittest.main()
