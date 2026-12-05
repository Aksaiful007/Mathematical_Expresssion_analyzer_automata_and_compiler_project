
"""
Mathematical Expression Analyzer
Module: ui/theme/colors.py
Purpose: Centralized visual design system.
"""

DARK = {
    "background": "#071329",
    "sidebar": "#09152C",

    "surface": "#101D35",
    "surface_alt": "#152744",
    "surface_hover": "#20395F",

    "border": "#2A4268",
    "border_highlight": "#3C5D8B",

    "text": "#F4F7FF",
    "text_secondary": "#A8B8D2",
    "muted": "#7488A8",

    "primary": "#6657F5",
    "primary_hover": "#8174FF",

    "cyan": "#35C9E9",
    "success": "#3DDAA5",
    "warning": "#F4BB59",
    "danger": "#F27488",

    "glow_blue": "#1765D8",
    "glow_cyan": "#087EAB",
}

LIGHT = {
    "background": "#F2F5FC",
    "sidebar": "#FFFFFF",

    "surface": "#FFFFFF",
    "surface_alt": "#F0F3FA",
    "surface_hover": "#E5EBF7",

    "border": "#DCE4F1",
    "border_highlight": "#B9C8E2",

    "text": "#17233A",
    "text_secondary": "#596A84",
    "muted": "#8290A6",

    "primary": "#6254E8",
    "primary_hover": "#5144D0",

    "cyan": "#159DBD",
    "success": "#159B70",
    "warning": "#B77A17",
    "danger": "#D34F69",

    "glow_blue": "#DCE8FF",
    "glow_cyan": "#D9F4FA",
}


def get_palette(mode="dark"):
    return LIGHT if mode.lower() == "light" else DARK
