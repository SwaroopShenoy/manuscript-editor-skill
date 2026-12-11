# Author: Swaroop Shenoy (https://github.com/SwaroopShenoy) - MIT License
# -*- coding: utf-8 -*-
"""Smoke tests for the manuscript-editor toolkit, run against the bundled example.

    python -m unittest discover -s tests -v

Standard library only. Each test works on a temporary copy of examples/, never the originals.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TK = ROOT / "toolkit"
EX = ROOT / "examples"


def run(script, *args, check=True):
    p = subprocess.run([sys.executable, str(TK / script), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8")
    if check and p.returncode != 0:
        raise AssertionError(f"{script} {args} failed ({p.returncode}):\n{p.stdout}\n{p.stderr}")
    return p


class ToolkitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="me-test-"))
        self.proj = self.tmp / "lantern-keeper"
        shutil.copytree(EX / "lantern-keeper", self.proj)
        self.flat = self.tmp / "flat.md"
        shutil.copy(EX / "lantern-keeper-flat.md", self.flat)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def chapter_file(self, name="Chapter 1"):
        out = self.tmp / (name.replace(" ", "_") + ".txt")
        run("nw_tool.py", "get", self.proj, name, "--out", out)
        return out

    # ---- nw_tool: read side
    def test_list_and_get(self):
        out = run("nw_tool.py", "list", self.proj).stdout
        self.assertIn("Chapter 1", out)
        self.assertIn("Chapter 3", out)
        self.assertIn("Mara Quill", self.chapter_file().read_text(encoding="utf-8"))

    def test_lint_finds_the_planted_problems(self):
        out = run("nw_tool.py", "lint", self.proj, "Chapter 1").stdout
        for kind in ("straight-apostrophe", "straight-double-quote", "doubled-word", "triple-dot-ellipsis"):
            self.assertIn(kind, out)

    def test_flat_list_and_get(self):
        out = run("nw_tool.py", "flat-list", self.flat).stdout
        self.assertIn("The Light at Harrow Point", out)
        got = self.tmp / "flat_ch2.txt"
        run("nw_tool.py", "flat-get", self.flat, "A Second Keeper", "--out", got)
        self.assertIn("Teo", got.read_text(encoding="utf-8"))

    # ---- nw_tool: write side
    def _patch_file(self):
        p = self.tmp / "fixes.json"
        shutil.copy(EX / "lantern-keeper-chapter1-fixes.json", p)
        return p

    def _handle(self, name):
        for line in run("nw_tool.py", "list", self.proj).stdout.splitlines():
            if line.rstrip().endswith(name) or (name in line):
                return line.split()[0]
        raise AssertionError("handle not found")

    def test_patch_dry_run_then_apply_with_backup(self):
        handle = self._handle("Chapter 1")
        doc = self.proj / "content" / f"{handle}.md"
        before = doc.read_text(encoding="utf-8")
        run("nw_tool.py", "patch", self.proj, handle, self._patch_file(), "--dry-run")
        self.assertEqual(before, doc.read_text(encoding="utf-8"), "dry run must not write")
        run("nw_tool.py", "patch", self.proj, handle, self._patch_file())
        after = doc.read_text(encoding="utf-8")
        self.assertNotEqual(before, after)
        self.assertNotIn("The the wind", after)
        self.assertIn("lens\u2026", after)
        backups = list((self.proj / "_edits" / "backups").glob("*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), before)
        # lint is clean afterwards
        self.assertNotIn("hit(s)", run("nw_tool.py", "lint", self.proj, "Chapter 1").stdout)

    def test_patch_is_all_or_nothing(self):
        handle = self._handle("Chapter 1")
        doc = self.proj / "content" / f"{handle}.md"
        before = doc.read_text(encoding="utf-8")
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps([{"old": "The the wind", "new": "The wind"},
                                   {"old": "this text is not in the chapter", "new": "x"}]), encoding="utf-8")
        p = run("nw_tool.py", "patch", self.proj, handle, bad, check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(before, doc.read_text(encoding="utf-8"), "a failed patch set must write nothing")

    def test_lock_file_blocks_writes(self):
        handle = self._handle("Chapter 1")
        doc = self.proj / "content" / f"{handle}.md"
        before = doc.read_text(encoding="utf-8")
        (self.proj / "nwProject.lock").write_text("locked", encoding="utf-8")
        p = run("nw_tool.py", "patch", self.proj, handle, self._patch_file(), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("REFUSING", p.stdout + p.stderr)
        self.assertEqual(before, doc.read_text(encoding="utf-8"))

    def test_flat_patch(self):
        run("nw_tool.py", "flat-patch", self.flat, "The Light at Harrow Point", self._patch_file(), "--dry-run")
        run("nw_tool.py", "flat-patch", self.flat, "The Light at Harrow Point", self._patch_file())
        self.assertNotIn("The the wind", self.flat.read_text(encoding="utf-8"))

    # ---- tracking
    def test_init_tracking_never_overwrites(self):
        run("init_tracking.py", self.proj, "Lantern Keeper")
        log = self.proj / "_edits" / "edit_log.md"
        self.assertTrue(log.exists())
        log.write_text("# my own notes\n", encoding="utf-8")
        run("init_tracking.py", self.proj, "Lantern Keeper")
        self.assertEqual(log.read_text(encoding="utf-8"), "# my own notes\n")

    def test_log_append(self):
        run("init_tracking.py", self.proj, "Lantern Keeper")
        row = self.tmp / "row.md"
        row.write_text("| Chapter 1 | copyedit | 2026-01-02 | fixed 4 lint hits |\n", encoding="utf-8")
        run("nw_tool.py", "log-append", self.proj / "_edits" / "edit_log.md", row)
        self.assertIn("fixed 4 lint hits", (self.proj / "_edits" / "edit_log.md").read_text(encoding="utf-8"))

    # ---- analysis tools
    def test_prose_tools(self):
        ch = self.chapter_file()
        self.assertIn("nodded", run("prose_tools.py", "tics", ch).stdout)
        self.assertIn("paragraphs:", run("prose_tools.py", "paras", ch).stdout)
        self.assertIn("for a moment", run("prose_tools.py", "pauses", ch).stdout)
        self.assertIn("words", run("prose_tools.py", "stats", ch).stdout.lower())

    def test_beat_tools(self):
        ch = self.chapter_file()
        cands = self.tmp / "beats.json"
        out = run("beat_tools.py", "beats", ch, "--json", cands).stdout
        self.assertIn("REPEATED STOCK BEATS", out)
        self.assertIn("'nodded'", out)
        data = json.loads(cands.read_text(encoding="utf-8"))
        self.assertTrue(data)

    def test_continuity_ledger_flags_name_variant(self):
        c1, c2 = self.chapter_file("Chapter 1"), self.chapter_file("Chapter 2")
        out = run("continuity_tools.py", "ledger", c1, c2).stdout
        self.assertIn("FLAGS", out)
        self.assertIn("Teo", out)
        self.assertIn("Theo", out)
        known = run("continuity_tools.py", "ledger", c1, c2, "--known", "Theo=Teo").stdout
        self.assertNotIn("variant or nickname", known)


if __name__ == "__main__":
    unittest.main()
