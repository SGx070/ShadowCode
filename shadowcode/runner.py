"""Run the current file in an external terminal (Linux).

Execution is intentionally kept out of the GUI process: a small shell script
is generated in the user's cache directory and handed to a terminal emulator.
The editor therefore stays responsive, and the child program owns the terminal
for input and output.
"""

import os
import shlex
import shutil
import subprocess
import sys
import tempfile

CACHE_ROOT = os.path.expanduser("~/.cache/ShadowCode/build")

# extension -> (kind, interpreter/compiler)
LANGUAGES = {
    ".py": ("python", "python3"),
    ".c": ("c", "gcc"),
    ".cpp": ("cpp", "g++"),
    ".cc": ("cpp", "g++"),
    ".cxx": ("cpp", "g++"),
    ".js": ("javascript", "node"),
    ".mjs": ("javascript", "node"),
    ".sh": ("bash", "bash"),
    ".bash": ("bash", "bash"),
}


class RunError(Exception):
    pass


def language_for_run(path):
    ext = os.path.splitext(path)[1].lower()
    return LANGUAGES.get(ext)


def _terminal_command(script):
    """Return (argv, terminal_name) for the first available terminal."""
    candidates = [
        ("x-terminal-emulator", ["-e", "bash", script]),
        ("gnome-terminal", ["--", "bash", script]),
        ("konsole", ["-e", "bash", script]),
        ("xfce4-terminal", ["-x", "bash", script]),
        ("mate-terminal", ["-x", "bash", script]),
        ("xterm", ["-e", "bash", script]),
    ]
    for name, args in candidates:
        exe = shutil.which(name)
        if exe:
            return [exe, *args], name
    raise RunError(
        "No terminal emulator found. Install one of: "
        "x-terminal-emulator, gnome-terminal, konsole, xfce4-terminal, xterm."
    )


def _write_script(script_path, source, parent, kind, build_dir):
    q_source = shlex.quote(source)
    q_parent = shlex.quote(parent)
    lines = [
        "#!/usr/bin/env bash",
        f"cd -- {q_parent} || exit 1",
        "echo",
    ]
    if kind in ("c", "cpp"):
        q_build = shlex.quote(build_dir)
        q_bin = shlex.quote(os.path.join(build_dir, "program"))
        kind_name = "C" if kind == "c" else "C++"
        lines += [
            f"echo 'Compiling {kind_name} program...'",
            f"mkdir -p {q_build}",
            f"gcc -std=c11 -Wall -o {q_bin} {q_source}" if kind == "c"
            else f"g++ -std=c++17 -Wall -o {q_bin} {q_source}",
            "status=$?",
            "if [ $status -ne 0 ]; then",
            "    echo",
            "    echo 'Compilation failed. See the errors above.'",
            "else",
            "    echo 'Running...'",
            "    echo",
            f"    {q_bin}",
            "    status=$?",
            "fi",
        ]
    else:
        interpreter = {
            "python": "python3",
            "javascript": "node",
            "bash": "bash",
        }[kind]
        lines += [
            f"echo 'Running with {interpreter}...'",
            "echo",
            f"{interpreter} {q_source}",
            "status=$?",
        ]

    lines += [
        "echo",
        "if [ $status -eq 0 ]; then",
        "    echo 'Program finished successfully.'",
        "else",
        "    echo \"Program exited with status $status.\"",
        "fi",
        "echo",
        "read -r -p 'Press Enter to close this terminal...' _",
        "exit $status",
    ]
    with open(script_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(script_path, 0o700)


def run_file(path):
    """Launch an external terminal that compiles/runs *path*.

    Raises RunError with a user-readable message on any setup problem.
    Returns the terminal name.
    """
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise RunError(f"File does not exist: {path}")

    entry = language_for_run(path)
    if not entry:
        ext = os.path.splitext(path)[1] or "(no extension)"
        raise RunError(
            f"Running {ext} files is not supported yet. "
            "Supported: Python, C, C++, JavaScript, Bash."
        )
    kind, tool = entry
    if not shutil.which(tool):
        raise RunError(f"'{tool}' is not installed or not on PATH.")

    if sys.platform.startswith("win"):
        raise RunError("The Run feature is currently implemented for Linux only.")

    os.makedirs(CACHE_ROOT, exist_ok=True)
    build_dir = tempfile.mkdtemp(prefix="run-", dir=CACHE_ROOT)
    script_path = os.path.join(build_dir, "run.sh")

    _write_script(script_path, path, os.path.dirname(path), kind, build_dir)
    argv, terminal_name = _terminal_command(script_path)
    try:
        subprocess.Popen(argv, start_new_session=True)
    except OSError as exc:
        raise RunError(f"Could not launch terminal: {exc}") from exc
    return terminal_name
