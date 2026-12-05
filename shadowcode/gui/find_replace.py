"""Find and Replace toolbar for ShadowCode."""

import customtkinter as ctk
from .colors import BG_TOOLBAR, FG_TEXT, BORDER, HOVER, ACCENT


class FindReplaceBar(ctk.CTkFrame):
    def __init__(self, master, text_widget, **kwargs):
        super().__init__(master, height=38, corner_radius=0, fg_color=BG_TOOLBAR,
                         border_width=1, border_color=BORDER, **kwargs)
        self.text = text_widget
        self.matches = []
        self.current = -1

        self.text.tag_configure("search_all", background="#2A2A4A")
        self.text.tag_configure("search_current", background="#6366F1", foreground="#FFFFFF")

        self.search_var = ctk.StringVar()
        self.replace_var = ctk.StringVar()

        ctk.CTkLabel(self, text="Find:", text_color=FG_TEXT).pack(side="left", padx=(10, 4))
        self.search_entry = ctk.CTkEntry(self, textvariable=self.search_var, width=180,
                                         fg_color="#0A0A0A", border_color=BORDER, text_color=FG_TEXT)
        self.search_entry.pack(side="left", padx=4)
        self.search_entry.bind("<KeyRelease>", lambda e: self._update_matches())
        self.search_entry.bind("<Return>", lambda e: self.next_match())

        ctk.CTkLabel(self, text="Replace:", text_color=FG_TEXT).pack(side="left", padx=(8, 4))
        self.replace_entry = ctk.CTkEntry(self, textvariable=self.replace_var, width=160,
                                          fg_color="#0A0A0A", border_color=BORDER, text_color=FG_TEXT)
        self.replace_entry.pack(side="left", padx=4)

        self.case_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(self, text="Aa", variable=self.case_var, width=50,
                        command=self._update_matches,
                        text_color=FG_TEXT, fg_color=ACCENT).pack(side="left", padx=4)

        for label, cmd in (("Prev", self.prev_match), ("Next", self.next_match),
                           ("Replace", self.replace_current), ("All", self.replace_all)):
            ctk.CTkButton(self, text=label, width=60, height=24, command=cmd,
                          fg_color=HOVER, hover_color=ACCENT, text_color=FG_TEXT,
                          border_width=1, border_color=BORDER).pack(side="left", padx=2)

        ctk.CTkButton(self, text="✕", width=28, height=24, command=self.close,
                      fg_color=HOVER, hover_color="#B00020", text_color=FG_TEXT).pack(side="right", padx=8)

        self.count_label = ctk.CTkLabel(self, text="", text_color="#8A8A8A")
        self.count_label.pack(side="right", padx=6)

    def open(self, replace=False):
        self.pack_forget()
        self.grid()
        self.search_entry.focus_set()
        if replace:
            self.replace_entry.focus_set()
        self._update_matches()

    def close(self):
        self._clear_tags()
        self.grid_remove()
        self.text.focus_set()

    def _clear_tags(self):
        self.text.tag_remove("search_all", "1.0", "end")
        self.text.tag_remove("search_current", "1.0", "end")
        self.matches = []
        self.current = -1
        self.count_label.configure(text="")

    def _update_matches(self):
        self._clear_tags()
        query = self.search_var.get()
        if not query:
            return
        nocase = not self.case_var.get()
        start = "1.0"
        while True:
            pos = self.text.search(query, start, stopindex="end", nocase=nocase)
            if not pos:
                break
            end = f"{pos}+{len(query)}c"
            self.matches.append((pos, end))
            self.text.tag_add("search_all", pos, end)
            start = end
        self.count_label.configure(text=f"{len(self.matches)} matches")
        if self.matches:
            self.current = 0
            self._show_current()

    def _show_current(self):
        self.text.tag_remove("search_current", "1.0", "end")
        if 0 <= self.current < len(self.matches):
            s, e = self.matches[self.current]
            self.text.tag_add("search_current", s, e)
            self.text.see(s)
            self.count_label.configure(text=f"{self.current + 1}/{len(self.matches)}")

    def next_match(self):
        if not self.matches:
            self._update_matches()
            return
        self.current = (self.current + 1) % len(self.matches)
        self._show_current()

    def prev_match(self):
        if not self.matches:
            self._update_matches()
            return
        self.current = (self.current - 1) % len(self.matches)
        self._show_current()

    def replace_current(self):
        if not self.matches:
            return
        s, e = self.matches[self.current]
        self.text.delete(s, e)
        self.text.insert(s, self.replace_var.get())
        self._update_matches()

    def replace_all(self):
        if not self.matches:
            return
        count = len(self.matches)
        for s, e in reversed(self.matches):
            self.text.delete(s, e)
            self.text.insert(s, self.replace_var.get())
        self._clear_tags()
        self.count_label.configure(text=f"{count} replaced")
        self._update_matches()
