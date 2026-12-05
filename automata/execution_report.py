
"""
Mathematical Expression Analyzer

Module: execution_report.py
Purpose:
    Build structured and human-readable reports
    from NFA and DFA recognition results.
"""

import json


class AutomataReportBuilder:
    """
    Converts automata execution results into report data
    suitable for terminal output and future GUI display.
    """

    @staticmethod
    def _normalize_states(states):
        """
        Convert a state or collection of states into
        a consistently ordered list of strings.
        """

        if states is None:
            return None

        if isinstance(states, (set, frozenset, list, tuple)):
            return sorted(str(state) for state in states)

        return [str(states)]

    @staticmethod
    def _format_states(states):
        """
        Format states for readable text reports.
        """

        normalized = AutomataReportBuilder._normalize_states(states)

        if normalized is None:
            return "—"

        if len(normalized) == 1:
            return normalized[0]

        return "{" + ", ".join(normalized) + "}"

    @classmethod
    def build_recognition_report(cls, result):
        """
        Build structured report data from a RecognitionResult.
        """

        if not hasattr(result, "transition_history"):
            raise TypeError(
                "Expected an automata RecognitionResult."
            )

        transition_trace = []

        for step in result.transition_history:
            transition_trace.append({
                "position": step.position,
                "display_position": step.position + 1,
                "symbol": step.symbol,
                "symbol_class": step.symbol_class,
                "current_states": cls._normalize_states(
                    step.current_state
                ),
                "next_states": cls._normalize_states(
                    step.next_state
                ),
                "accepted_transition": step.accepted_transition,
            })

        return {
            "input": result.input_string,
            "automata_type": result.automata_type,
            "accepted": result.accepted,
            "initial_states": cls._normalize_states(
                result.initial_state
            ),
            "final_states": cls._normalize_states(
                result.final_state
            ),
            "accepting_states": cls._normalize_states(
                result.accepting_states
            ),
            "total_steps": len(result.transition_history),
            "rejection_reason": result.rejection_reason,
            "transition_trace": transition_trace,
        }

    @classmethod
    def format_recognition_report(cls, result):
        """
        Generate a readable text report.
        """

        report = cls.build_recognition_report(result)

        status = "ACCEPTED" if report["accepted"] else "REJECTED"

        lines = [
            "=" * 55,
            f"{report['automata_type']} EXECUTION REPORT",
            "=" * 55,
            f"Input: {report['input']}",
            f"Result: {status}",
            f"Initial State: {cls._format_states(result.initial_state)}",
            f"Final State: {cls._format_states(result.final_state)}",
            (
                "Accepting States: "
                f"{cls._format_states(result.accepting_states)}"
            ),
            f"Total Transitions: {report['total_steps']}",
            "",
            "TRANSITION HISTORY",
            "-" * 55,
        ]

        if not report["transition_trace"]:
            lines.append("No transitions were performed.")

        for step in report["transition_trace"]:
            current = cls._format_states(step["current_states"])
            next_state = cls._format_states(step["next_states"])

            transition_status = (
                "VALID" if step["accepted_transition"] else "INVALID"
            )

            lines.append(
                f"Step {step['display_position']}: "
                f"'{step['symbol']}' "
                f"[{step['symbol_class']}] | "
                f"{current} -> {next_state} | "
                f"{transition_status}"
            )

        if report["rejection_reason"]:
            lines.extend([
                "",
                f"Rejection Reason: {report['rejection_reason']}"
            ])

        lines.append("=" * 55)

        return "\n".join(lines)

    @classmethod
    def to_json(cls, result):
        """
        Export a recognition report as formatted JSON.
        """

        report = cls.build_recognition_report(result)

        return json.dumps(
            report,
            indent=4,
            ensure_ascii=False
        )

    @classmethod
    def build_equivalence_report(cls, nfa_result, dfa_result):
        """
        Compare the acceptance results of an NFA and DFA
        processing the same input.
        """

        if nfa_result.input_string != dfa_result.input_string:
            raise ValueError(
                "NFA and DFA must process the same input."
            )

        equivalent = (
            nfa_result.accepted == dfa_result.accepted
        )

        return {
            "input": nfa_result.input_string,
            "nfa_accepted": nfa_result.accepted,
            "dfa_accepted": dfa_result.accepted,
            "equivalent": equivalent,
            "status": (
                "EQUIVALENT" if equivalent else "NOT EQUIVALENT"
            ),
            "explanation": (
                "Both automata produced the same acceptance result."
                if equivalent
                else
                "The automata produced different acceptance results."
            ),
        }
