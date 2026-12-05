
"""
Mathematical Expression Analyzer

Module: reports_page.py
Purpose: Displays analysis reports, statistics, filters, and export options.
"""

from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.report_generator import ReportGenerator


class ReportsPage(ctk.CTkFrame):

    def __init__(self, master, palette=None, **kwargs):
        super().__init__(master, **kwargs)

        self.palette = palette or {}
        self.generator = ReportGenerator()
        self.current_filter = "ALL"

        self.colors = {
            "background": self._get_color(
                ("background", "bg", "bg_primary"),
                "#0B1220"
            ),
            "surface": self._get_color(
                ("surface", "card", "panel", "bg_secondary"),
                "#111C2E"
            ),
            "surface_alt": self._get_color(
                ("surface_alt", "card_alt", "panel_alt"),
                "#17243A"
            ),
            "text": self._get_color(
                ("text", "text_primary", "foreground"),
                "#F1F5F9"
            ),
            "muted": self._get_color(
                ("muted", "text_secondary", "secondary_text"),
                "#94A3B8"
            ),
            "accent": self._get_color(
                ("accent", "primary", "cyan"),
                "#38BDF8"
            ),
            "success": self._get_color(
                ("success", "green"),
                "#22C55E"
            ),
            "danger": self._get_color(
                ("danger", "error", "red"),
                "#EF4444"
            ),
            "border": self._get_color(
                ("border", "outline"),
                "#26364D"
            ),
        }

        self.configure(fg_color=self.colors["background"])

        self._build_interface()
        self.refresh_reports()

    # =========================================================
    # COLOR HELPER
    # =========================================================

    def _get_color(self, keys, default):
        for key in keys:
            value = self.palette.get(key)
            if isinstance(value, str):
                return value
        return default

    # =========================================================
    # MAIN INTERFACE
    # =========================================================

    def _build_interface(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._build_header()
        self._build_statistics()
        self._build_toolbar()
        self._build_records_section()

    # =========================================================
    # HEADER
    # =========================================================

    def _build_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=25,
            pady=(20, 10)
        )

        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="Analysis Reports",
            font=ctk.CTkFont(size=27, weight="bold"),
            text_color=self.colors["text"]
        )
        title.grid(row=0, column=0, sticky="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Review, filter, and export your expression analysis records.",
            font=ctk.CTkFont(size=12),
            text_color=self.colors["muted"]
        )
        subtitle.grid(
            row=1,
            column=0,
            sticky="w",
            pady=(5, 0)
        )

        refresh_button = ctk.CTkButton(
            header,
            text="↻  Refresh",
            width=110,
            height=34,
            fg_color=self.colors["surface_alt"],
            hover_color=self.colors["border"],
            text_color=self.colors["text"],
            command=self.refresh_reports
        )
        refresh_button.grid(
            row=0,
            column=1,
            rowspan=2,
            padx=(15, 0)
        )

    # =========================================================
    # STATISTICS
    # =========================================================

    def _build_statistics(self):

        self.stats_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.stats_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=25,
            pady=12
        )

        self.stats_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        definitions = [
            ("total", "TOTAL ANALYSES", "0", self.colors["accent"]),
            ("successful", "SUCCESSFUL", "0", self.colors["success"]),
            ("failed", "FAILED", "0", self.colors["danger"]),
            ("success_rate", "SUCCESS RATE", "0%", self.colors["accent"]),
        ]

        self.stat_values = {}

        for index, (key, heading, initial, accent) in enumerate(definitions):

            card = ctk.CTkFrame(
                self.stats_frame,
                fg_color=self.colors["surface"],
                corner_radius=12,
                border_width=1,
                border_color=self.colors["border"]
            )
            card.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=heading,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self.colors["muted"]
            ).pack(
                anchor="w",
                padx=15,
                pady=(15, 5)
            )

            value_label = ctk.CTkLabel(
                card,
                text=initial,
                font=ctk.CTkFont(size=25, weight="bold"),
                text_color=accent
            )
            value_label.pack(
                anchor="w",
                padx=15,
                pady=(0, 15)
            )

            self.stat_values[key] = value_label

    # =========================================================
    # TOOLBAR AND FILTER
    # =========================================================

    def _build_toolbar(self):

        toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        toolbar.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=25,
            pady=(8, 12)
        )

        toolbar.grid_columnconfigure(0, weight=1)

        filter_section = ctk.CTkFrame(
            toolbar,
            fg_color="transparent"
        )
        filter_section.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            filter_section,
            text="Filter records:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.colors["text"]
        ).pack(side="left", padx=(0, 10))

        self.filter_menu = ctk.CTkOptionMenu(
            filter_section,
            values=["ALL", "SUCCESS", "FAILED"],
            width=125,
            height=32,
            fg_color=self.colors["surface_alt"],
            button_color=self.colors["accent"],
            button_hover_color=self.colors["border"],
            text_color=self.colors["text"],
            command=self._on_filter_change
        )
        self.filter_menu.set("ALL")
        self.filter_menu.pack(side="left")

        export_section = ctk.CTkFrame(
            toolbar,
            fg_color="transparent"
        )
        export_section.grid(row=0, column=1, sticky="e")

        export_buttons = [
            ("Export CSV", self.export_csv),
            ("Export JSON", self.export_json),
            ("Export HTML", self.export_html),
        ]

        for text, command in export_buttons:

            button = ctk.CTkButton(
                export_section,
                text=text,
                width=105,
                height=32,
                fg_color=self.colors["surface_alt"],
                hover_color=self.colors["border"],
                text_color=self.colors["text"],
                command=command
            )
            button.pack(side="left", padx=4)

    # =========================================================
    # RECORDS SECTION
    # =========================================================

    def _build_records_section(self):

        self.records_container = ctk.CTkFrame(
            self,
            fg_color=self.colors["surface"],
            corner_radius=12,
            border_width=1,
            border_color=self.colors["border"]
        )
        self.records_container.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(5, 20)
        )

        self.records_container.grid_columnconfigure(0, weight=1)
        self.records_container.grid_rowconfigure(1, weight=1)

        section_header = ctk.CTkFrame(
            self.records_container,
            fg_color="transparent"
        )
        section_header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=18,
            pady=(15, 10)
        )

        section_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            section_header,
            text="Analysis Records",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=self.colors["text"]
        ).grid(row=0, column=0, sticky="w")

        self.record_count_label = ctk.CTkLabel(
            section_header,
            text="0 records",
            font=ctk.CTkFont(size=11),
            text_color=self.colors["muted"]
        )
        self.record_count_label.grid(row=0, column=1, sticky="e")

        self.records_scroll = ctk.CTkScrollableFrame(
            self.records_container,
            fg_color="transparent"
        )
        self.records_scroll.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )
        self.records_scroll.grid_columnconfigure(0, weight=1)

    # =========================================================
    # DATA REFRESH
    # =========================================================

    def refresh_reports(self):

        try:
            data = self.generator.get_report_data(
                status=self.current_filter
            )

            statistics = data["statistics"]
            records = data["records"]

            self.stat_values["total"].configure(
                text=str(statistics.get("total", 0))
            )
            self.stat_values["successful"].configure(
                text=str(statistics.get("successful", 0))
            )
            self.stat_values["failed"].configure(
                text=str(statistics.get("failed", 0))
            )
            self.stat_values["success_rate"].configure(
                text=f"{statistics.get('success_rate', 0)}%"
            )

            self._display_records(records)

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                f"Could not load report data:\n\n{error}"
            )

    # =========================================================
    # FILTER
    # =========================================================

    def _on_filter_change(self, selected_filter):

        self.current_filter = selected_filter
        self.refresh_reports()

    # =========================================================
    # DISPLAY RECORDS
    # =========================================================

    def _display_records(self, records):

        for widget in self.records_scroll.winfo_children():
            widget.destroy()

        self.record_count_label.configure(
            text=f"{len(records)} records"
        )

        if not records:

            empty_label = ctk.CTkLabel(
                self.records_scroll,
                text="No analysis records found.\n"
                     "Run an expression analysis to generate report data.",
                font=ctk.CTkFont(size=13),
                text_color=self.colors["muted"],
                justify="center"
            )
            empty_label.grid(
                row=0,
                column=0,
                pady=60
            )
            return

        for index, record in enumerate(records):

            self._create_record_card(record, index)

    def _create_record_card(self, record, index):

        status = str(record.get("status", "UNKNOWN")).upper()

        status_color = (
            self.colors["success"]
            if status == "SUCCESS"
            else self.colors["danger"]
        )

        card = ctk.CTkFrame(
            self.records_scroll,
            fg_color=self.colors["surface_alt"],
            corner_radius=10,
            border_width=1,
            border_color=self.colors["border"]
        )
        card.grid(
            row=index,
            column=0,
            sticky="ew",
            padx=5,
            pady=6
        )

        card.grid_columnconfigure(0, weight=1)

        expression = str(record.get("expression", "Unknown expression"))
        timestamp = self._format_timestamp(record.get("timestamp", ""))

        result = self._format_result(record)
        errors = self._format_errors(record)

        top_row = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        top_row.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(12, 5)
        )
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text=expression,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors["text"],
            anchor="w",
            wraplength=650
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            top_row,
            text=status,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=status_color,
            fg_color=self.colors["background"],
            corner_radius=6
        ).grid(
            row=0,
            column=1,
            sticky="e",
            padx=(10, 0),
            ipadx=9,
            ipady=5
        )

        ctk.CTkLabel(
            card,
            text=f"Result: {result}",
            font=ctk.CTkFont(size=12),
            text_color=self.colors["muted"],
            anchor="w",
            wraplength=800
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            padx=14,
            pady=3
        )

        if errors:
            ctk.CTkLabel(
                card,
                text=f"Errors: {errors}",
                font=ctk.CTkFont(size=11),
                text_color=self.colors["danger"],
                anchor="w",
                wraplength=800
            ).grid(
                row=2,
                column=0,
                sticky="ew",
                padx=14,
                pady=3
            )

        ctk.CTkLabel(
            card,
            text=timestamp,
            font=ctk.CTkFont(size=10),
            text_color=self.colors["muted"],
            anchor="w"
        ).grid(
            row=3,
            column=0,
            sticky="ew",
            padx=14,
            pady=(4, 12)
        )

    # =========================================================
    # RECORD FORMATTING
    # =========================================================

    def _format_result(self, record):

        result = record.get("result", {})

        if isinstance(result, dict):

            for key in (
                "formatted_value",
                "value",
                "final_result",
                "result"
            ):
                if result.get(key) is not None:
                    return str(result[key])

            return "N/A"

        if result is None:
            return "N/A"

        return str(result)

    def _format_errors(self, record):

        errors = record.get("errors", [])

        if not errors:
            return ""

        if isinstance(errors, (list, tuple)):
            return "; ".join(str(error) for error in errors)

        return str(errors)

    def _format_timestamp(self, timestamp):

        if not timestamp:
            return "Date unavailable"

        try:
            parsed = datetime.fromisoformat(
                str(timestamp).replace("Z", "+00:00")
            )
            return parsed.astimezone().strftime(
                "%d %b %Y  |  %I:%M %p"
            )
        except (ValueError, TypeError):
            return str(timestamp)

    # =========================================================
    # EXPORT HELPERS
    # =========================================================

    def _export_report(self, file_type, extension, export_method):

        default_name = (
            f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            f".{extension}"
        )

        output_path = filedialog.asksaveasfilename(
            title=f"Export {file_type} Report",
            initialdir=str(Path("data").resolve()),
            initialfile=default_name,
            defaultextension=f".{extension}",
            filetypes=[
                (f"{file_type} files", f"*.{extension}"),
                ("All files", "*.*")
            ]
        )

        if not output_path:
            return

        try:
            exported_path = export_method(
                output_path,
                status=self.current_filter
            )

            messagebox.showinfo(
                "Export Successful",
                f"Your {file_type} report was exported successfully.\n\n"
                f"Location:\n{exported_path}"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Could not export the {file_type} report:\n\n{error}"
            )

    def export_csv(self):
        self._export_report(
            "CSV",
            "csv",
            self.generator.export_csv
        )

    def export_json(self):
        self._export_report(
            "JSON",
            "json",
            self.generator.export_json
        )

    def export_html(self):
        self._export_report(
            "HTML",
            "html",
            self.generator.export_html
        )
