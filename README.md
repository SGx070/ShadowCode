<div align="center">

![ShadowCode icon](assets/shadowcode.png)

# ShadowCode

</div>

A lightweight, dark-themed desktop code editor for Linux, built with Python and
CustomTkinter. ShadowCode focuses on a small footprint, fast startup, and the
editing features you actually need — without Electron, a browser engine, or a
large dependency tree.

![ShadowCode main window](screenshots/main-window.png)


## Project goals

- Keep a native, responsive editor that starts quickly on modest hardware.
- Provide a clean dark interface that stays out of the way.
- Use Python's standard library and a minimal set of well-maintained packages.
- Remain approachable for beginners and easy to extend for contributors.

## Features

- Dark, minimal interface with a custom colour palette.
- Code editor with line numbers and live syntax highlighting.
- Live highlighting while typing, pasting, deleting, undoing and redoing.
- Language detection from file extensions, plus a manual language selector.
- File operations: New, Open (native file dialog), Save, Save As.
- Embedded Explorer sidebar with:
  - Single-click selection, Ctrl+Click multi-select, Shift+Click range select.
  - Ctrl+A select all, F2 rename, Delete to Trash.
  - Double-click to open files or navigate into folders.
  - Editable path field, Up and Refresh controls.
  - Right-click context menu (Open, Rename, Delete).
- Find and Replace with match highlighting, Next/Previous, and Replace All.
- Run the current file in an external terminal (F5): Python, C, C++, JavaScript
  and Bash. C/C++ sources are compiled into a cache directory first, so build
  artifacts do not clutter the source tree.
- Auto indentation (language-aware for Python, brace languages, HTML and XML).
- Auto-close brackets and quotes, with sensible Backspace handling.
- Persistent settings stored under `~/.config/ShadowCode/`.
- Editor and interface font sizes, font family, word wrap, and line-number
  visibility.
- Keyboard shortcuts for common actions.
- Optional `scode` terminal launcher and Linux Mint Applications menu entry.
- Deleted files are moved to Trash, with a Freedesktop-compliant fallback to
  the home Trash when a mounted drive's per-volume Trash is unavailable.

## Supported languages

Syntax highlighting is provided by Pygments:

- Python
- HTML
- CSS
- JavaScript
- JSON
- C
- C++
- Java
- PHP
- SQL
- XML
- Markdown
- Bash
- Plain Text (no highlighting)

Language is detected automatically from the file extension when a file is
opened, and can be changed at any time from the status bar.

## Technologies used

- **Python 3** — application language.
- **Tkinter** — text editor widget and native dialogs.
- **CustomTkinter** — modern dark-themed widgets.
- **Pygments** — syntax tokenisation.
- **GIO** (`gio trash`) — moving deleted files to Trash, with a standard-library
  fallback that implements the Freedesktop Trash layout.

No web technologies, Electron, or background services are used.

## Project structure

```text
ShadowCode/
├── shadowcode/
│   ├── __main__.py          # python -m shadowcode entry point
│   ├── main.py              # CLI argument handling
│   ├── settings.py          # Persistent settings load/save
│   ├── gui/
│   │   ├── app.py           # Main window, menus, shortcuts, file actions
│   │   ├── colors.py        # Dark theme palette
│   │   ├── editor_area.py   # Text widget, line numbers, editing behaviours
│   │   ├── find_replace.py  # Find/Replace bar
│   │   ├── settings_window.py
│   │   ├── sidebar.py       # File explorer and selection/deletion
│   │   └── toolbar.py
│   ├── highlighter/
│   │   └── syntax.py        # Pygments integration and token colours
│   ├── filemanager/
│   │   └── trash.py         # Trash handling and fallback
│   ├── runner.py            # External-terminal run/compile support
│   ├── editor/              # Reserved for future editor modules
│   └── __init__.py
├── assets/
│   └── shadowcode.svg       # Application icon
├── screenshots/             # Add project screenshots here
├── tests/
├── requirements.txt
├── INSTALL.md
├── README.md
└── .gitignore
```

## Installation

ShadowCode currently targets **Linux Mint** (and compatible Debian/Ubuntu-based
distributions). Windows and macOS are future possibilities, not released
platforms.

Quick start:

```bash
sudo apt install python3-tk python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m shadowcode
```

For a complete walkthrough, including the terminal launcher and Applications
menu entry, see [INSTALL.md](INSTALL.md).

## Launching ShadowCode

From the project root:

```bash
python -m shadowcode
```

Open a file directly:

```bash
python -m shadowcode path/to/file.py
```

Files that do not exist yet are opened as empty documents bound to that path;
the file is created only when you press Save.

## Terminal command: `scode`

After installing the launcher described in [INSTALL.md](INSTALL.md), you can run
from any directory:

```bash
scode
scode main.py
scode "/path/to/file with spaces.py"
```

Relative paths are resolved against the directory where you ran `scode`, not the
ShadowCode installation directory.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Ctrl+N` | New file |
| `Ctrl+O` | Open file (native dialog) |
| `Ctrl+S` | Save |
| `F5` | Run the current file in an external terminal |
| `Ctrl+F` | Find |
| `Ctrl+H` | Find and Replace |
| `Escape` | Close the Find/Replace bar |
| `Ctrl++` / `Ctrl+-` | Increase / decrease editor font size |
| `Ctrl+0` | Reset editor font size |
| `Ctrl+A` | Select all items in the focused Explorer |
| `F2` | Rename the selected Explorer item |
| `Delete` | Move selected Explorer items to Trash |
| `Ctrl+Click` | Toggle individual Explorer selection |
| `Shift+Click` | Select an Explorer range |

## Settings and customization

Open **Settings** from the toolbar and click **Save** to persist changes to:

```text
~/.config/ShadowCode/settings.json
```

Available options:

- Editor font size (10–32) and font family.
- Interface font size (10–24), independent of the editor font.
- Word wrap on/off.
- Line numbers on/off.
- Auto indentation on/off.
- Auto-close brackets on/off.

Saved settings are restored on the next launch. If the configuration file is
missing or invalid, sensible defaults are used.

## Screenshots

Screenshots are not committed yet. Add genuine screenshots to the
[`screenshots/`](screenshots/README.md) directory and reference them here.
Please do not add mocked-up or unrelated images.

## Current development status

ShadowCode is an early-stage, working desktop editor. It is usable for everyday
editing on Linux, but the following limitations are known:

- One editor buffer is open at a time; tabs are not implemented.
- No integrated terminal, debugger, or plugin system.
- Linux is the only supported platform at present.
- Trash behaviour depends on the desktop's GIO implementation; a
  Freedesktop-compatible home-Trash fallback is included.

## Planned future improvements

These are ideas, not promises or released features:

- Multiple file tabs.
- Session restore and recent-files list.
- Configurable tab width and indentation size.
- Additional themes.
- Optional Git status integration.
- Packaging as a `.deb` or Flatpak for easier installation.
- Exploratory Windows and macOS support.

## Contributors

- **SGx070** – Creator and maintainer of ShadowCode.

## AI Development Assistance

- **OpenCode** – Assisted with code implementation, debugging, feature development and documentation.
- **DeepSeek V4.1 Flash Free** – Provided AI coding assistance through OpenCode.

All AI-assisted changes were reviewed, adapted and tested as part of the development process.

## Contributing

Contributions are welcome. Before opening a pull request:

1. Keep changes focused and consistent with the existing structure.
2. Test the affected feature manually; there is currently no automated test suite.
3. Do not commit generated files, virtual environments, or personal settings.
4. Describe the change and any known limitations in the pull request.

For bugs, include your Linux distribution, Python version, steps to reproduce,
and the terminal output if an exception occurred.

## License

ShadowCode is released under the **MIT License**. See [LICENSE](LICENSE) for
the full text.

Copyright (c) 2026 SGx070
