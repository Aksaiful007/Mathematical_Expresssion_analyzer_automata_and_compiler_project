
"""
Mathematical Expression Analyzer

Module: semantic_page.py
Purpose:
    Interactive Semantic Analysis workspace.
    Uses the actual Lexer, Parser, and SemanticAnalyzer.
"""

import customtkinter as ctk

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer


class SemanticPage(ctk.CTkScrollableFrame):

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

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_semantic_result = None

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
            text="Semantic Analysis Workspace",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=self._color("text", "#F1F5F9")
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Validate AST structures, numeric literals, "
                "operators, and operand relationships."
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
            text="Analyze Semantics",
            command=self._analyze_expression,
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
            ("nodes", "TOTAL NODES", "0"),
            ("numbers", "NUMBER NODES", "0"),
            ("operators", "OPERATORS", "0"),
            ("type", "INFERRED TYPE", "—"),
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
                font=ctk.CTkFont(size=20, weight="bold"),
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
            text="SEMANTIC ANALYSIS RESULTS",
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

        self.tabs.add("AST Overview")
        self.tabs.add("Diagnostics")
        self.tabs.add("Analysis Details")
        self.tabs.add("Semantic Rules")

        self._build_ast_tab()
        self._build_diagnostics_tab()
        self._build_details_tab()
        self._build_rules_tab()

    # =========================================================
    # AST OVERVIEW
    # =========================================================

    def _build_ast_tab(self):

        tab = self.tabs.tab("AST Overview")
        tab.grid_columnconfigure(0, weight=1)

        self.ast_overview = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.ast_overview.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.ast_overview,
            "Run semantic analysis to inspect the AST structure."
        )

    # =========================================================
    # DIAGNOSTICS TAB
    # =========================================================

    def _build_diagnostics_tab(self):

        tab = self.tabs.tab("Diagnostics")
        tab.grid_columnconfigure(0, weight=1)

        self.diagnostics_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.diagnostics_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.diagnostics_text,
            "No semantic analysis has been performed yet."
        )

    # =========================================================
    # DETAILS TAB
    # =========================================================

    def _build_details_tab(self):

        tab = self.tabs.tab("Analysis Details")
        tab.grid_columnconfigure(0, weight=1)

        self.details_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.details_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.details_text,
            "Semantic analysis data will appear here."
        )

    # =========================================================
    # RULES TAB
    # =========================================================

    def _build_rules_tab(self):

        tab = self.tabs.tab("Semantic Rules")
        tab.grid_columnconfigure(0, weight=1)

        rules = """SEMANTIC VALIDATION RULES

1. VALID AST NODES
   The analyzer supports:
   - NumberNode
   - UnaryOpNode
   - BinaryOpNode

2. NUMERIC LITERALS
   Every numeric literal must be convertible to a
   finite Decimal value.

3. UNARY OPERATORS
   Supported unary operators:
   - +
   - -

   Each unary operation must have a valid AST operand.

4. BINARY OPERATORS
   Supported binary operators:
   - +
   - -
   - *
   - /
   - ^

   Each binary operation must have valid left and
   right AST operands.

5. INFERRED TYPE
   A successful expression receives the inferred type:
   NUMBER

6. RUNTIME ERROR SEPARATION
   Division by zero is not checked here.
   It is handled by the Expression Evaluator.

SEMANTIC ANALYSIS FLOW

Source Expression
       |
       v
   Lexer
       |
       v
   Parser
       |
       v
   Abstract Syntax Tree
       |
       v
 Semantic Analyzer
       |
       v
 Validation Result
"""

        self.rules_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.rules_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.rules_text,
            rules
        )

    # =========================================================
    # SEMANTIC ANALYSIS
    # =========================================================

    def _analyze_expression(self):

        source = self.source_input.get(
            "1.0",
            "end-1c"
        )

        self.last_lexer_result = None
        self.last_parse_result = None
        self.last_semantic_result = None

        try:
            # Stage 1: Lexical analysis.
            lexer_result = self.lexer.tokenize(source)
            self.last_lexer_result = lexer_result

            if not lexer_result.success:
                self._show_stage_errors(
                    "LEXICAL ANALYSIS FAILED",
                    lexer_result.errors,
                    "Parsing and semantic analysis were skipped."
                )
                self._reset_metrics()
                return

            # Stage 2: Syntax analysis.
            parse_result = self.parser.parse(
                lexer_result.tokens
            )
            self.last_parse_result = parse_result

            if not parse_result.success:
                self._show_stage_errors(
                    "PARSING FAILED",
                    parse_result.errors,
                    "Semantic analysis was skipped because "
                    "no valid AST was generated."
                )
                self._reset_metrics()
                return

            # Stage 3: Semantic analysis.
            semantic_result = self.semantic_analyzer.analyze(
                parse_result.ast
            )
            self.last_semantic_result = semantic_result

            # Display actual semantic results.
            self._update_metrics(semantic_result)
            self._display_ast_overview(parse_result.ast)
            self._display_semantic_details(semantic_result)
            self._display_diagnostics(semantic_result)

        except Exception as error:

            self._reset_metrics()

            self._set_text(
                self.diagnostics_text,
                (
                    "SEMANTIC ANALYSIS EXECUTION FAILED\n\n"
                    f"{type(error).__name__}: {error}"
                )
            )

    # =========================================================
    # METRIC UPDATES
    # =========================================================

    def _update_metrics(self, result):

        self.metric_values["nodes"].configure(
            text=str(result.node_count)
        )

        self.metric_values["numbers"].configure(
            text=str(result.number_count)
        )

        self.metric_values["operators"].configure(
            text=str(result.operator_count)
        )

        self.metric_values["type"].configure(
            text=result.inferred_type or "—"
        )

    def _reset_metrics(self):

        self.metric_values["nodes"].configure(text="0")
        self.metric_values["numbers"].configure(text="0")
        self.metric_values["operators"].configure(text="0")
        self.metric_values["type"].configure(text="—")

        self._set_text(
            self.ast_overview,
            "AST unavailable. Resolve the earlier stage errors."
        )

        self._set_text(
            self.details_text,
            "Semantic analysis was not completed."
        )

    # =========================================================
    # AST DESCRIPTION
    # =========================================================

    def _display_ast_overview(self, ast):

        lines = [
            "ABSTRACT SYNTAX TREE OVERVIEW",
            "=" * 48,
            ""
        ]

        self._append_ast_lines(
            ast,
            lines,
            depth=0,
            relation="ROOT"
        )

        self._set_text(
            self.ast_overview,
            "\n".join(lines)
        )

    def _append_ast_lines(
        self,
        node,
        lines,
        depth,
        relation
    ):

        if node is None:
            return

        node_type = type(node).__name__
        prefix = "    " * depth

        if node_type == "NumberNode":

            description = f"NumberNode(value={node.value!r})"

        elif node_type == "UnaryOpNode":

            description = (
                f"UnaryOpNode(operator={node.operator!r})"
            )

        elif node_type == "BinaryOpNode":

            description = (
                f"BinaryOpNode(operator={node.operator!r})"
            )

        else:
            description = node_type

        lines.append(
            f"{prefix}[{relation}] {description}"
        )

        lines.append(
            f"{prefix}    Position: {node.position}, "
            f"Line: {node.line}, Column: {node.column}"
        )

        if node_type == "UnaryOpNode":

            self._append_ast_lines(
                node.operand,
                lines,
                depth + 1,
                "OPERAND"
            )

        elif node_type == "BinaryOpNode":

            self._append_ast_lines(
                node.left,
                lines,
                depth + 1,
                "LEFT"
            )

            self._append_ast_lines(
                node.right,
                lines,
                depth + 1,
                "RIGHT"
            )

    # =========================================================
    # SEMANTIC DETAILS
    # =========================================================

    def _display_semantic_details(self, result):

        status = (
            "SUCCESSFUL"
            if result.success
            else "FAILED"
        )

        lines = [
            "SEMANTIC ANALYSIS REPORT",
            "=" * 48,
            "",
            f"Status          : {status}",
            f"Inferred Type   : {result.inferred_type or 'None'}",
            f"Total Nodes     : {result.node_count}",
            f"Number Nodes    : {result.number_count}",
            f"Operator Nodes  : {result.operator_count}",
            f"Error Count     : {len(result.errors)}",
            "",
            "VALIDATION SCOPE",
            "-" * 48,
            "AST node structure",
            "Numeric literal validity",
            "Unary operator validity",
            "Binary operator validity",
            "Operand structure",
            "",
            "NOT CHECKED HERE",
            "-" * 48,
            "Division by zero and other runtime arithmetic "
            "conditions are handled by the evaluator."
        ]

        self._set_text(
            self.details_text,
            "\n".join(lines)
        )

    # =========================================================
    # DIAGNOSTICS
    # =========================================================

    def _display_diagnostics(self, result):

        if result.success:

            message = (
                "SEMANTIC ANALYSIS SUCCESSFUL\n"
                "=" * 48
                + "\n\n"
                "No semantic errors were detected.\n\n"
                f"Validated nodes : {result.node_count}\n"
                f"Numeric literals: {result.number_count}\n"
                f"Operators       : {result.operator_count}\n"
                f"Inferred type   : {result.inferred_type}\n\n"
                "The AST passed all semantic validation rules."
            )

            self._set_text(
                self.diagnostics_text,
                message
            )
            return

        lines = [
            "SEMANTIC ERRORS DETECTED",
            "=" * 48,
            ""
        ]

        for index, error in enumerate(
            result.errors,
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
            self.diagnostics_text,
            "\n".join(lines)
        )

    # =========================================================
    # EARLIER STAGE ERRORS
    # =========================================================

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
            self.diagnostics_text,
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
        self.last_semantic_result = None

        self._reset_metrics()

        self._set_text(
            self.diagnostics_text,
            "No semantic analysis has been performed yet."
        )
