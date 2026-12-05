
"""
Reusable workspace card for the main dashboard.

Displays a workspace title, description, status, and optional action.
"""

import customtkinter as ctk


class WorkspaceCard(ctk.CTkFrame):
    """Modern clickable dashboard workspace card."""

    def __init__(
        self,
        parent,
        title: str,
        description: str,
        category: str = "WORKSPACE",
        accent: str = "#4DA3FF",
        status: str = "READY",
        command=None,
        palette: dict | None = None,
        **kwargs
    ):
        self.palette = palette or {}

        self.surface = self.palette.get("surface", "#111B2E")
        self.border = self.palette.get("border", "#263750")
        self.text = self.palette.get("text", "#EAF2FF")
        self.muted = self.palette.get("muted", "#91A3BA")
        self.status_bg = self.palette.get("status_bg", "#173B36")
        self.status_text = self.palette.get("status_text", "#55D6A0")

        super().__init__(
            parent,
            fg_color=self.surface,
            border_color=self.border,
            border_width=1,
            corner_radius=16,
            **kwargs
        )

        self.title = title
        self.description = description
        self.category = category
        self.accent = accent
        self.status = status
        self.command = command

        self.grid_columnconfigure(0, weight=1)

        # Main content container
        self.content = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.content.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=18,
            pady=18
        )
        self.content.grid_columnconfigure(0, weight=1)

        # Category and status row
        self.top_row = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        self.top_row.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 16)
        )
        self.top_row.grid_columnconfigure(0, weight=1)

        self.category_label = ctk.CTkLabel(
            self.top_row,
            text=category.upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=accent
        )
        self.category_label.grid(
            row=0,
            column=0,
            sticky="w"
        )

        self.status_label = ctk.CTkLabel(
            self.top_row,
            text=f"● {status.upper()}",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=self.status_text,
            fg_color=self.status_bg,
            corner_radius=8,
            padx=9,
            pady=5
        )
        self.status_label.grid(
            row=0,
            column=1,
            sticky="e"
        )

        # Workspace title
        self.title_label = ctk.CTkLabel(
            self.content,
            text=title,
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=self.text,
            anchor="w"
        )
        self.title_label.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 7)
        )

        # Workspace description
        self.description_label = ctk.CTkLabel(
            self.content,
            text=description,
            font=ctk.CTkFont(size=12),
            text_color=self.muted,
            anchor="w",
            justify="left",
            wraplength=250
        )
        self.description_label.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 18)
        )

        # Bottom action row
        self.action_row = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        self.action_row.grid(
            row=3,
            column=0,
            sticky="ew"
        )
        self.action_row.grid_columnconfigure(0, weight=1)

        self.open_label = ctk.CTkLabel(
            self.action_row,
            text="OPEN WORKSPACE",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=accent
        )
        self.open_label.grid(
            row=0,
            column=0,
            sticky="w"
        )

        self.arrow_label = ctk.CTkLabel(
            self.action_row,
            text="↗",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=accent
        )
        self.arrow_label.grid(
            row=0,
            column=1,
            sticky="e"
        )

        # Make the card clickable when a command is provided.
        self._bind_click_events(self)

        if command is None:
            self.configure(cursor="arrow")
        else:
            self.configure(cursor="hand2")

    def _bind_click_events(self, widget):
        """Bind click events to the card and its child widgets."""
        widget.bind("<Button-1>", self._handle_click)

        for child in widget.winfo_children():
            self._bind_click_events(child)

    def _handle_click(self, _event=None):
        """Execute the assigned workspace action."""
        if self.command is not None:
            self.command()

    def set_status(self, status: str):
        """Update the workspace status label."""
        self.status = status
        self.status_label.configure(
            text=f"● {status.upper()}"
        )

    def update_theme(self, palette: dict):
        """Update card colors when the application theme changes."""
        self.palette = palette

        self.surface = palette.get("surface", self.surface)
        self.border = palette.get("border", self.border)
        self.text = palette.get("text", self.text)
        self.muted = palette.get("muted", self.muted)
        self.status_bg = palette.get("status_bg", self.status_bg)
        self.status_text = palette.get("status_text", self.status_text)

        self.configure(
            fg_color=self.surface,
            border_color=self.border
        )

        self.title_label.configure(text_color=self.text)
        self.description_label.configure(text_color=self.muted)
        self.status_label.configure(
            text_color=self.status_text,
            fg_color=self.status_bg
        )
