
"""
Mathematical Expression Analyzer

Module: parser_page.py
Purpose:
    Interactive Parser and Abstract Syntax Tree workspace.
    Uses the actual Lexer, Parser, and AST node implementations.
"""

import json
import tkinter as tk
import customtkinter as ctk

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.token_types import TokenType


class ParserPage(ctk.CTkScrollableFrame):

    def __init__(self, master, palette=None, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        self.palette = palette or {}

        self.lexer = Lexer()
        self.parser = Parser()

        self.last_lexer_result = None
        self.last_parse_result = None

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
        self._build_result_area()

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
            text="Parser & AST Workspace",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=self._color("text", "#F1F5F9")
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Explore recursive-descent parsing, syntax validation, "
                "and Abstract Syntax Tree construction."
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
            height=110,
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
            text="Parse Expression",
            command=self._parse_expression,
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

        for column in range(3):
            container.grid_columnconfigure(column, weight=1)

        self.metric_values = {}

        metrics = [
            ("nodes", "AST NODES", "0"),
            ("depth", "TREE DEPTH", "0"),
            ("status", "PARSER STATUS", "WAITING"),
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
                padx=14,
                pady=(13, 4)
            )

            value = ctk.CTkLabel(
                card,
                text=initial,
                font=ctk.CTkFont(size=21, weight="bold"),
                text_color=self._color("text", "#F1F5F9")
            )
            value.pack(
                anchor="w",
                padx=14,
                pady=(0, 13)
            )

            self.metric_values[key] = value

    # =========================================================
    # RESULT TABS
    # =========================================================

    def _build_result_area(self):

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
            text="PARSER RESULTS",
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

        self.tabs.add("AST Tree")
        self.tabs.add("AST Details")
        self.tabs.add("Syntax Errors")
        self.tabs.add("Grammar")

        self._build_tree_tab()
        self._build_details_tab()
        self._build_errors_tab()
        self._build_grammar_tab()

    # =========================================================
    # AST TREE TAB
    # =========================================================

    def _build_tree_tab(self):

        tab = self.tabs.tab("AST Tree")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.tree_container = ctk.CTkScrollableFrame(
            tab,
            fg_color="transparent"
        )
        self.tree_container.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._show_tree_message(
            "Run the parser to visualize the Abstract Syntax Tree."
        )

    def _clear_tree(self):

        for widget in self.tree_container.winfo_children():
            widget.destroy()

    def _show_tree_message(self, message):

        self._clear_tree()

        ctk.CTkLabel(
            self.tree_container,
            text=message,
            font=ctk.CTkFont(size=13),
            text_color=self._color("muted", "#94A3B8")
        ).pack(
            anchor="center",
            padx=15,
            pady=35
        )

    def _render_ast(self, node, parent, depth=0):

        if node is None:
            return

        node_type = type(node).__name__

        if node_type == "NumberNode":
            title = f"NUMBER  |  {node.value}"
            description = "Numeric literal"

        elif node_type == "UnaryOpNode":
            title = f"UNARY OPERATION  |  {node.operator}"
            description = "Single operand operation"

        elif node_type == "BinaryOpNode":
            title = f"BINARY OPERATION  |  {node.operator}"
            description = "Left and right operand operation"

        else:
            title = node_type
            description = "AST node"

        node_frame = ctk.CTkFrame(
            parent,
            fg_color=self._color("card", "#151F32"),
            border_width=1,
            border_color=self._color("border", "#26364D"),
            corner_radius=9
        )
        node_frame.pack(
            anchor="w",
            padx=(depth * 22, 5),
            pady=5,
            fill="x"
        )

        ctk.CTkLabel(
            node_frame,
            text=title,
            font=ctk.CTkFont(
                family="Consolas",
                size=12,
                weight="bold"
            ),
            text_color=self._color("accent", "#60A5FA")
        ).pack(
            anchor="w",
            padx=12,
            pady=(9, 2)
        )

        ctk.CTkLabel(
            node_frame,
            text=(
                f"{description}  |  "
                f"Line {node.line}, Column {node.column}, "
                f"Position {node.position}"
            ),
            font=ctk.CTkFont(size=10),
            text_color=self._color("muted", "#94A3B8")
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 9)
        )

        if node_type == "UnaryOpNode":
            child_container = ctk.CTkFrame(
                parent,
                fg_color="transparent"
            )
            child_container.pack(
                anchor="w",
                fill="x"
            )

            self._render_ast(
                node.operand,
                child_container,
                depth + 1
            )

        elif node_type == "BinaryOpNode":

            child_container = ctk.CTkFrame(
                parent,
                fg_color="transparent"
            )
            child_container.pack(
                anchor="w",
                fill="x"
            )

            self._render_ast(
                node.left,
                child_container,
                depth + 1
            )

            self._render_ast(
                node.right,
                child_container,
                depth + 1
            )

    # =========================================================
    # AST DETAILS TAB
    # =========================================================

    def _build_details_tab(self):

        tab = self.tabs.tab("AST Details")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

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
            "AST serialization will appear here after parsing."
        )

    # =========================================================
    # SYNTAX ERRORS TAB
    # =========================================================

    def _build_errors_tab(self):

        tab = self.tabs.tab("Syntax Errors")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.errors_text = ctk.CTkTextbox(
            tab,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.errors_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.errors_text,
            "No parsing has been performed yet."
        )

    # =========================================================
    # GRAMMAR TAB
    # =========================================================

    def _build_grammar_tab(self):

        tab = self.tabs.tab("Grammar")
        tab.grid_columnconfigure(0, weight=1)

        grammar = """RECURSIVE-DESCENT GRAMMAR

expression
    -> term (("+" | "-") term)*

term
    -> unary (("*" | "/") unary)*

unary
    -> ("+" | "-") unary
     | power

power
    -> primary ("^" unary)?

primary
    -> NUMBER
     | "(" expression ")"


OPERATOR PRECEDENCE

1. Parentheses
2. Exponentiation (^)
3. Unary signs (+ and -)
4. Multiplication and division (* and /)
5. Addition and subtraction (+ and -)


PARSER DESIGN

The parser uses recursive-descent parsing.

Each grammar rule is implemented by a dedicated method.
The parser consumes tokens produced by the lexer and
constructs an Abstract Syntax Tree.

Exponentiation is right-associative because the power
rule parses its right operand through the unary rule.
"""

        self.grammar_text = ctk.CTkTextbox(
            tab,
            height=300,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            fg_color="transparent",
            text_color=self._color("text", "#F1F5F9"),
            wrap="word"
        )
        self.grammar_text.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=8,
            pady=8
        )

        self._set_text(
            self.grammar_text,
            grammar
        )

    # =========================================================
    # PARSING
    # =========================================================

    def _parse_expression(self):

        source = self.source_input.get(
            "1.0",
            "end-1c"
        )

        self.last_lexer_result = None
        self.last_parse_result = None

        try:
            # Stage 1: Tokenize the source.
            lexer_result = self.lexer.tokenize(source)
            self.last_lexer_result = lexer_result

            if not lexer_result.success:
                self._display_lexical_errors(lexer_result)
                self._reset_ast_results("LEXICAL ERROR")
                return

            # Stage 2: Parse the generated tokens.
            parse_result = self.parser.parse(
                lexer_result.tokens
            )

            self.last_parse_result = parse_result

            if not parse_result.success:
                self._update_metrics(
                    node_count=0,
                    depth=0,
                    status="FAILED"
                )

                self._show_tree_message(
                    "No AST was generated because parsing failed."
                )

                self._set_text(
                    self.details_text,
                    "AST is unavailable because the parser "
                    "did not successfully construct a tree."
                )

                self._display_parser_errors(parse_result)
                return

            # Stage 3: Display the actual AST.
            ast = parse_result.ast

            node_count = self._count_nodes(ast)
            tree_depth = self._get_depth(ast)

            self._update_metrics(
                node_count=node_count,
                depth=tree_depth,
                status="SUCCESS"
            )

            self._clear_tree()

            self._render_ast(
                ast,
                self.tree_container
            )

            ast_data = ast.to_dict()

            self._set_text(
                self.details_text,
                json.dumps(
                    ast_data,
                    indent=4
                )
            )

            self._set_text(
                self.errors_text,
                (
                    "PARSING SUCCESSFUL\n"
                    "No syntax errors were detected.\n\n"
                    f"AST nodes generated: {node_count}\n"
                    f"Tree depth: {tree_depth}"
                )
            )

        except Exception as error:

            self._reset_ast_results("ERROR")

            self._set_text(
                self.errors_text,
                (
                    "PARSER EXECUTION FAILED\n\n"
                    f"{type(error).__name__}: {error}"
                )
            )

    # =========================================================
    # AST ANALYSIS
    # =========================================================

    def _count_nodes(self, node):

        if node is None:
            return 0

        node_type = type(node).__name__

        if node_type == "NumberNode":
            return 1

        if node_type == "UnaryOpNode":
            return 1 + self._count_nodes(node.operand)

        if node_type == "BinaryOpNode":
            return (
                1
                + self._count_nodes(node.left)
                + self._count_nodes(node.right)
            )

        return 1

    def _get_depth(self, node):

        if node is None:
            return 0

        node_type = type(node).__name__

        if node_type == "NumberNode":
            return 1

        if node_type == "UnaryOpNode":
            return 1 + self._get_depth(node.operand)

        if node_type == "BinaryOpNode":
            return 1 + max(
                self._get_depth(node.left),
                self._get_depth(node.right)
            )

        return 1

    # =========================================================
    # METRICS
    # =========================================================

    def _update_metrics(
        self,
        node_count,
        depth,
        status
    ):

        self.metric_values["nodes"].configure(
            text=str(node_count)
        )

        self.metric_values["depth"].configure(
            text=str(depth)
        )

        self.metric_values["status"].configure(
            text=status,
            text_color=(
                "#22C55E"
                if status == "SUCCESS"
                else "#F87171"
            )
        )

    def _reset_ast_results(self, status):

        self._update_metrics(
            node_count=0,
            depth=0,
            status=status
        )

        self._show_tree_message(
            "AST unavailable. Resolve the input errors first."
        )

        self._set_text(
            self.details_text,
            "No valid AST is available."
        )

    # =========================================================
    # ERROR DISPLAY
    # =========================================================

    def _display_parser_errors(self, result):

        lines = [
            "SYNTAX ERRORS DETECTED",
            "=" * 42,
            ""
        ]

        for index, error in enumerate(
            result.errors,
            start=1
        ):

            lines.extend([
                f"Error #{index}",
                f"Message  : {error.message}",
                f"Lexeme   : {error.lexeme!r}",
                f"Position : {error.position}",
                f"Line     : {error.line}",
                f"Column   : {error.column}",
                "-" * 42,
                ""
            ])

        self._set_text(
            self.errors_text,
            "\n".join(lines)
        )

    def _display_lexical_errors(self, result):

        lines = [
            "LEXICAL ERRORS PREVENTED PARSING",
            "=" * 42,
            ""
        ]

        for index, error in enumerate(
            result.errors,
            start=1
        ):

            lines.extend([
                f"Error #{index}",
                f"Message  : {error.message}",
                f"Lexeme   : {error.lexeme!r}",
                f"Position : {error.position}",
                f"Line     : {error.line}",
                f"Column   : {error.column}",
                "-" * 42,
                ""
            ])

        self._set_text(
            self.errors_text,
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

        self._reset_ast_results("WAITING")

        self._set_text(
            self.errors_text,
            "No parsing has been performed yet."
        )
