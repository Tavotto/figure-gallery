"""Check gallery entries against the rules in CONTRIBUTING.md.

Usage:
    python scripts/check_entries.py                   # check every entry
    python scripts/check_entries.py gallery/x/y ...   # check these entries
    python scripts/check_entries.py --changed FILE    # check the entries touched
                                                      # by the paths listed in FILE
                                                      # (one per line), and the
                                                      # one-figure-per-PR rule
    python scripts/check_entries.py --draft ...       # first review: list what is
                                                      # left to finish (after.png,
                                                      # README.md) without failing

Exits 1 if any entry breaks a rule. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import ast
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GALLERY = ROOT / "gallery"

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = ("figure.py", "README.md", "SOURCE.md", "before.png", "after.png")
SECOND_REVIEW = {"README.md", "after.png"}  # may be unfinished in a draft pull request
# Written by Tavotto next to figure.py; .gitignore keeps them out of commits.
TAVOTTO_FILES = {"tavottofile", "tavotto_registry.json"}
DATA_SUFFIXES = {".csv", ".tsv", ".txt", ".json"}
MAX_DATA_FILE = 2 * 1024 * 1024
MAX_DATA_TOTAL = 5 * 1024 * 1024
MAX_PNG = 2 * 1024 * 1024
MAX_PNG_SIDE = 4000
MIN_README_WORDS = 150

ALLOWED_THIRD_PARTY = {"numpy", "pandas", "scipy", "matplotlib"}
ALLOWED_STDLIB = {
    "__future__",
    "collections",
    "csv",
    "dataclasses",
    "datetime",
    "functools",
    "itertools",
    "json",
    "math",
    "pathlib",
    "random",
    "re",
    "statistics",
    "string",
    "textwrap",
    "typing",
}
FORBIDDEN_CALLS = {"eval", "exec", "compile", "__import__", "input", "breakpoint"}

# Licences whose terms let us redistribute the data and publish derived figures
# under CC BY 4.0. Matched case-insensitively against the "Data licence" line.
ALLOWED_LICENCES = (
    "CC0",
    "CC BY 4.0",
    "CC BY 3.0",
    "CC BY 2.0",
    "CC-BY-4.0",
    "CC-BY-3.0",
    "ODbL",
    "ODC-By",
    "PDDL",
    "Public domain",
    "Open Government Licence",
    "Etalab",
    "MIT",
    "BSD",
)
REJECTED_LICENCE_PARTS = ("NC", "ND", "SA", "All rights reserved", "proprietary")

PLACEHOLDER_RE = re.compile(r"<(?!!--)[A-Za-z][^<>\n]*>")


def png_size(path: Path) -> tuple[int, int] | None:
    head = path.read_bytes()[:24]
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def placeholders(text: str) -> list[str]:
    # Ignore HTML comments and fenced code blocks; flag template slots like <link>.
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return [
        m
        for m in PLACEHOLDER_RE.findall(text)
        if not m.lower().startswith(("<img", "<br", "<a ", "<sup", "<sub"))
    ]


def check_python(path: Path, errors: list[str]) -> None:
    rel = path.relative_to(ROOT)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(rel))
    except SyntaxError as exc:
        errors.append(f"{rel}: syntax error on line {exc.lineno}")
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods = [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            mods = [] if node.level else [(node.module or "").split(".")[0]]
        else:
            mods = []
        for mod in mods:
            if mod not in ALLOWED_THIRD_PARTY | ALLOWED_STDLIB:
                errors.append(
                    f"{rel}:{node.lineno}: import of '{mod}' is not allowed; "
                    "figures may use numpy, pandas, scipy, matplotlib and a few standard modules"
                )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
            errors.append(f"{rel}:{node.lineno}: call to {node.func.id}() is not allowed")
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            v = node.value.strip()
            if re.match(r"^(https?|ftp)://", v):
                errors.append(
                    f"{rel}:{node.lineno}: the script must not download anything; put the data in data/"
                )
            elif re.match(r"^(/|~|[A-Za-z]:[\\/])", v) and "\n" not in v:
                errors.append(
                    f"{rel}:{node.lineno}: absolute path '{v[:40]}'; use paths relative to the script"
                )


def check_entry(entry: Path, todo: list[str] | None = None) -> list[str]:
    """Return the broken rules.

    With a `todo` list (a draft pull request), what belongs to the second review,
    a missing after.png and an unfinished README.md, goes there instead.
    """
    errors: list[str] = []
    unfinished = errors if todo is None else todo
    rel = entry.relative_to(ROOT)
    parts = entry.relative_to(GALLERY).parts
    if len(parts) != 2:
        return [f"{rel}: entries must live at gallery/<field>/<short-name>/"]
    for p in parts:
        if not NAME_RE.match(p):
            errors.append(f"{rel}: '{p}' must be lowercase words joined by hyphens")
    if not entry.is_dir():
        return errors + [f"{rel}: not a folder"]

    for name in REQUIRED:
        if not (entry / name).is_file():
            (unfinished if name in SECOND_REVIEW else errors).append(f"{rel}: missing {name}")

    data_total = 0
    for f in sorted(entry.rglob("*")):
        if f.is_dir() or "__pycache__" in f.parts:
            continue
        frel = f.relative_to(entry)
        if frel.parts[0] in TAVOTTO_FILES:
            continue
        if frel.parts[0] == "data" and len(frel.parts) == 2:
            if f.suffix.lower() not in DATA_SUFFIXES:
                errors.append(f"{rel}/{frel}: data files must be {', '.join(sorted(DATA_SUFFIXES))}")
            size = f.stat().st_size
            data_total += size
            if size > MAX_DATA_FILE:
                errors.append(
                    f"{rel}/{frel}: {size // 1024} KB; keep each data file under {MAX_DATA_FILE // 1024 // 1024} MB (subset the data)"
                )
        elif len(frel.parts) == 1 and (frel.name in REQUIRED or f.suffix == ".py"):
            pass
        else:
            errors.append(
                f"{rel}/{frel}: unexpected file; an entry holds only {', '.join(REQUIRED)}, "
                "data/*, and helper .py scripts (never a published figure image)"
            )
    if data_total > MAX_DATA_TOTAL:
        errors.append(
            f"{rel}/data: {data_total // 1024} KB in total; keep it under {MAX_DATA_TOTAL // 1024 // 1024} MB"
        )
    if not (entry / "data").is_dir() and not any(p.name != "figure.py" for p in entry.glob("*.py")):
        errors.append(f"{rel}: needs a data/ folder, or a helper script that generates the data")

    for name in ("before.png", "after.png"):
        f = entry / name
        if not f.is_file():
            continue
        dims = png_size(f)
        if dims is None:
            errors.append(f"{rel}/{name}: not a PNG file")
            continue
        if f.stat().st_size > MAX_PNG:
            errors.append(f"{rel}/{name}: larger than {MAX_PNG // 1024 // 1024} MB")
        if max(dims) > MAX_PNG_SIDE:
            errors.append(f"{rel}/{name}: {dims[0]}x{dims[1]} px; keep each side under {MAX_PNG_SIDE} px")

    for py in sorted(entry.glob("*.py")):
        check_python(py, errors)
    fig = entry / "figure.py"
    if fig.is_file() and "before.png" not in fig.read_text(encoding="utf-8"):
        errors.append(f"{rel}/figure.py: must save its output as before.png next to the script")

    src = entry / "SOURCE.md"
    if src.is_file():
        text = src.read_text(encoding="utf-8")
        for ph in placeholders(text):
            errors.append(f"{rel}/SOURCE.md: template text {ph} is still there")
        m = re.search(r"\*\*Data licence:\*\*\s*(.+)", text)
        if not m:
            errors.append(f"{rel}/SOURCE.md: missing the '**Data licence:**' line")
        else:
            lic = m.group(1)
            if not any(a.lower() in lic.lower() for a in ALLOWED_LICENCES):
                errors.append(
                    f"{rel}/SOURCE.md: licence '{lic.strip()}' is not on the open-licence list; "
                    "ask a maintainer in the issue before using this data"
                )
            for bad in REJECTED_LICENCE_PARTS:
                if re.search(
                    rf"(?<![A-Za-z]){re.escape(bad)}(?![A-Za-z])", lic, flags=re.I if len(bad) > 2 else 0
                ):
                    errors.append(
                        f"{rel}/SOURCE.md: licence '{lic.strip()}' ({bad}) does not allow us to publish the figure under CC BY 4.0"
                    )
        if not re.search(r"https?://", text):
            errors.append(f"{rel}/SOURCE.md: link to the data source")

    readme = entry / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8")
        for ph in placeholders(text):
            unfinished.append(f"{rel}/README.md: template text {ph} is still there")
        for img in ("before.png", "after.png"):
            if img not in text:
                unfinished.append(f"{rel}/README.md: should show {img}")
        if not re.search(r"^## Three decisions\s*$", text, flags=re.M):
            unfinished.append(f"{rel}/README.md: missing the '## Three decisions' section")
        words = len(re.findall(r"[A-Za-z]+", re.sub(r"```.*?```", "", text, flags=re.S)))
        if words < MIN_README_WORDS:
            unfinished.append(
                f"{rel}/README.md: {words} words; the walkthrough needs at least {MIN_README_WORDS} "
                "(what the figure shows, what the script output gets wrong, what you changed)"
            )
    return errors


def all_entries() -> list[Path]:
    return sorted(p for p in GALLERY.glob("*/*") if p.is_dir() and not p.parts[-2].startswith("_"))


def entries_from_changed(paths: list[str]) -> tuple[list[Path], list[str], list[str]]:
    entries: set[Path] = set()
    outside: list[str] = []
    errors: list[str] = []
    for p in paths:
        parts = Path(p).parts
        if len(parts) >= 2 and parts[0] == "gallery" and parts[1].startswith("_"):
            outside.append(p)
        elif parts and parts[0] == "gallery":
            if len(parts) < 4:
                errors.append(f"{p}: files in gallery/ belong inside gallery/<field>/<short-name>/")
            else:
                entries.add(ROOT / parts[0] / parts[1] / parts[2])
        else:
            outside.append(p)
    return sorted(entries), outside, errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("entries", nargs="*")
    ap.add_argument("--changed", help="file listing the paths changed by a pull request")
    ap.add_argument("--list", action="store_true", help="print the entries to check and exit")
    ap.add_argument(
        "--draft", action="store_true", help="report unfinished README.md and after.png without failing"
    )
    args = ap.parse_args(argv)

    errors: list[str] = []
    notes: list[str] = []
    todo: list[str] = []
    if args.changed:
        changed = [line.strip() for line in Path(args.changed).read_text().splitlines() if line.strip()]
        entries, outside, errors = entries_from_changed(changed)
        entries = [e for e in entries if e.exists()]  # a deleted entry needs no check
        if len(entries) > 1:
            errors.append(
                "this pull request changes more than one gallery entry ("
                + ", ".join(str(e.relative_to(ROOT)) for e in entries)
                + "); please send one figure per pull request"
            )
        if outside and entries:
            notes.append("this pull request also changes files outside the entry: " + ", ".join(outside))
    else:
        entries = [ROOT / e if not Path(e).is_absolute() else Path(e) for e in args.entries] or all_entries()

    if args.list:
        for e in entries:
            print(e.relative_to(ROOT))
        return 0

    for e in entries:
        errors.extend(check_entry(e.resolve(), todo if args.draft else None))
    for t in todo:
        print(f"::notice::still to do before the second review: {t}")
    for n in notes:
        print(f"::notice::{n}")
    for e in errors:
        print(f"::error::{e}")
    if errors:
        print(f"\n{len(errors)} problem(s). See CONTRIBUTING.md for the rules.")
        return 1
    print(f"OK: {len(entries)} entr{'y' if len(entries) == 1 else 'ies'} checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
