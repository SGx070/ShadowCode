"""Syntax highlighting using Pygments."""

from pygments import lex
from pygments.lexers import get_lexer_for_filename, get_lexer_by_name, TextLexer
from pygments.token import Token
from pygments.util import ClassNotFound

# Dark editor palette
COLORS = {
    "keyword": "#569CD6",
    "string": "#CE9178",
    "comment": "#6A9955",
    "function": "#DCDCAA",
    "number": "#B5CEA8",
    "operator": "#D4D4D4",
    "class": "#4EC9B0",
    "builtin": "#4FC1FF",
    "default": "#E0E0E0",
}

EXT_MAP = {
    ".py": "python",
    ".html": "html", ".htm": "html",
    ".css": "css",
    ".js": "javascript", ".mjs": "javascript",
    ".json": "json",
    ".c": "c",
    ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".h": "c", ".hpp": "cpp",
    ".java": "java",
    ".php": "php",
    ".sql": "sql",
    ".xml": "xml",
    ".md": "markdown", ".markdown": "markdown",
    ".sh": "bash", ".bash": "bash",
}


def language_for_path(path):
    if not path:
        return None
    import os
    ext = os.path.splitext(path)[1].lower()
    return EXT_MAP.get(ext)


def lexer_for_language(language):
    if not language:
        return TextLexer()
    try:
        return get_lexer_by_name(language)
    except ClassNotFound:
        try:
            return get_lexer_for_filename("x." + language)
        except ClassNotFound:
            return TextLexer()


def lexer_for_path(path):
    lang = language_for_path(path)
    if lang:
        try:
            return get_lexer_by_name(lang)
        except ClassNotFound:
            pass
    try:
        return get_lexer_for_filename(path)
    except ClassNotFound:
        return TextLexer()


def token_color(ttype):
    if ttype in Token.Keyword:
        return COLORS["keyword"]
    if ttype in Token.String:
        return COLORS["string"]
    if ttype in Token.Comment:
        return COLORS["comment"]
    if ttype in Token.Name.Function:
        return COLORS["function"]
    if ttype in Token.Name.Class:
        return COLORS["class"]
    if ttype in Token.Name.Builtin:
        return COLORS["builtin"]
    if ttype in Token.Number:
        return COLORS["number"]
    if ttype in Token.Operator:
        return COLORS["operator"]
    return None


class SyntaxHighlighter:
    TAGS = ("keyword", "string", "comment", "function", "class", "builtin",
            "number", "operator")

    def __init__(self, text_widget):
        self.text = text_widget
        self._configure_tags()

    def _configure_tags(self):
        for tag, color in COLORS.items():
            if tag == "default":
                continue
            self.text.tag_configure(tag, foreground=color)

    def highlight(self, lexer=None):
        code = self.text.get("1.0", "end-1c")
        if lexer is None:
            lexer = TextLexer()
        # clear tags
        for tag in self.TAGS:
            self.text.tag_remove(tag, "1.0", "end")

        # Save view + cursor + selection
        view = self.text.yview()
        sel_ranges = self.text.tag_ranges("sel")
        cursor = self.text.index("insert")

        # Tokenize
        idx_line, idx_col = 1, 0
        for ttype, value in lex(code, lexer):
            color = token_color(ttype)
            start_line, start_col = idx_line, idx_col
            # advance
            parts = value.split("\n")
            for i, part in enumerate(parts):
                if i > 0:
                    idx_line += 1
                    idx_col = 0
                idx_col += len(part)
            if color and value.strip():
                start = f"{start_line}.{start_col}"
                end = f"{idx_line}.{idx_col}"
                tag = None
                # map color back to tag name
                for t, c in COLORS.items():
                    if c == color and t != "default":
                        tag = t
                        break
                if tag:
                    self.text.tag_add(tag, start, end)

        # Restore view, cursor, selection
        self.text.yview_moveto(view[0])
        self.text.mark_set("insert", cursor)
        if sel_ranges:
            self.text.tag_add("sel", sel_ranges[0], sel_ranges[1])
