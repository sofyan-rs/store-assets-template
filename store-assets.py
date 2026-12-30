#!/usr/bin/env python3
"""Runs the generator on Windows, macOS and Linux. The first run makes a small Python environment with Pillow.

It lives in %LOCALAPPDATA%\\store-assets on Windows and in ~/.cache/store-assets elsewhere. `store-assets` (bash) and
`store-assets.cmd` (Windows) only call this file.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"


def has_pillow(python):
    return subprocess.run([str(python), "-c", "import PIL"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def environment():
    """The Python to use: our own environment's."""
    if WINDOWS:
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    venv = base / "store-assets" / "venv"
    python = venv / ("Scripts/python.exe" if WINDOWS else "bin/python")
    if python.exists() and has_pillow(python):
        return python
    print(f"First run: installing Pillow into {venv}", file=sys.stderr)
    # --clear: an environment left half made, or made by a Python that is gone, is made again.
    made = subprocess.run([sys.executable, "-m", "venv", "--clear", str(venv)], stdout=sys.stderr)
    if made.returncode:
        if has_pillow(sys.executable):
            return sys.executable
        sys.exit("store-assets: could not make a Python environment. On Debian or Ubuntu: sudo apt install python3-venv")
    if subprocess.run([str(python), "-m", "pip", "install", "-q", "--disable-pip-version-check", "pillow"], stdout=sys.stderr).returncode:
        sys.exit("store-assets: could not install Pillow. Check the internet connection and try again")
    return python


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit(f"store-assets: needs Python 3.9 or newer, this is {sys.version.split()[0]}")
    # UTF-8 for files and output: a Windows console may use another code page.
    env = {**os.environ, "PYTHONUTF8": "1"}
    try:
        sys.exit(subprocess.run([str(environment()), str(HERE / "engine/cli.py"), *sys.argv[1:]], env=env).returncode)
    except KeyboardInterrupt:
        sys.exit(130)
