from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from test_scripts import PYTHON, ROOT, run


PROJECT = str(ROOT / "scripts" / "project.py")
PACKAGE = str(ROOT / "scripts" / "package_outputs.py")


class DeliveryTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def initialize(self, title: str, *options: str, expect: int = 0) -> Path:
        run(PYTHON, PROJECT, "init", "--root", str(self.root), "--title", title, *options, expect=expect)
        return self.root / title

    def verify(self, project: Path, expect: int = 0) -> dict:
        result = run(PYTHON, PROJECT, "verify", "--project", str(project), "--json", expect=expect)
        report = json.loads(result.stdout)
        self.assertNotIn(str(self.root), str(report).replace("\\\\", "\\"))
        return report

    def test_defaults_and_legacy_manifest(self) -> None:
        project = self.initialize("旧项目", "--ratio", "9:16")
        path = project / "project.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["platform"], "generic")
        self.assertEqual(data["targetDurationSeconds"], 0)
        self.assertEqual((data["width"], data["height"]), (1080, 1920))
        self.assertEqual(data.pop("delivery"), "package")
        self.assertEqual(data.pop("audio"), "narrated")
        path.write_text(json.dumps(data), encoding="utf-8")
        report = self.verify(project, expect=2)
        self.assertEqual(len(report["files"]), 4)
        self.assertFalse(report["captions"]["ok"])
        for key in ("delivery", "audio"):
            path.write_text(json.dumps({**data, key: "invalid"}), encoding="utf-8")
            result = run(PYTHON, PROJECT, "verify", "--project", str(project), expect=1)
            self.assertIn(key, result.stderr)

    def test_invalid_options_do_not_create_project(self) -> None:
        for options in (("--size", "0x100"), ("--size", "2400x1000", "--ratio", "16:9"),
                        ("--audio", "maybe"), ("--delivery", "other")):
            with self.subTest(options=options):
                self.assertFalse(self.initialize("无效", *options, expect=2).exists())
        self.assertFalse(self.initialize("负数", "--duration", "-1", expect=1).exists())

    def test_delivery_arguments(self) -> None:
        for delivery, extra in (("video", ["--copy", __file__]), ("package", [])):
            project = self.initialize(delivery, "--delivery", delivery)
            run(PYTHON, PACKAGE, "--project", str(project), "--title", delivery,
                "--video", __file__, *extra, expect=2)
            self.assertFalse(list((project / "产出").iterdir()))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "需要 FFmpeg")
    def test_video_modes_and_track_mismatch(self) -> None:
        silent = self.root / "silent.mp4"
        sound = self.root / "sound.mp4"
        run("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=s=2400x1000:r=30:d=0.2",
            "-c:v", "libx264", "-an", str(silent))
        run("ffmpeg", "-loglevel", "error", "-i", str(silent), "-f", "lavfi", "-i", "sine=d=0.2",
            "-c:v", "copy", "-c:a", "aac", str(sound))
        for mode, good, bad in (("silent", silent, sound), ("sound", sound, silent)):
            with self.subTest(mode=mode):
                project = self.initialize(mode, "--delivery", "video", "--audio", mode, "--size", "2400x1000")
                manifest = json.loads((project / "project.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["ratio"], "12:5")
                command = (PYTHON, PACKAGE, "--project", str(project), "--title", mode, "--video")
                self.assertIn(mode, run(*command, str(bad), expect=1).stderr)
                self.assertFalse(list((project / "产出").iterdir()))
                run(*command, str(good))
                report = self.verify(project)
                self.assertTrue(report["captions"]["skipped"])
                self.assertEqual(list(report["files"]), ["video"])
                output = project / report["files"]["video"]["path"]
                self.assertEqual(output.read_bytes(), good.read_bytes())
                extra = output.with_name("发布文案.md")
                extra.write_text("多余文件", encoding="utf-8")
                self.assertEqual(self.verify(project, expect=2)["unexpectedOutputFiles"], ["产出/发布文案.md"])
                extra.unlink()
                shutil.copyfile(bad, output)
                self.assertIn(mode, str(self.verify(project, expect=2)["errors"]))

        narrated = self.initialize("旁白", "--delivery", "video", "--size", "2400x1000")
        run(PYTHON, PACKAGE, "--project", str(narrated), "--title", narrated.name, "--video", str(sound))
        self.assertFalse(self.verify(narrated, expect=2)["captions"]["ok"])
