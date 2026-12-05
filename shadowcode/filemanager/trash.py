"""Move files to the Freedesktop Trash, with a safe home-trash fallback.

Uses GIO first (the desktop's trash implementation). If the drive's
per-volume trash is unusable (e.g. a mount where .Trash-UID cannot be
created or lacks the required structure), the item is moved to the home
trash following the Freedesktop Trash specification.

No item is ever permanently deleted here.
"""

import os
import shutil
import subprocess
import sys
import time
import urllib.parse

HOME_TRASH = os.path.expanduser("~/.local/share/Trash")
HOME_FILES = os.path.join(HOME_TRASH, "files")
HOME_INFO = os.path.join(HOME_TRASH, "info")


def _gio_trash(path):
    """Return True when GIO reports success and the path is gone."""
    try:
        result = subprocess.run(
            ["gio", "trash", "--", path],
            capture_output=True, text=True,
        )
    except (OSError, ValueError):
        return False, "gio is not available"
    if result.returncode == 0 and not os.path.lexists(path):
        return True, ""
    msg = (result.stderr or "").strip() or "gio trash failed"
    return False, msg


def _unique_name(name):
    base, ext = os.path.splitext(name)
    candidate = name
    n = 1
    while os.path.lexists(os.path.join(HOME_FILES, candidate)) or \
            os.path.lexists(os.path.join(HOME_INFO, candidate + ".trashinfo")):
        candidate = f"{base}.{n}{ext}"
        n += 1
    return candidate


def _home_trash(path):
    """Move a path into ~/.local/share/Trash per the Freedesktop spec."""
    if not os.path.lexists(path):
        return False, "path no longer exists"
    try:
        os.makedirs(HOME_FILES, exist_ok=True)
        os.makedirs(HOME_INFO, exist_ok=True)
    except OSError as exc:
        return False, f"cannot create home trash directories: {exc}"

    name = _unique_name(os.path.basename(path.rstrip(os.sep)) or "item")
    dest = os.path.join(HOME_FILES, name)
    info_path = os.path.join(HOME_INFO, name + ".trashinfo")
    try:
        # shutil.move handles cross-filesystem moves (copy + remove).
        shutil.move(path, dest)
    except OSError as exc:
        return False, f"cannot move to home trash: {exc}"

    try:
        original = urllib.parse.quote(os.path.abspath(path), safe="/")
        with open(info_path, "w", encoding="utf-8") as f:
            f.write("[Trash Info]\n")
            f.write(f"Path={original}\n")
            f.write(f"DeletionDate={time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
    except OSError as exc:
        # The payload moved but metadata failed; try to put it back.
        try:
            shutil.move(dest, path)
        except OSError:
            pass
        return False, f"cannot write trash metadata: {exc}"

    if os.path.lexists(dest) and not os.path.lexists(path):
        return True, ""
    return False, "move did not complete"


def trash(paths):
    """Trash several paths.

    Returns (trashed, failures) where failures is a list of (path, error).
    """
    trashed = []
    failures = []
    if sys.platform.startswith("win"):
        # Placeholder for a future native Recycle Bin implementation.
        return trashed, [(p, "Trash is not implemented on this platform") for p in paths]
    for path in paths:
        ok, err = _gio_trash(path)
        if not ok:
            ok, fallback_err = _home_trash(path)
            if not ok:
                err = f"{err}; home trash fallback failed: {fallback_err}"
        if ok:
            trashed.append(path)
        else:
            failures.append((path, err))
    return trashed, failures


def permanently_delete(paths):
    """Delete paths permanently. Caller must obtain explicit confirmation."""
    errors = []
    for path in paths:
        try:
            if os.path.isdir(path) and not os.path.islink(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        except FileNotFoundError:
            pass
        except OSError as exc:
            errors.append(f"{path}: {exc}")
    return errors
