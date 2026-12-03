"""Check that everything the agent needs is installed, on Windows, macOS or Linux (decision D53).

Usage:  python scripts/doctor.py            (all stages)
        python scripts/doctor.py --stage 1  (only what a stage needs; 1 = scripts + validator, as in CI)
Exit code 0 when everything required for the chosen stage is present, else 1.

It also prints the PYTHON COMMAND to use in the skills ("PY"), the NPX command, and the cache folder.
"""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sherpa_env import cache_dir, find_tool, is_windows_store_stub  # noqa: E402

OS = "windows" if sys.platform.startswith("win") else "macos" if sys.platform == "darwin" else "linux"
INSTALL = {  # tool -> per-OS install hint
    "python": {"windows": "winget install -e --id Python.Python.3.12", "macos": "brew install python@3.12",
               "linux": "sudo apt install python3 python3-pip python3-venv"},
    "ffmpeg": {"windows": "winget install -e --id Gyan.FFmpeg", "macos": "brew install ffmpeg",
               "linux": "sudo apt install ffmpeg"},
    "yt-dlp": {"windows": "winget install -e --id yt-dlp.yt-dlp", "macos": "brew install yt-dlp",
               "linux": "python3 -m pip install -U yt-dlp"},
    "node": {"windows": "winget install -e --id OpenJS.NodeJS.LTS", "macos": "brew install node",
             "linux": "install Node 22+ from https://nodejs.org (or: curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install nodejs)"},
    "hyperframes": {k: "npm install   (in the repo root; then: npx hyperframes browser ensure)" for k in ("windows", "macos", "linux")},
}
PY_PKGS = {  # import name -> (pip name, stage that needs it)
    "requests": ("requests", 1), "bs4": ("beautifulsoup4", 1), "jsonschema": ("jsonschema", 1),
    "numpy": ("numpy", 1), "platformdirs": ("platformdirs", 1),
    "whisper": ("openai-whisper", 0), "edge_tts": ("edge-tts", 2),
}
# stage -> tools it needs (stage 0 also needs whisper; stage 2 needs node + hyperframes)
NEEDS = {0: {"ffmpeg", "ffprobe", "yt-dlp"}, 1: set(), 2: {"ffmpeg", "ffprobe", "node", "npx", "hyperframes"}}


def version(cmd, args=("--version",)):
    try:
        out = subprocess.run([cmd, *args], capture_output=True, text=True, timeout=60)
        return (out.stdout or out.stderr).strip().splitlines()[0][:80]
    except Exception as e:  # noqa: BLE001
        return f"(found, but '{' '.join(args)}' failed: {e})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=int, choices=[0, 1, 2], help="check only what this stage needs")
    a = ap.parse_args()
    stages = [a.stage] if a.stage is not None else [0, 1, 2]
    required_tools = set().union(*(NEEDS[s] for s in stages))
    rows, missing = [], []

    # Python itself: this interpreter is the one to use in the skills
    py_ok = sys.version_info >= (3, 10)
    py_cmd = sys.executable
    rows.append(("python", py_ok, f"{sys.version.split()[0]} at {py_cmd}"))
    if is_windows_store_stub(py_cmd):
        rows.append(("python", False, "this is the Microsoft Store stub; install real Python"))
        py_ok = False
    if not py_ok:
        missing.append("python")

    for mod, (pip, stage) in PY_PKGS.items():
        need = stage in stages or (stage == 1 and stages)  # stage-1 packages are used by every stage
        present = importlib.util.find_spec(mod) is not None
        if need or present:
            rows.append((f"  pip: {pip}", present, "ok" if present else f"{sys.executable} -m pip install {pip}"))
        if need and not present:
            missing.append(f"pip:{pip}")

    for tool in ["ffmpeg", "ffprobe", "yt-dlp", "node", "npx"]:
        path = find_tool(tool)
        need = tool in required_tools
        if path:
            rows.append((tool, True, f"{version(path, ('-version',) if tool.startswith('ff') else ('--version',))} at {path}"))
        elif need:
            rows.append((tool, False, INSTALL.get("ffmpeg" if tool == "ffprobe" else "node" if tool == "npx" else tool, {}).get(OS, "")))
            missing.append(tool)

    hf_bin = ROOT / "node_modules" / ".bin" / ("hyperframes.cmd" if OS == "windows" else "hyperframes")
    hf_ok = hf_bin.exists()
    if hf_ok:
        pinned = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["devDependencies"].get("hyperframes")
        rows.append(("hyperframes", True, f"{pinned} in node_modules"))
    elif "hyperframes" in required_tools:
        rows.append(("hyperframes", False, INSTALL["hyperframes"][OS]))
        missing.append("hyperframes")

    width = max(len(r[0]) for r in rows)
    print(f"Sherpa video agent doctor ({OS}, stages {', '.join(map(str, stages))})\n")
    for name, ok, info in rows:
        print(f"  {'OK ' if ok else 'MISSING'} {name:<{width}}  {info}")
    print(f"\n  PY    = {py_cmd}")
    print(f"  NPX   = {find_tool('npx') or 'npx (not found)'}")
    print(f"  CACHE = {cache_dir()}  (set SHERPA_CACHE to change it)")
    if OS == "windows":
        print('\n  PowerShell: & "$PY" scripts/...   bash: "$PY" scripts/...')
    if missing:
        print(f"\n{len(missing)} required item(s) missing: {', '.join(missing)}")
        sys.exit(1)
    print("\nAll required tools are installed.")


if __name__ == "__main__":
    main()
