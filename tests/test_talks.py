"""The daily round: the script keeps the memory and refuses what the rules forbid."""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "mktstack" / "scripts"))
import mkt  # noqa: E402
import talks  # noqa: E402

THREAD = "https://www.reddit.com/r/aws/comments/abc123/some_title/"


class TalksTest(unittest.TestCase):
    def setUp(self):
        self.old, self.folder = os.getcwd(), tempfile.TemporaryDirectory()
        os.chdir(self.folder.name)
        self.now = "2027-01-05"
        self.clock = mock.patch.object(mkt, "today", lambda: self.now)
        self.clock.start()
        Path("a.md").write_text("Try another zone first.", encoding="utf-8")

    def tearDown(self):
        self.clock.stop()
        os.chdir(self.old)
        self.folder.cleanup()

    def run_it(self, *words):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = mkt.main(list(words))
        return code, out.getvalue()

    def rules(self, allows="help", *more):
        return self.run_it("rules", "r/aws", "--words", "No ads", "--allows", allows, *more)

    def talk(self, link=THREAD, kind="help", posted="2027-01-04", *more):
        return self.run_it("talk", link, "--place", "r/aws", "--posted", posted, "--need", "no GPU", "--solves", "x", "--proof", "https://a.example", "--reply", "a.md", "--kind", kind, *more)

    def test_needs_rules_first(self):
        code, text = self.talk(kind="name")
        self.assertEqual(code, 1)
        self.assertIn("Nobody has read the rules", text)
        code, text = self.talk()
        self.assertEqual(code, 0)
        self.assertIn("before posting", text)
        self.assertIn("BEFORE IT IS POSTED", self.run_it("today")[1])

    def test_old_rules_are_read_again(self):
        self.rules()
        self.now = "2027-02-10"
        self.assertIn("more than 30 days ago", self.talk(kind="name", posted="2027-02-09")[1])

    def test_product_only_where_allowed(self):
        self.rules("help")
        self.assertIn("allows: help", self.talk(kind="link")[1])
        self.rules("link", "--by", "guide")
        self.assertEqual(self.talk(kind="name")[0], 1)
        self.rules("link")
        self.assertEqual(self.talk(kind="link")[0], 0)

    def test_help_reply_may_not_name_the_product(self):
        self.rules()
        mkt.write_json(mkt.SITE, {"url": "https://www.aquaria.example/"})
        Path("a.md").write_text("Use Aquaria.", encoding="utf-8")
        self.assertIn("names the product", self.talk()[1])

    def test_same_thread_once(self):
        self.rules()
        self.talk()
        code, text = self.talk("https://old.reddit.com/r/aws/comments/abc123/?utm=1")
        self.assertEqual(code, 1)
        self.assertIn("already t1", text)

    def test_two_hacker_news_threads_differ(self):
        self.assertNotEqual(talks.key("https://news.ycombinator.com/item?id=1"), talks.key("https://news.ycombinator.com/item?id=2"))

    def test_old_question_needs_a_reason(self):
        self.rules()
        self.assertIn("16 days ago", self.talk(posted="2026-12-20")[1])
        self.assertEqual(self.talk(THREAD, "help", "2026-12-20", "--still-open", "asked again on 4 January")[0], 0)
        self.assertIn("future", self.talk("https://b.example/1", posted="2027-01-09")[1])

    def test_three_a_day(self):
        self.rules()
        for n in range(3):
            self.assertEqual(self.talk(f"https://a.example/{n}")[0], 0)
        self.assertIn("limit", self.talk("https://a.example/9")[1])
        self.now = "2027-01-06"
        self.assertEqual(self.talk("https://a.example/9")[0], 0)

    def test_round_remembers_and_learns(self):
        self.rules()
        self.talk()
        self.assertIn("was it sent?", self.run_it("today")[1])
        self.run_it("said", "t1", "sent")
        self.now = "2027-01-07"
        self.assertIn("Sent 2 days ago", self.run_it("today")[1])
        self.run_it("said", "t1", "answered", "--note", "asked the price")
        text = self.run_it("today")[1]
        self.assertIn("asked the price", text)
        self.assertIn("r/aws: 1, 1, 0", text)
        self.run_it("said", "t1", "won")
        self.assertIn("No open talks", self.run_it("today")[1])

    def test_skipped_threads_are_remembered(self):
        self.run_it("skip", "https://old.reddit.com/r/aws/comments/abc123/x/?a=1", "--why", "already solved")
        self.run_it("skip", THREAD, "--why", "already solved")
        text = self.run_it("today")[1]
        self.assertIn("SKIPPED: 1", text)
        self.assertIn("already solved", text)

    def test_one_job_a_day(self):
        turns = []
        for day in range(1, 16):
            self.now = f"2027-01-{day:02d}"
            job = self.run_it("today")[1].split("THE JOB FOR TODAY: ")[1].split(",")[0].split(".")[0]
            turns.append(job)
            if job in talks.ROUND:
                self.run_it("did", job)
                self.assertIn("none is due", self.run_it("today")[1])
        self.assertEqual(turns[:4], ["signup", "seo", "listings", "site"])
        self.assertEqual((turns.count("signup"), turns.count("seo"), turns.count("site")), (3, 2, 1))

    def test_results_comes_when_there_is_something_to_ask(self):
        done = {"signup": "2027-01-04", "seo": "2027-01-04", "listings": "2027-01-04", "site": "2027-01-04"}
        self.assertEqual(talks.due(done, "2027-01-05"), "results")
        self.assertIsNone(talks.due(dict(done, results="2027-01-05"), "2027-01-05"))

    def test_first_time_and_age(self):
        self.assertIn("FIRST TIME", self.run_it("today")[1])
        Path(".market").mkdir(exist_ok=True)
        Path(".market/brand.md").write_text("x", encoding="utf-8")
        self.assertNotIn("FIRST TIME", self.run_it("today")[1])
        row = lambda posted, answered: {"posted": posted, "sent": "2027-01-05", "answered": answered, "state": "sent"}
        self.assertEqual(talks.by_age([row("2027-01-05", "x"), row("2027-01-05", ""), row("2027-01-01", "")]), {"the same day": [2, 1, 0], "3 to 7 days": [1, 0, 0]})

    def test_a_silent_place_is_stopped(self):
        rows = [{"place": "r/aws", "sent": "x", "answered": "", "state": "closed"}] * 5
        self.assertEqual(talks.stopped(rows), ["r/aws"])
        self.assertEqual(talks.stopped(rows[:4]), [])


if __name__ == "__main__":
    unittest.main()
