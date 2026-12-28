#!/usr/bin/env python3
"""Check what this machine can do. Nothing here is needed for every project; see the note on each line."""
import importlib, os, platform, sqlite3, subprocess, sys
from common import find_chrome, find_gs

bad = 0


def line(ok, what, fix="", needed=True):
    global bad
    print(("OK    " if ok else ("MISSING" if needed else "note  ")), what, "" if ok else f"-> {fix}")
    bad += (not ok and needed)


line(True, f"Python {platform.python_version()} on {platform.system()}")
for mod, pip in (("PIL", "pillow"), ("pymupdf", "pymupdf"), ("pillow_heif", "pillow-heif")):
    try:
        importlib.import_module(mod); ok = True
    except ImportError:
        ok = False
    line(ok, f"Python package {pip}", f"pip install {pip}")
c = find_chrome()
line(bool(c), f"Chrome {c or ''}", "install Google Chrome, or set CHROME=/path/to/binary (turns HTML into PDF)", needed=False)
g = find_gs()
line(bool(g), f"Ghostscript {g or ''}", "macOS: brew install ghostscript · Debian/Ubuntu: apt install ghostscript · "
     "Windows: ghostscript.com (only if a printer requires PDF/X)", needed=False)
if platform.system() == "Darwin":
    db = os.path.expanduser("~/Library/Messages/chat.db")
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        n = con.execute("select count(*) from message").fetchone()[0]
        line(True, f"iMessage database readable ({n:,} messages)")
    except sqlite3.Error:
        line(False, "iMessage database", "System Settings > Privacy & Security > Full Disk Access: add the app this agent "
             "runs in, then quit and reopen that app", needed=False)
else:
    line(False, "iMessage database", "not a Mac: see references/gathering.md for other message sources", needed=False)
sys.exit(1 if bad else 0)
