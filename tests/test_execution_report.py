
"""
Tests for the Automata Execution Reporting Module.
"""

import json
import unittest

from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction
from automata.execution_report import AutomataReportBuilder


class TestAutomataReportBuilder(unittest.TestCase):

    def setUp(self):
        self.nfa = build_number_nfa()

        converter = SubsetConstruction(self.nfa)
        self.dfa = converter.convert()

        self.nfa_result = self.nfa.recognize("123.45")
        self.dfa_result = self.dfa.recognize("123.45")

    def test_build_nfa_recognition_report(self):
        report = AutomataReportBuilder.build_recognition_report(
            self.nfa_result
        )

        self.assertEqual(report["automata_type"], "NFA")
        self.assertTrue(report["accepted"])
        self.assertEqual(report["input"], "123.45")

    def test_build_dfa_recognition_report(self):
        report = AutomataReportBuilder.build_recognition_report(
            self.dfa_result
        )

        self.assertEqual(report["automata_type"], "DFA")
        self.assertTrue(report["accepted"])
        self.assertEqual(report["final_states"], ["E"])

    def test_transition_trace_length(self):
        report = AutomataReportBuilder.build_recognition_report(
            self.dfa_result
        )

        self.assertEqual(report["total_steps"], 6)
        self.assertEqual(len(report["transition_trace"]), 6)

    def test_transition_positions(self):
        report = AutomataReportBuilder.build_recognition_report(
            self.dfa_result
        )

        positions = [
            step["display_position"]
            for step in report["transition_trace"]
        ]

        self.assertEqual(positions, [1, 2, 3, 4, 5, 6])

    def test_transition_states_are_normalized(self):
        report = AutomataReportBuilder.build_recognition_report(
            self.nfa_result
        )

        first_step = report["transition_trace"][0]

        self.assertEqual(first_step["current_states"], ["q0"])
        self.assertEqual(first_step["next_states"], ["q1", "q2"])

    def test_format_recognition_report(self):
        text_report = (
            AutomataReportBuilder.format_recognition_report(
                self.dfa_result
            )
        )

        self.assertIn("DFA EXECUTION REPORT", text_report)
        self.assertIn("ACCEPTED", text_report)
        self.assertIn("123.45", text_report)
        self.assertIn("TRANSITION HISTORY", text_report)

    def test_json_export(self):
        json_report = AutomataReportBuilder.to_json(
            self.dfa_result
        )

        parsed = json.loads(json_report)

        self.assertEqual(parsed["automata_type"], "DFA")
        self.assertTrue(parsed["accepted"])
        self.assertEqual(parsed["total_steps"], 6)

    def test_equivalence_report(self):
        report = AutomataReportBuilder.build_equivalence_report(
            self.nfa_result,
            self.dfa_result
        )

        self.assertTrue(report["equivalent"])
        self.assertEqual(report["status"], "EQUIVALENT")
        self.assertTrue(report["nfa_accepted"])
        self.assertTrue(report["dfa_accepted"])

    def test_equivalence_report_detects_difference(self):
        nfa_result = self.nfa.recognize("12.")
        dfa_result = self.dfa.recognize("12.")

        report = AutomataReportBuilder.build_equivalence_report(
            nfa_result,
            dfa_result
        )

        self.assertTrue(report["equivalent"])
        self.assertFalse(report["nfa_accepted"])
        self.assertFalse(report["dfa_accepted"])

    def test_equivalence_requires_same_input(self):
        nfa_result = self.nfa.recognize("123")
        dfa_result = self.dfa.recognize("456")

        with self.assertRaises(ValueError):
            AutomataReportBuilder.build_equivalence_report(
                nfa_result,
                dfa_result
            )

    def test_invalid_report_input(self):
        with self.assertRaises(TypeError):
            AutomataReportBuilder.build_recognition_report(
                "not a recognition result"
            )


if __name__ == "__main__":
    unittest.main()
