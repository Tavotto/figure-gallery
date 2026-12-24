"""Tests for scripts/check_entries.py. Run: python -m unittest discover -s tests"""

from __future__ import annotations

import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_entries as ce  # noqa: E402


def tiny_png(w: int = 4, h: int = 3) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    raw = b"".join(b"\x00" + b"\xff\xff\xff" * w for _ in range(h))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


GOOD_FIGURE = """from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
HERE = Path(__file__).resolve().parent
df = pd.read_csv(HERE / "data" / "values.csv")
fig, ax = plt.subplots()
ax.plot(df["x"], df["y"])
fig.savefig(HERE / "before.png", dpi=150)
"""
GOOD_SOURCE = """# Source

- **Data:** Example series, Example Agency, 2025. https://example.org/data
- **Data licence:** CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
"""
GOOD_README = "# Example\n\n## Three decisions\n\n![Script output](before.png)\n\n![Tavotto export](after.png)\n\n" + (
    "This walkthrough explains what the figure shows and what changed. " * 20
)


class CheckEntriesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self._saved = (ce.ROOT, ce.GALLERY)
        ce.ROOT, ce.GALLERY = self.root, self.root / "gallery"
        self.entry = self.make_entry("climate", "temperature-anomaly")

    def tearDown(self) -> None:
        ce.ROOT, ce.GALLERY = self._saved
        self.tmp.cleanup()

    def make_entry(self, field: str, name: str) -> Path:
        e = self.root / "gallery" / field / name
        (e / "data").mkdir(parents=True)
        (e / "data" / "values.csv").write_text("x,y\n0,0\n1,1\n")
        (e / "figure.py").write_text(GOOD_FIGURE)
        (e / "SOURCE.md").write_text(GOOD_SOURCE)
        (e / "README.md").write_text(GOOD_README)
        (e / "before.png").write_bytes(tiny_png())
        (e / "after.png").write_bytes(tiny_png())
        return e

    def errors(self) -> list[str]:
        return ce.check_entry(self.entry)

    def assertError(self, needle: str) -> None:
        errs = self.errors()
        self.assertTrue(any(needle in e for e in errs), f"no error containing {needle!r} in {errs}")

    def test_good_entry_passes(self) -> None:
        self.assertEqual(self.errors(), [])

    def test_missing_after_png(self) -> None:
        (self.entry / "after.png").unlink()
        self.assertError("missing after.png")

    def test_bad_folder_name(self) -> None:
        self.entry = self.make_entry("Climate", "Temp_Anomaly")
        self.assertError("lowercase words joined by hyphens")

    def test_forbidden_import(self) -> None:
        (self.entry / "figure.py").write_text("import requests\n" + GOOD_FIGURE)
        self.assertError("import of 'requests' is not allowed")

    def test_seaborn_not_allowed(self) -> None:
        (self.entry / "figure.py").write_text("import seaborn as sns\n" + GOOD_FIGURE)
        self.assertError("import of 'seaborn'")

    def test_download_in_script(self) -> None:
        (self.entry / "figure.py").write_text(GOOD_FIGURE + 'URL = "https://example.org/x.csv"\n')
        self.assertError("must not download")

    def test_absolute_path(self) -> None:
        (self.entry / "figure.py").write_text(GOOD_FIGURE + 'P = "/Users/me/data.csv"\n')
        self.assertError("absolute path")

    def test_eval_call(self) -> None:
        (self.entry / "figure.py").write_text(GOOD_FIGURE + 'eval("1")\n')
        self.assertError("eval() is not allowed")

    def test_must_save_before_png(self) -> None:
        (self.entry / "figure.py").write_text(GOOD_FIGURE.replace("before.png", "out.png"))
        self.assertError("must save its output as before.png")

    def test_extra_image_rejected(self) -> None:
        (self.entry / "original-figure.jpg").write_bytes(b"x")
        self.assertError("unexpected file")

    def test_tavotto_project_files_ignored(self) -> None:
        export = self.entry / "tavottofile" / "export"
        export.mkdir(parents=True)
        (export / "after.png").write_bytes(tiny_png())
        (self.entry / "tavotto_registry.json").write_text("{}")
        self.assertEqual(self.errors(), [])

    def test_data_type_and_size(self) -> None:
        (self.entry / "data" / "big.csv").write_bytes(b"0" * (ce.MAX_DATA_FILE + 1))
        (self.entry / "data" / "table.xlsx").write_bytes(b"x")
        self.assertError("keep each data file under")
        self.assertError("data files must be")

    def test_not_a_png(self) -> None:
        (self.entry / "before.png").write_bytes(b"GIF89a....................")
        self.assertError("before.png: not a PNG")

    def test_png_too_large_in_pixels(self) -> None:
        (self.entry / "after.png").write_bytes(tiny_png(5000, 1))
        self.assertError("keep each side under")

    def test_template_text_left(self) -> None:
        (self.entry / "SOURCE.md").write_text(
            GOOD_SOURCE + "- **Inspired by (optional):** <article citation>\n"
        )
        self.assertError("template text <article citation>")

    def test_licences(self) -> None:
        for lic, ok in [
            ("CC0 1.0", True),
            ("ODbL 1.0", True),
            ("Public domain (US government work)", True),
            ("CC BY-NC 4.0", False),
            ("CC BY-SA 4.0", False),
            ("CC BY-ND 4.0", False),
            ("All rights reserved", False),
            ("Free for research use", False),
        ]:
            with self.subTest(lic=lic):
                (self.entry / "SOURCE.md").write_text(GOOD_SOURCE.replace("CC BY 4.0 (", f"{lic} ("))
                self.assertEqual(not any("licence" in e for e in self.errors()), ok, self.errors())

    def test_source_needs_link(self) -> None:
        (self.entry / "SOURCE.md").write_text("**Data licence:** CC0\n")
        self.assertError("link to the data source")

    def test_short_readme(self) -> None:
        (self.entry / "README.md").write_text("# T\n\nbefore.png after.png\n")
        self.assertError("words; the walkthrough needs")

    def test_three_decisions_required(self) -> None:
        (self.entry / "README.md").write_text(GOOD_README.replace("## Three decisions", ""))
        self.assertError("missing the '## Three decisions' section")

    def make_unfinished(self) -> None:
        (self.entry / "after.png").unlink()
        (self.entry / "README.md").write_text("# <Figure title>\n")

    def test_draft_lists_unfinished_parts(self) -> None:
        self.make_unfinished()
        todo: list[str] = []
        self.assertEqual(ce.check_entry(self.entry, todo), [])
        for needle in ("missing after.png", "<Figure title>", "Three decisions", "words"):
            self.assertTrue(any(needle in t for t in todo), f"{needle!r} not in {todo}")

    def test_unfinished_fails_unless_draft(self) -> None:
        self.make_unfinished()
        entry = str(self.entry)
        self.assertEqual(ce.main(["--draft", entry]), 0)
        self.assertEqual(ce.main([entry]), 1)

    def test_draft_still_checks_data_and_script(self) -> None:
        self.make_unfinished()
        (self.entry / "before.png").unlink()
        (self.entry / "SOURCE.md").write_text(GOOD_SOURCE.replace("CC BY 4.0", "CC BY-NC 4.0"))
        (self.entry / "figure.py").write_text("import requests\n" + GOOD_FIGURE)
        errs = ce.check_entry(self.entry, [])
        for needle in ("missing before.png", "does not allow us", "import of 'requests'"):
            self.assertTrue(any(needle in e for e in errs), f"{needle!r} not in {errs}")

    def test_generated_data_allowed(self) -> None:
        for f in (self.entry / "data").iterdir():
            f.unlink()
        (self.entry / "data").rmdir()
        (self.entry / "make_data.py").write_text("import numpy as np\n")
        self.assertEqual(self.errors(), [])

    def test_changed_one_entry(self) -> None:
        entries, outside, errs = ce.entries_from_changed(
            ["gallery/climate/temperature-anomaly/figure.py", "README.md"]
        )
        self.assertEqual(entries, [self.entry])
        self.assertEqual(outside, ["README.md"])
        self.assertEqual(errs, [])

    def test_changed_loose_file(self) -> None:
        _, _, errs = ce.entries_from_changed(["gallery/climate/notes.md"])
        self.assertTrue(errs)

    def test_one_figure_per_pr(self) -> None:
        self.make_entry("ecology", "penguins")
        changed = self.root / "changed.txt"
        changed.write_text(
            "gallery/climate/temperature-anomaly/figure.py\ngallery/ecology/penguins/figure.py\n"
        )
        self.assertEqual(ce.main(["--changed", str(changed)]), 1)

    def test_template_folder_not_an_entry(self) -> None:
        (self.root / "gallery" / "_template").mkdir()
        self.assertEqual(ce.all_entries(), [self.entry])


if __name__ == "__main__":
    unittest.main()
