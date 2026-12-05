
"""
Mathematical Expression Analyzer

Module: intermediate_code_page.py
Purpose:
    Interactive Three-Address Code generation workspace.
    Uses the actual Lexer, Parser, and IntermediateCodeGenerator.
"""

import customtkinter as ctk

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.intermediate_code import IntermediateCodeGenerator


class IntermediateCodePage(ctk.CTkScrollableFrame):

    def __init__(self, master, palette=None, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        self.palette = palette or {}

        self.lexer = Lexer()
        self.parser = Parser()
        self.generator = IntermediateCodeGenerator()

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_code_result = None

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
            text="Intermediate Code Generation",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=self._color("text", "#F1F5F9")
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Transform an Abstract Syntax Tree into "
                "Three-Address Code using temporary variables."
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
            "12 + 5 * (8 - 3)"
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
            text="Generate TAC",
            command=self._generate_code,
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
            ("instructions", "TAC INSTRUCTIONS", "0"),
            ("temporaries", "TEMPORARY VARIABLES", "0"),
            ("final", "FINAL RESULT", "—"),
            ("status", "GENERATION STATUS", "WAITING"),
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
            text="CODE GENERATION RESULTS",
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

        self.tabs.add("TAC Instructions")
        self.tabs.add("Instruction Details")
        self.tabs.add("Generation Report")
        self.tabs.add("How It Works")

        self._build_tac_tab()
        self._build_instruction_tab()
        self._build_report_tab()
        self._build_explanation_tab()

    # =========================================================
    # TAC INSTRUCTIONS TAB
    # =========================================================

    def _build_tac_tab(self):

        tab = self.tabs.tab("TAC Instructions")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.tac_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=14
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="none"
        )
        self.tac_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.tac_text,
            "Generated Three-Address Code will appear here."
        )

    # =========================================================
    # INSTRUCTION DETAILS TAB
    # =========================================================

    def _build_instruction_tab(self):

        tab = self.tabs.tab("Instruction Details")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.instruction_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.instruction_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.instruction_text,
            "Instruction breakdown will appear here."
        )

    # =========================================================
    # GENERATION REPORT TAB
    # =========================================================

    def _build_report_tab(self):

        tab = self.tabs.tab("Generation Report")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.report_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.report_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.report_text,
            "Generation report will appear here."
        )

    # =========================================================
    # EXPLANATION TAB
    # =========================================================

    def _build_explanation_tab(self):

        tab = self.tabs.tab("How It Works")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        explanation = """THREE-ADDRESS CODE GENERATION

Three-Address Code (TAC) is an intermediate representation
used by compilers.

Each instruction contains at most three addresses:
one result and up to two operands.

BASIC INSTRUCTION FORMAT

    result = operand1 operator operand2

Example:

    t1 = 8 - 3
    t2 = 5 * t1
    t3 = 12 + t2

TEMPORARY VARIABLES

Temporary variables store intermediate results.
They are generated sequentially by the code generator:

    t1, t2, t3, ...

UNARY OPERATIONS

Unary instructions use one operand:

    t1 = -5

SUBTREE GENERATION STRATEGY

The generator counts the instructions required by
each independent subtree.

It generates the more complex subtree first.

If both subtrees have equal complexity and contain
operations, the right subtree is generated first.

This is the actual strategy implemented by:

    _subtree_instruction_count()
    _generate_node()

FINAL RESULT

The final_result field identifies the variable or
literal that represents the complete expression.

For example:

    t3 = 12 + t2

The final result is t3.

PIPELINE POSITION

Lexer
  |
Parser
  |
Semantic Analysis
  |
Intermediate Code Generation
  |
Code Optimization
  |
Evaluation
"""

        self.explanation_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.explanation_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.explanation_text,
            explanation
        )

    # =========================================================
    # GENERATION PIPELINE
    # =========================================================

    def _generate_code(self):

        source = self.source_input.get(
            "1.0",
            "end-1c"
        )

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_code_result = None

        try:
            # Stage 1: Lexical analysis.
            lexer_result = self.lexer.tokenize(source)
            self.last_lexer_result = lexer_result

            if not lexer_result.success:
                self._show_stage_errors(
                    "LEXICAL ANALYSIS FAILED",
                    lexer_result.errors,
                    "Code generation was skipped."
                )
                self._reset_metrics()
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
                    "Code generation was skipped because "
                    "no valid AST was generated."
                )
                self._reset_metrics()
                return

            # Stage 3: Intermediate code generation.
            code_result = self.generator.generate(
                parse_result.ast
            )
            self.last_code_result = code_result

            self._update_metrics(code_result)

            if not code_result.success:
                self._display_generation_errors(code_result)
                return

            self._display_tac(code_result)
            self._display_instruction_details(code_result)
            self._display_report(code_result)

        except Exception as error:

            self._reset_metrics()

            self._set_text(
                self.report_text,
                (
                    "CODE GENERATION EXECUTION FAILED\n\n"
                    f"{type(error).__name__}: {error}"
                )
            )

    # =========================================================
    # METRICS
    # =========================================================

    def _update_metrics(self, result):

        instruction_count = result.instruction_count

        temporary_count = sum(
            1
            for instruction in result.instructions
            if instruction.result.startswith("t")
        )

        self.metric_values["instructions"].configure(
            text=str(instruction_count)
        )

        self.metric_values["temporaries"].configure(
            text=str(temporary_count)
        )

        self.metric_values["final"].configure(
            text=result.final_result or "—"
        )

        self.metric_values["status"].configure(
            text="SUCCESS" if result.success else "FAILED",
            text_color=(
                "#22C55E"
                if result.success
                else "#F87171"
            )
        )

    def _reset_metrics(self):

        self.metric_values["instructions"].configure(text="0")
        self.metric_values["temporaries"].configure(text="0")
        self.metric_values["final"].configure(text="—")

        self.metric_values["status"].configure(
            text="FAILED",
            text_color="#F87171"
        )

        self._set_text(
            self.tac_text,
            "No TAC is available."
        )

        self._set_text(
            self.instruction_text,
            "No instruction details are available."
        )

    # =========================================================
    # DISPLAY TAC
    # =========================================================

    def _display_tac(self, result):

        lines = [
            "THREE-ADDRESS CODE",
            "=" * 48,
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
            "-" * 48,
            f"FINAL RESULT: {result.final_result}"
        ])

        self._set_text(
            self.tac_text,
            "\n".join(lines)
        )

    # =========================================================
    # INSTRUCTION BREAKDOWN
    # =========================================================

    def _display_instruction_details(self, result):

        lines = [
            "THREE-ADDRESS INSTRUCTION BREAKDOWN",
            "=" * 52,
            ""
        ]

        for index, instruction in enumerate(
            result.instructions,
            start=1
        ):

            lines.extend([
                f"INSTRUCTION #{index}",
                "-" * 52,
                f"Result   : {instruction.result}",
                f"Operator : {instruction.operator}",
                f"Operand 1: {instruction.operand1}",
                f"Operand 2: {instruction.operand2 or 'None'}",
                f"Formatted: {instruction.format()}",
                ""
            ])

        lines.extend([
            "=" * 52,
            f"Instruction count: {result.instruction_count}",
            f"Final result: {result.final_result}"
        ])

        self._set_text(
            self.instruction_text,
            "\n".join(lines)
        )

    # =========================================================
    # GENERATION REPORT
    # =========================================================

    def _display_report(self, result):

        temporary_names = [
            instruction.result
            for instruction in result.instructions
        ]

        lines = [
            "INTERMEDIATE CODE GENERATION REPORT",
            "=" * 52,
            "",
            "STATUS",
            "SUCCESSFUL",
            "",
            "GENERATION STATISTICS",
            "-" * 52,
            f"Instruction count : {result.instruction_count}",
            f"Temporary count   : {len(temporary_names)}",
            f"Final result      : {result.final_result}",
            "",
            "TEMPORARY VARIABLES",
            "-" * 52,
            (
                ", ".join(temporary_names)
                if temporary_names
                else "No temporary variables required."
            ),
            "",
            "GENERATED CODE",
            "-" * 52,
            result.get_code() or "No instructions generated.",
            "",
            "GENERATION ERRORS",
            "-" * 52,
            "None"
        ]

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

    # =========================================================
    # ERROR DISPLAY
    # =========================================================

    def _display_generation_errors(self, result):

        lines = [
            "CODE GENERATION ERRORS",
            "=" * 48,
            ""
        ]

        for index, error in enumerate(
            result.errors,
            start=1
        ):

            lines.extend([
                f"Error #{index}",
                f"Message   : {error.message}",
                f"Node type : {error.node_type}",
                f"Position  : {error.position}",
                f"Line      : {error.line}",
                f"Column    : {error.column}",
                "-" * 48,
                ""
            ])

        self._set_text(
            self.tac_text,
            "Code generation failed. No valid TAC was produced."
        )

        self._set_text(
            self.instruction_text,
            "Instruction details are unavailable."
        )

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

    def _show_stage_errors(
        self,
        heading,
        errors,
        explanation
    ):

        lines = [
            heading,
            "=" * 48,
            "",
            explanation,
            ""
        ]

        for index, error in enumerate(
            errors,
            start=1
        ):

            lines.extend([
                f"Error #{index}",
                f"Message  : {error.message}",
                f"Position : {error.position}",
                f"Line     : {error.line}",
                f"Column   : {error.column}",
                "-" * 48,
                ""
            ])

        self._set_text(
            self.report_text,
            "\n".join(lines)
        )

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
            "12 + 5 * (8 - 3)"
        )

    def _clear(self):

        self.source_input.delete("1.0", "end")

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_code_result = None

        self._reset_metrics()

        self._set_text(
            self.report_text,
            "No code generation has been performed yet."
        )
