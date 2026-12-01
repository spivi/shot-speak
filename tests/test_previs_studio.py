"""Exercise the offline route and sequence handoff without a browser or Blender."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from support import ROOT, run
import previs_studio as JS
import shotspeak as S


class OfflineStudioTests(unittest.TestCase):
    def setUp(self):
        self.options = ROOT / "examples" / "dog-bullet-time" / "options.json"
        self.doc = json.loads(self.options.read_text())

    def test_default_previs_creates_hashed_offline_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(S.P, "detect", side_effect=AssertionError):
            code, out, err = run(["previs", "--options", str(self.options), "--only", "A", "--out", tmp])
            self.assertEqual(code, 0, err)
            self.assertIn("index.html", out)
            manifest = json.loads((Path(tmp) / "previs.json").read_text())
            self.assertEqual(manifest["route"], "browser")
            for entry in manifest["options"][0]["files"]:
                self.assertEqual(S.P.sha256_file(Path(tmp) / entry["path"]), entry["sha256"])
            self.assertFalse((Path(tmp) / "option_A" / "blocking.py").exists())

    def test_sequence_has_the_same_cast_under_each_camera(self):
        doc = {**self.doc, "subject": "five adult performers", "action": "walk toward the marks"}
        seq = S.build_sequence(doc, "A", "coverage", 12)
        payload = JS.package(doc, sequence=seq)
        plan = payload["options"][0]["plan"]
        self.assertEqual(len(plan["subjects"]), 5)
        self.assertEqual([cut["frame"] for cut in plan["cuts"]],
                         [round(shot["start_s"] * plan["fps"]) for shot in seq["shots"]])
        self.assertEqual(len(plan["cameras"]), len(seq["shots"]))
        self.assertTrue(all(len(camera["samples"]) == plan["frames"] for camera in plan["cameras"]))

    def test_studio_manifest_alone_cannot_approve_a_layout_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = JS.publish(self.doc, tmp, only=["A"])
            with self.assertRaisesRegex(S.Refusal, "verified layout still"):
                S.choose(self.doc, "A", previs=S.previs_for(manifest, "A"), layout_ref=True)


if __name__ == "__main__":
    unittest.main()
