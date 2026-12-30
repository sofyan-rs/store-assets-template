#!/usr/bin/env python3
"""Adds the two skills to Claude Code, as links to this folder, so `git pull` updates them.

    python3 install.py      macOS, Linux
    py install.py           Windows (no administrator rights needed)

It never replaces a skill that is already there and is not a link to this folder.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "skills"


def link(name, target):
    dest = SKILLS / name
    if os.path.lexists(dest):
        if dest.resolve() == target:
            print(f"ok       {dest}")
            return True
        print(f"skipped  {dest} is there already and is not this folder. Move it away, then run this again")
        return False
    if os.name == "nt":  # a junction: a symlink needs administrator rights or developer mode
        made = subprocess.run(["cmd", "/c", "mklink", "/J", str(dest), str(target)], capture_output=True, text=True)
        if made.returncode:
            print(f"failed   {dest}: {(made.stderr or made.stdout).strip()}")
            return False
    else:
        dest.symlink_to(target, target_is_directory=True)
    print(f"added    {dest} -> {target}")
    return True


if __name__ == "__main__":
    SKILLS.mkdir(parents=True, exist_ok=True)
    done = [link("store-assets", HERE), link("status-bar", HERE / "status-bar")]
    print("Start a new Claude Code session to use /store-assets and /status-bar." if all(done) else "Not everything was added.")
    sys.exit(0 if all(done) else 1)
