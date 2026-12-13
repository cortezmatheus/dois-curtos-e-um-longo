"""Offline checks for the film manifest, renderer, screening room and release."""

import ast
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SCENES = ROOT / "work" / "curta"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SCENES))
import download
import recriar
from monta import shots
from lote import batches

DATA = json.loads((DOCS / "shots.js").read_text("utf8").split("=", 1)[1].strip().rstrip(";"))


class FilmTests(unittest.TestCase):
    def test_timeline(self):
        self.assertEqual(sum(shots.values()), 42 * 24)
        self.assertEqual(len(shots), 13)
        self.assertEqual(list(shots), list(recriar.SHOTS))
        self.assertEqual(list(shots), [s["id"] for s in DATA])
        self.assertEqual(set(shots), set(recriar.SPEC))
        start = 0
        for s in DATA:
            k = s["id"]
            self.assertEqual(s["start"], start)
            self.assertEqual(s["frames"], shots[k])
            self.assertEqual(s["preview"], recriar.SPEC[k][2])
            self.assertTrue(1 <= s["preview"] <= shots[k])
            self.assertEqual(s["script"], recriar.SHOTS[k])
            self.assertTrue((SCENES / (s["script"] + ".py")).is_file())
            start += s["frames"]

    def test_batch_coverage(self):
        for k, n in shots.items():
            indices = []
            for (samples, minimum, threshold), frames in batches(k):
                self.assertGreaterEqual(samples, minimum)
                self.assertTrue(0 < threshold < 1)
                indices.extend(frames)
            self.assertEqual(sorted(indices), list(range(1, n + 1)), k)

    def test_render_ledger(self):
        with (DOCS / "render-times.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["shot"] for r in rows], list(shots))
        self.assertEqual(sum(int(r["frame_count"]) for r in rows), 1008)
        self.assertAlmostEqual(sum(float(r["render_seconds"]) for r in rows), 55926.53, places=2)

    def test_shared_modules(self):
        for name in ["base", "desenhar", "montagem", "midia", "edicao", "pacote", "lote"]:
            self.assertTrue((SCENES / (name + ".py")).is_file())
        for path in (ROOT / "work").rglob("*.py"):
            tree = ast.parse(path.read_text("utf8"), filename=str(path))
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "src"
                    and isinstance(node.args[0], ast.Constant)
                ):
                    self.assertTrue((SCENES / (node.args[0].value + ".py")).exists(), path)

    def test_web_and_release(self):
        items = download.manifest()
        self.assertEqual(
            {name for name in items if name.endswith(".blend")}, {s["asset"] for s in DATA}
        )
        for s in DATA:
            self.assertTrue((DOCS / "boards" / (s["board"] + ".jpg")).is_file())
            self.assertTrue((DOCS / "stills" / (s["id"] + ".jpg")).is_file())
        html = (DOCS / "index.html").read_text("utf8")
        for name in re.findall(r'(?:src|href|poster)="([^"]+)"', html):
            if name.startswith(download.BASE):
                self.assertIn(name.split("/")[-1], items)
            elif not name.startswith(("#", "https://")):
                self.assertTrue((DOCS / name).is_file(), name)
        for locale in ("en", "pt"):
            cues = (DOCS / "media" / (locale + ".vtt")).read_text("utf8")
            self.assertTrue(cues.startswith("WEBVTT"))
            self.assertEqual(cues.count("-->"), 14)

    def test_local_links(self):
        for page in [*ROOT.glob("*.md"), *DOCS.glob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text("utf8")):
                if not link.startswith(("https://", "#")):
                    self.assertTrue((page.parent / link.split("#")[0]).exists(), link)

    def test_downloader_keeps_edits(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(download, "urlopen") as network:
            path = Path(folder) / "05-first-contact.blend"
            path.write_bytes(b"local changes")
            with self.assertRaises(FileExistsError):
                download.fetch(path.parent, path.name, "0" * 64)
            self.assertEqual(path.read_bytes(), b"local changes")
            network.assert_not_called()

    @unittest.skipUnless(shutil.which("ffprobe"), "FFprobe is optional for metadata checks")
    def test_player_media(self):
        data = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(DOCS / "media/film.mp4")]
        )
        streams = {s["codec_type"]: s for s in json.loads(data)["streams"]}
        video, audio = streams["video"], streams["audio"]
        self.assertEqual(int(video["nb_frames"]), 1008)
        self.assertEqual(video["r_frame_rate"], "24/1")
        self.assertEqual((video["width"], video["height"]), (1280, 720))
        self.assertEqual(audio["channels"], 2)
        self.assertEqual(audio["sample_rate"], "48000")
        for stream in (video, audio):
            self.assertAlmostEqual(float(stream["duration"]), 42, places=3)


if __name__ == "__main__":
    unittest.main()
