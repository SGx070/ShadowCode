# Installing ShadowCode

ShadowCode is currently supported on **Linux Mint** and compatible
Debian/Ubuntu-based distributions. Windows and macOS are future possibilities,
not released platforms.

## Prerequisites

- Linux Mint (or a compatible distribution) with a graphical desktop.
- Python 3.10 or newer.
- Tkinter, Python's standard GUI toolkit.
- `pip` and `venv` for installing dependencies in a virtual environment.
- `gio` (part of GLib) for moving deleted files to Trash. It is normally
  already installed on Linux Mint.

Install the system packages:

```bash
sudo apt update
sudo apt install python3 python3-tk python3-venv python3-pip
```

Verify Python:

```bash
python3 --version
```

### Optional: Run feature tools

The **Run** feature (F5) launches an external terminal. Linux Mint normally
provides one already. You can also install the compilers/interpreters for the
languages you want to run:

```bash
sudo apt install gcc g++ nodejs
```

- Python uses `python3` (already installed).
- C uses `gcc`.
- C++ uses `g++`.
- JavaScript uses `node`.
- Bash uses `bash`.

ShadowCode checks for the required tool and shows an error if it is missing.
No compilation plugin or embedded terminal is used.

## 1. Get the project

Clone the repository (or place the project directory wherever you prefer):

```bash
git clone https://github.com/SGx070/ShadowCode.git
cd ShadowCode
```

> `SGx070` is the configured GitHub username. If the repository is moved to a
> different account or organization, replace `SGx070` in the URL with the
> actual GitHub username or organization name. Keep the repository name
> `ShadowCode`.

The commands below assume the project is in the current directory. Adjust paths
if you moved it.

## 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Your shell prompt should now start with `(.venv)`.

## 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` contains only the runtime dependencies:

- `customtkinter` — dark-themed widgets.
- `pygments` — syntax highlighting.

Tkinter is provided by the `python3-tk` system package, not by pip.

## 4. Run from source

With the virtual environment active and the project directory as the current
directory:

```bash
python -m shadowcode
```

Open a file directly:

```bash
python -m shadowcode path/to/file.py
```

A path that does not exist yet opens an empty document; the file is created when
you save.

## 5. Install the `scode` terminal launcher

The launcher lets you run `scode` from any directory. It is a small shell script
installed in your user's `~/.local/bin`, so **no root privileges are required**.

Create the directory if needed:

```bash
mkdir -p ~/.local/bin
```

Create `~/.local/bin/scode` with the following content. Replace
`/path/to/ShadowCode` with the absolute path to this project, and use the
virtual environment's Python if you installed dependencies there.

```bash
#!/usr/bin/env bash
# scode — ShadowCode launcher
PROJECT="/path/to/ShadowCode"
PYTHON="$PROJECT/.venv/bin/python"   # or: PYTHON="python3"

if [ ! -x "$PYTHON" ]; then
    PYTHON="python3"
fi

# Resolve relative file arguments against the caller's current directory.
ARGS=()
for arg in "$@"; do
    case "$arg" in
        /*) ARGS+=("$arg") ;;
        -*) ARGS+=("$arg") ;;
        *)  ARGS+=("$(pwd)/$arg") ;;
    esac
done

export PYTHONPATH="$PROJECT${PYTHONPATH:+:$PYTHONPATH}"
exec "$PYTHON" -m shadowcode "${ARGS[@]}"
```

Make it executable:

```bash
chmod +x ~/.local/bin/scode
```

Ensure `~/.local/bin` is on your `PATH`. On Linux Mint it usually is; check with:

```bash
echo "$PATH" | tr ':' '\n' | grep -q "$HOME/.local/bin" && echo "PATH OK"
```

If it is missing, add this line to `~/.profile` or `~/.bashrc` and open a new
terminal:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Test from any directory:

```bash
scode
scode main.py
scode "/path/to/file with spaces.py"
```

## 6. Applications menu entry (optional)

Create `~/.local/share/applications/shadowcode.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=ShadowCode
Comment=Lightweight code editor for Linux
Exec=/home/YOUR_USER/.local/bin/scode %F
Path=/path/to/ShadowCode
Icon=/path/to/ShadowCode/assets/shadowcode.svg
Terminal=false
Categories=Development;TextEditor;Utility;
Keywords=code;editor;python;text;
StartupNotify=true
```

Replace `YOUR_USER` and `/path/to/ShadowCode` with your actual values.

Make it executable and refresh the menu database:

```bash
chmod +x ~/.local/share/applications/shadowcode.desktop
update-desktop-database ~/.local/share/applications
```

ShadowCode should now appear in the Applications menu. You can also copy the
icon to a user icon directory:

```bash
mkdir -p ~/.local/share/icons/hicolor/scalable/apps
cp assets/shadowcode.svg ~/.local/share/icons/hicolor/scalable/apps/
```

Then set `Icon=shadowcode` in the desktop file if your desktop environment
prefers icon-theme names.

## Troubleshooting

### `ModuleNotFoundError: No module named 'customtkinter'`

The dependencies are not installed in the active Python environment. Activate
the virtual environment and run:

```bash
pip install -r requirements.txt
```

If launching through `scode`, make sure the launcher uses the same Python
interpreter as the environment where you installed the packages.

### `ModuleNotFoundError: No module named 'tkinter'`

Tkinter is a system package on Linux Mint:

```bash
sudo apt install python3-tk
```

### `python: command not found`

Use `python3` instead, or create and activate a virtual environment.

### `scode: command not found`

- Confirm the file exists: `ls -l ~/.local/bin/scode`.
- Make it executable: `chmod +x ~/.local/bin/scode`.
- Check that `~/.local/bin` is in `PATH` (see section 5).
- Open a new terminal after changing `PATH`.

### `Permission denied` when running `scode`

```bash
chmod +x ~/.local/bin/scode
```

### The launcher opens the wrong project

Edit `PROJECT=` inside `~/.local/bin/scode` so it points to the actual project
directory.

### Deleted files do not appear in Trash

ShadowCode first uses `gio trash`. If a mounted drive cannot provide a working
per-volume Trash, it falls back to `~/.local/share/Trash` using the Freedesktop
Trash layout. If both fail, ShadowCode shows an error and does **not** delete
the files automatically. Make sure `gio` is installed:

```bash
sudo apt install libglib2.0-bin
```

### The Run feature says a compiler is missing

Install the tool for that language (`gcc`, `g++`, `nodejs`) or check `PATH`.
ShadowCode deliberately does not bundle compilers.

### The Run feature cannot find a terminal

Install a terminal emulator such as `x-terminal-emulator` (usually provided by
Linux Mint), `gnome-terminal` or `xterm`. The editor stays responsive while the
program runs in that terminal.

### The application does not start on a headless machine

ShadowCode needs a graphical display. Run it from a desktop session, or use a
virtual display such as Xvfb for testing.

### Settings do not persist

Settings are stored at `~/.config/ShadowCode/settings.json`. Ensure your home
directory is writable. Corrupt or missing configuration files are ignored and
defaults are used.

## Uninstall

User-local installation can be removed without affecting the project source:

```bash
rm -f ~/.local/bin/scode
rm -f ~/.local/share/applications/shadowcode.desktop
rm -f ~/.local/share/icons/hicolor/scalable/apps/shadowcode.svg
update-desktop-database ~/.local/share/applications
```

Optionally remove saved preferences:

```bash
rm -rf ~/.config/ShadowCode
```

Then delete the project directory if you no longer need it.
