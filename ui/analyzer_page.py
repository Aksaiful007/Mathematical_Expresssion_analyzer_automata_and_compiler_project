
"""
Mathematical Expression Analyzer

Module: ui/analyzer_page.py
Purpose: Functional expression analysis workspace.
"""

import json
import customtkinter as ctk

from core.history_manager import HistoryManager
from integration.analyzer import IntegratedAnalyzer


class AnalyzerPage(ctk.CTkScrollableFrame):
    """Main workspace for integrated expression analysis."""

    STAGES = [
        ("Overview", None),
        ("Automata", "automata"),
        ("Lexer", "lexer"),
        ("Parser", "parser"),
        ("Semantic", "semantic"),
        ("Intermediate Code", "code_generation"),
        ("Optimization", "optimization"),
        ("Evaluation", "evaluation"),
        ("Errors", "errors"),
    ]

    def __init__(self, master, palette, **kwargs):

        super().__init__(
            master,
            fg_color="transparent",
            corner_radius=0,
            **kwargs,
        )

        self.palette = palette
        self.analyzer = IntegratedAnalyzer()
        self.history_manager = HistoryManager()

        self.last_result = None
        self.last_payload = None
        self.stage_textboxes = {}

        self._build_interface()

    # --------------------------------------------------
    # INTERFACE
    # --------------------------------------------------

    def _build_interface(self):

        p = self.palette

        self.grid_columnconfigure(0, weight=1)

        # --------------------------------------------------
        # PAGE INTRODUCTION
        # --------------------------------------------------

        intro = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        intro.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(5, 18),
        )

        ctk.CTkLabel(
            intro,
            text="Expression Analyzer",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=p["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            intro,
            text=(
                "Enter a mathematical expression and inspect "
                "the complete Automata Theory and Compiler Design pipeline."
            ),
            font=ctk.CTkFont(size=12),
            text_color=p["text_secondary"],
            wraplength=850,
            justify="left",
        ).pack(anchor="w", pady=(5, 0))

        # --------------------------------------------------
        # INPUT CARD
        # --------------------------------------------------

        self.input_card = ctk.CTkFrame(
            self,
            fg_color=p["surface"],
            corner_radius=15,
            border_width=1,
            border_color=p["border"],
        )
        self.input_card.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 16),
        )
        self.input_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.input_card,
            text="SOURCE EXPRESSION",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=p["text_secondary"],
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(18, 8),
        )

        input_row = ctk.CTkFrame(
            self.input_card,
            fg_color="transparent",
        )
        input_row.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
        )
        input_row.grid_columnconfigure(0, weight=1)

        self.expression_entry = ctk.CTkEntry(
            input_row,
            height=46,
            font=ctk.CTkFont(size=15),
            placeholder_text="Example: (12 + 8) * 3 - 10 / 2",
            corner_radius=9,
            border_width=1,
            border_color=p["border"],
            fg_color=p["surface_alt"],
            text_color=p["text"],
            placeholder_text_color=p["muted"],
        )
        self.expression_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10),
        )

        self.analyze_button = ctk.CTkButton(
            input_row,
            text="Analyze Expression",
            height=46,
            width=175,
            corner_radius=9,
            fg_color=p["primary"],
            hover_color=p["primary_hover"],
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.analyze_expression,
        )
        self.analyze_button.grid(
            row=0,
            column=1,
        )

        actions = ctk.CTkFrame(
            self.input_card,
            fg_color="transparent",
        )
        actions.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(10, 17),
        )

        ctk.CTkLabel(
            actions,
            text="Try: (12 + 8) * 3 - 10 / 2",
            font=ctk.CTkFont(size=11),
            text_color=p["muted"],
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Load Example",
            width=105,
            height=29,
            corner_radius=7,
            fg_color=p["surface_alt"],
            hover_color=p["surface_hover"],
            text_color=p["text"],
            command=self.load_example,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            actions,
            text="Clear",
            width=65,
            height=29,
            corner_radius=7,
            fg_color="transparent",
            hover_color=p["surface_hover"],
            border_width=1,
            border_color=p["border"],
            text_color=p["text_secondary"],
            command=self.clear_workspace,
        ).pack(side="right")

        self.expression_entry.bind(
            "<Return>",
            lambda event: self.analyze_expression(),
        )

        # --------------------------------------------------
        # RESULT SUMMARY
        # --------------------------------------------------

        self.result_card = ctk.CTkFrame(
            self,
            fg_color=p["surface"],
            corner_radius=15,
            border_width=1,
            border_color=p["border"],
        )
        self.result_card.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 16),
        )
        self.result_card.grid_columnconfigure(0, weight=1)

        result_header = ctk.CTkFrame(
            self.result_card,
            fg_color="transparent",
        )
        result_header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(16, 8),
        )
        result_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            result_header,
            text="ANALYSIS RESULT",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=p["text_secondary"],
        ).grid(row=0, column=0, sticky="w")

        self.status_label = ctk.CTkLabel(
            result_header,
            text="WAITING FOR INPUT",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=p["muted"],
        )
        self.status_label.grid(row=0, column=1, sticky="e")

        self.final_result_label = ctk.CTkLabel(
            self.result_card,
            text="—",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color=p["text"],
        )
        self.final_result_label.grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(3, 5),
        )

        self.result_description = ctk.CTkLabel(
            self.result_card,
            text="Run an analysis to see the final evaluation result.",
            font=ctk.CTkFont(size=11),
            text_color=p["muted"],
        )
        self.result_description.grid(
            row=2,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 17),
        )

        # --------------------------------------------------
        # STAGE REPORTS
        # --------------------------------------------------

        ctk.CTkLabel(
            self,
            text="DETAILED ANALYSIS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=p["text_secondary"],
        ).grid(
            row=3,
            column=0,
            sticky="w",
            pady=(2, 9),
        )

        self.tabs = ctk.CTkTabview(
            self,
            fg_color=p["surface"],
            segmented_button_fg_color=p["surface_alt"],
            segmented_button_selected_color=p["primary"],
            segmented_button_selected_hover_color=p["primary_hover"],
            segmented_button_unselected_color=p["surface_alt"],
            segmented_button_unselected_hover_color=p["surface_hover"],
            text_color=p["text"],
            corner_radius=12,
        )
        self.tabs.grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        for tab_name, _ in self.STAGES:

            self.tabs.add(tab_name)

            tab = self.tabs.tab(tab_name)
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

            textbox = ctk.CTkTextbox(
                tab,
                height=260,
                wrap="word",
                corner_radius=8,
                border_width=1,
                border_color=p["border"],
                fg_color=p["surface_alt"],
                text_color=p["text_secondary"],
                font=ctk.CTkFont(
                    family="Consolas",
                    size=11,
                ),
            )
            textbox.grid(
                row=0,
                column=0,
                sticky="nsew",
                padx=8,
                pady=8,
            )

            textbox.insert(
                "1.0",
                "No analysis data available yet.\n\n"
                "Enter an expression and click Analyze Expression.",
            )
            textbox.configure(state="disabled")

            self.stage_textboxes[tab_name] = textbox

    # --------------------------------------------------
    # ANALYSIS
    # --------------------------------------------------

    def analyze_expression(self):

        source = self.expression_entry.get().strip()

        if not source:
            self._show_input_error(
                "Please enter a mathematical expression."
            )
            return

        self.analyze_button.configure(
            state="disabled",
            text="Analyzing...",
        )
        self.update_idletasks()

        try:

            result = self.analyzer.analyze(source)

            self.last_result = result
            self.last_payload = result.to_dict()

            # Save analysis to history
            try:

                self.history_manager.add_record(
                    expression=source,
                    result=self.last_payload,
                    status=(
                        "SUCCESS"
                        if result.success
                        else "FAILED"
                    ),
                    metadata={
                        "source": "Expression Analyzer"
                    },
                )

                print(
                    f"[HISTORY] Analysis saved: {source}"
                )

            except Exception as history_error:

                print(
                    "[HISTORY ERROR] Could not save analysis:",
                    history_error
                )

            # Display analysis result
            self._display_result(
                result,
                self.last_payload
            )

        except Exception as error:

            self._show_input_error(
                f"An unexpected analysis error occurred:\n{error}"
            )

        finally:

            self.analyze_button.configure(
                state="normal",
                text="Analyze Expression",
            )

    # --------------------------------------------------
    # RESULT DISPLAY
    # --------------------------------------------------

    def _display_result(self, result, payload):

        p = self.palette

        success = result.success
        compiler_data = payload.get("compiler") or {}

        if success:

            self.status_label.configure(
                text="ANALYSIS SUCCESSFUL",
                text_color=p["success"],
            )

            final_value = result.final_result

            self.final_result_label.configure(
                text=str(final_value),
                text_color=p["success"],
            )

            self.result_description.configure(
                text=(
                    "All analysis stages completed successfully. "
                    "The expression was accepted and evaluated."
                )
            )

        else:

            self.status_label.configure(
                text="ANALYSIS FAILED",
                text_color=p["danger"],
            )

            self.final_result_label.configure(
                text="Analysis unsuccessful",
                text_color=p["danger"],
                font=ctk.CTkFont(size=19, weight="bold"),
            )

            self.result_description.configure(
                text=(
                    f"{len(result.errors)} issue(s) reported. "
                    "Inspect the Errors tab for details."
                )
            )

        stages = compiler_data.get("stages") or {}
        automata_data = payload.get("automata") or {}

        overview = {
            "source": payload.get("source"),
            "success": payload.get("success"),
            "final_result": payload.get("final_result"),
            "automata_summary": {
                "accepted": automata_data.get("accepted"),
                "equivalent": automata_data.get("equivalent"),
                "numeric_token_count": automata_data.get(
                    "numeric_token_count"
                ),
            },
            "compiler_success": compiler_data.get("success"),
        }

        self._set_report(
            "Overview",
            overview,
        )

        self._set_report(
            "Automata",
            automata_data,
        )

        stage_mapping = {
            "Lexer": "lexer",
            "Parser": "parser",
            "Semantic": "semantic",
            "Intermediate Code": "code_generation",
            "Optimization": "optimization",
            "Evaluation": "evaluation",
        }

        for tab_name, stage_key in stage_mapping.items():

            self._set_report(
                tab_name,
                stages.get(stage_key),
            )

        self._set_report(
            "Errors",
            [error.to_dict() for error in result.errors],
        )

        self.tabs.set("Overview")

    # --------------------------------------------------
    # REPORT HELPERS
    # --------------------------------------------------

    def _set_report(self, tab_name, data):

        textbox = self.stage_textboxes[tab_name]

        if data is None:

            report = "No data was produced for this stage."

        elif data == []:

            report = "No errors reported."

        else:

            report = json.dumps(
                data,
                indent=4,
                ensure_ascii=False,
                default=str,
            )

        textbox.configure(state="normal")
        textbox.delete("1.0", "end")
        textbox.insert("1.0", report)
        textbox.configure(state="disabled")

    # --------------------------------------------------
    # INPUT HELPERS
    # --------------------------------------------------

    def load_example(self):

        self.expression_entry.delete(0, "end")

        self.expression_entry.insert(
            0,
            "(12 + 8) * 3 - 10 / 2",
        )

    def clear_workspace(self):

        self.expression_entry.delete(0, "end")

        self.last_result = None
        self.last_payload = None

        self.status_label.configure(
            text="WAITING FOR INPUT",
            text_color=self.palette["muted"],
        )

        self.final_result_label.configure(
            text="—",
            text_color=self.palette["text"],
            font=ctk.CTkFont(size=30, weight="bold"),
        )

        self.result_description.configure(
            text="Run an analysis to see the final evaluation result."
        )

        for tab_name, _ in self.STAGES:

            self._set_report(
                tab_name,
                None,
            )

        self.tabs.set("Overview")

    def _show_input_error(self, message):

        self.status_label.configure(
            text="INPUT / SYSTEM ERROR",
            text_color=self.palette["danger"],
        )

        self.final_result_label.configure(
            text="Unable to analyze",
            text_color=self.palette["danger"],
            font=ctk.CTkFont(size=20, weight="bold"),
        )

        self.result_description.configure(
            text=message
        )

        self._set_report(
            "Errors",
            [{"message": message}],
        )

        self.tabs.set("Errors")
