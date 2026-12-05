"""Settings window for ShadowCode."""

import customtkinter as ctk
from ..settings import load_settings, save_settings
from .colors import BG_MAIN, FG_TEXT, BORDER, HOVER, ACCENT


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, master, on_apply):
        super().__init__(master)
        self.title("Settings")
        self.geometry("460x560")
        self.configure(fg_color=BG_MAIN)
        self.on_apply = on_apply
        self.settings = load_settings()

        ctk.CTkLabel(self, text="Settings", font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=ACCENT).grid(row=0, column=0, columnspan=2, pady=(16, 8))

        r = 1
        r = self._section(r, "Editor Appearance")
        r = self._row(r, "Editor font size", self._slider("editor_font_size", 10, 32))
        r = self._row(r, "Font family", self._font_menu())
        r = self._row(r, "Word wrap", self._switch("word_wrap"))
        r = self._row(r, "Line numbers", self._switch("line_numbers"))

        r = self._section(r, "Application Appearance")
        r = self._row(r, "Interface font size", self._slider("interface_font_size", 10, 24))

        r = self._section(r, "Editing Preferences")
        r = self._row(r, "Auto indentation", self._switch("auto_indent"))
        r = self._row(r, "Auto-close brackets", self._switch("auto_close_brackets"))

        ctk.CTkButton(self, text="Save", command=self._save, fg_color=ACCENT).grid(
            row=r+1, column=0, columnspan=2, pady=20)

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

    def _section(self, r, text):
        ctk.CTkLabel(self, text=text, font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=FG_TEXT).grid(row=r, column=0, columnspan=2, sticky="w", padx=20, pady=(12, 4))
        return r + 1

    def _row(self, r, label, widget):
        ctk.CTkLabel(self, text=label, text_color=FG_TEXT).grid(row=r, column=0, sticky="w", padx=20, pady=4)
        widget.grid(row=r, column=1, sticky="e", padx=20, pady=4)
        return r + 1

    def _slider(self, key, lo, hi):
        s = ctk.CTkSlider(self, from_=lo, to=hi, number_of_steps=hi-lo)
        s.set(self.settings[key])
        setattr(self, key + "_slider", s)
        return s

    def _font_menu(self):
        import tkinter.font as tkfont
        avail = tkfont.families()
        preferred = ["DejaVu Sans Mono", "Liberation Mono", "Ubuntu Mono", "Monospace", "Courier New", "Courier"]
        fonts = [f for f in preferred if f in avail]
        if not fonts:
            fonts = sorted(set(avail))[:20]
        m = ctk.CTkOptionMenu(self, values=fonts, fg_color=HOVER, button_color=BORDER)
        if self.settings["editor_font_family"] in fonts:
            m.set(self.settings["editor_font_family"])
        else:
            m.set(fonts[0])
        self.font_family_menu = m
        return m

    def _switch(self, key):
        sw = ctk.CTkSwitch(self, text="")
        if self.settings[key]:
            sw.select()
        setattr(self, key + "_switch", sw)
        return sw

    def _save(self):
        self.settings["editor_font_size"] = int(self.editor_font_size_slider.get())
        self.settings["editor_font_family"] = self.font_family_menu.get()
        self.settings["word_wrap"] = bool(self.word_wrap_switch.get())
        self.settings["line_numbers"] = bool(self.line_numbers_switch.get())
        self.settings["interface_font_size"] = int(self.interface_font_size_slider.get())
        self.settings["auto_indent"] = bool(self.auto_indent_switch.get())
        self.settings["auto_close_brackets"] = bool(self.auto_close_brackets_switch.get())
        save_settings(self.settings)
        self.on_apply(self.settings)
        self.destroy()
