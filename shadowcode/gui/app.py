"""Main application window."""

import customtkinter as ctk
from .colors import BG_MAIN, BG_EDITOR, BORDER
from .toolbar import Toolbar
from .sidebar import Sidebar
from .editor_area import EditorArea


class ShadowCodeApp(ctk.CTk):
    def __init__(self, initial_file=None):
        super().__init__(baseName="shadowcode", className="ShadowCode")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("ShadowCode")
        self._set_window_icon()
        self._wm_class_set = False
        self.bind("<Map>", self._on_window_mapped, add="+")
        self.geometry("1200x760")
        self.minsize(900, 600)
        self.configure(fg_color=BG_MAIN)

        # Grid layout
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Toolbar
        from ..settings import load_settings
        self.settings = load_settings()
        self.toolbar = Toolbar(
            self,
            on_new=self.new_file,
            on_open=self.open_file,
            on_save=self.save_file,
            on_save_as=self.save_as,
            on_settings=self.open_settings,
            on_run=self.run_current_file,
        )
        self.toolbar.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Sidebar
        self.sidebar = Sidebar(
            self,
            on_open_file=self._open_path,
            get_open_file=lambda: self.current_file,
            on_file_deleted=self._on_file_deleted,
            on_file_renamed=self._on_file_renamed,
        )
        self.sidebar.grid(row=2, column=0, sticky="nsew")

        # Editor area
        self.editor = EditorArea(self)
        self.editor.grid(row=2, column=1, sticky="nsew", padx=(1, 0))
        self.editor.apply_settings(self.settings)

        # Find / Replace bar (hidden until Ctrl+F / Ctrl+H)
        from .find_replace import FindReplaceBar
        self.find_bar = FindReplaceBar(self, self.editor.text)
        self.find_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.find_bar.grid_remove()

        # Status bar
        self.status_frame = ctk.CTkFrame(self, height=24, corner_radius=0, fg_color="#0F0F0F")
        self.status_frame.grid(row=3, column=0, columnspan=2, sticky="ew")
        self.status_frame.grid_propagate(False)

        self.status = ctk.CTkLabel(
            self.status_frame, text="Ready",
            anchor="w", text_color="#8A8A8A", font=ctk.CTkFont(size=11),
        )
        self.status.pack(side="left", padx=12)

        self.lang_value = "Plain Text"
        self.lang_button = ctk.CTkButton(
            self.status_frame, text=self.lang_value, width=120, height=20,
            fg_color="#1A1A1A", hover_color="#252525", text_color="#E0E0E0",
            font=ctk.CTkFont(size=11), command=self._toggle_lang_menu,
        )
        self.lang_button.pack(side="right", padx=12)
        self._lang_dropdown = None
        self.bind("<Configure>", lambda e: self._close_lang_menu())
        self._apply_interface_font(self.settings.get("interface_font_size", 12))

        # Keybindings
        self.bind_all("<Control-n>", lambda e: self.new_file())
        self.bind_all("<Control-o>", lambda e: self.open_file())
        self.bind_all("<Control-s>", lambda e: self.save_file())
        for seq in ("<Control-plus>", "<Control-equal>", "<Control-KP_Add>"):
            self.bind_all(seq, lambda e: self._change_font(1))
        for seq in ("<Control-minus>", "<Control-KP_Subtract>"):
            self.bind_all(seq, lambda e: self._change_font(-1))
        self.bind_all("<Control-0>", lambda e: self._reset_font())
        self.bind_all("<F5>", lambda e: self.run_current_file())
        self.bind_all("<Control-f>", lambda e: self.find_bar.open(replace=False))
        self.bind_all("<Control-h>", lambda e: self.find_bar.open(replace=True))
        self.bind_all("<Escape>", lambda e: self.find_bar.close())

        self.current_file = None

        if initial_file:
            self.after(0, lambda: self._open_initial(initial_file))

    def _on_file_renamed(self, old_path, new_path):
        import os
        if self.current_file and os.path.abspath(self.current_file) == os.path.abspath(old_path):
            self.current_file = new_path
            self.editor.set_language_for_path(new_path)
            detected = self.editor.language
            name = next((k for k, v in self.LANG_MAP.items() if v == detected), "Plain Text")
            self.lang_value = name
            self.lang_button.configure(text=name)
            self._set_status(f"Renamed to {os.path.basename(new_path)}")

    def _on_file_deleted(self, path):
        import os
        if self.current_file and os.path.abspath(self.current_file) == os.path.abspath(path):
            self.current_file = None
            self._set_status("Open file was deleted; Save will prompt for a new location")

    def _open_initial(self, path):
        import os
        if os.path.isdir(path):
            self._set_status(f"Cannot open directory as file: {path}")
            return
        if os.path.isfile(path):
            self._open_path(path)
            return
        parent = os.path.dirname(path) or os.getcwd()
        if not os.path.isdir(parent):
            self._set_status(f"Directory does not exist: {parent}")
            return
        # Non-existing file: open an empty document bound to the path.
        self.editor.clear()
        self.current_file = path
        self.editor.set_language_for_path(path)
        detected = self.editor.language
        name = next((k for k, v in self.LANG_MAP.items() if v == detected), "Plain Text")
        self.lang_value = name
        self.lang_button.configure(text=name)
        self._set_status(f"New file: {os.path.basename(path)}")

    def _set_window_icon(self):
        """Load the bundled PNG icon regardless of the current directory."""
        import os
        import tkinter as tk
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        icon_path = os.path.join(base, "assets", "shadowcode.png")
        try:
            self._icon_photo = tk.PhotoImage(file=icon_path)
            # Tk/X11 can reject very large icon requests; use a 128px
            # derivative for _NET_WM_ICON while keeping the 256px master.
            self._icon_photo_small = self._icon_photo.subsample(2, 2)
            self.iconphoto(False, self._icon_photo_small)
            self.iconphoto(True, self._icon_photo_small)
            self.iconname("ShadowCode")
        except Exception:
            # A missing icon must never prevent the editor from starting.
            self._icon_photo = None

    def _on_window_mapped(self, event=None):
        if not self._wm_class_set and (event is None or event.widget is self):
            self._wm_class_set = True
            self._set_wm_class()

    def _set_wm_class(self):
        """Set the exact X11 WM_CLASS (Tk normalises constructor names).

        Kept in a guarded helper so non-Linux platforms are unaffected.
        """
        import sys
        if not sys.platform.startswith("linux"):
            return
        try:
            import ctypes
            from ctypes import (c_char_p, c_uint, c_ulong, c_void_p,
                                byref, POINTER)

            class XClassHint(ctypes.Structure):
                _fields_ = [("res_name", c_char_p),
                            ("res_class", c_char_p)]

            x11 = ctypes.cdll.LoadLibrary("libX11.so.6")
            x11.XOpenDisplay.restype = c_void_p
            display = x11.XOpenDisplay(None)
            if not display:
                return
            x11.XQueryTree.argtypes = [
                c_void_p, c_ulong, POINTER(c_ulong), POINTER(c_ulong),
                POINTER(POINTER(c_ulong)), POINTER(c_uint),
            ]
            root = c_ulong()
            client = c_ulong()
            children = POINTER(c_ulong)()
            count = c_uint()
            # Tk's winfo_id is the child of the X11 client window that the
            # window manager sees, so use its parent.
            x11.XQueryTree(display, c_ulong(self.winfo_id()),
                           byref(root), byref(client),
                           byref(children), byref(count))
            hint = XClassHint(b"shadowcode", b"ShadowCode")
            x11.XSetClassHint(display, client, byref(hint))
            x11.XFlush(display)
            x11.XCloseDisplay(display)
        except Exception:
            pass

    LANG_MAP = {
        "Plain Text": None, "Python": "python", "HTML": "html", "CSS": "css",
        "JavaScript": "javascript", "JSON": "json", "C": "c", "C++": "cpp",
        "Java": "java", "PHP": "php", "SQL": "sql", "XML": "xml",
        "Markdown": "markdown", "Bash": "bash",
    }

    def _toggle_lang_menu(self):
        if self._lang_dropdown is not None and self._lang_dropdown.winfo_exists():
            self._close_lang_menu()
            return
        self._lang_dropdown = ctk.CTkToplevel(self)
        self._lang_dropdown.overrideredirect(True)
        self._lang_dropdown.attributes("-topmost", True)
        popup_h = 22 * 14 + 8
        popup_w = 140
        sel_x = self.lang_button.winfo_rootx()
        sel_y = self.lang_button.winfo_rooty()
        sel_h = self.lang_button.winfo_height()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        # horizontal clamp
        x = sel_x
        if x + popup_w > screen_w:
            x = screen_w - popup_w - 4
        if x < 0:
            x = 4

        # vertical: prefer below, else above
        if sel_y + sel_h + popup_h <= screen_h:
            y = sel_y + sel_h
        elif sel_y - popup_h >= 0:
            y = sel_y - popup_h
        else:
            # not enough room either way -> scrollable
            y = 4
            popup_h = min(popup_h, screen_h - 8)

        self._lang_dropdown.geometry(f"{popup_w}x{popup_h}+{x}+{y}")
        frame = ctk.CTkScrollableFrame(self._lang_dropdown, fg_color="#1A1A1A", corner_radius=6)
        frame.pack(fill="both", expand=True)
        for name in ["Plain Text", "Python", "HTML", "CSS", "JavaScript", "JSON",
                     "C", "C++", "Java", "PHP", "SQL", "XML", "Markdown", "Bash"]:
            btn = ctk.CTkButton(
                frame, text=name, anchor="w", height=20, corner_radius=4,
                fg_color="transparent", hover_color="#6366F1", text_color="#E0E0E0",
                font=ctk.CTkFont(size=11),
                command=lambda n=name: self._select_language(n),
            )
            btn.pack(fill="x", padx=4, pady=1)
        self._lang_dropdown.bind("<FocusOut>", lambda e: self._close_lang_menu())
        self._lang_dropdown.focus_set()

    def _select_language(self, name):
        self.lang_value = name
        self.lang_button.configure(text=name)
        self._close_lang_menu()
        self._on_language_change(name)

    def _close_lang_menu(self):
        if self._lang_dropdown is not None:
            try:
                self._lang_dropdown.destroy()
            except Exception:
                pass
            self._lang_dropdown = None

    def _on_language_change(self, choice):
        lang = self.LANG_MAP.get(choice)
        self.editor.set_language(lang)
        self._set_status(f"Language: {choice}")

    # ---- File ops (stubs for this increment) ----
    def new_file(self):
        self.editor.clear()
        self.current_file = None
        self.editor.set_language("python")
        self._set_status("New file")

    def open_file(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename()
        if path:
            self._open_path(path)

    def _open_path(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as exc:
            self._set_status(f"Error: {exc}")
            return
        self.editor.set_text(content)
        self.current_file = path
        self.editor.set_language_for_path(path)
        # sync dropdown
        detected = self.editor.language
        name = next((k for k, v in self.LANG_MAP.items() if v == detected), "Plain Text")
        self.lang_value = name
        self.lang_button.configure(text=name)
        self._set_status(f"Opened {path}")

    def save_file(self):
        if self.current_file:
            try:
                with open(self.current_file, "w", encoding="utf-8") as f:
                    f.write(self.editor.get_text())
                self._set_status(f"Saved {self.current_file}")
            except Exception as exc:
                self._set_status(f"Error: {exc}")
        else:
            self.save_as()

    def run_current_file(self):
        from tkinter import messagebox
        from ..runner import run_file, RunError

        if not self.current_file:
            messagebox.showinfo("Run", "Save the file before running it.", parent=self)
            self.save_as()
            if not self.current_file:
                return
        self.save_file()
        if not self.current_file or not __import__("os").path.isfile(self.current_file):
            messagebox.showerror("Run", "The file could not be saved.", parent=self)
            return
        try:
            terminal = run_file(self.current_file)
        except RunError as exc:
            messagebox.showerror("Run", str(exc), parent=self)
            return
        import os
        self._set_status(f"Running {os.path.basename(self.current_file)} in {terminal}")

    def save_as(self):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename()
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self.editor.get_text())
                self.current_file = path
                self.editor.set_language_for_path(path)
                self._set_status(f"Saved {path}")
            except Exception as exc:
                self._set_status(f"Error: {exc}")

    def open_settings(self):
        from .settings_window import SettingsWindow
        SettingsWindow(self, self._apply_settings)

    def _apply_settings(self, settings):
        self.settings = settings
        self.editor.apply_settings(settings)
        self._apply_interface_font(settings.get("interface_font_size", 12))

    def _apply_interface_font(self, size):
        font = ctk.CTkFont(size=size)
        def apply(w):
            try:
                w.configure(font=font)
            except Exception:
                pass
            for c in w.winfo_children():
                apply(c)
        for w in (self.toolbar, self.sidebar, self.status_frame):
            apply(w)
        try:
            self.sidebar.set_interface_font(size)
        except Exception:
            pass

    def _change_font(self, delta):
        self.settings["editor_font_size"] = max(10, min(32, self.settings["editor_font_size"] + delta))
        self._apply_settings(self.settings)
        from ..settings import save_settings
        save_settings(self.settings)

    def _reset_font(self):
        self.settings["editor_font_size"] = 12
        self._apply_settings(self.settings)
        from ..settings import save_settings
        save_settings(self.settings)

    def _set_status(self, msg):
        self.status.configure(text=msg)
