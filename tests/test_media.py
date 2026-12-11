"""Real CLI tests. All media and captions are generated locally."""
import functools
import http.server
import json
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path


class FixtureHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Keep signed fixture URLs out of CI logs.


class Media(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                        "color=size=128x72:rate=10", "-f", "lavfi", "-i", "anullsrc",
                        "-t", "1", "-c:v", "mpeg4", "-c:a", "aac", "clip.mp4"],
                       cwd=cls.root, check=True)
        handler = functools.partial(FixtureHandler, directory=str(cls.root))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/clip.mp4"
        item = dict(id="sample", title="Example", extractor="generic", extractor_key="Generic",
                    webpage_url=url, formats=[dict(format_id="small", height=72, url=url,
                    ext="mp4", vcodec="mpeg4", acodec="aac")],
                    subtitles={"en": [{"ext": "vtt", "data": "WEBVTT\n\n00:00.000 --> 00:00.900\nHello\n"}]})
        (cls.root / "item.json").write_text(json.dumps(item))
        playlist = dict(_type="playlist", extractor="generic", extractor_key="Generic", webpage_url=url, id="list", title="List",
                        entries=[dict(item, id=str(n)) for n in range(3)])
        (cls.root / "list.json").write_text(json.dumps(playlist))

    def cli(self, *args, playlist=False, fail=False):
        cmd = ["yt-dlp", "--ignore-config", "--no-plugin-dirs", "--no-remote-components",
               "--no-cache-dir", "--no-overwrites", "--proxy", "", "--no-clean-info-json", "--load-info-json"]
        cmd += ["list.json", "--yes-playlist", "-I", "2:3"] if playlist else ["item.json", "--no-playlist", "-I", "1"]
        result = subprocess.run(cmd + list(args), cwd=self.root, text=True, timeout=30, capture_output=True)
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        return result.stderr if fail else result.stdout.strip()

    def test_metadata(self):
        self.assertEqual(self.cli("--simulate", "--print", "%(id)s %(title)j"), 'sample "Example"')

    def test_range(self):
        self.assertEqual(self.cli("--simulate", "--print", "id", playlist=True).splitlines(), ["1", "2"])

    def test_limit(self):
        self.assertEqual(self.cli("-f", "bv[height<=720]+ba/b[height<=720]", "--print", "format_id"), "small")
        self.assertIn("format", self.cli("-f", "b[height<=36]", "--simulate", fail=True))

    def test_caption(self):
        self.cli("--skip-download", "--write-subs", "--sub-langs", "en", "--convert-subs", "srt", "-o", "caption.%(ext)s")
        self.assertIn("Hello", (self.root / "caption.en.srt").read_text())

    def test_audio(self):
        path = self.cli("-x", "--audio-format", "mp3", "--audio-quality", "192K",
                        "--no-simulate", "--print", "after_move:filepath", "-o", "%(id)s.%(ext)s")
        self.assertEqual(Path(path).name, "sample.mp3")
        self.assertEqual(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                         "stream=codec_name", "-of", "csv=p=0", path], cwd=self.root, text=True).strip(), "mp3")

    def test_filtered_inspection(self):
        import sys
        script = Path("skills/yt-dlp/scripts/links.py").resolve()
        source = json.loads((self.root / "item.json").read_text())["webpage_url"]
        result = subprocess.run([sys.executable, "-I", str(script), "--inspect", "1"],
                                input=source + "?sig=SECRET", text=True, capture_output=True,
                                timeout=30, cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("SECRET", result.stdout + result.stderr)
        self.assertIsInstance(json.loads(result.stdout), dict)
