
"""
Mathematical Expression Analyzer

Module: ui/nfa_dfa_page.py
Purpose: Interactive NFA / DFA visualization and exploration.
"""

import math
import tkinter as tk

import customtkinter as ctk

from automata.number_nfa import build_number_nfa
from automata.subset_construction import SubsetConstruction


class NFADFAExplorerPage(ctk.CTkScrollableFrame):
    """Explore NFA, DFA, transitions, subsets and recognition."""

    SYMBOL_ORDER = {
        "DIGIT": 0,
        "DECIMAL_POINT": 1,
    }

    def __init__(self, master, palette):
        super().__init__(
            master,
            fg_color="transparent",
            scrollbar_button_color=palette["border"],
            scrollbar_button_hover_color=palette["muted"],
        )

        self.palette = palette

        # Build the real automata.
        self.nfa = build_number_nfa()
        self.converter = SubsetConstruction(self.nfa)
        self.dfa = self.converter.convert()

        self.nfa_canvas = None
        self.dfa_canvas = None

        self._build_interface()

    # ==================================================
    # INTERFACE
    # ==================================================

    def _build_interface(self):

        self._build_header()
        self._build_metrics()
        self._build_tabs()

    def _build_header(self):

        p = self.palette

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        header.pack(
            fill="x",
            padx=8,
            pady=(10, 20),
        )

        ctk.CTkLabel(
            header,
            text="NFA / DFA Explorer",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=p["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Explore finite automata, transition structures, "
                "subset construction and recognition behavior."
            ),
            font=ctk.CTkFont(size=12),
            text_color=p["text_secondary"],
        ).pack(
            anchor="w",
            pady=(5, 0),
        )

    def _build_metrics(self):

        p = self.palette

        metrics = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        metrics.pack(
            fill="x",
            padx=8,
            pady=(0, 18),
        )

        metrics.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
        )

        data = [
            ("NFA STATES", len(self.nfa.states)),
            ("DFA STATES", len(self.dfa.states)),
            ("INPUT SYMBOLS", len(self.nfa.alphabet)),
            ("DFA ACCEPTING", len(self.dfa.accepting_states)),
        ]

        for column, (label, value) in enumerate(data):

            card = ctk.CTkFrame(
                metrics,
                fg_color=p["surface"],
                corner_radius=12,
                border_width=1,
                border_color=p["border"],
            )

            card.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=5,
            )

            ctk.CTkLabel(
                card,
                text=label,
                font=ctk.CTkFont(size=9, weight="bold"),
                text_color=p["muted"],
            ).pack(
                anchor="w",
                padx=15,
                pady=(13, 3),
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                font=ctk.CTkFont(size=25, weight="bold"),
                text_color=p["primary"],
            ).pack(
                anchor="w",
                padx=15,
                pady=(0, 13),
            )

    # ==================================================
    # TABS
    # ==================================================

    def _build_tabs(self):

        p = self.palette

        self.tabs = ctk.CTkTabview(
            self,
            fg_color=p["surface"],
            segmented_button_fg_color=p["surface_alt"],
            segmented_button_selected_color=p["primary"],
            segmented_button_selected_hover_color=p["primary_hover"],
            segmented_button_unselected_color=p["surface_alt"],
            segmented_button_unselected_hover_color=p["surface_hover"],
            text_color=p["text"],
        )

        self.tabs.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 15),
        )

        self.nfa_tab = self.tabs.add("NFA Structure")
        self.dfa_tab = self.tabs.add("DFA Structure")
        self.subset_tab = self.tabs.add("Subset Construction")
        self.simulator_tab = self.tabs.add("Input Simulator")

        self._build_nfa_tab()
        self._build_dfa_tab()
        self._build_subset_tab()
        self._build_simulator_tab()

    # ==================================================
    # COMMON COMPONENTS
    # ==================================================

    def _section_title(self, parent, title, description=None):

        p = self.palette

        ctk.CTkLabel(
            parent,
            text=title,
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=p["text"],
        ).pack(
            anchor="w",
            padx=12,
            pady=(12, 3),
        )

        if description:
            ctk.CTkLabel(
                parent,
                text=description,
                font=ctk.CTkFont(size=11),
                text_color=p["text_secondary"],
            ).pack(
                anchor="w",
                padx=12,
                pady=(0, 10),
            )

    def _create_canvas(self, parent, height=390):

        canvas = tk.Canvas(
            parent,
            height=height,
            bg=self.palette["surface"],
            highlightthickness=0,
            bd=0,
        )

        canvas.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12,
        )

        return canvas

    def _draw_state(
        self,
        canvas,
        x,
        y,
        label,
        accepting=False,
        radius=27,
    ):
        """Draw a normal or accepting automaton state."""

        p = self.palette

        canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=p["surface_alt"],
            outline=p["primary"],
            width=2,
        )

        if accepting:
            canvas.create_oval(
                x - radius + 5,
                y - radius + 5,
                x + radius - 5,
                y + radius - 5,
                outline=p["cyan"],
                width=2,
            )

        canvas.create_text(
            x,
            y,
            text=label,
            fill=p["text"],
            font=("Segoe UI", 11, "bold"),
        )

    def _draw_start_arrow(self, canvas, x, y):

        canvas.create_line(
            x - 65,
            y,
            x - 30,
            y,
            fill=self.palette["cyan"],
            width=2,
            arrow=tk.LAST,
        )

    def _draw_transition(
        self,
        canvas,
        x1,
        y1,
        x2,
        y2,
        label,
        offset=0,
    ):
        """Draw a directed transition between two states."""

        p = self.palette

        if abs(x1 - x2) < 1 and abs(y1 - y2) < 1:

            radius = 27

            canvas.create_oval(
                x1 - 18,
                y1 - 65,
                x1 + 18,
                y1 - 29,
                outline=p["cyan"],
                width=2,
            )

            canvas.create_line(
                x1 + 9,
                y1 - 34,
                x1 + 19,
                y1 - 28,
                fill=p["cyan"],
                width=2,
                arrow=tk.LAST,
            )

            canvas.create_text(
                x1 + 32,
                y1 - 66,
                text=label,
                fill=p["text_secondary"],
                font=("Segoe UI", 9),
            )

            return

        dx = x2 - x1
        dy = y2 - y1
        distance = math.sqrt(dx * dx + dy * dy)

        if distance == 0:
            return

        ux = dx / distance
        uy = dy / distance

        px = -uy
        py = ux

        radius = 29

        start_x = x1 + ux * radius
        start_y = y1 + uy * radius

        end_x = x2 - ux * radius
        end_y = y2 - uy * radius

        middle_x = (start_x + end_x) / 2 + px * offset
        middle_y = (start_y + end_y) / 2 + py * offset

        canvas.create_line(
            start_x,
            start_y,
            middle_x,
            middle_y,
            end_x,
            end_y,
            fill=p["cyan"],
            width=1.8,
            smooth=True,
            arrow=tk.LAST,
        )

        canvas.create_text(
            middle_x + px * 13,
            middle_y + py * 13,
            text=label,
            fill=p["text_secondary"],
            font=("Segoe UI", 9, "bold"),
        )

    # ==================================================
    # NFA STRUCTURE
    # ==================================================

    def _build_nfa_tab(self):

        p = self.palette

        self._section_title(
            self.nfa_tab,
            "Nondeterministic Finite Automaton",
            "The original five-state number-recognition NFA.",
        )

        self.nfa_canvas = self._create_canvas(
            self.nfa_tab,
            height=390,
        )

        self.nfa_canvas.bind(
            "<Configure>",
            lambda event: self._render_nfa(),
        )

        self._render_nfa()

        self._build_nfa_table()

    def _render_nfa(self):

        canvas = self.nfa_canvas

        if canvas is None:
            return

        width = canvas.winfo_width()

        if width < 100:
            return

        canvas.delete("all")

        height = max(canvas.winfo_height(), 350)

        positions = {
            "q0": (width * 0.10, height * 0.50),
            "q1": (width * 0.34, height * 0.27),
            "q2": (width * 0.34, height * 0.73),
            "q3": (width * 0.62, height * 0.50),
            "q4": (width * 0.87, height * 0.50),
        }

        self._draw_start_arrow(
            canvas,
            *positions["q0"],
        )

        self._draw_transition(
            canvas,
            *positions["q0"],
            *positions["q1"],
            "DIGIT",
            offset=-12,
        )

        self._draw_transition(
            canvas,
            *positions["q0"],
            *positions["q2"],
            "DIGIT",
            offset=12,
        )

        self._draw_transition(
            canvas,
            *positions["q1"],
            *positions["q1"],
            "DIGIT",
        )

        self._draw_transition(
            canvas,
            *positions["q2"],
            *positions["q2"],
            "DIGIT",
        )

        self._draw_transition(
            canvas,
            *positions["q1"],
            *positions["q3"],
            "DECIMAL_POINT",
            offset=-12,
        )

        self._draw_transition(
            canvas,
            *positions["q2"],
            *positions["q3"],
            "DECIMAL_POINT",
            offset=12,
        )

        self._draw_transition(
            canvas,
            *positions["q3"],
            *positions["q4"],
            "DIGIT",
        )

        self._draw_transition(
            canvas,
            *positions["q4"],
            *positions["q4"],
            "DIGIT",
        )

        for state, (x, y) in positions.items():

            self._draw_state(
                canvas,
                x,
                y,
                state,
                accepting=state in self.nfa.accepting_states,
            )

        canvas.create_text(
            15,
            height - 15,
            text="Double circles indicate accepting states.",
            anchor="sw",
            fill=self.palette["muted"],
            font=("Segoe UI", 9),
        )

    def _build_nfa_table(self):

        self._section_title(
            self.nfa_tab,
            "NFA Transition Table",
            "Each cell contains a set of possible destination states.",
        )

        headers = ["STATE", "DIGIT", "DECIMAL_POINT"]

        table = ctk.CTkFrame(
            self.nfa_tab,
            fg_color=self.palette["surface_alt"],
            corner_radius=10,
        )
        table.pack(
            fill="x",
            padx=12,
            pady=(0, 15),
        )

        for column, header in enumerate(headers):

            ctk.CTkLabel(
                table,
                text=header,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self.palette["cyan"],
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=12,
                pady=10,
            )

            table.grid_columnconfigure(
                column,
                weight=1,
            )

        for row, state in enumerate(sorted(self.nfa.states), start=1):

            values = [
                state,
                self._format_set(
                    self.nfa.get_transitions(state, "DIGIT")
                ),
                self._format_set(
                    self.nfa.get_transitions(state, "DECIMAL_POINT")
                ),
            ]

            for column, value in enumerate(values):

                ctk.CTkLabel(
                    table,
                    text=value,
                    font=ctk.CTkFont(size=11),
                    text_color=self.palette["text"],
                ).grid(
                    row=row,
                    column=column,
                    sticky="ew",
                    padx=12,
                    pady=7,
                )

    # ==================================================
    # DFA STRUCTURE
    # ==================================================

    def _build_dfa_tab(self):

        self._section_title(
            self.dfa_tab,
            "Deterministic Finite Automaton",
            "Generated automatically through subset construction.",
        )

        self.dfa_canvas = self._create_canvas(
            self.dfa_tab,
            height=410,
        )

        self.dfa_canvas.bind(
            "<Configure>",
            lambda event: self._render_dfa(),
        )

        self._render_dfa()

        self._build_dfa_table()

    def _render_dfa(self):

        canvas = self.dfa_canvas

        if canvas is None:
            return

        width = canvas.winfo_width()

        if width < 100:
            return

        canvas.delete("all")

        height = max(canvas.winfo_height(), 350)

        states = sorted(self.dfa.states)

        count = len(states)

        center_x = width / 2
        center_y = height / 2
        radius = min(width * 0.34, height * 0.34)

        positions = {}

        for index, state in enumerate(states):

            angle = (
                -math.pi / 2
                + (2 * math.pi * index / max(count, 1))
            )

            positions[state] = (
                center_x + radius * math.cos(angle),
                center_y + radius * math.sin(angle),
            )

        self._draw_start_arrow(
            canvas,
            *positions[self.dfa.start_state],
        )

        # Group symbols that share the same source and destination.
        grouped = {}

        for (source, symbol), destination in self.dfa.transitions.items():

            grouped.setdefault(
                (source, destination),
                [],
            ).append(symbol)

        for (source, destination), symbols in grouped.items():

            labels = ", ".join(
                sorted(
                    symbols,
                    key=lambda item: self.SYMBOL_ORDER.get(item, 999),
                )
            )

            self._draw_transition(
                canvas,
                *positions[source],
                *positions[destination],
                labels,
            )

        for state, (x, y) in positions.items():

            self._draw_state(
                canvas,
                x,
                y,
                state,
                accepting=state in self.dfa.accepting_states,
                radius=27,
            )

        canvas.create_text(
            15,
            height - 15,
            text="Each DFA state represents an NFA-state subset.",
            anchor="sw",
            fill=self.palette["muted"],
            font=("Segoe UI", 9),
        )

    def _build_dfa_table(self):

        self._section_title(
            self.dfa_tab,
            "DFA Transition Table",
            "Every state has exactly one destination per input symbol.",
        )

        headers = [
            "DFA STATE",
            "DIGIT",
            "DECIMAL_POINT",
            "NFA SUBSET",
        ]

        table = ctk.CTkFrame(
            self.dfa_tab,
            fg_color=self.palette["surface_alt"],
            corner_radius=10,
        )

        table.pack(
            fill="x",
            padx=12,
            pady=(0, 15),
        )

        for column, header in enumerate(headers):

            ctk.CTkLabel(
                table,
                text=header,
                font=ctk.CTkFont(size=9, weight="bold"),
                text_color=self.palette["cyan"],
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=8,
                pady=10,
            )

            table.grid_columnconfigure(
                column,
                weight=1,
            )

        transition_table = self.dfa.get_transition_table()

        for row, state in enumerate(sorted(self.dfa.states), start=1):

            subset = self.dfa.get_state_subset(state)

            values = [
                state,
                transition_table[state]["DIGIT"],
                transition_table[state]["DECIMAL_POINT"],
                self._format_set(subset),
            ]

            for column, value in enumerate(values):

                ctk.CTkLabel(
                    table,
                    text=str(value),
                    font=ctk.CTkFont(size=10),
                    text_color=self.palette["text"],
                ).grid(
                    row=row,
                    column=column,
                    sticky="ew",
                    padx=8,
                    pady=8,
                )

    # ==================================================
    # SUBSET CONSTRUCTION
    # ==================================================

    def _build_subset_tab(self):

        self._section_title(
            self.subset_tab,
            "Subset Construction Report",
            "Each DFA state is generated from a subset of NFA states.",
        )

        report = self.converter.get_conversion_report()

        table = ctk.CTkFrame(
            self.subset_tab,
            fg_color=self.palette["surface_alt"],
            corner_radius=10,
        )
        table.pack(
            fill="x",
            padx=12,
            pady=12,
        )

        headers = [
            "DFA STATE",
            "NFA STATES",
            "ACCEPTING",
        ]

        for column, header in enumerate(headers):

            ctk.CTkLabel(
                table,
                text=header,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self.palette["cyan"],
            ).grid(
                row=0,
                column=column,
                sticky="ew",
                padx=12,
                pady=12,
            )

            table.grid_columnconfigure(
                column,
                weight=1,
            )

        for row, item in enumerate(report, start=1):

            values = [
                item["dfa_state"],
                self._format_set(item["nfa_states"]),
                "YES" if item["is_accepting"] else "NO",
            ]

            for column, value in enumerate(values):

                ctk.CTkLabel(
                    table,
                    text=str(value),
                    font=ctk.CTkFont(size=11),
                    text_color=(
                        self.palette["success"]
                        if column == 2 and item["is_accepting"]
                        else self.palette["text"]
                    ),
                ).grid(
                    row=row,
                    column=column,
                    sticky="ew",
                    padx=12,
                    pady=10,
                )

        explanation = (
            "How subset construction works:\n\n"
            "1. Begin with the epsilon closure of the NFA start state.\n"
            "2. Create a DFA state for that subset.\n"
            "3. Calculate the destination subset for every input symbol.\n"
            "4. Repeat until no new subsets are discovered.\n"
            "5. Mark a DFA state accepting if its subset contains "
            "at least one NFA accepting state.\n"
        )

        self._show_information(
            self.subset_tab,
            "Algorithm Explanation",
            explanation,
        )

    # ==================================================
    # INPUT SIMULATOR
    # ==================================================

    def _build_simulator_tab(self):

        p = self.palette

        self._section_title(
            self.simulator_tab,
            "Automata Input Simulator",
            "Run the same input through both machines and compare results.",
        )

        controls = ctk.CTkFrame(
            self.simulator_tab,
            fg_color=p["surface_alt"],
            corner_radius=12,
        )
        controls.pack(
            fill="x",
            padx=12,
            pady=12,
        )

        self.input_entry = ctk.CTkEntry(
            controls,
            height=42,
            placeholder_text="Enter a number, e.g. 123.45",
            font=ctk.CTkFont(size=13),
            border_color=p["border"],
        )
        self.input_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(14, 8),
            pady=14,
        )

        ctk.CTkButton(
            controls,
            text="Run Simulation",
            height=42,
            fg_color=p["primary"],
            hover_color=p["primary_hover"],
            command=self._run_simulation,
        ).pack(
            side="right",
            padx=(8, 14),
            pady=14,
        )

        examples = ctk.CTkFrame(
            self.simulator_tab,
            fg_color="transparent",
        )
        examples.pack(
            fill="x",
            padx=12,
        )

        ctk.CTkLabel(
            examples,
            text="QUICK EXAMPLES",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=p["muted"],
        ).pack(
            side="left",
            padx=(0, 10),
        )

        for example in ("123", "12.45", "12.", "abc"):

            ctk.CTkButton(
                examples,
                text=example,
                width=75,
                height=30,
                corner_radius=7,
                fg_color=p["surface_alt"],
                hover_color=p["surface_hover"],
                text_color=p["text"],
                command=lambda value=example: self._load_example(value),
            ).pack(
                side="left",
                padx=4,
            )

        self.simulation_status = ctk.CTkLabel(
            self.simulator_tab,
            text="Enter an input to begin simulation.",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=p["text_secondary"],
        )
        self.simulation_status.pack(
            anchor="w",
            padx=14,
            pady=(18, 5),
        )

        self.simulation_output = ctk.CTkTextbox(
            self.simulator_tab,
            height=340,
            corner_radius=10,
            fg_color=p["surface_alt"],
            text_color=p["text"],
            font=ctk.CTkFont(
                family="Consolas",
                size=11,
            ),
            wrap="word",
        )
        self.simulation_output.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(5, 15),
        )

        self.simulation_output.insert(
            "1.0",
            "Simulation results will appear here.",
        )
        self.simulation_output.configure(
            state="disabled",
        )

    def _load_example(self, value):

        self.input_entry.delete(0, "end")
        self.input_entry.insert(0, value)

        self._run_simulation()

    def _run_simulation(self):

        value = self.input_entry.get()

        try:
            nfa_result = self.nfa.recognize(value)
            dfa_result = self.dfa.recognize(value)

        except Exception as error:

            self.simulation_status.configure(
                text=f"Simulation error: {error}",
                text_color=self.palette["danger"],
            )
            return

        equivalent = (
            nfa_result.accepted == dfa_result.accepted
        )

        if equivalent and nfa_result.accepted:
            status = "BOTH MACHINES ACCEPTED THE INPUT"
            color = self.palette["success"]

        elif equivalent:
            status = "BOTH MACHINES REJECTED THE INPUT"
            color = self.palette["danger"]

        else:
            status = "MACHINES PRODUCED DIFFERENT RESULTS"
            color = self.palette["warning"]

        self.simulation_status.configure(
            text=status,
            text_color=color,
        )

        lines = []

        lines.append("=" * 58)
        lines.append("NFA / DFA SIMULATION REPORT")
        lines.append("=" * 58)
        lines.append(f"Input: {value!r}")
        lines.append("")

        lines.append("FINAL RESULTS")
        lines.append("-" * 58)
        lines.append(
            f"NFA: {'ACCEPTED' if nfa_result.accepted else 'REJECTED'}"
        )
        lines.append(
            f"DFA: {'ACCEPTED' if dfa_result.accepted else 'REJECTED'}"
        )
        lines.append(
            f"Agreement: {'YES' if equivalent else 'NO'}"
        )
        lines.append("")

        lines.append("NFA EXECUTION HISTORY")
        lines.append("-" * 58)

        for step in nfa_result.transition_history:

            lines.append(
                f"Position {step.position} | "
                f"Input: {step.symbol!r} | "
                f"Class: {step.symbol_class}"
            )

            lines.append(
                f"  Current states: {self._format_set(step.current_state)}"
            )

            lines.append(
                f"  Next states: {self._format_set(step.next_state)}"
            )

            lines.append(
                f"  Transition: "
                f"{'VALID' if step.accepted_transition else 'INVALID'}"
            )
            lines.append("")

        lines.append(
            f"Final NFA states: {self._format_set(nfa_result.final_state)}"
        )

        if nfa_result.rejection_reason:
            lines.append(
                f"Reason: {nfa_result.rejection_reason}"
            )

        lines.append("")
        lines.append("DFA EXECUTION HISTORY")
        lines.append("-" * 58)

        for step in dfa_result.transition_history:

            lines.append(
                f"Position {step.position} | "
                f"Input: {step.symbol!r} | "
                f"Class: {step.symbol_class}"
            )

            lines.append(
                f"  Current state: {step.current_state}"
            )

            lines.append(
                f"  Next state: {step.next_state}"
            )

            lines.append(
                f"  Transition: "
                f"{'VALID' if step.accepted_transition else 'INVALID'}"
            )
            lines.append("")

        lines.append(
            f"Final DFA state: {dfa_result.final_state}"
        )

        if dfa_result.rejection_reason:
            lines.append(
                f"Reason: {dfa_result.rejection_reason}"
            )

        output = "\n".join(lines)

        self.simulation_output.configure(
            state="normal",
        )
        self.simulation_output.delete(
            "1.0",
            "end",
        )
        self.simulation_output.insert(
            "1.0",
            output,
        )
        self.simulation_output.configure(
            state="disabled",
        )

    # ==================================================
    # HELPERS
    # ==================================================

    @staticmethod
    def _format_set(values):

        if values is None:
            return "∅"

        if isinstance(values, str):
            return values

        values = sorted(values)

        if not values:
            return "∅"

        return "{ " + ", ".join(values) + " }"

    def _show_information(self, parent, title, message):

        p = self.palette

        card = ctk.CTkFrame(
            parent,
            fg_color=p["surface_alt"],
            corner_radius=10,
        )
        card.pack(
            fill="x",
            padx=12,
            pady=12,
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=p["text"],
        ).pack(
            anchor="w",
            padx=15,
            pady=(12, 5),
        )

        ctk.CTkLabel(
            card,
            text=message,
            font=ctk.CTkFont(size=11),
            text_color=p["text_secondary"],
            justify="left",
        ).pack(
            anchor="w",
            padx=15,
            pady=(0, 14),
        )
