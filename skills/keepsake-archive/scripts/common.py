"""Shared helpers: JSON files, finding Chrome and Ghostscript."""
import json, os, shutil, sys
from pathlib import Path

if sys.version_info < (3, 9):
    sys.exit("Python 3.9 or newer is required.")


def load(path, default=None):
    p = Path(path).expanduser()
    if not p.exists():
        if default is None:
            sys.exit(f"Missing {p}")
        return default
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{p} is not valid JSON: {e}")


def save(path, obj):
    p = Path(path).expanduser()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def find_chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for base in ("/Applications", os.path.expanduser("~/Applications")):
        for n in ("Google Chrome", "Chromium", "Brave Browser", "Microsoft Edge"):
            p = f"{base}/{n}.app/Contents/MacOS/{n}"
            if os.path.exists(p):
                return p
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        if shutil.which(n):
            return shutil.which(n)
    for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        for tail in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
            if os.environ.get(env) and os.path.exists(os.path.join(os.environ[env], tail)):
                return os.path.join(os.environ[env], tail)
    return None


def find_gs():
    return os.environ.get("GS") or next((shutil.which(n) for n in ("gs", "gswin64c", "gswin32c") if shutil.which(n)), None)
