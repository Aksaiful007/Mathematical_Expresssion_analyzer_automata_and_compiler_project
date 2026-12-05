
"""
Reusable dashboard metric card.

Displays a title, a prominent metric value, and a short description.
"""

import customtkinter as ctk


class MetricCard(ctk.CTkFrame):
    """Modern dashboard card for displaying a single metric."""

    def __init__(
        self,
        parent,
        title: str,
        value: str | int,
        description: str,
        accent: str = "#4DA3FF",
        palette: dict | None = None,
        **kwargs
    ):
        self.palette = palette or {}

        self.surface = self.palette.get("surface", "#111B2E")
        self.border = self.palette.get("border", "#263750")
        self.text = self.palette.get("text", "#EAF2FF")
        self.muted = self.palette.get("muted", "#91A3BA")

        super().__init__(
            parent,
            fg_color=self.surface,
            border_color=self.border,
            border_width=1,
            corner_radius=16,
            **kwargs
        )

        self.accent = accent

        self.grid_columnconfigure(0, weight=1)

        # Top accent indicator
        self.accent_line = ctk.CTkFrame(
            self,
            width=36,
            height=4,
            corner_radius=4,
            fg_color=self.accent
        )
        self.accent_line.grid(
            row=0,
            column=0,
            sticky="w",
            padx=18,
            pady=(18, 14)
        )

        # Metric title
        self.title_label = ctk.CTkLabel(
            self,
            text=title.upper(),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.muted,
            anchor="w"
        )
        self.title_label.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 5)
        )

        # Metric value
        self.value_label = ctk.CTkLabel(
            self,
            text=str(value),
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color=self.text,
            anchor="w"
        )
        self.value_label.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 5)
        )

        # Supporting description
        self.description_label = ctk.CTkLabel(
            self,
            text=description,
            font=ctk.CTkFont(size=12),
            text_color=self.muted,
            anchor="w",
            wraplength=220
        )
        self.description_label.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=18,
            pady=(0, 18)
        )

    def update_value(self, value: str | int):
        """Update the displayed metric."""
        self.value_label.configure(text=str(value))

    def update_description(self, description: str):
        """Update the supporting description."""
        self.description_label.configure(text=description)

    def update_theme(self, palette: dict):
        """Apply updated colors when the application theme changes."""
        self.palette = palette

        self.surface = palette.get("surface", self.surface)
        self.border = palette.get("border", self.border)
        self.text = palette.get("text", self.text)
        self.muted = palette.get("muted", self.muted)

        self.configure(
            fg_color=self.surface,
            border_color=self.border
        )

        self.title_label.configure(text_color=self.muted)
        self.value_label.configure(text_color=self.text)
        self.description_label.configure(text_color=self.muted)
