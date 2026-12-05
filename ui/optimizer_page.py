
"""
Mathematical Expression Analyzer

Module: optimizer_page.py
Purpose:
    Interactive Code Optimization workspace.
    Uses the actual Lexer, Parser, SemanticAnalyzer,
    IntermediateCodeGenerator, and CodeOptimizer.
"""

import customtkinter as ctk

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer
from compiler.intermediate_code import IntermediateCodeGenerator
from compiler.optimizer import CodeOptimizer


class OptimizerPage(ctk.CTkScrollableFrame):

    def __init__(self, master, palette=None, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        self.palette = palette or {}

        self.lexer = Lexer()
        self.parser = Parser()
        self.semantic_analyzer = SemanticAnalyzer()
        self.generator = IntermediateCodeGenerator()
        self.optimizer = CodeOptimizer()

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_semantic_result = None
        self.last_code_result = None
        self.last_optimization_result = None

        self._build_interface()

    # =========================================================
    # COLORS
    # =========================================================

    def _color(self, key, fallback):
        value = self.palette.get(key, fallback)

        if isinstance(value, (list, tuple)):
            return value[0]

        return value

    # =========================================================
    # MAIN INTERFACE
    # =========================================================

    def _build_interface(self):

        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_editor()
        self._build_metrics()
        self._build_results()

    def _build_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(24, 12)
        )

        ctk.CTkLabel(
            header,
            text="Code Optimization",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=self._color("text", "#F1F5F9")
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Improve generated Three-Address Code using "
                "constant folding, propagation, and safe "
                "algebraic simplification."
            ),
            font=ctk.CTkFont(size=13),
            text_color=self._color("muted", "#94A3B8")
        ).pack(anchor="w", pady=(5, 0))

    # =========================================================
    # SOURCE EDITOR
    # =========================================================

    def _build_editor(self):

        card = ctk.CTkFrame(
            self,
            corner_radius=14,
            fg_color=self._color("card", "#151F32"),
            border_width=1,
            border_color=self._color("border", "#26364D")
        )
        card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=24,
            pady=10
        )
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="SOURCE EXPRESSION",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self._color("muted", "#94A3B8")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(16, 8)
        )

        self.source_input = ctk.CTkTextbox(
            card,
            height=105,
            corner_radius=10,
            font=ctk.CTkFont(
                family="Consolas",
                size=15
            ),
            fg_color=self._color("input", "#0D1728"),
            text_color=self._color("text", "#F1F5F9"),
            border_width=1,
            border_color=self._color("border", "#26364D")
        )
        self.source_input.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 12)
        )

        self.source_input.insert(
            "1.0",
            "(10 + 5) * (8 - 3)"
        )

        buttons = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        buttons.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 16)
        )

        ctk.CTkButton(
            buttons,
            text="Optimize Expression",
            command=self._optimize_expression,
            height=36,
            corner_radius=8,
            fg_color=self._color("accent", "#2563EB"),
            hover_color=self._color("accent_hover", "#1D4ED8")
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            buttons,
            text="Load Example",
            command=self._load_example,
            height=36,
            corner_radius=8,
            fg_color=self._color("secondary", "#334155"),
            hover_color=self._color("secondary_hover", "#475569")
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            buttons,
            text="Clear",
            command=self._clear,
            height=36,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=self._color("border", "#26364D"),
            text_color=self._color("text", "#F1F5F9"),
            hover_color=self._color("hover", "#26364D")
        ).pack(side="left", padx=8)

    # =========================================================
    # METRICS
    # =========================================================

    def _build_metrics(self):

        container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        container.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=10
        )

        for column in range(4):
            container.grid_columnconfigure(column, weight=1)

        self.metric_values = {}

        metrics = [
            ("original", "ORIGINAL INSTRUCTIONS", "0"),
            ("optimized", "OPTIMIZED INSTRUCTIONS", "0"),
            ("removed", "INSTRUCTIONS REMOVED", "0"),
            ("status", "OPTIMIZATION STATUS", "WAITING"),
        ]

        for column, (key, heading, initial) in enumerate(metrics):

            card = ctk.CTkFrame(
                container,
                corner_radius=12,
                fg_color=self._color("card", "#151F32"),
                border_width=1,
                border_color=self._color("border", "#26364D")
            )
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=5,
                pady=4
            )

            ctk.CTkLabel(
                card,
                text=heading,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self._color("muted", "#94A3B8")
            ).pack(
                anchor="w",
                padx=12,
                pady=(13, 4)
            )

            value = ctk.CTkLabel(
                card,
                text=initial,
                font=ctk.CTkFont(size=19, weight="bold"),
                text_color=self._color("text", "#F1F5F9")
            )
            value.pack(
                anchor="w",
                padx=12,
                pady=(0, 13)
            )

            self.metric_values[key] = value

    # =========================================================
    # RESULTS AREA
    # =========================================================

    def _build_results(self):

        card = ctk.CTkFrame(
            self,
            corner_radius=14,
            fg_color=self._color("card", "#151F32"),
            border_width=1,
            border_color=self._color("border", "#26364D")
        )
        card.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=24,
            pady=(10, 24)
        )
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="OPTIMIZATION RESULTS",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self._color("muted", "#94A3B8")
        ).pack(
            anchor="w",
            padx=18,
            pady=(16, 8)
        )

        self.tabs = ctk.CTkTabview(
            card,
            corner_radius=10,
            fg_color=self._color("input", "#0D1728"),
            segmented_button_selected_color=self._color(
                "accent", "#2563EB"
            )
        )
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 16)
        )

        self.tabs.add("Original TAC")
        self.tabs.add("Optimized TAC")
        self.tabs.add("Comparison")
        self.tabs.add("Optimization Report")
        self.tabs.add("How It Works")

        self._build_original_tab()
        self._build_optimized_tab()
        self._build_comparison_tab()
        self._build_report_tab()
        self._build_explanation_tab()

    # =========================================================
    # TEXT TAB FACTORY
    # =========================================================

    def _create_text_tab(self, tab_name, placeholder):

        tab = self.tabs.tab(tab_name)
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        widget = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        widget.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(widget, placeholder)

        return widget

    # =========================================================
    # ORIGINAL TAC TAB
    # =========================================================

    def _build_original_tab(self):

        self.original_text = self._create_text_tab(
            "Original TAC",
            "Original Three-Address Code will appear here."
        )

    # =========================================================
    # OPTIMIZED TAC TAB
    # =========================================================

    def _build_optimized_tab(self):

        self.optimized_text = self._create_text_tab(
            "Optimized TAC",
            "Optimized Three-Address Code will appear here."
        )

    # =========================================================
    # COMPARISON TAB
    # =========================================================

    def _build_comparison_tab(self):

        self.comparison_text = self._create_text_tab(
            "Comparison",
            "The before-and-after comparison will appear here."
        )

    # =========================================================
    # OPTIMIZATION REPORT TAB
    # =========================================================

    def _build_report_tab(self):

        self.report_text = self._create_text_tab(
            "Optimization Report",
            "Optimization report will appear here."
        )

    # =========================================================
    # EXPLANATION TAB
    # =========================================================

    def _build_explanation_tab(self):

        explanation = """CODE OPTIMIZATION

Code optimization improves intermediate code while
preserving the intended result of the expression.

The optimizer in this application works directly on
Three-Address Code instructions.

1. CONSTANT FOLDING

Calculates operations when both operands are known
numeric constants.

Example:

    t1 = 10 + 5

After constant folding:

    t1 is represented by the constant 15.

The instruction is no longer required.

2. CONSTANT PROPAGATION

Replaces temporary variables with their known values.

Example:

    t1 = 10 + 5
    t2 = t1 * 2

After propagation and folding:

    t2 = 15 * 2

The optimizer can then fold the second operation.

3. ALGEBRAIC SIMPLIFICATION

Uses mathematical identities to remove unnecessary
operations.

Examples:

    x + 0 = x
    0 + x = x
    x - 0 = x
    x * 1 = x
    1 * x = x
    x / 1 = x
    x ^ 1 = x

4. TEMPORARY ELIMINATION

When an instruction becomes unnecessary because its
result can be replaced by a constant or an alias,
the optimizer does not preserve that instruction.

5. SAFE OPTIMIZATION

The optimizer preserves operations that cannot be
safely evaluated during optimization.

Examples include:

    x / 0
    0 ^ 0
    fractional constant exponents

These operations are not blindly evaluated.

OPTIMIZATION PIPELINE

Source Expression
       |
       v
Lexer
       |
       v
Parser
       |
       v
Semantic Analysis
       |
       v
Intermediate Code Generation
       |
       v
Code Optimizer
       |
       v
Optimized Three-Address Code

IMPORTANT

The optimizer processes instructions in execution
order and maintains its constant and alias information.

The final result is resolved after all instructions
have been processed.
"""

        self.explanation_text = self._create_text_tab(
            "How It Works",
            explanation
        )

    # =========================================================
    # OPTIMIZATION PIPELINE
    # =========================================================

    def _optimize_expression(self):

        source = self.source_input.get(
            "1.0",
            "end-1c"
        ).strip()

        self._reset_results()

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_semantic_result = None
        self.last_code_result = None
        self.last_optimization_result = None

        try:
            # Stage 1: Lexical analysis.
            lexer_result = self.lexer.tokenize(source)
            self.last_lexer_result = lexer_result

            if not lexer_result.success:
                self._show_stage_errors(
                    "LEXICAL ANALYSIS FAILED",
                    lexer_result.errors,
                    "Optimization was skipped."
                )
                return

            # Stage 2: Parsing.
            parse_result = self.parser.parse(
                lexer_result.tokens
            )
            self.last_parse_result = parse_result

            if not parse_result.success:
                self._show_stage_errors(
                    "PARSING FAILED",
                    parse_result.errors,
                    "Optimization was skipped because "
                    "no valid AST was generated."
                )
                return

            # Stage 3: Semantic analysis.
            semantic_result = self.semantic_analyzer.analyze(
                parse_result.ast
            )
            self.last_semantic_result = semantic_result

            if not semantic_result.success:
                self._show_semantic_errors(semantic_result)
                return

            # Stage 4: Intermediate code generation.
            code_result = self.generator.generate(
                parse_result.ast
            )
            self.last_code_result = code_result

            if not code_result.success:
                self._show_generation_errors(code_result)
                return

            # Display original TAC.
            self._display_original(code_result)

            # Stage 5: Code optimization.
            optimization_result = self.optimizer.optimize(
                code_result.instructions,
                code_result.final_result
            )
            self.last_optimization_result = optimization_result

            if not optimization_result.success:
                self._show_optimization_errors(
                    optimization_result
                )
                return

            self._update_metrics(
                code_result,
                optimization_result
            )

            self._display_optimized(optimization_result)
            self._display_comparison(
                code_result,
                optimization_result
            )
            self._display_report(
                code_result,
                optimization_result
            )

        except Exception as error:

            self._set_status("FAILED", "#F87171")

            self._set_text(
                self.report_text,
                (
                    "OPTIMIZATION EXECUTION FAILED\n\n"
                    f"{type(error).__name__}: {error}"
                )
            )

    # =========================================================
    # METRICS
    # =========================================================

    def _update_metrics(self, original, optimized):

        self.metric_values["original"].configure(
            text=str(original.instruction_count)
        )

        self.metric_values["optimized"].configure(
            text=str(optimized.optimized_instruction_count)
        )

        self.metric_values["removed"].configure(
            text=str(optimized.instructions_removed)
        )

        self._set_status(
            "SUCCESS" if optimized.success else "FAILED",
            "#22C55E" if optimized.success else "#F87171"
        )

    def _set_status(self, value, color):

        self.metric_values["status"].configure(
            text=value,
            text_color=color
        )

    def _reset_results(self):

        for key in ("original", "optimized", "removed"):
            self.metric_values[key].configure(text="0")

        self._set_status("WAITING", self._color("text", "#F1F5F9"))

        self._set_text(
            self.original_text,
            "Original TAC is not available."
        )

        self._set_text(
            self.optimized_text,
            "Optimized TAC is not available."
        )

        self._set_text(
            self.comparison_text,
            "No comparison is available."
        )

        self._set_text(
            self.report_text,
            "No optimization has been performed yet."
        )

    # =========================================================
    # ORIGINAL TAC DISPLAY
    # =========================================================

    def _display_original(self, result):

        lines = [
            "ORIGINAL THREE-ADDRESS CODE",
            "=" * 52,
            ""
        ]

        for index, instruction in enumerate(
            result.instructions,
            start=1
        ):
            lines.append(
                f"{index:02d}. {instruction.format()}"
            )

        lines.extend([
            "",
            "-" * 52,
            f"ORIGINAL INSTRUCTION COUNT: {result.instruction_count}",
            f"ORIGINAL FINAL RESULT: {result.final_result}",
        ])

        if not result.instructions:
            lines.insert(
                3,
                "No instructions were required for this expression."
            )

        self._set_text(
            self.original_text,
            "\n".join(lines)
        )

    # =========================================================
    # OPTIMIZED TAC DISPLAY
    # =========================================================

    def _display_optimized(self, result):

        lines = [
            "OPTIMIZED THREE-ADDRESS CODE",
            "=" * 52,
            ""
        ]

        for index, instruction in enumerate(
            result.instructions,
            start=1
        ):
            lines.append(
                f"{index:02d}. {instruction.format()}"
            )

        if not result.instructions:
            lines.append(
                "No instructions remain after optimization."
            )

        lines.extend([
            "",
            "-" * 52,
            f"OPTIMIZED INSTRUCTION COUNT: {result.optimized_instruction_count}",
            f"OPTIMIZED FINAL RESULT: {result.final_result}",
        ])

        self._set_text(
            self.optimized_text,
            "\n".join(lines)
        )

    # =========================================================
    # BEFORE-AND-AFTER COMPARISON
    # =========================================================

    def _display_comparison(self, original, optimized):

        lines = [
            "OPTIMIZATION COMPARISON",
            "=" * 58,
            "",
            "BEFORE OPTIMIZATION",
            "-" * 58,
        ]

        if original.instructions:
            for index, instruction in enumerate(
                original.instructions,
                start=1
            ):
                lines.append(
                    f"{index:02d}. {instruction.format()}"
                )
        else:
            lines.append("No original instructions.")

        lines.extend([
            "",
            "AFTER OPTIMIZATION",
            "-" * 58,
        ])

        if optimized.instructions:
            for index, instruction in enumerate(
                optimized.instructions,
                start=1
            ):
                lines.append(
                    f"{index:02d}. {instruction.format()}"
                )
        else:
            lines.append("No optimized instructions remain.")

        lines.extend([
            "",
            "=" * 58,
            "STATISTICS",
            "-" * 58,
            f"Original instructions   : {original.instruction_count}",
            f"Optimized instructions  : {optimized.optimized_instruction_count}",
            f"Instructions removed    : {optimized.instructions_removed}",
            f"Original final result   : {original.final_result}",
            f"Optimized final result  : {optimized.final_result}",
        ])

        self._set_text(
            self.comparison_text,
            "\n".join(lines)
        )

    # =========================================================
    # OPTIMIZATION REPORT
    # =========================================================

    def _display_report(self, original, optimized):

        original_count = original.instruction_count
        optimized_count = optimized.optimized_instruction_count
        removed = optimized.instructions_removed

        if original_count > 0:
            reduction = (removed / original_count) * 100
            reduction_text = f"{reduction:.2f}%"
        else:
            reduction_text = "0.00%"

        lines = [
            "CODE OPTIMIZATION REPORT",
            "=" * 58,
            "",
            "EXECUTION STATUS",
            "-" * 58,
            "SUCCESSFUL",
            "",
            "OPTIMIZATION STATISTICS",
            "-" * 58,
            f"Original instructions   : {original_count}",
            f"Optimized instructions  : {optimized_count}",
            f"Instructions removed    : {removed}",
            f"Instruction reduction   : {reduction_text}",
            "",
            "FINAL RESULT",
            "-" * 58,
            f"Before optimization : {original.final_result}",
            f"After optimization  : {optimized.final_result}",
            "",
            "OPTIMIZATION TECHNIQUES",
            "-" * 58,
            "1. Constant folding",
            "2. Constant propagation",
            "3. Algebraic simplification",
            "4. Temporary elimination",
            "",
            "OPTIMIZED CODE",
            "-" * 58,
            optimized.get_code() or "No instructions remain.",
            "",
            "DIAGNOSTICS",
            "-" * 58,
            "No optimization errors.",
            "",
            "NOTE",
            "-" * 58,
            (
                "The techniques listed above are supported by "
                "the optimizer. This report does not claim that "
                "every technique was applied to every expression."
            )
        ]

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

    # =========================================================
    # ERROR DISPLAY
    # =========================================================

    def _show_stage_errors(
        self,
        heading,
        errors,
        explanation
    ):

        lines = [
            heading,
            "=" * 52,
            "",
            explanation,
            ""
        ]

        for index, error in enumerate(errors, start=1):

            lines.extend([
                f"Error #{index}",
                f"Message  : {error.message}",
                f"Position : {error.position}",
                f"Line     : {error.line}",
                f"Column   : {error.column}",
                "-" * 52,
                ""
            ])

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

        self._set_status("FAILED", "#F87171")

    def _show_semantic_errors(self, result):

        lines = [
            "SEMANTIC ANALYSIS FAILED",
            "=" * 52,
            "",
            "Optimization was skipped because semantic "
            "validation did not succeed.",
            ""
        ]

        for index, error in enumerate(result.errors, start=1):

            lines.extend([
                f"Error #{index}",
                f"Message  : {error.message}",
                f"Position : {error.position}",
                f"Line     : {error.line}",
                f"Column   : {error.column}",
                "-" * 52,
                ""
            ])

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

        self._set_status("FAILED", "#F87171")

    def _show_generation_errors(self, result):

        lines = [
            "INTERMEDIATE CODE GENERATION FAILED",
            "=" * 52,
            ""
        ]

        for index, error in enumerate(result.errors, start=1):

            lines.extend([
                f"Error #{index}",
                f"Message   : {error.message}",
                f"Node type : {error.node_type}",
                f"Position  : {error.position}",
                f"Line      : {error.line}",
                f"Column    : {error.column}",
                "-" * 52,
                ""
            ])

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

        self._set_status("FAILED", "#F87171")

    def _show_optimization_errors(self, result):

        lines = [
            "CODE OPTIMIZATION FAILED",
            "=" * 52,
            "",
            "The optimizer reported one or more errors.",
            "Partially optimized code was not displayed.",
            ""
        ]

        for index, error in enumerate(result.errors, start=1):

            lines.extend([
                f"Error #{index}",
                f"Message            : {error.message}",
                f"Instruction index  : {error.instruction_index}",
                "-" * 52,
                ""
            ])

        self._set_text(
            self.optimized_text,
            "Optimization failed. No optimized TAC is available."
        )

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

        self._set_status("FAILED", "#F87171")

    # =========================================================
    # UTILITIES
    # =========================================================

    @staticmethod
    def _set_text(widget, content):

        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _load_example(self):

        self.source_input.delete("1.0", "end")

        self.source_input.insert(
            "1.0",
            "(10 + 5) * (8 - 3)"
        )

    def _clear(self):

        self.source_input.delete("1.0", "end")

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_semantic_result = None
        self.last_code_result = None
        self.last_optimization_result = None

        self._reset_results()
