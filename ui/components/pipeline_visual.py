
"""
Pipeline visualization component.

Displays the major processing stages of the
Mathematical Expression Analyzer.
"""

import customtkinter as ctk


class PipelineVisual(ctk.CTkFrame):
    """Displays a connected visual representation of the analyzer pipeline."""

    DEFAULT_STAGES = [
        ("Automata", "Pattern Recognition"),
        ("Lexer", "Tokenization"),
        ("Parser", "Syntax Analysis"),
        ("Semantic", "Meaning Validation"),
        ("Intermediate Code", "TAC Generation"),
        ("Optimizer", "Code Optimization"),
        ("Evaluation", "Final Result"),
    ]

    STATUS_COLORS = {
        "READY": "#36C995",
        "ACTIVE": "#4DA3FF",
        "PENDING": "#91A3BA",
        "ERROR": "#F16D7A",
    }

    def __init__(
        self,
        parent,
        palette: dict | None = None,
        stages=None,
        **kwargs
    ):
        self.palette = palette or {}

        self.surface = self.palette.get("surface", "#111B2E")
        self.border = self.palette.get("border", "#263750")
        self.text = self.palette.get("text", "#EAF2FF")
        self.muted = self.palette.get("muted", "#91A3BA")
        self.panel = self.palette.get("panel", "#17243A")

        super().__init__(
            parent,
            fg_color=self.surface,
            border_color=self.border,
            border_width=1,
            corner_radius=16,
            **kwargs
        )

        self.stages = stages or self.DEFAULT_STAGES
        self.stage_widgets = {}

        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_pipeline()

    def _build_header(self):
        """Build the component heading."""

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(18, 14)
        )

        header.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            header,
            text="ANALYSIS PIPELINE",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.text,
            anchor="w"
        )
        self.title_label.grid(
            row=0,
            column=0,
            sticky="w"
        )

        self.subtitle_label = ctk.CTkLabel(
            header,
            text="Expression processing workflow",
            font=ctk.CTkFont(size=11),
            text_color=self.muted,
            anchor="w"
        )
        self.subtitle_label.grid(
            row=1,
            column=0,
            sticky="w",
            pady=(4, 0)
        )

    def _build_pipeline(self):
        """Build connected stage cards."""

        pipeline_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        pipeline_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=16,
            pady=(0, 20)
        )

        total_columns = len(self.stages) * 2 - 1

        for column in range(total_columns):
            pipeline_frame.grid_columnconfigure(
                column,
                weight=1
            )

        for index, (name, description) in enumerate(self.stages):
            card_column = index * 2

            card = ctk.CTkFrame(
                pipeline_frame,
                fg_color=self.panel,
                border_color=self.border,
                border_width=1,
                corner_radius=12
            )
            card.grid(
                row=0,
                column=card_column,
                sticky="nsew",
                padx=2,
                pady=3
            )

            card.grid_columnconfigure(0, weight=1)

            stage_number = ctk.CTkLabel(
                card,
                text=f"{index + 1:02d}",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#4DA3FF"
            )
            stage_number.grid(
                row=0,
                column=0,
                sticky="w",
                padx=10,
                pady=(10, 4)
            )

            stage_name = ctk.CTkLabel(
                card,
                text=name,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=self.text,
                anchor="w",
                wraplength=105
            )
            stage_name.grid(
                row=1,
                column=0,
                sticky="ew",
                padx=10,
                pady=(0, 4)
            )

            stage_description = ctk.CTkLabel(
                card,
                text=description,
                font=ctk.CTkFont(size=9),
                text_color=self.muted,
                anchor="w",
                wraplength=105
            )
            stage_description.grid(
                row=2,
                column=0,
                sticky="ew",
                padx=10,
                pady=(0, 8)
            )

            status_label = ctk.CTkLabel(
                card,
                text="● READY",
                font=ctk.CTkFont(size=9, weight="bold"),
                text_color=self.STATUS_COLORS["READY"],
                anchor="w"
            )
            status_label.grid(
                row=3,
                column=0,
                sticky="w",
                padx=10,
                pady=(0, 10)
            )

            self.stage_widgets[name] = {
                "card": card,
                "number": stage_number,
                "name": stage_name,
                "description": stage_description,
                "status": status_label,
                "current_status": "READY",
            }

            # Add connector between consecutive stages.
            if index < len(self.stages) - 1:
                arrow = ctk.CTkLabel(
                    pipeline_frame,
                    text="›",
                    font=ctk.CTkFont(size=22, weight="bold"),
                    text_color="#4DA3FF"
                )
                arrow.grid(
                    row=0,
                    column=card_column + 1,
                    padx=0
                )

    def update_stage(self, stage_name: str, status: str):
        """
        Update one pipeline stage.

        Supported statuses:
        READY, ACTIVE, PENDING, ERROR
        """

        if stage_name not in self.stage_widgets:
            raise ValueError(
                f"Unknown pipeline stage: {stage_name}"
            )

        status = status.upper()

        if status not in self.STATUS_COLORS:
            raise ValueError(
                f"Unsupported status: {status}"
            )

        stage = self.stage_widgets[stage_name]

        stage["current_status"] = status
        stage["status"].configure(
            text=f"● {status}",
            text_color=self.STATUS_COLORS[status]
        )

    def update_theme(self, palette: dict):
        """Update component colors when the application theme changes."""

        self.palette = palette

        self.surface = palette.get("surface", self.surface)
        self.border = palette.get("border", self.border)
        self.text = palette.get("text", self.text)
        self.muted = palette.get("muted", self.muted)
        self.panel = palette.get("panel", self.panel)

        self.configure(
            fg_color=self.surface,
            border_color=self.border
        )

        self.title_label.configure(
            text_color=self.text
        )
        self.subtitle_label.configure(
            text_color=self.muted
        )

        for stage in self.stage_widgets.values():
            stage["card"].configure(
                fg_color=self.panel,
                border_color=self.border
            )
            stage["name"].configure(
                text_color=self.text
            )
            stage["description"].configure(
                text_color=self.muted
            )
