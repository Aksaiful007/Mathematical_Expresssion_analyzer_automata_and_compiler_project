
"""
Mathematical Expression Analyzer

Module: ui/dashboard.py
Purpose: Integrated application overview dashboard.
"""

import customtkinter as ctk

from datetime import datetime, timedelta

from core.history_manager import HistoryManager

from ui.components.metric_card import MetricCard
from ui.components.workspace_card import WorkspaceCard
from ui.components.pipeline_visual import PipelineVisual
from ui.components.activity_chart import ActivityChart


class DashboardPage(ctk.CTkScrollableFrame):
    """Main overview dashboard for the Mathematical Expression Analyzer."""

    def __init__(self, master, palette, on_navigate):
        super().__init__(
            master,
            fg_color="transparent",
            scrollbar_button_color=palette["border"],
            scrollbar_button_hover_color=palette["muted"],
        )

        self.palette = palette
        self.on_navigate = on_navigate

        self.metric_cards = {}
        self.workspace_cards = {}

        # Shared persistent analysis history
        self.history_manager = HistoryManager()

        self._build()

    # ---------------------------------------------------------
    # MAIN DASHBOARD
    # ---------------------------------------------------------

    def _build(self):
        self.grid_columnconfigure(0, weight=1)

        self._build_welcome_section()
        self._build_metrics()
        self._build_workspace()
        self._build_pipeline()
        self._build_activity_section()
        self._build_project_status()

        # Load actual saved data after all widgets are created.
        self._refresh_dashboard()

    # ---------------------------------------------------------
    # WELCOME SECTION
    # ---------------------------------------------------------

    def _build_welcome_section(self):

        p = self.palette

        welcome = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        welcome.pack(
            fill="x",
            pady=(18, 22),
        )

        welcome.grid_columnconfigure(0, weight=1)

        information = ctk.CTkFrame(
            welcome,
            fg_color="transparent",
        )

        information.grid(
            row=0,
            column=0,
            sticky="w",
        )

        ctk.CTkLabel(
            information,
            text="Welcome to MathFlow",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=p["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            information,
            text=(
                "Explore mathematical expressions through "
                "Automata Theory and Compiler Design."
            ),
            font=ctk.CTkFont(size=12),
            text_color=p["text_secondary"],
        ).pack(
            anchor="w",
            pady=(6, 0),
        )

        self.refresh_button = ctk.CTkButton(
            welcome,
            text="↻  Refresh",
            width=105,
            height=34,
            corner_radius=8,
            fg_color=p["surface"],
            hover_color=p["border"],
            text_color=p["text"],
            border_width=1,
            border_color=p["border"],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._refresh_dashboard,
        )

        self.refresh_button.grid(
            row=0,
            column=1,
            sticky="e",
            padx=(10, 0),
        )

    # ---------------------------------------------------------
    # METRIC CARDS
    # ---------------------------------------------------------

    def _build_metrics(self):

        p = self.palette

        metrics_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        metrics_frame.pack(
            fill="x",
            pady=(0, 25),
        )

        metrics_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
            uniform="metrics",
        )

        metrics = [
            (
                "Total Analyses",
                "0",
                "Saved expression analyses",
                p["primary"],
            ),
            (
                "Successful",
                "0",
                "Successfully evaluated",
                p["success"],
            ),
            (
                "Failed",
                "0",
                "Analyses with errors",
                p["danger"],
            ),
            (
                "Success Rate",
                "0%",
                "Based on saved records",
                p["cyan"],
            ),
        ]

        for index, (title, value, description, accent) in enumerate(metrics):

            card = MetricCard(
                metrics_frame,
                title=title,
                value=value,
                description=description,
                accent=accent,
                palette=p,
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(
                    (0, 6) if index == 0
                    else (6, 6) if index < 3
                    else (6, 0)
                ),
            )

            self.metric_cards[title] = card

    # ---------------------------------------------------------
    # DYNAMIC DASHBOARD DATA
    # ---------------------------------------------------------

    def _refresh_dashboard(self):

        try:
            statistics = self.history_manager.get_statistics()

            total = statistics.get("total", 0)
            successful = statistics.get("successful", 0)
            failed = statistics.get("failed", 0)
            success_rate = statistics.get("success_rate", 0)

            self.metric_cards["Total Analyses"].update_value(
                str(total)
            )

            self.metric_cards["Total Analyses"].update_description(
                "Saved expression analyses"
            )

            self.metric_cards["Successful"].update_value(
                str(successful)
            )

            self.metric_cards["Successful"].update_description(
                f"{successful} successful analyses"
            )

            self.metric_cards["Failed"].update_value(
                str(failed)
            )

            self.metric_cards["Failed"].update_description(
                f"{failed} analyses with errors"
            )

            self.metric_cards["Success Rate"].update_value(
                f"{success_rate:g}%"
            )

            self.metric_cards["Success Rate"].update_description(
                "Based on saved records"
            )

            self._refresh_activity_chart()

        except Exception as error:

            print(
                f"Dashboard refresh error: {error}"
            )

    # ---------------------------------------------------------
    # SEVEN-DAY ACTIVITY DATA
    # ---------------------------------------------------------

    def _refresh_activity_chart(self):

        records = self.history_manager.get_all_records()

        today = datetime.now().astimezone().date()

        # Create the seven dates, including today.
        dates = [
            today - timedelta(days=offset)
            for offset in range(6, -1, -1)
        ]

        daily_counts = {
            current_date: 0
            for current_date in dates
        }

        for record in records:

            timestamp = record.get("timestamp")

            if not timestamp:
                continue

            try:
                parsed_timestamp = datetime.fromisoformat(
                    timestamp.replace("Z", "+00:00")
                )

                # Convert timezone-aware timestamps to local time.
                if parsed_timestamp.tzinfo is not None:
                    record_date = (
                        parsed_timestamp.astimezone().date()
                    )
                else:
                    record_date = parsed_timestamp.date()

                if record_date in daily_counts:
                    daily_counts[record_date] += 1

            except (ValueError, TypeError, AttributeError):
                continue

        labels = [
            current_date.strftime("%a")
            for current_date in dates
        ]

        values = [
            daily_counts[current_date]
            for current_date in dates
        ]

        self.activity_chart.update_chart(
            labels,
            values,
        )

    # ---------------------------------------------------------
    # WORKSPACE SECTION
    # ---------------------------------------------------------

    def _build_workspace(self):

        p = self.palette

        self._section_title("WORKSPACE")

        workspace_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        workspace_frame.pack(
            fill="x",
            pady=(0, 24),
        )

        workspace_frame.grid_columnconfigure(
            (0, 1),
            weight=1,
            uniform="workspace",
        )

        workspace_definitions = [
            {
                "title": "Expression Analyzer",
                "description": (
                    "Enter a mathematical expression and inspect "
                    "its complete analysis."
                ),
                "category": "ANALYSIS",
                "accent": p["primary"],
                "page": "Expression Analyzer",
            },
            {
                "title": "Automata Laboratory",
                "description": (
                    "Explore numeric recognition, NFA, DFA "
                    "and state transitions."
                ),
                "category": "AUTOMATA THEORY",
                "accent": p["cyan"],
                "page": "Automata Lab",
            },
            {
                "title": "Compiler Laboratory",
                "description": (
                    "Explore lexical, syntax and semantic analysis."
                ),
                "category": "COMPILER DESIGN",
                "accent": p["success"],
                "page": "Lexer",
            },
            {
                "title": "Code Engine",
                "description": (
                    "Inspect intermediate code, optimization "
                    "and expression evaluation."
                ),
                "category": "CODE GENERATION",
                "accent": p["warning"],
                "page": "Intermediate Code",
            },
        ]

        for index, definition in enumerate(workspace_definitions):

            row = index // 2
            column = index % 2

            card = WorkspaceCard(
                workspace_frame,
                title=definition["title"],
                description=definition["description"],
                category=definition["category"],
                accent=definition["accent"],
                status="READY",
                command=lambda page=definition["page"]: (
                    self.on_navigate(page)
                ),
                palette=p,
            )

            card.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=(
                    (0, 8) if column == 0
                    else (8, 0)
                ),
                pady=7,
            )

            self.workspace_cards[definition["title"]] = card

    # ---------------------------------------------------------
    # COMPILER PIPELINE
    # ---------------------------------------------------------

    def _build_pipeline(self):

        self._section_title("COMPILER PIPELINE")

        self.pipeline = PipelineVisual(
            self,
            palette=self.palette,
        )

        self.pipeline.pack(
            fill="x",
            pady=(0, 24),
        )

    # ---------------------------------------------------------
    # ANALYSIS ACTIVITY
    # ---------------------------------------------------------

    def _build_activity_section(self):

        self._section_title("ANALYSIS ACTIVITY")

        self.activity_chart = ActivityChart(
            self,
            palette=self.palette,
        )

        self.activity_chart.pack(
            fill="x",
            pady=(0, 24),
        )

    # ---------------------------------------------------------
    # PROJECT STATUS
    # ---------------------------------------------------------

    def _build_project_status(self):

        p = self.palette

        self._section_title("PROJECT STATUS")

        status_card = ctk.CTkFrame(
            self,
            fg_color=p["surface"],
            corner_radius=16,
            border_width=1,
            border_color=p["border"],
        )

        status_card.pack(
            fill="x",
            pady=(0, 20),
        )

        status_items = [
            (
                "Automata Theory Engine",
                "NFA, DFA and subset construction",
            ),
            (
                "Compiler Design Pipeline",
                "Lexer through expression evaluation",
            ),
            (
                "Automata–Compiler Integration",
                "Integrated expression analysis",
            ),
        ]

        for index, (title, description) in enumerate(status_items):

            self._status_row(
                status_card,
                title,
                description,
                last=(index == len(status_items) - 1),
            )

    # ---------------------------------------------------------
    # REUSABLE SECTION HEADING
    # ---------------------------------------------------------

    def _section_title(self, title):

        ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.palette["muted"],
        ).pack(
            anchor="w",
            pady=(0, 10),
        )

    # ---------------------------------------------------------
    # PROJECT STATUS ROW
    # ---------------------------------------------------------

    def _status_row(self, parent, title, description, last=False):

        p = self.palette

        row = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )

        row.pack(
            fill="x",
            padx=18,
            pady=12,
        )

        information = ctk.CTkFrame(
            row,
            fg_color="transparent",
        )

        information.pack(
            side="left",
            fill="x",
            expand=True,
        )

        ctk.CTkLabel(
            information,
            text=title,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=p["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            information,
            text=description,
            font=ctk.CTkFont(size=10),
            text_color=p["text_secondary"],
        ).pack(
            anchor="w",
            pady=(4, 0),
        )

        ctk.CTkLabel(
            row,
            text="● READY",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=p["success"],
        ).pack(
            side="right",
            padx=5,
        )

        if not last:

            ctk.CTkFrame(
                parent,
                height=1,
                fg_color=p["border"],
            ).pack(
                fill="x",
                padx=18,
            )
