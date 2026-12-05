
"""
Mathematical Expression Analyzer

Module: pipeline.py
Purpose: Integrates all compiler stages into one workflow.
"""

from dataclasses import dataclass, field

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer
from compiler.intermediate_code import IntermediateCodeGenerator
from compiler.optimizer import CodeOptimizer
from compiler.evaluator import ExpressionEvaluator


@dataclass
class PipelineError:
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
class CompilerPipelineResult:
    source: str
    lexical_result: object = None
    parse_result: object = None
    semantic_result: object = None
    code_generation_result: object = None
    optimization_result: object = None
    evaluation_result: object = None
    errors: list = field(default_factory=list)

    @property
    def success(self):
        return (
            not self.errors
            and self.evaluation_result is not None
            and self.evaluation_result.success
        )

    @property
    def value(self):
        if self.evaluation_result is None:
            return None

        return self.evaluation_result.value

    @property
    def formatted_value(self):
        if self.evaluation_result is None:
            return None

        return self.evaluation_result.formatted_value

    @property
    def final_result(self):
        return self.formatted_value

    @staticmethod
    def _serialize_result(stage_result):
        if stage_result is None:
            return None

        serializer = getattr(stage_result, "to_dict", None)

        if callable(serializer):
            return serializer()

        return {
            "success": getattr(stage_result, "success", None),
            "errors": [
                {
                    "message": getattr(error, "message", str(error)),
                    "position": getattr(error, "position", None),
                    "line": getattr(error, "line", None),
                    "column": getattr(error, "column", None),
                }
                for error in getattr(stage_result, "errors", [])
            ],
        }

    def to_dict(self):
        return {
            "source": self.source,
            "success": self.success,
            "final_result": self.final_result,
            "errors": [
                error.to_dict()
                for error in self.errors
            ],
            "stages": {
                "lexer": self._serialize_result(
                    self.lexical_result
                ),
                "parser": self._serialize_result(
                    self.parse_result
                ),
                "semantic": self._serialize_result(
                    self.semantic_result
                ),
                "code_generation": self._serialize_result(
                    self.code_generation_result
                ),
                "optimization": self._serialize_result(
                    self.optimization_result
                ),
                "evaluation": self._serialize_result(
                    self.evaluation_result
                ),
            },
        }

    
    @staticmethod
    def _serialize_result(stage_result):
        if stage_result is None:
            return None

        serializer = getattr(stage_result, "to_dict", None)

        if callable(serializer):
            return serializer()

        return {
            "success": getattr(stage_result, "success", None),
            "errors": [
                {
                    "message": getattr(error, "message", str(error)),
                    "position": getattr(error, "position", None),
                    "line": getattr(error, "line", None),
                    "column": getattr(error, "column", None),
                }
                for error in getattr(stage_result, "errors", [])
            ],
        }


        def to_dict(self):
            return {
                "source": self.source,
                "success": self.success,
                "final_result": self.final_result,
                "errors": [
                    error.to_dict()
                   for error in self.errors
               ],
                "stages": {
                    "lexer": self._serialize_result(
                        self.lexical_result
                    ),
                    "parser": self._serialize_result(
                        self.parse_result
                   ),
                    "semantic": self._serialize_result(
                        self.semantic_result
                   ),
                    "code_generation": self._serialize_result(
                        self.code_generation_result
                    ),
                    "optimization": self._serialize_result(
                        self.optimization_result
                   ),
                    "evaluation": self._serialize_result(
                        self.evaluation_result
                   ),
                },
        }
            
        


class CompilerPipeline:
    """
    Coordinates the complete mathematical expression compiler.

    Workflow:
        Lexer
        -> Parser
        -> Semantic Analyzer
        -> Intermediate Code Generator
        -> Code Optimizer
        -> Expression Evaluator
    """

    def __init__(
        self,
        lexer=None,
        parser=None,
        semantic_analyzer=None,
        code_generator=None,
        optimizer=None,
        evaluator=None,
    ):
        self.lexer = lexer or Lexer()
        self.parser = parser or Parser()
        self.semantic_analyzer = semantic_analyzer or SemanticAnalyzer()
        self.code_generator = (
            code_generator or IntermediateCodeGenerator()
        )
        self.optimizer = optimizer or CodeOptimizer()
        self.evaluator = evaluator or ExpressionEvaluator()

    @staticmethod
    def _make_error(stage, error):
        if isinstance(error, dict):
            return PipelineError(
                stage=stage,
                message=str(error.get("message", error)),
                position=error.get("position"),
                line=error.get("line"),
                column=error.get("column"),
            )

        return PipelineError(
            stage=stage,
            message=str(getattr(error, "message", error)),
            position=getattr(error, "position", None),
            line=getattr(error, "line", None),
            column=getattr(error, "column", None),
        )

    def _collect_errors(self, stage, errors):
        if not errors:
            return

        for error in errors:
            self._current_errors.append(
                self._make_error(stage, error)
            )

    def compile(self, source):
        """
        Compile and evaluate a mathematical expression.

        Returns:
            CompilerPipelineResult
        """

        self._current_errors = []

        result = CompilerPipelineResult(source=source)

        if not isinstance(source, str):
            result.errors.append(
                PipelineError(
                    stage="input",
                    message="Source expression must be a string."
                )
            )
            return result

        if not source.strip():
            result.errors.append(
                PipelineError(
                    stage="input",
                    message="Source expression cannot be empty."
                )
            )
            return result

        # Stage 1: Lexical Analysis
        try:
            result.lexical_result = self.lexer.tokenize(source)

            self._collect_errors(
                "lexer",
                result.lexical_result.errors
            )

            if not result.lexical_result.success:
                result.errors = self._current_errors.copy()
                return result

        except Exception as error:
            result.errors.append(
                self._make_error("lexer", error)
            )
            return result

        # Stage 2: Syntax Analysis
        try:
            result.parse_result = self.parser.parse(
                result.lexical_result.tokens
            )

            self._collect_errors(
                "parser",
                result.parse_result.errors
            )

            if not result.parse_result.success:
                result.errors = self._current_errors.copy()
                return result

        except Exception as error:
            result.errors.append(
                self._make_error("parser", error)
            )
            return result

        ast = result.parse_result.ast

        # Stage 3: Semantic Analysis
        try:
            result.semantic_result = (
                self.semantic_analyzer.analyze(ast)
            )

            self._collect_errors(
                "semantic",
                result.semantic_result.errors
            )

            if not result.semantic_result.success:
                result.errors = self._current_errors.copy()
                return result

        except Exception as error:
            result.errors.append(
                self._make_error("semantic", error)
            )
            return result

        # Stage 4: Intermediate Code Generation
        try:
            result.code_generation_result = (
                self.code_generator.generate(ast)
            )

            self._collect_errors(
                "code_generation",
                result.code_generation_result.errors
            )

            if not result.code_generation_result.success:
                result.errors = self._current_errors.copy()
                return result

        except Exception as error:
            result.errors.append(
                self._make_error("code_generation", error)
            )
            return result

        # Stage 5: Code Optimization
        try:
            result.optimization_result = self.optimizer.optimize(
                result.code_generation_result.instructions,
                final_result=result.code_generation_result.final_result,
            )

            self._collect_errors(
                "optimization",
                result.optimization_result.errors
            )

            if not result.optimization_result.success:
                result.errors = self._current_errors.copy()
                return result

        except Exception as error:
            result.errors.append(
                self._make_error("optimization", error)
            )
            return result

        # Stage 6: Expression Evaluation
        try:
            result.evaluation_result = self.evaluator.evaluate(ast)

            self._collect_errors(
                "evaluation",
                result.evaluation_result.errors
            )

            if not result.evaluation_result.success:
                result.errors = self._current_errors.copy()
                return result

        except Exception as error:
            result.errors.append(
                self._make_error("evaluation", error)
            )
            return result

        result.errors = self._current_errors.copy()

        return result

    def analyze(self, source):
        """
        Alias for compile(), useful for analysis-oriented interfaces.
        """
        return self.compile(source)
