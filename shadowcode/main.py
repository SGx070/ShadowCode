"""Entry point for ShadowCode."""

import os
import sys

from .gui.app import ShadowCodeApp


def main():
    initial_file = sys.argv[1] if len(sys.argv) > 1 else None
    if initial_file:
        initial_file = os.path.abspath(os.path.expanduser(initial_file))
    app = ShadowCodeApp(initial_file=initial_file)
    app.mainloop()


if __name__ == "__main__":
    main()
