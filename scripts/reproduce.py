"""Run each entry's figure.py from a clean copy and check it draws before.png.

Usage:
    python scripts/reproduce.py gallery/<field>/<short-name> [...]

For every entry: copy the folder to a temporary directory without before.png,
run `python figure.py` there (non-interactive backend, time limit), and check
that it wrote a before.png with the same pixel size as the committed one.
Exits 1 if any entry fails.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_entries import ROOT, png_size  # noqa: E402

TIMEOUT_S = 180


def reproduce(entry: Path) -> list[str]:
    rel = entry.relative_to(ROOT)
    committed = png_size(entry / "before.png") if (entry / "before.png").is_file() else None
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / entry.name
        shutil.copytree(entry, work, ignore=shutil.ignore_patterns("before.png", "__pycache__"))
        env = {**os.environ, "MPLBACKEND": "Agg", "PYTHONHASHSEED": "0"}
        try:
            proc = subprocess.run(
                [sys.executable, "figure.py"],
                cwd=work,
                env=env,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_S,
            )
        except subprocess.TimeoutExpired:
            return [f"{rel}/figure.py: still running after {TIMEOUT_S} s"]
        if proc.returncode != 0:
            tail = "\n".join((proc.stderr or proc.stdout).strip().splitlines()[-15:])
            return [f"{rel}/figure.py: exited with code {proc.returncode}\n{tail}"]
        out = work / "before.png"
        if not out.is_file():
            return [f"{rel}/figure.py: ran but did not write before.png next to the script"]
        made = png_size(out)
        if committed and made != committed:
            return [
                f"{rel}/before.png: the script draws {made[0]}x{made[1]} px but the committed file is "
                f"{committed[0]}x{committed[1]} px; run figure.py again with requirements.txt and commit its output"
            ]
    return []


def main(argv: list[str]) -> int:
    errors: list[str] = []
    for arg in argv:
        entry = (ROOT / arg).resolve()
        found = reproduce(entry)
        print(f"{'FAIL' if found else 'ok  '} {entry.relative_to(ROOT)}")
        errors.extend(found)
    for e in errors:
        first, _, rest = e.partition("\n")
        print(f"::error::{first}")
        if rest:
            print(rest)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
