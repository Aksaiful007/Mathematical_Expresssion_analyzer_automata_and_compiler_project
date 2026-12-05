
"""
Mathematical Expression Analyzer

Module: ui/components/navigation.py
Purpose: Reusable sidebar and top navigation components.
"""

import customtkinter as ctk


class Sidebar(ctk.CTkFrame):
    """Application sidebar with grouped navigation."""

    NAVIGATION = [
        ("WORKSPACE", [
            ("Overview", "⌂"),
            ("Expression Analyzer", "⌕"),
        ]),
        ("AUTOMATA LAB", [
            ("Automata Lab", "◇"),
            ("NFA / DFA", "◎"),
        ]),
        ("COMPILER LAB", [
            ("Lexer", "▤"),
            ("Parser & AST", "⌘"),
            ("Semantic Analysis", "◈"),
        ]),
        ("CODE ENGINE", [
            ("Intermediate Code", "≡"),
            ("Optimization", "⚙"),
            ("Evaluation", "∑"),
        ]),
        ("REPORTS", [
            ("Analysis History", "◷"),
            ("Reports", "▧"),
        ]),
    ]

    def __init__(
        self,
        master,
        palette,
        on_navigate,
        active_page="Overview",
    ):
        super().__init__(
            master,
            width=245,
            corner_radius=0,
            fg_color=palette["sidebar"],
        )

        self.palette = palette
        self.on_navigate = on_navigate
        self.active_page = active_page
        self.nav_buttons = {}

        self.grid_propagate(False)

        self._build_brand()
        self._build_navigation()
        self._build_footer()

    def _build_brand(self):
        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(25, 30))

        logo = ctk.CTkFrame(
            brand,
            width=39,
            height=39,
            corner_radius=12,
            fg_color=self.palette["primary"],
        )
        logo.pack(side="left")
        logo.pack_propagate(False)

        ctk.CTkLabel(
            logo,
            text="∑",
            font=ctk.CTkFont(
                family="Segoe UI",
                size=24,
                weight="bold",
            ),
            text_color="#FFFFFF",
        ).pack(expand=True)

        name_area = ctk.CTkFrame(
            brand,
            fg_color="transparent",
        )
        name_area.pack(side="left", padx=10)

        ctk.CTkLabel(
            name_area,
            text="MathFlow",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color=self.palette["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            name_area,
            text="EXPRESSION ANALYZER",
            font=ctk.CTkFont(size=8, weight="bold"),
            text_color=self.palette["muted"],
        ).pack(anchor="w")

    def _build_navigation(self):
        nav = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=self.palette["border"],
            scrollbar_button_hover_color=self.palette["muted"],
        )
        nav.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 10),
        )

        for section, items in self.NAVIGATION:

            ctk.CTkLabel(
                nav,
                text=section,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self.palette["muted"],
                anchor="w",
            ).pack(
                fill="x",
                padx=10,
                pady=(15, 8),
            )

            for page_name, symbol in items:
                self._create_nav_button(
                    nav,
                    page_name,
                    symbol,
                )

    def _create_nav_button(self, parent, page_name, symbol):

        button = ctk.CTkButton(
            parent,
            text=f"  {symbol}     {page_name}",
            height=40,
            corner_radius=9,
            anchor="w",
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            hover_color=self.palette["surface_hover"],
            text_color=self.palette["text_secondary"],
            command=lambda name=page_name: self.on_navigate(name),
        )

        button.pack(
            fill="x",
            padx=3,
            pady=2,
        )

        self.nav_buttons[page_name] = button

        if page_name == self.active_page:
            self._style_button(page_name, active=True)

    def _style_button(self, page_name, active):
        button = self.nav_buttons.get(page_name)

        if button is None:
            return

        button.configure(
            fg_color=(
                self.palette["primary"]
                if active
                else "transparent"
            ),
            hover_color=(
                self.palette["primary_hover"]
                if active
                else self.palette["surface_hover"]
            ),
            text_color=(
                "#FFFFFF"
                if active
                else self.palette["text_secondary"]
            ),
            font=ctk.CTkFont(
                size=12,
                weight="bold" if active else "normal",
            ),
        )

    def set_active_page(self, page_name):
        """Update the selected navigation item without rebuilding."""

        if page_name == self.active_page:
            return

        previous_page = self.active_page

        self._style_button(previous_page, active=False)

        self.active_page = page_name

        self._style_button(page_name, active=True)

    def _build_footer(self):
        footer = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        footer.pack(
            fill="x",
            padx=20,
            pady=18,
        )

        ctk.CTkFrame(
            footer,
            height=1,
            fg_color=self.palette["border"],
        ).pack(
            fill="x",
            pady=(0, 14),
        )

        ctk.CTkLabel(
            footer,
            text="MATHEMATICAL EXPRESSION ANALYZER",
            font=ctk.CTkFont(size=8, weight="bold"),
            text_color=self.palette["muted"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            footer,
            text="Version 1.0.0",
            font=ctk.CTkFont(size=10),
            text_color=self.palette["text_secondary"],
        ).pack(
            anchor="w",
            pady=(5, 0),
        )


class TopBar(ctk.CTkFrame):
    """Top navigation bar with page information and theme control."""

    def __init__(
        self,
        master,
        palette,
        page_title,
        page_description,
        appearance_mode,
        on_theme_change,
    ):
        super().__init__(
            master,
            fg_color="transparent",
            corner_radius=0,
            height=75,
        )

        self.palette = palette
        self.appearance_mode = appearance_mode
        self.on_theme_change = on_theme_change

        self.grid_propagate(False)

        self._build(
            page_title,
            page_description,
        )

    def _build(self, page_title, page_description):

        left = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        left.pack(
            side="left",
            fill="y",
        )

        self.title_label = ctk.CTkLabel(
            left,
            text=page_title,
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=self.palette["text"],
        )
        self.title_label.pack(
            anchor="w",
            pady=(9, 0),
        )

        self.description_label = ctk.CTkLabel(
            left,
            text=page_description,
            font=ctk.CTkFont(size=11),
            text_color=self.palette["text_secondary"],
        )
        self.description_label.pack(
            anchor="w",
            pady=(3, 0),
        )

        right = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        right.pack(
            side="right",
            fill="y",
        )

        self.theme_button = ctk.CTkButton(
            right,
            text=self._get_theme_label(),
            width=112,
            height=35,
            corner_radius=9,
            fg_color=self.palette["surface"],
            hover_color=self.palette["surface_hover"],
            border_width=1,
            border_color=self.palette["border"],
            text_color=self.palette["text"],
            font=ctk.CTkFont(size=10, weight="bold"),
            command=self.on_theme_change,
        )
        self.theme_button.pack(
            side="right",
            pady=14,
        )

        status = ctk.CTkFrame(
            right,
            fg_color=self.palette["surface"],
            corner_radius=9,
            border_width=1,
            border_color=self.palette["border"],
        )
        status.pack(
            side="right",
            padx=(0, 12),
            pady=14,
        )

        ctk.CTkLabel(
            status,
            text="●  SYSTEM READY",
            text_color=self.palette["success"],
            font=ctk.CTkFont(size=9, weight="bold"),
        ).pack(
            padx=12,
            pady=9,
        )

    def _get_theme_label(self):
        return (
            "☀  Light Mode"
            if self.appearance_mode == "dark"
            else "☾  Dark Mode"
        )

    def update_page(self, page_title, page_description):
        """Update page heading without rebuilding the topbar."""

        self.title_label.configure(
            text=page_title,
        )

        self.description_label.configure(
            text=page_description,
        )
