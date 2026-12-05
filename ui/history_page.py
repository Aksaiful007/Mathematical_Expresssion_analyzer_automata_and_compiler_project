
"""
Mathematical Expression Analyzer

Module: history_page.py
Purpose: Displays and manages persistent expression analysis history.
"""

import json
import tkinter.messagebox as messagebox

import customtkinter as ctk

from core.history_manager import HistoryManager


class HistoryPage(ctk.CTkFrame):

    def __init__(self, master, palette=None, **kwargs):

        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        self.palette = palette or {}
        self.manager = HistoryManager()
        self.selected_record_id = None
        self.records = []

        self.colors = {
            "surface": self.palette.get("surface", "#111C2E"),
            "background": self.palette.get("background", "#0B1220"),
            "border": self.palette.get("border", "#263750"),
            "text": self.palette.get("text", "#E6EDF7"),
            "secondary": self.palette.get("text_secondary", "#91A3BB"),
            "muted": self.palette.get("muted", "#71839D"),
            "primary": self.palette.get("primary", "#3B82F6"),
            "primary_hover": self.palette.get("primary_hover", "#2563EB"),
            "green": self.palette.get("success", "#22C55E"),
            "red": self.palette.get("danger", "#F87171"),
            "yellow": self.palette.get("warning", "#FBBF24"),
            "panel_alt": self.palette.get("surface_alt", "#162338")
        }

        self._build_ui()
        self.refresh_history()

    # =========================================================
    # UI
    # =========================================================

    def _build_ui(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_statistics()
        self._build_content()

    def _build_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=22,
            pady=(18, 12)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Analysis History",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=self.colors["text"]
        ).grid(
            row=0,
            column=0,
            sticky="w"
        )

        ctk.CTkLabel(
            header,
            text=(
                "Review previous expressions, results, "
                "and analysis diagnostics."
            ),
            font=ctk.CTkFont(size=12),
            text_color=self.colors["secondary"]
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(5, 0)
        )

        ctk.CTkButton(
            header,
            text="↻  Refresh",
            width=105,
            height=34,
            fg_color=self.colors["panel_alt"],
            hover_color=self.colors["border"],
            text_color=self.colors["text"],
            command=self.refresh_history
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            padx=(12, 0)
        )

    def _build_statistics(self):

        self.stats_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.stats_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=22,
            pady=(0, 12)
        )

        for column in range(4):
            self.stats_frame.grid_columnconfigure(
                column,
                weight=1
            )

        self.stat_labels = {}

        stat_definitions = [
            ("total", "TOTAL RECORDS", "0", self.colors["text"]),
            ("successful", "SUCCESSFUL", "0", self.colors["green"]),
            ("failed", "FAILED", "0", self.colors["red"]),
            ("success_rate", "SUCCESS RATE", "0%", self.colors["primary"])
        ]

        for column, (key, heading, initial, color) in enumerate(
            stat_definitions
        ):

            card = ctk.CTkFrame(
                self.stats_frame,
                fg_color=self.colors["surface"],
                corner_radius=12,
                border_width=1,
                border_color=self.colors["border"]
            )
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=(0 if column == 0 else 7, 7),
                pady=3
            )

            ctk.CTkLabel(
                card,
                text=heading,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self.colors["secondary"]
            ).pack(
                anchor="w",
                padx=13,
                pady=(11, 2)
            )

            value_label = ctk.CTkLabel(
                card,
                text=initial,
                font=ctk.CTkFont(size=21, weight="bold"),
                text_color=color
            )
            value_label.pack(
                anchor="w",
                padx=13,
                pady=(0, 11)
            )

            self.stat_labels[key] = value_label

    def _build_content(self):

        content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        content.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=22,
            pady=(0, 18)
        )

        content.grid_columnconfigure(0, weight=5)
        content.grid_columnconfigure(1, weight=6)
        content.grid_rowconfigure(0, weight=1)

        self._build_record_list(content)
        self._build_detail_panel(content)

    def _build_record_list(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=self.colors["surface"],
            corner_radius=12,
            border_width=1,
            border_color=self.colors["border"]
        )
        panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 7)
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            panel,
            text="SAVED ANALYSES",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.colors["secondary"]
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=14,
            pady=(14, 8)
        )

        search_row = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        search_row.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=12,
            pady=(0, 9)
        )
        search_row.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_row,
            height=36,
            placeholder_text="Search expressions, status, errors...",
            fg_color=self.colors["panel_alt"],
            border_color=self.colors["border"],
            text_color=self.colors["text"]
        )
        self.search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 7)
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self._search_history()
        )

        ctk.CTkButton(
            search_row,
            text="Clear",
            width=55,
            height=34,
            fg_color=self.colors["panel_alt"],
            hover_color=self.colors["border"],
            text_color=self.colors["text"],
            command=self._clear_search
        ).grid(
            row=0,
            column=1
        )

        self.record_list = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent",
            corner_radius=8
        )
        self.record_list.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=8,
            pady=(0, 8)
        )
        self.record_list.grid_columnconfigure(0, weight=1)

        actions = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        actions.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=12,
            pady=(0, 12)
        )

        ctk.CTkButton(
            actions,
            text="Delete Selected",
            height=34,
            fg_color="#7F1D1D",
            hover_color="#991B1B",
            text_color="#FFFFFF",
            command=self.delete_selected
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 5)
        )

        ctk.CTkButton(
            actions,
            text="Clear All",
            height=34,
            fg_color=self.colors["panel_alt"],
            hover_color=self.colors["border"],
            text_color=self.colors["red"],
            command=self.clear_all
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(5, 0)
        )

    def _build_detail_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=self.colors["surface"],
            corner_radius=12,
            border_width=1,
            border_color=self.colors["border"]
        )
        panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(7, 0)
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            panel,
            text="ANALYSIS DETAILS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.colors["secondary"]
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=16,
            pady=(14, 8)
        )

        self.detail_output = ctk.CTkTextbox(
            panel,
            fg_color=self.colors["panel_alt"],
            text_color=self.colors["text"],
            border_width=1,
            border_color=self.colors["border"],
            corner_radius=9,
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            ),
            wrap="word"
        )
        self.detail_output.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )

        self._set_details(
            "Select a saved analysis from the list to inspect its details."
        )

    # =========================================================
    # DATA REFRESH
    # =========================================================

    def refresh_history(self):

        try:

            self.records = self.manager.get_all_records()
            statistics = self.manager.get_statistics()

            self._update_statistics(statistics)
            self._render_records(self.records)

            if self.selected_record_id:

                selected = self.manager.get_record(
                    self.selected_record_id
                )

                if selected:
                    self._show_record_details(selected)
                else:
                    self.selected_record_id = None
                    self._set_details(
                        "The selected record is no longer available."
                    )

        except Exception as error:

            self._render_records([])

            self._set_details(
                f"Could not load analysis history.\n\n{error}"
            )

    def _update_statistics(self, statistics):

        self.stat_labels["total"].configure(
            text=str(statistics["total"])
        )

        self.stat_labels["successful"].configure(
            text=str(statistics["successful"])
        )

        self.stat_labels["failed"].configure(
            text=str(statistics["failed"])
        )

        self.stat_labels["success_rate"].configure(
            text=f'{statistics["success_rate"]}%'
        )

    # =========================================================
    # SEARCH AND RECORD LIST
    # =========================================================

    def _search_history(self):

        query = self.search_entry.get()

        try:
            matches = self.manager.search_records(query)
            self._render_records(matches)

        except Exception as error:
            self._set_details(
                f"Search failed:\n\n{error}"
            )

    def _clear_search(self):

        self.search_entry.delete(0, "end")
        self.refresh_history()

    def _render_records(self, records):

        for widget in self.record_list.winfo_children():
            widget.destroy()

        if not records:

            ctk.CTkLabel(
                self.record_list,
                text="No matching analysis records.",
                text_color=self.colors["muted"],
                font=ctk.CTkFont(size=12)
            ).grid(
                row=0,
                column=0,
                pady=30
            )

            return

        for index, record in enumerate(records):

            self._create_record_item(
                record,
                index
            )

    def _create_record_item(self, record, index):

        selected = (
            record.get("id") == self.selected_record_id
        )

        status = record.get("status", "UNKNOWN")

        status_color = (
            self.colors["green"]
            if status == "SUCCESS"
            else self.colors["red"]
        )

        background = (
            self.colors["panel_alt"]
            if selected
            else self.colors["surface"]
        )

        item = ctk.CTkFrame(
            self.record_list,
            fg_color=background,
            corner_radius=9,
            border_width=1,
            border_color=(
                self.colors["primary"]
                if selected
                else self.colors["border"]
            )
        )
        item.grid(
            row=index,
            column=0,
            sticky="ew",
            padx=3,
            pady=4
        )
        item.grid_columnconfigure(0, weight=1)

        expression = record.get(
            "expression",
            "(Unknown expression)"
        )

        timestamp = record.get(
            "timestamp",
            "Unknown date"
        )

        if len(expression) > 37:
            expression = expression[:34] + "..."

        ctk.CTkLabel(
            item,
            text=expression,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.colors["text"],
            anchor="w"
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=11,
            pady=(9, 2)
        )

        ctk.CTkLabel(
            item,
            text=timestamp,
            font=ctk.CTkFont(size=10),
            text_color=self.colors["muted"],
            anchor="w"
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=11,
            pady=(0, 9)
        )

        ctk.CTkLabel(
            item,
            text=status,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=status_color
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            padx=10
        )

        item.bind(
            "<Button-1>",
            lambda event, current=record: self.select_record(current)
        )

        for child in item.winfo_children():
            child.bind(
                "<Button-1>",
                lambda event, current=record: self.select_record(current)
            )

    # =========================================================
    # RECORD DETAILS
    # =========================================================

    def select_record(self, record):

        self.selected_record_id = record.get("id")

        self._render_records(
            self.manager.search_records(
                self.search_entry.get()
            )
        )

        self._show_record_details(record)

    def _show_record_details(self, record):

        result = record.get("result", {})
        errors = record.get("errors", [])

        lines = [
            "ANALYSIS RECORD",
            "=" * 45,
            "",
            f"Record ID: {record.get('id', 'N/A')}",
            f"Date: {record.get('timestamp', 'N/A')}",
            f"Status: {record.get('status', 'UNKNOWN')}",
            "",
            "EXPRESSION",
            "-" * 45,
            record.get("expression", "N/A"),
            "",
            "RESULT",
            "-" * 45
        ]

        if isinstance(result, dict):

            value = result.get(
                "formatted_value",
                result.get(
                    "value",
                    result.get("final_result", "N/A")
                )
            )

            lines.append(f"Value: {value}")

            if "success" in result:
                lines.append(
                    f"Evaluation success: {result['success']}"
                )

            lines.extend([
                "",
                "STORED RESULT DATA",
                "-" * 45,
                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False,
                    default=str
                )
            ])

        else:
            lines.append(str(result))

        lines.extend([
            "",
            "ERRORS",
            "-" * 45
        ])

        if errors:
            lines.extend(
                f"- {error}"
                for error in errors
            )
        else:
            lines.append("No recorded errors.")

        metadata = record.get("metadata", {})

        if metadata:
            lines.extend([
                "",
                "METADATA",
                "-" * 45,
                json.dumps(
                    metadata,
                    indent=4,
                    ensure_ascii=False,
                    default=str
                )
            ])

        self._set_details("\n".join(lines))

    def _set_details(self, content):

        self.detail_output.configure(state="normal")
        self.detail_output.delete("1.0", "end")
        self.detail_output.insert("1.0", content)
        self.detail_output.configure(state="disabled")

    # =========================================================
    # DELETE OPERATIONS
    # =========================================================

    def delete_selected(self):

        if not self.selected_record_id:

            messagebox.showinfo(
                "No Selection",
                "Please select an analysis record first."
            )
            return

        confirmed = messagebox.askyesno(
            "Delete Analysis",
            "Are you sure you want to delete the selected record?"
        )

        if not confirmed:
            return

        try:

            deleted = self.manager.delete_record(
                self.selected_record_id
            )

            if deleted:

                self.selected_record_id = None

                self._set_details(
                    "The selected analysis record has been deleted."
                )

                self.refresh_history()

        except Exception as error:

            messagebox.showerror(
                "Delete Failed",
                str(error)
            )

    def clear_all(self):

        if not self.records:

            messagebox.showinfo(
                "History Empty",
                "There are no records to clear."
            )
            return

        confirmed = messagebox.askyesno(
            "Clear Analysis History",
            "This will permanently delete all saved analysis records.\n\n"
            "Do you want to continue?"
        )

        if not confirmed:
            return

        try:

            self.manager.clear_history()

            self.selected_record_id = None

            self._set_details(
                "All analysis history records have been cleared."
            )

            self.refresh_history()

        except Exception as error:

            messagebox.showerror(
                "Clear Failed",
                str(error)
            )
