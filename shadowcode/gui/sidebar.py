"""Left sidebar file explorer."""

import os
import tkinter as tk
import customtkinter as ctk
from .colors import BG_SIDEBAR, FG_TEXT, BORDER, HOVER, ACCENT, FG_MUTED


class SafeScrollableFrame(ctk.CTkScrollableFrame):
    """CTkScrollableFrame with a mouse-wheel validity check that tolerates
    non-widget event sources (e.g. native Tk file dialogs)."""

    def _check_if_valid_scroll(self, widget):
        if isinstance(widget, str):
            return False
        try:
            return super()._check_if_valid_scroll(widget)
        except AttributeError:
            return False


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_open_file, get_open_file=None,
                 on_file_deleted=None, on_file_renamed=None, **kwargs):
        super().__init__(master, width=240, corner_radius=0, fg_color=BG_SIDEBAR,
                         border_width=1, border_color=BORDER, **kwargs)
        self.grid_propagate(False)
        self.on_open_file = on_open_file
        self.get_open_file = get_open_file or (lambda: None)
        self.on_file_deleted = on_file_deleted or (lambda path: None)
        self.on_file_renamed = on_file_renamed or (lambda old, new: None)
        self.current_dir = os.getcwd()
        self.ui_font_size = 12
        self.ui_font_family = None
        self.items = []
        self.selected = set()
        self.anchor = None

        self.header = ctk.CTkLabel(
            self, text="EXPLORER", font=self._font(11, weight="bold"),
            text_color=FG_MUTED,
        )
        self.header.pack(anchor="w", padx=16, pady=(12, 6))

        # Path entry
        self.path_var = ctk.StringVar(value=self.current_dir)
        self.path_entry = ctk.CTkEntry(
            self, textvariable=self.path_var, height=28, corner_radius=6,
            fg_color="#0A0A0A", border_color=BORDER, text_color=FG_TEXT,
            font=self._font(0),
        )
        self.path_entry.pack(fill="x", padx=12, pady=(0, 8))
        self.path_entry.bind("<Return>", lambda e: self._set_dir(self.path_var.get()))

        # Navigation controls
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=12, pady=(0, 8))
        self.up_btn = ctk.CTkButton(
            nav, text="Up", width=50, height=26, corner_radius=6,
            fg_color=HOVER, hover_color=ACCENT, text_color=FG_TEXT,
            font=self._font(0), command=self.go_up,
        )
        self.up_btn.pack(side="left")
        self.refresh_btn = ctk.CTkButton(
            nav, text="Refresh", height=26, corner_radius=6,
            fg_color=HOVER, hover_color=ACCENT, text_color=FG_TEXT,
            font=self._font(0), command=self.refresh,
        )
        self.refresh_btn.pack(side="left", fill="x", expand=True, padx=(6, 0))

        # File list
        self.listbox_frame = SafeScrollableFrame(
            self, fg_color="transparent", corner_radius=0,
        )
        self.listbox_frame.pack(fill="both", expand=True, padx=4, pady=4)
        self.listbox_frame.bind("<Control-a>", self._select_all)
        self.listbox_frame.bind("<Delete>", lambda e: self.delete_selected())
        self.listbox_frame.bind("<F2>", lambda e: self.rename_selected())

        self.refresh()

    def _font(self, offset=0, weight="normal"):
        kwargs = {"size": max(8, self.ui_font_size + offset), "weight": weight}
        if self.ui_font_family:
            kwargs["family"] = self.ui_font_family
        return ctk.CTkFont(**kwargs)

    def set_interface_font(self, size, family=None):
        self.ui_font_size = size
        if family:
            self.ui_font_family = family
        self.header.configure(font=self._font(0, weight="bold"))
        self.path_entry.configure(font=self._font(0))
        self.up_btn.configure(font=self._font(0))
        self.refresh_btn.configure(font=self._font(0))
        self.refresh()

    def _set_dir(self, path):
        path = os.path.abspath(os.path.expanduser(path.strip()))
        if os.path.isdir(path):
            try:
                os.listdir(path)
            except OSError as exc:
                self._show_error(f"Cannot open: {exc}")
                return
            self.current_dir = path
            self.path_var.set(path)
            self.refresh()
        else:
            self._show_error("Path does not exist or is not a directory")

    def _show_error(self, msg):
        self.path_var.set(self.current_dir)
        try:
            self.path_entry.configure(border_color="#B00020")
            self.after(2000, lambda: self.path_entry.configure(border_color=BORDER))
        except Exception:
            pass
        print(f"Explorer: {msg}")

    def go_up(self):
        parent = os.path.dirname(self.current_dir)
        if parent and parent != self.current_dir:
            self._set_dir(parent)

    def refresh(self):
        for w in self.listbox_frame.winfo_children():
            w.destroy()
        self.items = []
        self.selected = set()
        self.anchor = None

        try:
            entries = sorted(os.listdir(self.current_dir))
        except OSError as exc:
            self._show_error(f"Cannot read directory: {exc}")
            return

        # directories first
        dirs = [e for e in entries if os.path.isdir(os.path.join(self.current_dir, e)) and not e.startswith(".")]
        files = [e for e in entries if os.path.isfile(os.path.join(self.current_dir, e)) and not e.startswith(".")]
        hidden = [e for e in entries if e.startswith(".")]

        for name in dirs + files:
            full = os.path.join(self.current_dir, name)
            is_dir = os.path.isdir(full)
            idx = len(self.items)
            label = ("📁 " if is_dir else "📄 ") + name
            btn = ctk.CTkButton(
                self.listbox_frame, text=label, anchor="w", height=24,
                corner_radius=4, fg_color="transparent", hover_color=HOVER,
                text_color=FG_TEXT if not is_dir else "#B0B0FF",
                font=self._font(0),
            )
            btn.bind("<Button-1>", lambda e, i=idx: self._on_item_click(e, i))
            btn.bind("<Double-Button-1>", lambda e, i=idx: self._on_item_open(i))
            btn.bind("<Control-a>", self._select_all)
            btn.bind("<Delete>", lambda e: self.delete_selected())
            btn.bind("<F2>", lambda e: self.rename_selected())
            btn.bind("<ButtonRelease-3>", lambda e, i=idx: self._show_context_menu(e, i))
            btn.pack(fill="x", padx=4, pady=1)
            self.items.append({"path": full, "is_dir": is_dir, "btn": btn})

        # hidden toggle hint
        if hidden:
            hint = ctk.CTkLabel(
                self.listbox_frame, text=f"({len(hidden)} hidden)",
                font=self._font(-2), text_color=FG_MUTED,
            )
            hint.pack(anchor="w", padx=8, pady=(6, 0))

    def _on_item_click(self, event, idx):
        ctrl = bool(event.state & 0x0004)
        shift = bool(event.state & 0x0001)
        if ctrl:
            if idx in self.selected:
                self.selected.discard(idx)
            else:
                self.selected.add(idx)
            self.anchor = idx
        elif shift and self.anchor is not None:
            lo, hi = sorted((self.anchor, idx))
            self.selected = set(range(lo, hi + 1))
        else:
            self.selected = {idx}
            self.anchor = idx
        self._paint_selection()
        try:
            self.listbox_frame.focus_set()
        except Exception:
            pass

    def _on_item_open(self, idx):
        if not (0 <= idx < len(self.items)):
            return
        item = self.items[idx]
        if item["is_dir"]:
            self._set_dir(item["path"])
        else:
            self.on_open_file(item["path"])

    def _open_selected(self):
        if len(self.selected) != 1:
            return
        self._on_item_open(next(iter(self.selected)))

    def _select_all(self, event=None):
        self.selected = set(range(len(self.items)))
        self._paint_selection()
        return "break"

    def _paint_selection(self):
        for i, item in enumerate(self.items):
            try:
                item["btn"].configure(
                    fg_color="#1A1A2A" if i in self.selected else "transparent")
            except Exception:
                pass

    def _show_context_menu(self, event, idx):
        if idx not in self.selected:
            self.selected = {idx}
            self.anchor = idx
            self._paint_selection()
        menu = tk.Menu(self, tearoff=0, bg="#1A1A1A", fg=FG_TEXT,
                       activebackground=ACCENT, activeforeground="#FFFFFF",
                       bd=0)
        menu.add_command(label="Open", command=self._open_selected,
                         state="normal" if len(self.selected) == 1 else "disabled")
        menu.add_command(label="Rename…", command=self.rename_selected,
                         state="normal" if len(self.selected) == 1 else "disabled")
        menu.add_command(label=f"Delete {len(self.selected)} item(s)",
                         command=self.delete_selected)

        def popup():
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()

        # Post after the ButtonRelease event finishes, so the release cannot
        # activate the first menu entry.
        self.after_idle(popup)
        return "break"

    def rename_selected(self):
        from tkinter import messagebox
        if len(self.selected) != 1:
            messagebox.showinfo("Rename",
                                "Select exactly one file or folder to rename.",
                                parent=self)
            return
        idx = next(iter(self.selected))
        if not (0 <= idx < len(self.items)):
            return
        item = self.items[idx]
        old_path = item["path"]
        is_dir = item["is_dir"]
        old_name = os.path.basename(old_path)
        new_name = self._ask_new_name(old_name, is_dir)
        if not new_name or new_name == old_name:
            return
        if "/" in new_name or "\x00" in new_name or new_name in (".", ".."):
            messagebox.showerror("Rename", "Invalid file name.", parent=self)
            return
        # Preserve the original extension when the user omits one.
        if not is_dir:
            old_ext = os.path.splitext(old_name)[1]
            if old_ext and not os.path.splitext(new_name)[1]:
                new_name += old_ext
        new_path = os.path.join(os.path.dirname(old_path), new_name)
        if os.path.abspath(new_path) != os.path.abspath(old_path) and os.path.exists(new_path):
            messagebox.showerror("Rename",
                                 f"'{new_name}' already exists in this folder.",
                                 parent=self)
            return
        try:
            os.rename(old_path, new_path)
        except OSError as exc:
            messagebox.showerror("Rename failed", str(exc), parent=self)
            return

        # Keep the explorer pointing at the renamed folder / current subtree.
        cur = os.path.abspath(self.current_dir)
        old_abs = os.path.abspath(old_path)
        if cur == old_abs:
            self.current_dir = new_path
            self.path_var.set(new_path)
        elif cur.startswith(old_abs + os.sep):
            self.current_dir = new_path + cur[len(old_abs):]
            self.path_var.set(self.current_dir)

        if not is_dir:
            self.on_file_renamed(old_path, new_path)
        self.refresh()

    def _ask_new_name(self, current, is_dir):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Rename")
        dialog.geometry("360x140")
        dialog.configure(fg_color="#0A0A0A")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        ctk.CTkLabel(dialog, text=("Folder name:" if is_dir else "File name:"),
                     text_color=FG_TEXT).pack(anchor="w", padx=16, pady=(14, 4))
        var = ctk.StringVar(value=current)
        entry = ctk.CTkEntry(dialog, textvariable=var, fg_color="#0A0A0A",
                             border_color=BORDER, text_color=FG_TEXT)
        entry.pack(fill="x", padx=16)
        entry.focus_set()
        entry.select_range(0, "end")
        result = {"value": None}

        def ok(event=None):
            result["value"] = var.get().strip()
            dialog.destroy()

        def cancel(event=None):
            dialog.destroy()

        btns = ctk.CTkFrame(dialog, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=12)
        ctk.CTkButton(btns, text="Cancel", width=80, command=cancel,
                      fg_color=HOVER, hover_color=BORDER, text_color=FG_TEXT).pack(side="right")
        ctk.CTkButton(btns, text="Rename", width=80, command=ok,
                      fg_color=ACCENT, hover_color="#4F52D9").pack(side="right", padx=(0, 8))
        entry.bind("<Return>", ok)
        dialog.bind("<Escape>", cancel)
        dialog.wait_window()
        return result["value"]

    def delete_selected(self):
        from tkinter import messagebox
        from ..filemanager.trash import trash, permanently_delete
        if not self.selected:
            return
        paths = [self.items[i]["path"] for i in sorted(self.selected)
                 if 0 <= i < len(self.items)]
        if not paths:
            return
        open_file = self.get_open_file()
        open_selected = open_file and os.path.abspath(open_file) in \
            {os.path.abspath(p) for p in paths}
        msg = f"Move {len(paths)} selected item(s) to Trash?"
        if open_selected:
            msg += "\n\nThe open document is among them; unsaved changes will be lost."
        if not messagebox.askyesno("Delete", msg, parent=self):
            return

        deleted, failures = trash(paths)
        self._notify_deleted(deleted, open_file)

        if failures:
            if self._ask_permanent_delete(failures):
                failed_paths = [p for p, _ in failures]
                errors = permanently_delete(failed_paths)
                self._notify_deleted(
                    [p for p in failed_paths if not os.path.lexists(p)], open_file)
                if errors:
                    messagebox.showerror("Delete failed", "\n".join(errors), parent=self)
        self.refresh()

    def _notify_deleted(self, deleted, open_file):
        for path in deleted:
            if open_file and os.path.abspath(path) == os.path.abspath(open_file):
                self.on_file_deleted(path)

    def _ask_permanent_delete(self, failures):
        """Dark dialog: Cancel or explicitly permanently delete failed items."""
        from tkinter import messagebox
        dialog = ctk.CTkToplevel(self)
        dialog.title("Trash unavailable")
        dialog.geometry("520x300")
        dialog.configure(fg_color="#0A0A0A")
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Could not move to Trash",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#E0E0E0").pack(anchor="w", padx=16, pady=(16, 6))
        detail = "\n".join(f"• {os.path.basename(p)}: {err}" for p, err in failures[:6])
        ctk.CTkLabel(dialog, text=detail, justify="left", wraplength=480,
                     text_color="#B0B0B0").pack(anchor="w", padx=16)
        ctk.CTkLabel(dialog, text="Files were NOT deleted. You can cancel, or "
                     "explicitly delete them permanently.",
                     text_color="#E0E0E0", wraplength=480).pack(anchor="w", padx=16, pady=10)

        result = {"delete": False}

        def cancel():
            dialog.destroy()

        def do_delete():
            if messagebox.askyesno(
                    "Permanently delete?",
                    f"This cannot be undone. Permanently delete "
                    f"{len(failures)} item(s)?", parent=dialog):
                result["delete"] = True
                dialog.destroy()

        bar = ctk.CTkFrame(dialog, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=14)
        ctk.CTkButton(bar, text="Cancel", command=cancel, width=100,
                      fg_color=HOVER, hover_color=BORDER,
                      text_color=FG_TEXT).pack(side="right")
        ctk.CTkButton(bar, text="Permanently Delete", command=do_delete,
                      width=160, fg_color="#B00020",
                      hover_color="#8A0018").pack(side="right", padx=(0, 8))
        dialog.bind("<Escape>", lambda e: cancel())
        dialog.wait_window()
        return result["delete"]
