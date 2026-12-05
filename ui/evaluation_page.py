
"""
Mathematical Expression Analyzer

Module: evaluation_page.py
Purpose: Provides a GUI workspace for evaluating mathematical
expressions through the complete compiler pipeline.
"""

import json
import customtkinter as ctk

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer
from compiler.intermediate_code import IntermediateCodeGenerator
from compiler.optimizer import CodeOptimizer
from compiler.evaluator import ExpressionEvaluator
from core.history_manager import HistoryManager


class EvaluationPage(ctk.CTkFrame):

    BG = "#0B1220"
    PANEL = "#111C2E"
    PANEL_ALT = "#162338"
    BORDER = "#263750"
    TEXT = "#E6EDF7"
    MUTED = "#91A3BB"
    BLUE = "#3B82F6"
    CYAN = "#22D3EE"
    GREEN = "#22C55E"
    RED = "#F87171"
    YELLOW = "#FBBF24"

    def __init__(self, master, **kwargs):

        super().__init__(
            master,
            fg_color=self.BG,
            **kwargs
        )

        self.last_result = None
        self.history_manager = HistoryManager()

        self._build_ui()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_input_section()
        self._build_results_section()

    def _build_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=28,
            pady=(24, 12)
        )

        ctk.CTkLabel(
            header,
            text="Expression Evaluation",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=self.TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Execute mathematical expressions using the "
                "compiler pipeline and Decimal arithmetic."
            ),
            font=ctk.CTkFont(size=12),
            text_color=self.MUTED
        ).pack(anchor="w", pady=(5, 0))

    def _build_input_section(self):

        panel = ctk.CTkFrame(
            self,
            fg_color=self.PANEL,
            corner_radius=14,
            border_width=1,
            border_color=self.BORDER
        )

        panel.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=28,
            pady=10
        )

        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel,
            text="MATHEMATICAL EXPRESSION",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.MUTED
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(16, 8)
        )

        self.expression_entry = ctk.CTkEntry(
            panel,
            height=43,
            font=ctk.CTkFont(size=15),
            placeholder_text="Enter an expression, e.g. (10 + 5) * (8 - 3)",
            fg_color=self.PANEL_ALT,
            border_color=self.BORDER,
            text_color=self.TEXT
        )

        self.expression_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 12)
        )

        self.expression_entry.insert(
            0,
            "(10 + 5) * (8 - 3)"
        )

        self.expression_entry.bind(
            "<Return>",
            lambda event: self.run_evaluation()
        )

        button_row = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        button_row.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 16)
        )

        ctk.CTkButton(
            button_row,
            text="▶  Evaluate Expression",
            height=36,
            width=175,
            fg_color=self.BLUE,
            hover_color="#2563EB",
            command=self.run_evaluation
        ).pack(side="left")

        ctk.CTkButton(
            button_row,
            text="Load Example",
            height=36,
            width=115,
            fg_color=self.PANEL_ALT,
            hover_color="#243650",
            text_color=self.TEXT,
            command=self.load_example
        ).pack(side="left", padx=(10, 0))

        ctk.CTkButton(
            button_row,
            text="Clear",
            height=36,
            width=75,
            fg_color="transparent",
            border_width=1,
            border_color=self.BORDER,
            hover_color=self.PANEL_ALT,
            text_color=self.MUTED,
            command=self.clear_workspace
        ).pack(side="left", padx=(10, 0))

        self.status_label = ctk.CTkLabel(
            button_row,
            text="Ready",
            font=ctk.CTkFont(size=11),
            text_color=self.MUTED
        )

        self.status_label.pack(side="right")

    def _build_results_section(self):

        results = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        results.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=28,
            pady=(8, 24)
        )

        results.grid_columnconfigure(0, weight=1)
        results.grid_rowconfigure(1, weight=1)

        self._build_result_summary(results)

        self.tabs = ctk.CTkTabview(
            results,
            fg_color=self.PANEL,
            segmented_button_fg_color=self.PANEL_ALT,
            segmented_button_selected_color=self.BLUE,
            segmented_button_selected_hover_color="#2563EB",
            text_color=self.TEXT
        )

        self.tabs.grid(
            row=1,
            column=0,
            sticky="nsew",
            pady=(14, 0)
        )

        for tab_name in (
            "Evaluation",
            "Compiler Pipeline",
            "Runtime Diagnostics",
            "AST Structure",
            "About Evaluation"
        ):
            self.tabs.add(tab_name)

        self._build_evaluation_tab()
        self._build_pipeline_tab()
        self._build_diagnostics_tab()
        self._build_ast_tab()
        self._build_about_tab()

    def _build_result_summary(self, parent):

        summary = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        summary.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        summary.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        self.result_value = self._create_metric(
            summary, 0, "FINAL RESULT", "—"
        )

        self.result_status = self._create_metric(
            summary, 1, "EXECUTION STATUS", "Waiting"
        )

        self.result_precision = self._create_metric(
            summary, 2, "DECIMAL PRECISION", "28 digits"
        )

    def _create_metric(self, parent, column, heading, initial):

        card = ctk.CTkFrame(
            parent,
            fg_color=self.PANEL,
            corner_radius=12,
            border_width=1,
            border_color=self.BORDER
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=(0 if column == 0 else 8, 8),
            pady=4
        )

        ctk.CTkLabel(
            card,
            text=heading,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=self.MUTED
        ).pack(
            anchor="w",
            padx=14,
            pady=(12, 3)
        )

        value_label = ctk.CTkLabel(
            card,
            text=initial,
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color=self.TEXT
        )

        value_label.pack(
            anchor="w",
            padx=14,
            pady=(0, 12)
        )

        return value_label

    # ---------------------------------------------------------
    # RESULT TABS
    # ---------------------------------------------------------

    def _create_output(self, parent):

        output = ctk.CTkTextbox(
            parent,
            fg_color=self.PANEL_ALT,
            text_color=self.TEXT,
            border_width=1,
            border_color=self.BORDER,
            corner_radius=10,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            wrap="word"
        )

        output.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        output.configure(state="disabled")

        return output

    def _set_output(self, widget, content):

        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", str(content))
        widget.configure(state="disabled")

    def _build_evaluation_tab(self):

        tab = self.tabs.tab("Evaluation")

        self.evaluation_output = self._create_output(tab)

        self._set_output(
            self.evaluation_output,
            "Enter a mathematical expression and click Evaluate Expression."
        )

    def _build_pipeline_tab(self):

        tab = self.tabs.tab("Compiler Pipeline")

        self.pipeline_output = self._create_output(tab)

        self._set_output(
            self.pipeline_output,
            "Compiler pipeline information will appear here."
        )

    def _build_diagnostics_tab(self):

        tab = self.tabs.tab("Runtime Diagnostics")

        self.diagnostics_output = self._create_output(tab)

        self._set_output(
            self.diagnostics_output,
            "Runtime diagnostics will appear here."
        )

    def _build_ast_tab(self):

        tab = self.tabs.tab("AST Structure")

        self.ast_output = self._create_output(tab)

        self._set_output(
            self.ast_output,
            "The Abstract Syntax Tree will appear here."
        )

    def _build_about_tab(self):

        tab = self.tabs.tab("About Evaluation")

        information = """
EVALUATION ENGINE
=================

The Evaluation Workspace executes the expression represented
by the Abstract Syntax Tree.

COMPILER PIPELINE
-----------------

1. Lexical Analysis
   Converts the source expression into tokens.

2. Syntax Analysis
   Parses tokens and constructs an Abstract Syntax Tree.

3. Semantic Analysis
   Validates AST structure and supported operations.

4. Intermediate Code Generation
   Produces Three-Address Code instructions.

5. Code Optimization
   Applies constant folding, propagation, and algebraic
   simplification where safe.

6. Expression Evaluation
   Evaluates the AST using Python's Decimal arithmetic.

NUMERICAL PRECISION
-------------------

The evaluator uses Decimal arithmetic with a precision of
28 significant digits.

RUNTIME VALIDATION
------------------

The evaluator detects:

- Division by zero
- Zero raised to the power of zero
- Zero raised to a negative power
- Excessively large integer exponents
- Negative bases with fractional exponents
- Invalid or non-finite numerical results

IMPORTANT ARCHITECTURAL DETAIL
------------------------------

The optimizer processes intermediate code, while the
ExpressionEvaluator evaluates the AST directly.

The final numerical result therefore comes from the original
validated AST, not from executing optimized TAC.
"""

        label = ctk.CTkLabel(
            tab,
            text=information,
            justify="left",
            anchor="nw",
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            text_color=self.TEXT
        )

        label.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=18
        )

    # ---------------------------------------------------------
    # HISTORY RECORDING
    # ---------------------------------------------------------

    def _record_history(
        self,
        expression,
        success,
        final_result=None,
        errors=None
    ):

        try:

            error_records = [
                {"message": str(error)}
                for error in (errors or [])
            ]

            self.history_manager.add_record(
                expression=expression,
                result={
                    "success": bool(success),
                    "final_result": (
                        str(final_result)
                        if final_result is not None
                        else None
                    )
                },
                status="SUCCESS" if success else "FAILED",
                errors=error_records,
                metadata={
                    "source": "Evaluation",
                    "workspace": "Expression Evaluation"
                }
            )

        except Exception as error:

            print(
                f"Evaluation history recording error: {error}"
            )

    # ---------------------------------------------------------
    # COMPILER PIPELINE
    # ---------------------------------------------------------

    @staticmethod
    def _error_messages(errors):

        messages = []

        for error in errors or []:

            if hasattr(error, "message"):

                message = error.message

                line = getattr(error, "line", None)
                column = getattr(error, "column", None)

                if line is not None and column is not None:
                    message += (
                        f" (line {line}, column {column})"
                    )

                messages.append(message)

            elif isinstance(error, dict):

                messages.append(
                    error.get("message", str(error))
                )

            else:

                messages.append(str(error))

        return messages

    def run_evaluation(self):

        expression = self.expression_entry.get().strip()

        if not expression:

            self.status_label.configure(
                text="Enter an expression",
                text_color=self.YELLOW
            )

            return

        self._reset_result_summary()

        pipeline_lines = []
        diagnostics = []

        # Prevent duplicate records for one evaluation attempt.
        history_recorded = False

        try:

            # -------------------------------------------------
            # 1. LEXICAL ANALYSIS
            # -------------------------------------------------

            lexer = Lexer()
            lexer_result = lexer.tokenize(expression)

            pipeline_lines.append(
                "STAGE 1 — LEXICAL ANALYSIS"
            )

            pipeline_lines.append(
                f"Token count: {lexer_result.token_count}"
            )

            if not lexer_result.success:

                diagnostics.extend(
                    self._error_messages(
                        getattr(lexer_result, "errors", [])
                    )
                )

                raise ValueError(
                    "Lexical analysis failed."
                )

            pipeline_lines.append("Status: SUCCESS")

            # -------------------------------------------------
            # 2. SYNTAX ANALYSIS
            # -------------------------------------------------

            parser = Parser()

            parser_result = parser.parse(
                lexer_result.tokens
            )

            pipeline_lines.extend([
                "",
                "STAGE 2 — SYNTAX ANALYSIS",
                f"Status: {'SUCCESS' if parser_result.success else 'FAILED'}"
            ])

            if not parser_result.success:

                diagnostics.extend(
                    self._error_messages(
                        parser_result.errors
                    )
                )

                raise ValueError(
                    "Syntax analysis failed."
                )

            ast = parser_result.ast

            # -------------------------------------------------
            # 3. SEMANTIC ANALYSIS
            # -------------------------------------------------

            semantic_analyzer = SemanticAnalyzer()

            semantic_result = semantic_analyzer.analyze(ast)

            pipeline_lines.extend([
                "",
                "STAGE 3 — SEMANTIC ANALYSIS",
                f"Status: {'SUCCESS' if semantic_result.success else 'FAILED'}",
                f"AST nodes: {semantic_result.node_count}",
                f"Number nodes: {semantic_result.number_count}",
                f"Operator nodes: {semantic_result.operator_count}",
                f"Inferred type: {semantic_result.inferred_type}"
            ])

            if not semantic_result.success:

                diagnostics.extend(
                    self._error_messages(
                        semantic_result.errors
                    )
                )

                raise ValueError(
                    "Semantic analysis failed."
                )

            # -------------------------------------------------
            # 4. INTERMEDIATE CODE GENERATION
            # -------------------------------------------------

            generator = IntermediateCodeGenerator()

            code_result = generator.generate(ast)

            pipeline_lines.extend([
                "",
                "STAGE 4 — INTERMEDIATE CODE GENERATION",
                f"Status: {'SUCCESS' if code_result.success else 'FAILED'}",
                f"Instruction count: {code_result.instruction_count}",
                "",
                "Generated Three-Address Code:",
                code_result.get_code() or "(No instructions required)",
                f"Final reference: {code_result.final_result}"
            ])

            if not code_result.success:

                diagnostics.extend(
                    self._error_messages(
                        code_result.errors
                    )
                )

                raise ValueError(
                    "Intermediate code generation failed."
                )

            # -------------------------------------------------
            # 5. OPTIMIZATION
            # -------------------------------------------------

            optimizer = CodeOptimizer()

            optimization_result = optimizer.optimize(
                code_result.instructions,
                code_result.final_result
            )

            pipeline_lines.extend([
                "",
                "STAGE 5 — CODE OPTIMIZATION",
                f"Status: {'SUCCESS' if optimization_result.success else 'FAILED'}",
                f"Original instructions: {optimization_result.original_instruction_count}",
                f"Optimized instructions: {optimization_result.optimized_instruction_count}",
                f"Instructions removed: {optimization_result.instructions_removed}",
                "",
                "Optimized Three-Address Code:",
                optimization_result.get_code() or "(No instructions required)",
                f"Final reference: {optimization_result.final_result}"
            ])

            if not optimization_result.success:

                diagnostics.extend(
                    self._error_messages(
                        optimization_result.errors
                    )
                )

                raise ValueError(
                    "Code optimization failed."
                )

            # -------------------------------------------------
            # 6. AST EVALUATION
            # -------------------------------------------------

            evaluator = ExpressionEvaluator()

            evaluation_result = evaluator.evaluate(ast)

            pipeline_lines.extend([
                "",
                "STAGE 6 — EXPRESSION EVALUATION",
                f"Status: {'SUCCESS' if evaluation_result.success else 'FAILED'}",
                "Evaluation source: Validated Abstract Syntax Tree",
                "Arithmetic type: Decimal",
                "Decimal precision: 28"
            ])

            # -------------------------------------------------
            # RUNTIME FAILURE
            # -------------------------------------------------

            if not evaluation_result.success:

                diagnostics.extend(
                    self._error_messages(
                        evaluation_result.errors
                    )
                )

                self._set_output(
                    self.ast_output,
                    json.dumps(
                        ast.to_dict(),
                        indent=4
                    )
                )

                self._set_output(
                    self.pipeline_output,
                    "\n".join(pipeline_lines)
                )

                self._set_output(
                    self.diagnostics_output,
                    self._format_diagnostics(diagnostics)
                )

                self._set_output(
                    self.evaluation_output,
                    "EVALUATION FAILED\n"
                    "=================\n\n"
                    + self._format_diagnostics(diagnostics)
                )

                self.result_status.configure(
                    text="Failed",
                    text_color=self.RED
                )

                self.status_label.configure(
                    text="Runtime error",
                    text_color=self.RED
                )

                self.last_result = evaluation_result

                # Save the runtime failure exactly once.
                self._record_history(
                    expression=expression,
                    success=False,
                    errors=diagnostics
                )

                history_recorded = True

                self.tabs.set("Runtime Diagnostics")

                return

            # -------------------------------------------------
            # SUCCESSFUL EVALUATION
            # -------------------------------------------------

            formatted = evaluation_result.formatted_value

            pipeline_lines.extend([
                "",
                "FINAL RESULT",
                "============",
                formatted
            ])

            self._set_output(
                self.pipeline_output,
                "\n".join(pipeline_lines)
            )

            self._set_output(
                self.diagnostics_output,
                "No errors detected.\n\n"
                "All six processing stages completed successfully."
            )

            self._set_output(
                self.ast_output,
                json.dumps(
                    ast.to_dict(),
                    indent=4
                )
            )

            self._set_output(
                self.evaluation_output,
                "EVALUATION SUCCESSFUL\n"
                "=====================\n\n"
                f"Expression:\n{expression}\n\n"
                f"Final Result:\n{formatted}\n\n"
                f"Decimal Value:\n{evaluation_result.value}\n\n"
                "Arithmetic Engine:\nDecimal\n\n"
                "Precision:\n28 significant digits"
            )

            self.result_value.configure(
                text=formatted,
                text_color=self.GREEN
            )

            self.result_status.configure(
                text="Successful",
                text_color=self.GREEN
            )

            self.result_precision.configure(
                text="28 digits"
            )

            self.status_label.configure(
                text="Evaluation successful",
                text_color=self.GREEN
            )

            self.last_result = evaluation_result

            # Save successful evaluation.
            self._record_history(
                expression=expression,
                success=True,
                final_result=formatted
            )

            history_recorded = True

            self.tabs.set("Evaluation")

        except Exception as error:

            if str(error) not in diagnostics:
                diagnostics.append(str(error))

            self._set_output(
                self.pipeline_output,
                "\n".join(pipeline_lines)
            )

            self._set_output(
                self.diagnostics_output,
                self._format_diagnostics(diagnostics)
            )

            self._set_output(
                self.evaluation_output,
                "EXECUTION STOPPED\n"
                "=================\n\n"
                + self._format_diagnostics(diagnostics)
            )

            self.result_status.configure(
                text="Failed",
                text_color=self.RED
            )

            self.status_label.configure(
                text="Pipeline error",
                text_color=self.RED
            )

            self.last_result = None

            # Record lexical, syntax, semantic, and other
            # pipeline failures if they were not already saved.
            if not history_recorded:

                self._record_history(
                    expression=expression,
                    success=False,
                    errors=diagnostics
                )

                history_recorded = True

            self.tabs.set("Runtime Diagnostics")

    # ---------------------------------------------------------
    # HELPERS
    # ---------------------------------------------------------

    def _format_diagnostics(self, messages):

        if not messages:
            return "No diagnostic information available."

        return "\n".join(
            f"{index}. {message}"
            for index, message in enumerate(messages, 1)
        )

    def _reset_result_summary(self):

        self.result_value.configure(
            text="—",
            text_color=self.TEXT
        )

        self.result_status.configure(
            text="Processing",
            text_color=self.YELLOW
        )

    def load_example(self):

        examples = [
            "(10 + 5) * (8 - 3)",
            "10 + 20 * 3",
            "2 ^ 3 ^ 2",
            "-5 + 3",
            "10 / 0",
            "0 ^ 0",
            "2 ^ -3",
            "(-4) ^ 0.5"
        ]

        current = self.expression_entry.get().strip()

        try:

            index = examples.index(current)

            next_example = examples[
                (index + 1) % len(examples)
            ]

        except ValueError:

            next_example = examples[0]

        self.expression_entry.delete(0, "end")

        self.expression_entry.insert(
            0,
            next_example
        )

    def clear_workspace(self):

        self.expression_entry.delete(0, "end")

        self._reset_result_summary()

        self.result_status.configure(
            text="Waiting",
            text_color=self.TEXT
        )

        self._set_output(
            self.evaluation_output,
            "Enter a mathematical expression and click Evaluate Expression."
        )

        self._set_output(
            self.pipeline_output,
            "Compiler pipeline information will appear here."
        )

        self._set_output(
            self.diagnostics_output,
            "Runtime diagnostics will appear here."
        )

        self._set_output(
            self.ast_output,
            "The Abstract Syntax Tree will appear here."
        )

        self.status_label.configure(
            text="Ready",
            text_color=self.MUTED
        )

        self.last_result = None

        self.tabs.set("Evaluation")
