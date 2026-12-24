"""Runs vidsum with stand-ins for YouTube and the AIs, in a throwaway home folder."""
import importlib.machinery
import importlib.util
import json
import os
import pty
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools/vidsum/vidsum"
LINK = "https://www.youtube.com/watch?v=abc123DEF45"
sys.dont_write_bytecode = True

YTDLP = '''#!%s
import json, os, sys
a = sys.argv
if "-J" in a:
    print(json.dumps({"id": "abc123DEF45", "title": "درس: المياه/1", "extractor": "youtube", "language": "ar",
        "duration": 4000, "webpage_url": "%s", "subtitles": {},
        "automatic_captions": {"ar-orig": [], "ar": [], "en": []}}))
else:
    open(os.environ["HOME"] + "/downloads", "a").write("x")
    open(a[a.index("-o") + 1].replace("%%(ext)s", "ar.vtt"), "w").write("""WEBVTT

00:00:01.000 --> 00:00:04.000
بسم<00:00:02.000><c> الله</c>

00:00:04.000 --> 00:00:08.000
بسم الله
باب المياه

01:02:03.000 --> 01:02:05.000
الخاتمة
""")
''' % (sys.executable, LINK)

AI = '''#!%s
import os, sys
open(os.environ["HOME"] + "/prompt", "w").write(sys.stdin.read())
open(os.environ["HOME"] + "/args", "w").write(repr(sys.argv[1:]))
print("## [00:01] المقدمة\\n\\n- [1:02:03] الخاتمة <b>\\n- [9:00:00] خطأ")
''' % sys.executable


def load():
    loader = importlib.machinery.SourceFileLoader("vidsum", str(TOOL))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader("vidsum", loader))
    loader.exec_module(module)
    return module


# Stands in for the Keychain
SECURITY = '''#!/bin/sh
case "$1" in
  find*) cat "$HOME/key" 2>/dev/null ;;
  add*) echo secret > "$HOME/key" ;;
esac
'''


def in_terminal(cmd, env, steps):
    """Run cmd in a pretend Terminal. Each step waits for a text, then types an answer."""
    pid, fd = pty.fork()
    if not pid:
        signal.signal(signal.SIGINT, signal.SIG_DFL)  # a background job ignores Ctrl-C
        os.execvpe(cmd[0], cmd, env)
    seen, everything, steps, limit = "", b"", list(steps), time.time() + 8
    while time.time() < limit:
        if select.select([fd], [], [], 0.1)[0]:
            try:
                data = os.read(fd, 65536)
            except OSError:
                data = b""
            if not data:
                break
            everything += data
        text = everything.decode("utf-8", "replace")
        if steps and steps[0][0] in text[len(seen):]:
            seen = text
            os.write(fd, steps.pop(0)[1].encode())
    else:
        os.kill(pid, 9)
    os.close(fd)
    code = os.waitpid(pid, 0)[1]
    text = everything.decode("utf-8", "replace")
    assert not steps, "never saw %r in:\n%s" % (steps[0][0], text)
    return code, text


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.bin = self.home / "bin"
        self.bin.mkdir()
        for name, text in {"yt-dlp": YTDLP, "claude": AI, "codex": AI}.items():
            (self.bin / name).write_text(text, encoding="utf-8")
            (self.bin / name).chmod(0o755)

    def run_tool(self, *args, ok=True):
        env = {"HOME": str(self.home), "PATH": "%s:/usr/bin:/bin" % self.bin, "PYTHONUTF8": "1",
               "PYTHONDONTWRITEBYTECODE": "1"}
        p = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout + p.stderr

    def files(self):
        return sorted(f.name for f in self.home.glob("Video Summaries/*/*"))

    def read(self, name):
        return next(self.home.glob("Video Summaries/*/" + name)).read_text(encoding="utf-8")


class CommandTest(Fixture):
    def test_summary_links_real_times_and_marks_invented_ones(self):
        self.run_tool(LINK, "-c1")
        text = self.read("summary-short-claude.md")
        self.assertIn("[1:02:03](https://youtu.be/abc123DEF45?t=3723)", text)
        self.assertIn("[9:00:00 ⚠", text)

    def test_transcript_is_reused_until_refreshed(self):
        self.run_tool(LINK, "-c1")
        self.run_tool(LINK, "-g3")
        self.assertEqual((self.home / "downloads").read_text(), "x")
        self.run_tool(LINK, "-t", "-r")
        self.assertEqual((self.home / "downloads").read_text(), "xx")

    def test_results_are_never_replaced(self):
        self.run_tool(LINK, "-c1")
        self.run_tool(LINK, "-c1")
        self.assertEqual(self.files(), ["summary-short-claude-2.md", "summary-short-claude.md", "transcript.md"])
        out = self.home / "mine.md"
        out.write_text("keep")
        self.run_tool(LINK, "-c1", "-o", str(out), ok=False)
        self.assertEqual(out.read_text(), "keep")
        self.run_tool(LINK, "-c1", "-f", "-o", str(out))
        self.assertNotEqual(out.read_text(encoding="utf-8"), "keep")

    def test_model_no_times_and_page(self):
        self.run_tool(LINK, "-c", "-M", "opus", "-n3w")
        self.assertIn("summary-detailed-claude-opus-no-times.html", self.files())
        self.assertIn("'opus'", (self.home / "args").read_text())
        self.assertNotIn("[00:01]", (self.home / "prompt").read_text(encoding="utf-8"))

    def test_settings_and_prompt(self):
        self.run_tool("--set", "engine=chatgpt")
        self.run_tool("--set", "engine=nothing", ok=False)
        self.run_tool(LINK, "-p", "اذكر الأحاديث")
        self.assertIn("custom-chatgpt.md", self.files())
        self.assertIn("اذكر الأحاديث", (self.home / "prompt").read_text(encoding="utf-8"))

    def test_language_default_and_ways_around_it(self):
        def asked(*args):
            self.run_tool(LINK, *args)
            return (self.home / "prompt").read_text(encoding="utf-8")
        own = "Write in the same language as the transcript."
        self.assertIn(own, asked("-c1"))
        self.run_tool("--set", "language=English")
        self.assertIn("Write in English.", asked("-c1"))
        self.assertIn("Write in English.", asked("-c", "-p", "اذكر الأحاديث"))
        self.assertIn("Write in French.", asked("-c1", "-i", "French"))
        self.assertIn(own, asked("-ck1"))
        self.assertIn("Write in English.", asked("-c1"))
        self.run_tool(LINK, "-c1", "-k", "-i", "French", ok=False)

    def test_guide_and_version(self):
        self.assertIn("# vidsum", self.run_tool("--readme"))
        version = load().VERSION
        self.assertIn(version, self.run_tool("--version"))
        self.assertIn("## %s " % version, (TOOL.parent / "CHANGELOG.md").read_text(encoding="utf-8"))


class SetupTest(Fixture):
    def setUp(self):
        super().setUp()
        (self.bin / "security").write_text(SECURITY)
        (self.bin / "security").chmod(0o755)
        self.env = {"HOME": str(self.home), "PATH": "%s:/usr/bin:/bin" % self.bin, "PYTHONUTF8": "1",
                    "PYTHONDONTWRITEBYTECODE": "1", "TERM": "xterm"}

    def setup_tool(self, *steps, args=("--setup",)):
        code, text = in_terminal([sys.executable, str(TOOL), *args], self.env, steps)
        self.assertEqual(code, 0, text)
        return text

    def saved(self):
        return json.loads((self.home / ".config/vidsum/config.json").read_text(encoding="utf-8"))

    def test_choosing_everything(self):
        text = self.setup_tool(("1 of 8", "2"), ("ChatGPT model", "2"), ("Type the model", "gpt-x\n"), ("3 of 8", "\u0663"),
                               ("4 of 8", "2"), ("5 of 8", "\x1b[B\r"), ("6 of 8", "2"), ("7 of 8", "2"),
                               ("8 of 8", "2"), ("Type the folder", "~/My\\ Videos\n"), ("review", "\r"))
        self.assertIn("vidsum is set up", text)
        self.assertEqual(self.saved(), {
            "engine": "chatgpt", "chatgpt-model": "gpt-x", "length": "detailed", "times": "no", "view": "no",
            "language": "Arabic", "html": "yes", "folder": str(self.home / "My Videos")})

    def test_return_keeps_settings_and_quitting_changes_nothing(self):
        for pair in ("engine=claude", "claude-model=custom-1", "length=long", "language=French", "deepseek-url=https://x.test"):
            self.run_tool("--set", pair)
        before = self.saved()
        self.assertEqual(before["length"], "detailed")
        self.assertIn("Nothing was changed", self.setup_tool(("1 of 8", "2"), ("2 of 8", "q")))
        self.assertIn("Nothing was changed", self.setup_tool(("1 of 8", "\x03")))
        self.assertEqual(self.saved(), before)
        self.setup_tool(*[("%d of 8" % n, "\r") for n in range(1, 9)], ("review", "\r"))
        self.assertEqual(self.saved(), dict(before, times="yes", view="no", html="no"))

    def test_an_ai_that_is_missing_is_not_accepted_and_back_works(self):
        self.setup_tool(("1 of 8", "3"), ("Gemini needs the `agy` command", "6"), ("2 of 7", "b"), ("1 of 7", "1"),
                        ("2 of 8", "1"), *[("%d of 8" % n, "\r") for n in range(3, 9)], ("review", "1"))
        self.assertEqual(self.saved()["engine"], "claude")

    def test_deepseek_asks_for_its_key(self):
        self.setup_tool(("1 of 8", "4"), *[("%d of 8" % n, "\r") for n in range(2, 9)], ("review", "\r"))
        self.assertEqual((self.home / "key").read_text(), "secret\n")
        self.assertNotIn("secret", json.dumps(self.saved()))

    def test_setup_needs_a_terminal(self):
        self.assertIn("Terminal window", self.run_tool("--setup", ok=False))

    def test_installer_offers_setup_even_when_its_input_is_not_the_terminal(self):
        cmd = ["bash", "-c", 'bash "$0" vidsum < /dev/null', str(ROOT / "install.sh")]
        questions = [("%d of 8" % n, "\r") for n in range(1, 9)]
        code, text = in_terminal(cmd, self.env, questions + [("review", "\r")])
        self.assertEqual(code, 0, text)
        self.assertEqual(self.saved()["engine"], "claude")
        self.assertIn("Open a new Terminal window", text[text.index("vidsum is set up"):])
        code, text = in_terminal(cmd, self.env, [("already set up", "\n")])
        self.assertEqual(code, 0, text)
        self.assertIn("Kept your settings", text)


class PartsTest(unittest.TestCase):
    v = load()

    def test_rolling_captions_are_not_repeated(self):
        cues = self.v.parse_subs("1\n00:01,000 --> 00:02,000\none\n\n2\n00:02,000 --> 00:03,000\none\ntwo\n")
        self.assertEqual([t for _, t in cues], ["one", "two"])

    def test_track_choice(self):
        pick = lambda **k: self.v.pick_track(k, None)
        self.assertEqual(pick(language="en", automatic_captions={"en-orig": 1, "en": 1, "ar": 1}),
                         ("automatic", "en-orig"))
        self.assertEqual(pick(subtitles={"ar": 1}, automatic_captions={"ar-orig": 1}), ("uploaded", "ar"))

    def test_page_escapes_text(self):
        self.assertNotIn("<script>", self.v.to_html("- <script>alert(1)</script>"))


class InstallTest(unittest.TestCase):
    def test_install_twice_then_remove(self):
        with tempfile.TemporaryDirectory() as home:
            old = Path(home) / "scripts/bin/vidsum"
            old.parent.mkdir(parents=True)
            old.write_text("something else")

            def run(*a):
                return subprocess.run(["bash", str(ROOT / "install.sh"), *a], check=True, capture_output=True,
                                      text=True, env={"HOME": home, "PATH": os.environ["PATH"]}).stdout

            self.assertIn("vidsum", run())
            run("vidsum")
            run("all")
            self.assertEqual(old.read_bytes(), TOOL.read_bytes())
            self.assertEqual(len(list(Path(home).glob("scripts/backup/*"))), 1)
            self.assertEqual((Path(home) / ".zshrc").read_text().count("scripts/bin"), 1)
            self.assertTrue((Path(home) / "scripts/docs/vidsum.md").exists())
            run("--remove", "vidsum")
            self.assertFalse(old.exists())


if __name__ == "__main__":
    unittest.main()
