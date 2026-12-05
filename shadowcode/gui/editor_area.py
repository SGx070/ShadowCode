"""Main editor area with line numbers, syntax highlighting and a Tkinter Text widget."""

import tkinter as tk
from .colors import BG_EDITOR, FG_TEXT, BORDER, LINE_NUMBER, CURSOR, SELECTION
from ..highlighter.syntax import SyntaxHighlighter, lexer_for_language, language_for_path


class EditorArea(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=BG_EDITOR, **kwargs)

        self.language = None
        self._lexer = None
        self._highlight_job = None
        self._is_highlighting = False
        self.auto_indent = True
        self.auto_close = True

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Line numbers
        self.line_numbers = tk.Text(
            self, width=4, padx=4, takefocus=0, border=0,
            background=BG_EDITOR, foreground=LINE_NUMBER,
            font=("Consolas", 12), state="disabled", wrap="none",
        )
        self.line_numbers.grid(row=0, column=0, sticky="ns")

        # Main text editor
        self.text = tk.Text(
            self, wrap="none", undo=True, autoseparators=True,
            background=BG_EDITOR, foreground=FG_TEXT,
            insertbackground=CURSOR, selectbackground=SELECTION,
            selectforeground=FG_TEXT, border=0, padx=8, pady=4,
            font=("Consolas", 12), tabs=("4c",),
        )
        self.text.grid(row=0, column=1, sticky="nsew")

        # Scrollbar
        self.scrollbar = tk.Scrollbar(self, command=self._on_scroll, bg=BG_EDITOR,
                                     troughcolor=BG_EDITOR, activebackground=BORDER)
        self.scrollbar.grid(row=0, column=2, sticky="ns")
        self.text.config(yscrollcommand=self._on_text_scroll)
        self.line_numbers.config(yscrollcommand=self._sync_lines)

        self.highlighter = SyntaxHighlighter(self.text)

        self.text.bind("<KeyRelease>", self._on_edit)
        self.text.bind("<MouseWheel>", self._on_edit)
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<Return>", self._on_return)
        self.text.bind("<KeyPress>", self._on_keypress)
        self.text.bind("<BackSpace>", self._on_backspace)
        self._update_line_numbers()

    def _on_return(self, event=None):
        if not self.auto_indent:
            return None
        line_start = self.text.index("insert linestart")
        line = self.text.get(line_start, "insert")
        indent = line[:len(line) - len(line.lstrip())]
        stripped = line.rstrip()

        # Blank line: no extra indentation
        if not stripped:
            self.text.insert("insert", "\n")
            self.text.see("insert")
            return "break"

        unit = "\t" if "\t" in indent else "    "
        extra = ""
        lang = self.language

        if lang == "python":
            if stripped.endswith(":"):
                extra = unit
        elif lang in ("c", "cpp", "java", "javascript", "css"):
            body = stripped.lstrip()
            if body.startswith("}"):
                indent = self._dedent(indent, unit)
            if stripped.endswith("{"):
                extra = unit
        elif lang in ("html", "xml"):
            body = stripped.lstrip()
            if body.startswith("</"):
                indent = self._dedent(indent, unit)
            elif self._opens_tag(stripped):
                extra = unit

        self.text.insert("insert", "\n" + indent + extra)
        self.text.see("insert")
        return "break"

    @staticmethod
    def _dedent(indent, unit):
        if indent.endswith(unit):
            return indent[:-len(unit)]
        if unit == "    " and indent.endswith("  "):
            return indent[:-2]
        return indent

    @staticmethod
    def _opens_tag(line):
        """True when the line ends with a non-self-closing opening tag."""
        import re
        m = re.search(r"<(/?)([A-Za-z][\w:-]*)([^>]*)>\s*$", line)
        if not m:
            return False
        closing, attrs = m.group(1), m.group(3)
        if closing:
            return False
        if attrs.rstrip().endswith("/"):
            return False
        # void HTML elements
        void = {"br", "img", "input", "hr", "meta", "link", "area", "base",
                "col", "embed", "param", "source", "track", "wbr", "!doctype"}
        return m.group(2).lower() not in void

    def _on_keypress(self, event):
        if not self.auto_close:
            return None
        pairs = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}
        char = event.char
        if not char or char not in pairs:
            return None
        if self.text.tag_ranges("sel"):
            return None
        close = pairs[char]
        next_char = self.text.get("insert", "insert+1c")
        if next_char == close:
            self.text.mark_set("insert", "insert+1c")
            return "break"
        self.text.insert("insert", char + close)
        self.text.mark_set("insert", "insert-1c")
        return "break"

    def _on_backspace(self, event=None):
        if not self.auto_close:
            return None
        pairs = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}
        prev = self.text.get("insert-1c", "insert")
        nxt = self.text.get("insert", "insert+1c")
        if prev in pairs and nxt == pairs[prev]:
            self.text.delete("insert-1c", "insert+1c")
            return "break"
        return None

    def _on_scroll(self, *args):
        self.text.yview(*args)
        self.line_numbers.yview(*args)

    def _on_text_scroll(self, first, last):
        self.scrollbar.set(first, last)
        self.line_numbers.yview_moveto(first)

    def _sync_lines(self, *args):
        pass

    def _update_line_numbers(self, event=None):
        lines = self.text.get("1.0", "end-1c").count("\n") + 1
        self.line_numbers.config(state="normal")
        self.line_numbers.delete("1.0", "end")
        self.line_numbers.insert("1.0", "\n".join(str(i) for i in range(1, lines + 1)))
        self.line_numbers.config(state="disabled")

    def _on_edit(self, event=None):
        self._update_line_numbers()
        # Debounce highlighting
        if self._highlight_job is not None:
            self.after_cancel(self._highlight_job)
        self._highlight_job = self.after(250, self._do_highlight)

    def _on_modified(self, event=None):
        # Reset the modified flag so <<Modified>> fires again on next change.
        try:
            self.text.edit_modified(False)
        except tk.TclError:
            pass
        self._update_line_numbers()
        if self._highlight_job is not None:
            self.after_cancel(self._highlight_job)
        self._highlight_job = self.after(250, self._do_highlight)

    def _do_highlight(self):
        self._highlight_job = None
        if self._is_highlighting:
            return
        self._is_highlighting = True
        try:
            self.highlighter.highlight(self._lexer)
        finally:
            self._is_highlighting = False

    def set_language(self, language):
        self.language = language
        from ..highlighter.syntax import lexer_for_language
        self._lexer = lexer_for_language(language)
        self._do_highlight()

    def set_language_for_path(self, path):
        from ..highlighter.syntax import language_for_path
        self.set_language(language_for_path(path))

    def apply_settings(self, settings):
        import tkinter.font as tkfont
        size = int(settings.get("editor_font_size", 12))
        family = settings.get("editor_font_family", "DejaVu Sans Mono")
        available = tkfont.families()
        if family not in available:
            for fb in ("DejaVu Sans Mono", "Liberation Mono", "Monospace", "Courier"):
                if fb in available:
                    family = fb
                    break
        font = (family, size)
        self.auto_indent = bool(settings.get("auto_indent", True))
        self.auto_close = bool(settings.get("auto_close_brackets", True))
        self.text.configure(font=font, wrap="word" if settings.get("word_wrap") else "none")
        self.line_numbers.configure(font=font)
        if settings.get("line_numbers", True):
            self.line_numbers.grid()
        else:
            self.line_numbers.grid_remove()

    def get_text(self):
        return self.text.get("1.0", "end-1c")

    def set_text(self, content):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self._update_line_numbers()
        self._do_highlight()

    def clear(self):
        self.text.delete("1.0", "end")
        self._update_line_numbers()
        self._do_highlight()
