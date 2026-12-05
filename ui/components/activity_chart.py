
"""
Analysis activity chart.

Embeds a Matplotlib chart inside a CustomTkinter dashboard.
"""

import customtkinter as ctk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ActivityChart(ctk.CTkFrame):
    """Displays analysis activity over time."""

    def __init__(
        self,
        parent,
        palette: dict | None = None,
        **kwargs
    ):
        self.palette = palette or {}

        self.surface = self.palette.get("surface", "#111B2E")
        self.border = self.palette.get("border", "#263750")
        self.text = self.palette.get("text", "#EAF2FF")
        self.muted = self.palette.get("muted", "#91A3BA")
        self.accent = self.palette.get("accent", "#4DA3FF")

        super().__init__(
            parent,
            fg_color=self.surface,
            border_color=self.border,
            border_width=1,
            corner_radius=16,
            **kwargs
        )

        self.chart_canvas = None
        self.figure = None
        self.axes = None

        self._build_header()
        self._build_chart()

    def _build_header(self):
        """Create the chart heading."""

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.pack(
            fill="x",
            padx=20,
            pady=(18, 8)
        )

        self.title_label = ctk.CTkLabel(
            header,
            text="ANALYSIS ACTIVITY",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=self.text,
            anchor="w"
        )
        self.title_label.pack(anchor="w")

        self.subtitle_label = ctk.CTkLabel(
            header,
            text="Expression analysis history",
            font=ctk.CTkFont(size=11),
            text_color=self.muted,
            anchor="w"
        )
        self.subtitle_label.pack(
            anchor="w",
            pady=(4, 0)
        )

    def _build_chart(self):
        """Create the initial empty chart."""

        self.figure = Figure(
            figsize=(7, 2.5),
            dpi=100
        )

        self.figure.patch.set_facecolor(self.surface)

        self.axes = self.figure.add_subplot(111)
        self._style_axes()

        self.chart_canvas = FigureCanvasTkAgg(
            self.figure,
            master=self
        )

        self.chart_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        self._show_empty_state()

    def _style_axes(self):
        """Apply the dashboard chart styling."""

        self.axes.set_facecolor(self.surface)

        self.axes.spines["top"].set_visible(False)
        self.axes.spines["right"].set_visible(False)

        self.axes.spines["left"].set_color(self.border)
        self.axes.spines["bottom"].set_color(self.border)

        self.axes.tick_params(
            axis="both",
            colors=self.muted,
            labelsize=8
        )

        self.axes.grid(
            axis="y",
            color=self.border,
            linestyle="--",
            linewidth=0.6,
            alpha=0.7
        )

        self.axes.set_axisbelow(True)

    def _show_empty_state(self):
        """Display a message when there is no activity data."""

        self.axes.clear()
        self._style_axes()

        self.axes.text(
            0.5,
            0.5,
            "No analysis activity recorded yet",
            horizontalalignment="center",
            verticalalignment="center",
            transform=self.axes.transAxes,
            color=self.muted,
            fontsize=10
        )

        self.axes.set_xticks([])
        self.axes.set_yticks([])

        self.figure.tight_layout(pad=2)
        self.chart_canvas.draw()

    def update_chart(self, labels, values):
        """
        Update the chart with activity data.

        Args:
            labels: List of dates, days, or time labels.
            values: List of corresponding analysis counts.
        """

        if len(labels) != len(values):
            raise ValueError(
                "Labels and values must have equal lengths."
            )

        if not labels:
            self._show_empty_state()
            return

        if any(not isinstance(value, (int, float)) for value in values):
            raise ValueError(
                "Activity values must be numeric."
            )

        if any(value < 0 for value in values):
            raise ValueError(
                "Activity values cannot be negative."
            )

        self.axes.clear()
        self._style_axes()

        self.axes.plot(
            labels,
            values,
            color=self.accent,
            linewidth=2.2,
            marker="o",
            markersize=5,
            markerfacecolor=self.accent,
            markeredgecolor=self.surface,
            markeredgewidth=1.5
        )

        self.axes.fill_between(
            range(len(values)),
            values,
            color=self.accent,
            alpha=0.12
        )

        self.axes.set_xticks(
            range(len(labels))
        )

        self.axes.set_xticklabels(
            labels,
            rotation=0
        )

        self.axes.set_ylabel(
            "Analyses",
            color=self.muted,
            fontsize=8
        )

        self.figure.tight_layout(pad=2)
        self.chart_canvas.draw()

    def update_theme(self, palette: dict):
        """Refresh the chart colors when the application theme changes."""

        self.palette = palette

        self.surface = palette.get("surface", self.surface)
        self.border = palette.get("border", self.border)
        self.text = palette.get("text", self.text)
        self.muted = palette.get("muted", self.muted)
        self.accent = palette.get("accent", self.accent)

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

        self.figure.patch.set_facecolor(self.surface)

        self.axes.set_facecolor(self.surface)

        self.axes.spines["left"].set_color(self.border)
        self.axes.spines["bottom"].set_color(self.border)

        self.axes.tick_params(
            axis="both",
            colors=self.muted
        )

        self.axes.grid(
            axis="y",
            color=self.border
        )

        # Refresh the plotted line if activity data exists.
        for line in self.axes.lines:
            line.set_color(self.accent)
            line.set_markerfacecolor(self.accent)
            line.set_markeredgecolor(self.surface)

        for collection in self.axes.collections:
            collection.set_facecolor(self.accent)
            collection.set_alpha(0.12)

        self.chart_canvas.draw()
