"""Top toolbar with app name and file operations."""

import customtkinter as ctk
from .colors import BG_TOOLBAR, FG_TEXT, ACCENT, BORDER, HOVER


class Toolbar(ctk.CTkFrame):
    def __init__(self, master, on_new, on_open, on_save, on_save_as,
                 on_settings, on_run, **kwargs):
        super().__init__(master, height=44, corner_radius=0, fg_color=BG_TOOLBAR,
                         border_width=1, border_color=BORDER, **kwargs)
        self.grid_propagate(False)

        # App name
        title = ctk.CTkLabel(
            self, text="ShadowCode", font=ctk.CTkFont(size=15, weight="bold"),
            text_color=ACCENT,
        )
        title.pack(side="left", padx=(16, 24))

        # Action buttons
        buttons = [
            ("New", on_new),
            ("Open", on_open),
            ("Save", on_save),
            ("Save As", on_save_as),
            ("Run", on_run),
            ("Settings", on_settings),
        ]
        for label, cmd in buttons:
            btn = ctk.CTkButton(
                self, text=label, command=cmd, width=74, height=30,
                corner_radius=6, fg_color=HOVER, hover_color=ACCENT,
                text_color=FG_TEXT, font=ctk.CTkFont(size=12),
                border_width=1, border_color=BORDER,
            )
            btn.pack(side="left", padx=4)

        # Right-side hint
        hint = ctk.CTkLabel(
            self, text="Ctrl+N  Ctrl+O  Ctrl+S",
            font=ctk.CTkFont(size=11), text_color="#555555",
        )
        hint.pack(side="right", padx=16)
