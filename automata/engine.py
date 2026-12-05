
"""
Mathematical Expression Analyzer

Module: engine.py
Purpose:
    Integrate the regular expression recognizer,
    NFA, DFA, subset construction, and reporting
    into one central automata analysis engine.
"""

from automata.regex_engine import RegexEngine
from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction
from automata.execution_report import AutomataReportBuilder


class AutomataEngine:
    """
    Central interface for numeric-token recognition
    using Regex, NFA, and DFA.
    """

    def __init__(self):

        # Regular expression recognizer
        self.regex_engine = RegexEngine()

        # Build the NFA
        self.nfa = build_number_nfa()

        # Convert NFA into an equivalent DFA
        self.converter = SubsetConstruction(self.nfa)
        self.dfa = self.converter.convert()

        # Reporting service
        self.report_builder = AutomataReportBuilder

    def analyze(self, input_string):
        """
        Analyze an input using Regex, NFA, and DFA.

        Returns a structured dictionary containing
        recognition results and execution reports.
        """

        if not isinstance(input_string, str):
            raise TypeError("Automata input must be a string.")

        # 1. Regular expression recognition
        regex_accepted = self.regex_engine.recognize(input_string)

        # 2. NFA recognition
        nfa_result = self.nfa.recognize(input_string)

        # 3. DFA recognition
        dfa_result = self.dfa.recognize(input_string)

        # 4. Compare NFA and DFA
        equivalence_report = (
            self.report_builder.build_equivalence_report(
                nfa_result,
                dfa_result
            )
        )

        # 5. Generate execution reports
        nfa_report = (
            self.report_builder.build_recognition_report(
                nfa_result
            )
        )

        dfa_report = (
            self.report_builder.build_recognition_report(
                dfa_result
            )
        )

        # 6. Check whether all three recognizers agree
        all_agree = (
            regex_accepted == nfa_result.accepted
            and nfa_result.accepted == dfa_result.accepted
        )

        return {
            "input": input_string,

            "accepted": dfa_result.accepted,

            "recognizers": {
                "regex": {
                    "accepted": regex_accepted,
                },

                "nfa": {
                    "accepted": nfa_result.accepted,
                    "report": nfa_report,
                },

                "dfa": {
                    "accepted": dfa_result.accepted,
                    "report": dfa_report,
                },
            },

            "equivalence": equivalence_report,

            "consistency": {
                "all_recognizers_agree": all_agree,
                "status": (
                    "CONSISTENT" if all_agree else "INCONSISTENT"
                ),
            },
        }

    def get_automata_info(self):
        """
        Return the automata structure and conversion
        information for future visualization.
        """

        return {
            "nfa": {
                "states": sorted(self.nfa.states),
                "alphabet": sorted(self.nfa.alphabet),
                "start_state": self.nfa.start_state,
                "accepting_states": sorted(
                    self.nfa.accepting_states
                ),
            },

            "dfa": {
                "states": sorted(self.dfa.states),
                "alphabet": sorted(self.dfa.alphabet),
                "start_state": self.dfa.start_state,
                "accepting_states": sorted(
                    self.dfa.accepting_states
                ),
                "transition_table": (
                    self.dfa.get_transition_table()
                ),
            },

            "subset_construction": (
                self.converter.get_conversion_report()
            ),
        }

    def format_analysis_report(self, input_string):
        """
        Produce a concise combined report for an input.
        """

        result = self.analyze(input_string)

        regex_status = (
            "ACCEPTED"
            if result["recognizers"]["regex"]["accepted"]
            else "REJECTED"
        )

        nfa_status = (
            "ACCEPTED"
            if result["recognizers"]["nfa"]["accepted"]
            else "REJECTED"
        )

        dfa_status = (
            "ACCEPTED"
            if result["recognizers"]["dfa"]["accepted"]
            else "REJECTED"
        )

        lines = [
            "=" * 60,
            "AUTOMATA ANALYSIS REPORT",
            "=" * 60,
            f"Input: {result['input']}",
            "",
            "RECOGNITION RESULTS",
            "-" * 60,
            f"Regular Expression: {regex_status}",
            f"NFA:                {nfa_status}",
            f"DFA:                {dfa_status}",
            "",
            "EQUIVALENCE CHECK",
            "-" * 60,
            f"NFA/DFA: {result['equivalence']['status']}",
            "",
            "CONSISTENCY CHECK",
            "-" * 60,
            f"All Recognizers: {result['consistency']['status']}",
            "",
            f"FINAL RESULT: {dfa_status}",
            "=" * 60,
        ]

        return "\n".join(lines)
