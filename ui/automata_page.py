
"""
Mathematical Expression Analyzer

Module: ui/automata_page.py
Purpose: Interactive Automata Theory workspace.
"""

import json
import customtkinter as ctk

from automata.engine import AutomataEngine


class AutomataPage(ctk.CTkScrollableFrame):
    """Interactive workspace for Regex, NFA, and DFA analysis."""

    def __init__(self, master, palette, **kwargs):
        super().__init__(
            master,
            fg_color="transparent",
            corner_radius=0,
            **kwargs,
        )

        self.palette = palette
        self.engine = AutomataEngine()

        self.last_analysis = None
        self.automata_info = self.engine.get_automata_info()

        self._build_interface()
        self._load_structure_reports()

    # --------------------------------------------------
    # MAIN INTERFACE
    # --------------------------------------------------

    def _build_interface(self):

        p = self.palette

        self.grid_columnconfigure(0, weight=1)

        # --------------------------------------------------
        # INTRODUCTION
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
            text="Automata Lab",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=p["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            intro,
            text=(
                "Experiment with numeric pattern recognition, "
                "NFA/DFA execution, and automata equivalence."
            ),
            font=ctk.CTkFont(size=12),
            text_color=p["text_secondary"],
            wraplength=850,
            justify="left",
        ).pack(anchor="w", pady=(5, 0))

        # --------------------------------------------------
        # INPUT SECTION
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
            text="TEST INPUT",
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

        self.input_entry = ctk.CTkEntry(
            input_row,
            height=45,
            font=ctk.CTkFont(size=14),
            placeholder_text="Enter a numeric string, e.g. 123.45",
            corner_radius=9,
            fg_color=p["surface_alt"],
            border_color=p["border"],
            text_color=p["text"],
            placeholder_text_color=p["muted"],
        )
        self.input_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10),
        )

        self.test_button = ctk.CTkButton(
            input_row,
            text="Run Recognition",
            height=45,
            width=155,
            corner_radius=9,
            fg_color=p["primary"],
            hover_color=p["primary_hover"],
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.run_recognition,
        )
        self.test_button.grid(
            row=0,
            column=1,
        )

        examples = ctk.CTkFrame(
            self.input_card,
            fg_color="transparent",
        )
        examples.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=20,
            pady=(10, 17),
        )

        ctk.CTkLabel(
            examples,
            text="Examples:",
            font=ctk.CTkFont(size=10),
            text_color=p["muted"],
        ).pack(side="left", padx=(0, 8))

        for example in ["123", "12.45", "-25.6", "12."]:
            ctk.CTkButton(
                examples,
                text=example,
                width=65,
                height=27,
                corner_radius=7,
                fg_color=p["surface_alt"],
                hover_color=p["surface_hover"],
                text_color=p["text_secondary"],
                command=lambda value=example: self.load_example(value),
            ).pack(side="left", padx=3)

        self.input_entry.bind(
            "<Return>",
            lambda event: self.run_recognition(),
        )

        # --------------------------------------------------
        # RECOGNITION SUMMARY
        # --------------------------------------------------

        ctk.CTkLabel(
            self,
            text="RECOGNITION RESULTS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=p["text_secondary"],
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(2, 9),
        )

        self.result_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        self.result_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(0, 16),
        )

        self.result_frame.grid_columnconfigure(
            (0, 1, 2),
            weight=1,
        )

        self.result_cards = {}

        recognizers = [
            ("Regex", "Regular Expression"),
            ("NFA", "Nondeterministic FA"),
            ("DFA", "Deterministic FA"),
        ]

        for index, (key, description) in enumerate(recognizers):

            card = ctk.CTkFrame(
                self.result_frame,
                fg_color=p["surface"],
                corner_radius=13,
                border_width=1,
                border_color=p["border"],
            )
            card.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=(0 if index == 0 else 5, 5 if index < 2 else 0),
            )

            ctk.CTkLabel(
                card,
                text=key,
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color=p["text"],
            ).pack(anchor="w", padx=15, pady=(14, 2))

            ctk.CTkLabel(
                card,
                text=description,
                font=ctk.CTkFont(size=10),
                text_color=p["muted"],
            ).pack(anchor="w", padx=15)

            status = ctk.CTkLabel(
                card,
                text="NOT TESTED",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=p["muted"],
            )
            status.pack(anchor="w", padx=15, pady=(12, 15))

            self.result_cards[key] = status

        # --------------------------------------------------
        # EQUIVALENCE AND CONSISTENCY
        # --------------------------------------------------

        self.comparison_card = ctk.CTkFrame(
            self,
            fg_color=p["surface"],
            corner_radius=13,
            border_width=1,
            border_color=p["border"],
        )
        self.comparison_card.grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(0, 16),
        )
        self.comparison_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.comparison_card,
            text="AUTOMATA COMPARISON",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=p["text_secondary"],
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(15, 8),
        )

        self.equivalence_label = ctk.CTkLabel(
            self.comparison_card,
            text="NFA / DFA Equivalence: Waiting for input",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=p["muted"],
        )
        self.equivalence_label.grid(
            row=1,
            column=0,
            sticky="w",
            padx=18,
            pady=4,
        )

        self.consistency_label = ctk.CTkLabel(
            self.comparison_card,
            text="Recognizer Consistency: Waiting for input",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=p["muted"],
        )
        self.consistency_label.grid(
            row=2,
            column=0,
            sticky="w",
            padx=18,
            pady=(4, 15),
        )

        # --------------------------------------------------
        # STRUCTURE AND REPORT TABS
        # --------------------------------------------------

        ctk.CTkLabel(
            self,
            text="AUTOMATA INSPECTOR",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=p["text_secondary"],
        ).grid(
            row=5,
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
            row=6,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        tab_names = [
            "NFA Structure",
            "DFA Structure",
            "Subset Construction",
            "Execution Reports",
        ]

        self.report_boxes = {}

        for name in tab_names:

            self.tabs.add(name)

            tab = self.tabs.tab(name)
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)

            textbox = ctk.CTkTextbox(
                tab,
                height=300,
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

            self.report_boxes[name] = textbox

    # --------------------------------------------------
    # RECOGNITION
    # --------------------------------------------------

    def run_recognition(self):

        input_string = self.input_entry.get()

        if not input_string:
            self._show_input_error(
                "Please enter a string to test."
            )
            return

        self.test_button.configure(
            state="disabled",
            text="Processing...",
        )
        self.update_idletasks()

        try:
            result = self.engine.analyze(input_string)

            self.last_analysis = result

            self._display_recognition(result)

        except Exception as error:
            self._show_input_error(
                f"Recognition failed:\n{error}"
            )

        finally:
            self.test_button.configure(
                state="normal",
                text="Run Recognition",
            )

    # --------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------

    def _display_recognition(self, result):

        p = self.palette

        recognizers = result["recognizers"]

        regex_accepted = recognizers["regex"]["accepted"]
        nfa_accepted = recognizers["nfa"]["accepted"]
        dfa_accepted = recognizers["dfa"]["accepted"]

        statuses = {
            "Regex": regex_accepted,
            "NFA": nfa_accepted,
            "DFA": dfa_accepted,
        }

        for name, accepted in statuses.items():

            self.result_cards[name].configure(
                text="ACCEPTED" if accepted else "REJECTED",
                text_color=(
                    p["success"] if accepted else p["danger"]
                ),
            )

        equivalence = result["equivalence"]
        equivalent = equivalence.get("equivalent", False)

        self.equivalence_label.configure(
            text=(
                "NFA / DFA Equivalence: "
                + ("CONFIRMED" if equivalent else "NOT CONFIRMED")
            ),
            text_color=(
                p["success"] if equivalent else p["danger"]
            ),
        )

        consistency = result["consistency"]
        consistent = consistency["all_recognizers_agree"]

        self.consistency_label.configure(
            text=(
                "Recognizer Consistency: "
                + ("CONSISTENT" if consistent else "INCONSISTENT")
            ),
            text_color=(
                p["success"] if consistent else p["danger"]
            ),
        )

        execution_report = {
            "input": result["input"],
            "recognizers": {
                "regex": recognizers["regex"],
                "nfa": recognizers["nfa"],
                "dfa": recognizers["dfa"],
            },
            "equivalence": equivalence,
            "consistency": consistency,
        }

        self._set_report(
            "Execution Reports",
            execution_report,
        )

        self.tabs.set("Execution Reports")

    # --------------------------------------------------
    # AUTOMATA STRUCTURE
    # --------------------------------------------------

    def _load_structure_reports(self):

        self._set_report(
            "NFA Structure",
            self.automata_info.get("nfa"),
        )

        self._set_report(
            "DFA Structure",
            self.automata_info.get("dfa"),
        )

        self._set_report(
            "Subset Construction",
            self.automata_info.get("subset_construction"),
        )

        self._set_report(
            "Execution Reports",
            None,
        )

    # --------------------------------------------------
    # REPORT HELPERS
    # --------------------------------------------------

    def _set_report(self, name, data):

        textbox = self.report_boxes[name]

        if data is None:
            report = "No report available yet."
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

    def load_example(self, value):

        self.input_entry.delete(0, "end")
        self.input_entry.insert(0, value)

    def _show_input_error(self, message):

        self.equivalence_label.configure(
            text="NFA / DFA Equivalence: Not available",
            text_color=self.palette["danger"],
        )

        self.consistency_label.configure(
            text="Recognizer Consistency: Not available",
            text_color=self.palette["danger"],
        )

        self._set_report(
            "Execution Reports",
            {"error": message},
        )

        self.tabs.set("Execution Reports")
