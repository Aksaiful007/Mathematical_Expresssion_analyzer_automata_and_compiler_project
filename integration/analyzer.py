
"""
Mathematical Expression Analyzer

Module: analyzer.py
Purpose: Integrates Automata Theory with Compiler Design.
"""

from dataclasses import dataclass, field

from automata.engine import AutomataEngine

from compiler.lexer import Lexer
from compiler.pipeline import CompilerPipeline
from compiler.token_types import TokenType


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class AutomataTokenResult:
    lexeme: str
    position: int
    accepted: bool
    nfa_accepted: bool
    dfa_accepted: bool
    equivalent: bool
    report: str = ""

    def to_dict(self):
        return {
            "lexeme": self.lexeme,
            "position": self.position,
            "accepted": self.accepted,
            "nfa_accepted": self.nfa_accepted,
            "dfa_accepted": self.dfa_accepted,
            "equivalent": self.equivalent,
            "report": self.report,
        }


@dataclass
class IntegrationError:
    stage: str
    message: str
    position: int = None
    line: int = None
    column: int = None

    def to_dict(self):
        return {
            "stage": self.stage,
            "message": self.message,
            "position": self.position,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class IntegratedAnalysisResult:
    source: str
    automata_results: list = field(default_factory=list)
    compiler_result: object = None
    errors: list = field(default_factory=list)

    @property
    def automata_accepted(self):
        return (
            bool(self.automata_results)
            and all(item.accepted for item in self.automata_results)
        )

    @property
    def automata_equivalent(self):
        return (
            bool(self.automata_results)
            and all(item.equivalent for item in self.automata_results)
        )

    @property
    def compiler_success(self):
        return (
            self.compiler_result is not None
            and self.compiler_result.success
        )

    @property
    def success(self):
        return (
            not self.errors
            and self.compiler_success
            and self.automata_accepted
            and self.automata_equivalent
        )

    @property
    def final_result(self):
        if self.compiler_result is None:
            return None

        return self.compiler_result.formatted_value

    def to_dict(self):
        return {
            "source": self.source,
            "success": self.success,
            "automata": {
                "accepted": self.automata_accepted,
                "equivalent": self.automata_equivalent,
                "numeric_token_count": len(self.automata_results),
                "tokens": [
                    item.to_dict()
                    for item in self.automata_results
                ],
            },
            "compiler": (
                self.compiler_result.to_dict()
                if self.compiler_result is not None
                else None
            ),
            "final_result": self.final_result,
            "errors": [
                error.to_dict()
                for error in self.errors
            ],
        }


# ============================================================
# INTEGRATED ANALYZER
# ============================================================

class IntegratedAnalyzer:
    """
    Unified Automata Theory and Compiler Design analyzer.

    Workflow:
        1. Lexical tokenization
        2. Numeric token recognition using Automata
        3. NFA/DFA equivalence verification
        4. Complete compiler pipeline
        5. Unified result generation
    """

    def __init__(
        self,
        automata_engine=None,
        lexer=None,
        compiler_pipeline=None,
    ):
        self.automata_engine = (
            automata_engine if automata_engine is not None
            else AutomataEngine()
        )

        self.lexer = (
            lexer if lexer is not None
            else Lexer()
        )

        self.compiler_pipeline = (
            compiler_pipeline if compiler_pipeline is not None
            else CompilerPipeline(lexer=self.lexer)
        )

    # --------------------------------------------------------
    # GENERAL HELPERS
    # --------------------------------------------------------

    @staticmethod
    def _read_field(source, name, default=None):
        """Read one field from a dictionary or an object."""

        if source is None:
            return default

        if isinstance(source, dict):
            return source.get(name, default)

        return getattr(source, name, default)

    @classmethod
    def _make_error(cls, stage, error, node=None):
        """Convert different error representations into IntegrationError."""

        if isinstance(error, dict):
            message = error.get("message", str(error))
            error_stage = error.get("stage", stage)

            position = error.get("position")
            line = error.get("line")
            column = error.get("column")

        else:
            message = getattr(error, "message", str(error))
            error_stage = getattr(error, "stage", stage)

            position = getattr(error, "position", None)
            line = getattr(error, "line", None)
            column = getattr(error, "column", None)

        # Use the supplied token/node location when the error
        # itself does not provide location information.
        if node is not None:
            if position is None:
                position = getattr(node, "position", None)

            if line is None:
                line = getattr(node, "line", None)

            if column is None:
                column = getattr(node, "column", None)

        return IntegrationError(
            stage=str(error_stage),
            message=str(message),
            position=position,
            line=line,
            column=column,
        )

    @staticmethod
    def _read_accepted(result):
        """Extract the accepted flag from a result dictionary or object."""

        if isinstance(result, bool):
            return result

        if isinstance(result, dict):
            for key in ("accepted", "success", "is_accepted"):
                if key in result:
                    return bool(result[key])

            return False

        if result is None:
            return False

        for attribute in ("accepted", "success", "is_accepted"):
            if hasattr(result, attribute):
                return bool(getattr(result, attribute))

        return False

    # --------------------------------------------------------
    # AUTOMATA VALIDATION
    # --------------------------------------------------------

    def _validate_numeric_token(self, token):
        """
        Validate one numeric token using the Automata Engine.

        Expected AutomataEngine result structure:

        {
            "accepted": True,
            "recognizers": {
                "regex": {"accepted": True},
                "nfa": {"accepted": True, ...},
                "dfa": {"accepted": True, ...}
            },
            "equivalence": {
                "equivalent": True,
                ...
            },
            "consistency": {
                "all_recognizers_agree": True,
                ...
            }
        }
        """

        analysis = self.automata_engine.analyze(token.lexeme)

        if not isinstance(analysis, dict):
            raise TypeError(
                "AutomataEngine.analyze() must return a dictionary."
            )

        # Read the actual nested recognizer results.
        recognizers = analysis.get("recognizers", {})

        if not isinstance(recognizers, dict):
            raise TypeError(
                "Automata analysis must contain a recognizers dictionary."
            )

        nfa_result = recognizers.get("nfa")
        dfa_result = recognizers.get("dfa")

        nfa_accepted = self._read_accepted(nfa_result)
        dfa_accepted = self._read_accepted(dfa_result)

        # The engine's overall acceptance result.
        engine_accepted = self._read_accepted(
            analysis.get("accepted")
        )

        # Read the actual equivalence report.
        equivalence_report = analysis.get("equivalence", {})

        if isinstance(equivalence_report, dict):
            equivalent = bool(
                equivalence_report.get("equivalent", False)
            )
        else:
            equivalent = bool(
                getattr(equivalence_report, "equivalent", False)
            )

        # Read the consistency report as an additional safeguard.
        consistency_report = analysis.get("consistency", {})

        if isinstance(consistency_report, dict):
            consistent = consistency_report.get(
                "all_recognizers_agree",
                None
            )
        else:
            consistent = getattr(
                consistency_report,
                "all_recognizers_agree",
                None
            )

        # Both NFA and DFA must accept, and the engine must
        # not report rejection.
        accepted = (
            nfa_accepted
            and dfa_accepted
            and engine_accepted
        )

        # NFA and DFA must agree. If the engine supplies its
        # consistency result, that must also be true.
        equivalent = (
            equivalent
            and nfa_accepted == dfa_accepted
            and consistent is not False
        )

        # Generate the detailed automata report.
        report = self.automata_engine.format_analysis_report(
            token.lexeme
        )

        return AutomataTokenResult(
            lexeme=token.lexeme,
            position=token.position,
            accepted=accepted,
            nfa_accepted=nfa_accepted,
            dfa_accepted=dfa_accepted,
            equivalent=equivalent,
            report=str(report),
        )

    # --------------------------------------------------------
    # MAIN ANALYSIS WORKFLOW
    # --------------------------------------------------------

    def analyze(self, source):
        """Analyze a complete mathematical expression."""

        result = IntegratedAnalysisResult(source=source)

        # ----------------------------------------------------
        # INPUT VALIDATION
        # ----------------------------------------------------

        if not isinstance(source, str):
            result.errors.append(
                self._make_error(
                    "input",
                    "Source expression must be a string."
                )
            )
            return result

        if not source.strip():
            result.errors.append(
                self._make_error(
                    "input",
                    "Source expression cannot be empty."
                )
            )
            return result

        # ----------------------------------------------------
        # STAGE 1: LEXICAL ANALYSIS
        # ----------------------------------------------------

        try:
            lexical_result = self.lexer.tokenize(source)

        except Exception as error:
            result.errors.append(
                self._make_error("lexer", error)
            )
            return result

        # ----------------------------------------------------
        # STAGE 2: AUTOMATA VALIDATION
        # ----------------------------------------------------

        if lexical_result.success:

            for token in lexical_result.tokens:

                if token.token_type != TokenType.NUMBER:
                    continue

                try:
                    token_result = self._validate_numeric_token(token)

                    result.automata_results.append(token_result)

                    if not token_result.accepted:
                        result.errors.append(
                            self._make_error(
                                "automata",
                                (
                                    "Numeric token rejected: "
                                    f"{token.lexeme}"
                                ),
                                token
                            )
                        )

                    if not token_result.equivalent:
                        result.errors.append(
                            self._make_error(
                                "automata",
                                (
                                    "NFA and DFA recognition results "
                                    "do not agree for: "
                                    f"{token.lexeme}"
                                ),
                                token
                            )
                        )

                except Exception as error:
                    result.errors.append(
                        self._make_error(
                            "automata",
                            error,
                            token
                        )
                    )

        # ----------------------------------------------------
        # STAGE 3: COMPLETE COMPILER PIPELINE
        # ----------------------------------------------------

        try:
            result.compiler_result = (
                self.compiler_pipeline.compile(source)
            )

            compiler_errors = getattr(
                result.compiler_result,
                "errors",
                []
            )

            for error in compiler_errors:
                result.errors.append(
                    self._make_error(
                        "compiler",
                        error
                    )
                )

        except Exception as error:
            result.errors.append(
                self._make_error("compiler", error)
            )

        return result

    # --------------------------------------------------------
    # ADDITIONAL METHODS
    # --------------------------------------------------------

    def get_automata_info(self):
        return self.automata_engine.get_automata_info()

    def analyze_and_report(self, source):
        """Return the complete integrated analysis as a dictionary."""

        return self.analyze(source).to_dict()
