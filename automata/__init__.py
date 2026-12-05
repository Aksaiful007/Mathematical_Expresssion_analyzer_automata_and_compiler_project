
"""
Automata Theory package.
"""

from automata.alphabet import Alphabet
from automata.regex_engine import RegexEngine
from automata.nfa import NFA
from automata.dfa import DFA

from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction
from automata.execution_report import AutomataReportBuilder
from automata.engine import AutomataEngine


__all__ = [
    "Alphabet",
    "RegexEngine",
    "NFA",
    "DFA",
    "build_number_nfa",
    "SubsetConstruction",
    "AutomataReportBuilder",
    "AutomataEngine",
]
