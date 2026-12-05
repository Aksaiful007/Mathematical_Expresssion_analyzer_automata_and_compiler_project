
"""
Mathematical Expression Analyzer

Module: ui/app.py
Purpose: Main CustomTkinter desktop application.
"""

import tkinter as tk

import customtkinter as ctk

from config import APP_NAME, WINDOW_MIN_HEIGHT, WINDOW_MIN_WIDTH
from ui.nfa_dfa_page import NFADFAExplorerPage
from ui.analyzer_page import AnalyzerPage
from ui.automata_page import AutomataPage
from ui.components.navigation import Sidebar, TopBar
from ui.dashboard import DashboardPage
from ui.theme.background import create_background_photo
from ui.theme.colors import get_palette
from ui.lexer_page import LexerPage
from ui.parser_page import ParserPage
from ui.semantic_page import SemanticPage
from ui.intermediate_code_page import IntermediateCodePage
from ui.optimizer_page import OptimizerPage
from ui.evaluation_page import EvaluationPage
from ui.history_page import HistoryPage
from ui.reports_page import ReportsPage


class AnalyzerApp(ctk.CTk):

    PAGE_DESCRIPTIONS = {
        "Overview": "Your project overview and system status.",
        "Expression Analyzer": (
            "Analyze mathematical expressions from beginning to end."
        ),
        "Automata Lab": (
            "Explore finite automata and numeric recognition."
        ),
        "NFA / DFA": "Inspect nondeterministic and deterministic automata.",
        "Lexer": "Examine tokens generated from mathematical expressions.",
        "Parser & AST": (
            "Explore syntax analysis and abstract syntax trees."
        ),
        "Semantic Analysis": (
            "Inspect semantic validation of expressions."
        ),
        "Intermediate Code": (
            "Explore three-address code generation."
        ),
        "Optimization": (
            "Inspect optimization and constant folding."
        ),
        "Evaluation": (
            "Evaluate expressions and inspect calculation results."
        ),
        "Analysis History": "Review previous expression analyses.",
        "Reports": "Explore detailed analysis reports.",
    }

    def __init__(self):
        super().__init__()

        self.appearance_mode = "dark"
        self.current_page = "Overview"

        self.background_image = None
        self.background_label = None

        self.title(f"{APP_NAME} | MathFlow")
        self.geometry("1440x900")
        self.minsize(
            WINDOW_MIN_WIDTH,
            WINDOW_MIN_HEIGHT,
        )

        ctk.set_appearance_mode(self.appearance_mode)
        ctk.set_default_color_theme("blue")

        self._build_shell()

    # ==================================================
    # APPLICATION SHELL
    # ==================================================

    def _build_shell(self):
        """
        Build the main application shell.

        This method is used at startup and when changing themes.
        Ordinary page navigation does not rebuild the shell.
        """

        # Remove the previous shell if one exists.
        for widget in self.winfo_children():
            widget.destroy()

        self.background_image = None
        self.background_label = None

        self.palette = get_palette(self.appearance_mode)
        p = self.palette

        self.configure(
            fg_color=p["background"],
        )

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --------------------------------------------------
        # SIDEBAR
        # --------------------------------------------------

        self.sidebar = Sidebar(
            self,
            palette=p,
            on_navigate=self.show_page,
            active_page=self.current_page,
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        # --------------------------------------------------
        # MAIN CONTENT AREA
        # --------------------------------------------------

        self.main_area = ctk.CTkFrame(
            self,
            fg_color=p["background"],
            corner_radius=0,
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(0, 22),
        )

        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(1, weight=1)

        # --------------------------------------------------
        # TOPBAR
        # --------------------------------------------------

        self.topbar = TopBar(
            self.main_area,
            palette=p,
            page_title=self.current_page,
            page_description=self.PAGE_DESCRIPTIONS.get(
                self.current_page,
                "Mathematical Expression Analyzer workspace.",
            ),
            appearance_mode=self.appearance_mode,
            on_theme_change=self.toggle_theme,
        )

        self.topbar.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(17, 8),
        )

        # --------------------------------------------------
        # PAGE CONTAINER
        # --------------------------------------------------

        self.page_container = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent",
        )

        self.page_container.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=24,
            pady=(0, 12),
        )

        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

        # --------------------------------------------------
        # BACKGROUND
        # --------------------------------------------------

        self._build_background()

        # --------------------------------------------------
        # INITIAL WORKSPACE
        # --------------------------------------------------

        self._render_current_page()

    # ==================================================
    # BACKGROUND
    # ==================================================

    def _build_background(self):
        """Display the cached atmospheric image behind workspace widgets."""

        if self.appearance_mode != "dark":
            return

        self.background_image = create_background_photo()

        self.background_label = tk.Label(
            self.page_container,
            image=self.background_image,
            bd=0,
            highlightthickness=0,
            bg=self.palette["background"],
            anchor="nw",
        )

        self.background_label.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1,
        )

        self.background_label.lower()

    # ==================================================
    # WORKSPACE MANAGEMENT
    # ==================================================

    def _clear_workspace(self):
        """
        Remove the current page widgets while preserving the background.
        """

        for widget in self.page_container.winfo_children():

            if widget is self.background_label:
                continue

            widget.destroy()

    def _render_current_page(self):
        """Render the currently selected workspace."""

        renderers = {
            "Overview": self._show_dashboard,
            "Expression Analyzer": self._show_expression_analyzer,
            "Automata Lab": self._show_automata_lab,
            "NFA / DFA": self._show_nfa_dfa_explorer,
            "Lexer": self._show_lexer,
            "Parser & AST": self._show_parser,
            "Semantic Analysis": self._show_semantic,
            "Intermediate Code": self._show_intermediate_code,
            "Optimization": self._show_optimizer,
            "Evaluation": self._show_evaluation,
            "Analysis History": self._show_history,
            "Reports": self._show_reports,
        }

        renderer = renderers.get(
            self.current_page,
            self._show_placeholder,
        )

        renderer()
    # ==================================================
    # DASHBOARD
    # ==================================================

    def _show_dashboard(self):

        dashboard = DashboardPage(
            self.page_container,
            palette=self.palette,
            on_navigate=self.show_page,
        )

        dashboard.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

    # ==================================================
    # EXPRESSION ANALYZER
    # ==================================================

    def _show_expression_analyzer(self):

        analyzer_page = AnalyzerPage(
            self.page_container,
            palette=self.palette,
        )

        analyzer_page.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

    # ==================================================
    # AUTOMATA LAB
    # ==================================================

    def _show_automata_lab(self):

        automata_page = AutomataPage(
            self.page_container,
            palette=self.palette,
        )

        automata_page.grid(
            row=0,
            column=0,
            sticky="nsew",
        )


    def _show_lexer(self):
        lexer_page = LexerPage(
            self.page_container,
            palette=self.palette,
        )
        lexer_page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # NFA / DFA EXPLORER
    # ==================================================

    def _show_nfa_dfa_explorer(self):

        explorer = NFADFAExplorerPage(
            self.page_container,
            palette=self.palette,
       )

        explorer.grid(
            row=0,
            column=0,
            sticky="nsew",
      )

    def _show_parser(self):
        parser_page = ParserPage(
            self.page_container,
            palette=self.palette,
       )

        parser_page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    def _show_semantic(self):
        semantic_page = SemanticPage(
            self.page_container,
            palette=self.palette,
        )

        semantic_page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    def _show_intermediate_code(self):
        intermediate_page = IntermediateCodePage(
            self.page_container,
            palette=self.palette,
        )

        intermediate_page.grid(
           row=0,
           column=0,
           sticky="nsew"
        )

    def _show_optimizer(self):

        optimizer_page = OptimizerPage(
            self.page_container,
            palette=self.palette,
        )

        optimizer_page.grid(
           row=0,
           column=0,
           sticky="nsew"
        )

    def _show_evaluation(self):

        evaluation_page = EvaluationPage(
            self.page_container,
        )

        evaluation_page.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    def _show_history(self):

        history_page = HistoryPage(
            self.page_container,
            palette=self.palette,
        )

        history_page.grid(
            row=0,
            column=0,
            sticky="nsew"
       )

    def _show_reports(self):
            page = ReportsPage(
                self.page_container,
                palette=self.palette
            )
            page.grid(row=0, column=0, sticky="nsew")

    # ==================================================
    # PLACEHOLDER WORKSPACES
    # ==================================================

    def _show_placeholder(self):

        p = self.palette

        container = ctk.CTkFrame(
            self.page_container,
            fg_color=p["surface"],
            corner_radius=16,
            border_width=1,
            border_color=p["border"],
        )

        container.place(
            relx=0.5,
            rely=0.43,
            anchor="center",
            relwidth=0.85,
            relheight=0.45,
        )

        ctk.CTkLabel(
            container,
            text="✧",
            font=ctk.CTkFont(size=48),
            text_color=p["primary"],
        ).pack(pady=(45, 12))

        ctk.CTkLabel(
            container,
            text=self.current_page,
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=p["text"],
        ).pack(pady=5)

        ctk.CTkLabel(
            container,
            text="This workspace is being prepared.",
            font=ctk.CTkFont(size=13),
            text_color=p["text_secondary"],
        ).pack(pady=5)

        ctk.CTkLabel(
            container,
            text=(
                "The existing Automata Theory and Compiler Design "
                "modules will be connected here."
            ),
            font=ctk.CTkFont(size=11),
            text_color=p["muted"],
            wraplength=450,
            justify="center",
        ).pack(pady=(5, 20))

        ctk.CTkButton(
            container,
            text="← Back to Overview",
            height=38,
            corner_radius=9,
            fg_color=p["primary"],
            hover_color=p["primary_hover"],
            text_color="#FFFFFF",
            command=lambda: self.show_page("Overview"),
        ).pack(pady=10)

    # ==================================================
    # NAVIGATION
    # ==================================================

    def show_page(self, page_name):
        """
        Switch workspaces without rebuilding the application shell.
        """

        if page_name not in self.PAGE_DESCRIPTIONS:
            return

        if page_name == self.current_page:
            return

        self.current_page = page_name

        # Update the existing navigation components.
        self.sidebar.set_active_page(page_name)

        self.topbar.update_page(
            page_name,
            self.PAGE_DESCRIPTIONS[page_name],
        )

        # Replace only the workspace.
        self._clear_workspace()
        self._render_current_page()

    # ==================================================
    # THEME SWITCHING
    # ==================================================

    def toggle_theme(self):
        """
        Switch appearance mode and rebuild the shell once.
        """

        self.appearance_mode = (
            "light"
            if self.appearance_mode == "dark"
            else "dark"
        )

        ctk.set_appearance_mode(self.appearance_mode)

        self._build_shell()
