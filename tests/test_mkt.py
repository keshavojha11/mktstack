"""Tests for skills/mktstack/scripts/mkt.py. Run: python3 -m unittest discover tests
"""
import contextlib
import datetime
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "mktstack" / "scripts"))
import check  # noqa: E402
import mkt  # noqa: E402

LATER = (datetime.date.today() + datetime.timedelta(days=7)).isoformat()


class Base(unittest.TestCase):
    def setUp(self):
        old = os.getcwd()
        folder = tempfile.TemporaryDirectory()
        os.chdir(folder.name)
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, old)

    def run_it(self, *args, code=0):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            result = mkt.main([str(arg) for arg in args])
        self.assertEqual(result, code, out.getvalue())
        return out.getvalue()


class FailedLookTest(Base):
    def test_a_page_that_did_not_open_does_not_replace_what_is_known(self):
        def good(url, notes, kind):
            notes.update(kind="shop", text="Tea", goal="orders")
            return ["main headline: Tea"], [], []
        with mock.patch.object(mkt.look, "look_at_page", side_effect=lambda *_: ([], [], ["nothing answered"])):
            self.assertIn("did not open here", self.run_it("look", "https://a.example"))
            self.assertIn("has not been able to read it", self.run_it("status"))
        with mock.patch.object(mkt.look, "look_at_page", side_effect=good):
            self.run_it("look", "https://a.example")
        with mock.patch.object(mkt.look, "look_at_page", side_effect=lambda *_: ([], [], ["nothing answered"])):
            self.run_it("look", "https://a.example")
        self.assertIn("online shop", self.run_it("status"))


class QuoteTest(Base):
    def test_only_words_that_are_in_the_source_are_saved(self):
        Path("mail.txt").write_text("I spend every Friday\n“chasing” clients who don’t pay.", encoding="utf-8")
        self.run_it("quote", "--text", "every friday \"chasing\" clients who don't pay", "--source", "mail.txt")
        self.assertIn("not in the source", self.run_it("quote", "--text", "every Friday I chase clients", "--source", "mail.txt", code=1))
        self.assertIn("--unchecked", self.run_it("quote", "--text", "anything", "--source", "gone.txt", code=2))
        self.run_it("quote", "--text", "seen elsewhere", "--source", "https://a.example/x", "--unchecked")
        self.assertIn("NOT CHECKED", self.run_it("quotes", "--find", "elsewhere"))
        self.assertIn("2 quotes", self.run_it("quotes"))

    def test_repeats_and_chat(self):
        self.assertIn("nobody checked", self.run_it("quote", "--text", "It, was \"slow\"", "--source", "chat"))
        self.assertIn("Already", self.run_it("quote", "--text", "it, was  “slow”", "--source", "chat"))
        self.assertIn('It, was "slow"', self.run_it("quotes", "--find", "SLOW"))
        self.assertIn("0 quotes", self.run_it("quotes", "--find", "fast"))

    def test_git_ignores_the_folder(self):
        self.run_it("quote", "--text", "hello", "--source", "chat")
        self.assertIn("\n*\n", Path(".market/.gitignore").read_text())


class MoveTest(Base):
    """The memory of /mktstack: what was tried is asked about before anything new is chosen."""

    def move(self, *more, code=0):
        return self.run_it("move", "Post the clip", "--why", "clips spread", *more, code=code)

    def test_first_run_then_a_result_is_asked_for_and_kept(self):
        self.assertIn("This is the first run", self.run_it("status"))
        Path("clip.md").write_text("text")
        self.move("--file", "clip.md", "--measure", "downloads", "--expect", "20", "--by", LATER, "--passed-over", "ads: no money")
        text = self.run_it("status")
        self.assertIn("BEFORE YOU CHOOSE: get the result of m1", text)
        self.assertIn("passed over: ads: no money", text)
        self.assertIn("expected 20", text)
        self.run_it("result", "m1", "31 downloads", "--learned", "clips work")
        text = self.run_it("status")
        self.assertNotIn("BEFORE YOU CHOOSE", text)
        self.assertIn("result: 31 downloads", text)
        self.assertIn("learned: clips work", text)

    def test_work_that_does_not_exist_is_not_finished_work(self):
        self.assertIn("does not exist yet", self.move("--file", "gone.md", code=1))
        self.move("--by", "soon", code=3)
        self.run_it("result", "m9", "x", code=3)
        self.assertFalse(mkt.MOVES.exists())

    def test_what_the_user_said_is_shown(self):
        Path(".market").mkdir()
        Path(".market/brand.md").write_text("Never say cheap")
        self.assertIn("Never say cheap", self.run_it("status"))


class ReaderTest(Base):
    def start(self, kind, *options, want=4):
        return self.run_it("test", kind, "t", "--want", want, *options)

    def replies(self, items, code=0):
        Path("r.json").write_text(json.dumps(items))
        return self.run_it("save", "t", "r.json", code=code)

    def test_readers_never_see_the_right_answer_or_each_other(self):
        text = self.start("clarity", "--show", "text: Hello | World", "--expect", "SECRET ANSWER")
        blocks = re.split(r"--- reader \d+ ---\n", text)[1:]
        self.assertEqual(len(blocks), 4)
        self.assertEqual(len({block.splitlines()[0] for block in blocks}), 4)
        self.assertNotIn("SECRET", text)

    def test_a_missing_reader_is_not_filled_in(self):
        self.start("clarity", "--show", "text: Hi", "--expect", "x")
        reply = {"what": "an app", "who": "teams"}
        self.assertIn("Do not fill them in", self.replies([{**reply, "reader": n} for n in (1, 2, 3)], code=1))
        self.replies([{**reply, "reader": n} for n in (1, 2, 3, 3)], code=1)
        self.replies([{**reply, "reader": n} for n in (4, 3, 2, 1)])
        text = self.run_it("mark", "t", "--got", "1", "--missed", "2,3,4")
        self.assertIn("1 of 4 AI strangers got it", text)
        self.assertNotIn("people got it", text)

    def test_faceoff_swaps_sides_and_never_claims_a_winner(self):
        text = self.start("faceoff", "--show", "text: MINE", "--show", "text: THEIRS")
        sides = [re.search(r"Page 1: (\w+)", block).group(1) for block in re.split(r"--- reader", text)[1:]]
        self.assertEqual(sides, ["MINE", "THEIRS"] * 2)
        text = self.replies([{"reader": n, "pick": 1 if side == "MINE" else 2, "why": "clear"} for n, side in enumerate(sides, 1)])
        self.assertIn("Page 1: 4 of 4", text)
        self.assertNotIn("prefer", text)

    def finished(self, name, got, expect="x"):
        self.run_it("test", "clarity", name, "--want", 5, "--show", "text: Hi", "--expect", expect)
        Path("r.json").write_text(json.dumps([{"reader": n, "what": "w", "who": "me"} for n in range(1, 6)]))
        self.run_it("save", name, "r.json")
        numbers = [str(n) for n in range(1, 6)]
        return self.run_it("mark", name, "--got", ",".join(numbers[:got]), "--missed", ",".join(numbers[got:]))

    def test_no_score_until_every_answer_is_read(self):
        self.start("clarity", "--show", "text: Hi", "--expect", "x")
        self.assertIn("0 AI strangers", self.run_it("answers", "t"))
        self.replies([{"reader": n, "what": "w"} for n in range(1, 5)])
        self.assertIn("No score yet", self.run_it("mark", "t", "--got", "1"))
        self.run_it("mark", "t", "--got", "9", code=3)

    def test_wrong_use(self):
        self.run_it("test", "clarity", "t", "--show", "text: A", code=3)
        self.run_it("test", "faceoff", "t", "--show", "text: A", code=3)
        self.run_it("test", "clarity", "../t", "--show", "text: A", "--expect", "x", code=3)
        self.run_it("test", "clarity", "t", "--show", "no.png", "--expect", "x", code=2)
        Path("fake.png").write_text("not a picture")
        self.run_it("test", "clarity", "t", "--show", "fake.png", "--expect", "x", code=2)
        self.assertFalse(Path(".market/tests/t.json").exists())
        self.finished("t", 2)
        self.assertIn("already exists", self.run_it("test", "clarity", "t", "--show", "text: A", "--expect", "y", code=1))


class RivalTest(Base):
    def test_a_summary_is_kept_as_a_note(self):
        self.assertIn("cannot be tracked", self.run_it("rivals", "https://rival.test/p", "--note", "Pro $25"))
        self.assertIn("1 rival pages", self.run_it("status"))
        self.run_it("rivals", "--note", "x", code=3)

    def test_first_look_change_and_failure(self):
        url = "https://rival.test/pricing"
        pages = iter([(check.OK, "", "Plan\n$10 a month"), (check.OK, "", "Plan\n$10 a month"),
                      (check.OK, "", "Plan\n$19 a month"), (check.UNKNOWN, "HTTP 403", "")])
        with mock.patch.object(mkt.check, "read_page", side_effect=lambda _: (*next(pages), [], set())):
            self.assertIn("First look saved", self.run_it("rivals", url))
            self.assertIn("no change", self.run_it("rivals"))
            text = self.run_it("rivals")
            self.assertIn("-$10 a month", text)
            self.assertIn("+$19 a month", text)
            self.assertIn("Could not read it", self.run_it("rivals", code=2))

    def test_a_page_that_did_not_open_is_not_counted_and_a_copy_is(self):
        with mock.patch.object(mkt.check, "fetch", return_value=(check.UNKNOWN, "HTTP 403", "", "")):
            self.run_it("rivals", "https://rival.test/a", code=2)
        self.assertFalse(Path(".market/rivals/pages.json").exists())
        Path("a.txt").write_text("Solo $19 a month")
        self.run_it("rivals", "https://rival.test/a", "--copy", "a.txt")
        self.assertEqual(json.loads(Path(".market/rivals/pages.json").read_text()), ["https://rival.test/a"])
        with mock.patch.object(mkt.check, "read_page", return_value=(check.OK, "", "Solo $29 a month", [], set())):
            text = self.run_it("rivals")
        self.assertIn("may not be real changes", text)
        self.assertIn("+Solo $29 a month", text)
        self.run_it("rivals", "--copy", "a.txt", code=3)


if __name__ == "__main__":
    unittest.main()
