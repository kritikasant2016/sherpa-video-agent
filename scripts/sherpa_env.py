"""Cross-platform environment helpers (decision D53): cache folder and tool lookup, for Windows, macOS and Linux.

cache_dir()      SHERPA_CACHE if set, else the OS's standard user cache folder + "sherpa-video-agent":
                 Windows %LOCALAPPDATA%\\sherpa-video-agent\\Cache, macOS ~/Library/Caches/sherpa-video-agent,
                 Linux $XDG_CACHE_HOME/sherpa-video-agent (default ~/.cache/sherpa-video-agent).
                 Uses platformdirs when installed; otherwise the same rules by hand.
find_tool(name)  a tool on PATH first (shutil.which), then known install locations; None if missing.
require_tool()   like find_tool, but exits with a clear install hint.
"""
import os
import shutil
import sys
from pathlib import Path

APP = "sherpa-video-agent"


def cache_dir():
    env = os.environ.get("SHERPA_CACHE")
    if env:
        return Path(env).expanduser()
    try:
        from platformdirs import user_cache_dir
        return Path(user_cache_dir(APP, appauthor=False))
    except ImportError:
        if sys.platform.startswith("win"):
            base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
            return Path(base) / APP / "Cache"
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Caches" / APP
        return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / APP


def _known_locations(name):
    """Fallback install folders, only used when the tool isn't on PATH."""
    if sys.platform.startswith("win"):
        local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        pf = Path(os.environ.get("ProgramFiles") or "C:/Program Files")
        exe = name if name.endswith((".exe", ".cmd")) else name
        cands = [pf / "nodejs" / f"{exe}.cmd", pf / "nodejs" / f"{exe}.exe", pf / "Git" / "cmd" / f"{exe}.exe",
                 pf / "GitHub CLI" / f"{exe}.exe"]
        cands += sorted((local / "Programs" / "Python").glob(f"Python3*/{exe}.exe"), reverse=True)
        cands += sorted((local / "Microsoft" / "WinGet" / "Packages").glob(f"*/**/bin/{exe}.exe"))
        cands += sorted((local / "Microsoft" / "WinGet" / "Packages").glob(f"*/{exe}.exe"))
        return cands
    return [Path(p) / name for p in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", str(Path.home() / ".local" / "bin"))]


def is_windows_store_stub(path):
    return path is not None and "WindowsApps" in str(path)


def find_tool(name):
    hit = shutil.which(name)
    if hit and not is_windows_store_stub(hit):
        return hit
    for p in _known_locations(name):
        if p.is_file():
            return str(p)
    return None


def require_tool(name, hint=""):
    path = find_tool(name)
    if not path:
        sys.exit(f"'{name}' not found on PATH or in the usual install folders. {hint} "
                 f"Run `python scripts/doctor.py` for install instructions.")
    return path
