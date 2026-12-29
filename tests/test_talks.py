"""The daily round: the script keeps the memory and refuses what the rules forbid."""
import contextlib
import io
import os
import re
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

    def setup_done(self, *more):
        return self.run_it("setup", "aquaria.example", "--name", "Aquaria", "--sells", "fish tanks", "--for", "beginners", "--price", "$9", *more)

    def talk(self, link=THREAD, kind="help", posted="2027-01-04", *more):
        return self.run_it("talk", link, "--place", "r/aws", "--posted", posted, "--need", "no GPU", "--solves", "x", "--proof", "https://www.aquaria.example/pricing", "--reply", "a.md", "--kind", kind, *more)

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
        self.setup_done("--connection", "founder")
        self.rules("help")
        self.assertIn("allows: help", self.talk(kind="link")[1])
        self.rules("link", "--by", "guide")
        self.assertEqual(self.talk(kind="name")[0], 1)
        self.rules("link")
        self.assertEqual(self.talk(kind="link")[0], 0)

    def test_help_reply_may_not_name_the_product(self):
        self.rules()
        Path("a.md").write_text("Use Aquaria.", encoding="utf-8")
        self.assertIn("names the product", self.talk()[1])

    def test_guard_works_without_a_look_and_reads_only_the_post(self):
        self.setup_done("--connection", "team")
        self.assertFalse(Path(".market/site.json").exists())
        follow = "\n\n**We expect, then say:**\n- \"Which one?\" Only if the rules allow it:\n  > I work on Aquaria, https://aquaria.example"
        Path("a.md").write_text("**Rules here:** names no Aquaria product.\n\n**Post this** (as a reply):\n\n> Stop the machine each time." + follow, encoding="utf-8")
        self.assertEqual(0, self.talk()[0])
        for words, reason in (("Try aquaria for this.", "names the product"), ("See https://other.example/x", "holds a link"), ("Look at aquaria.example", "holds a link")):
            Path("a.md").write_text(f"**Post this:**\n> {words}" + follow, encoding="utf-8")
            code, text = self.talk("https://b.example/" + str(len(words)))
            self.assertEqual((1, True), (code, reason in text), text)

    def test_a_named_product_needs_the_writer(self):
        self.setup_done("--connection", "founder")
        self.rules("link")
        Path("a.md").write_text("**Post this:**\n> Aquaria does this well.", encoding="utf-8")
        self.assertIn("who is writing", self.talk(kind="name")[1])
        Path("a.md").write_text("**Post this:**\n> I work on Aquaria, so weigh that. It does this.", encoding="utf-8")
        self.assertEqual(0, self.talk(kind="name")[0])

    def test_names(self):
        self.assertEqual(({"acme"}, {"acme.co.uk"}), talks.product_names(["https://docs.acme.co.uk/x"]))
        self.assertEqual({"Tide Pools"}, talks.product_names(["https://apps.apple.com/app/id1"], "# Tide Pools (from its pages)\n")[0])
        known = talks.product_names(["https://linear.app/pricing"])
        self.assertEqual("", talks.check_reply("**Post this:**\n> A linear order works best.", "help", known))
        self.assertIn("names the product", talks.check_reply("**Post this:**\n> Use Linear.", "help", known))
        self.assertIn("not known", talks.check_reply("Hello", "help", (set(), set())))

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
        self.setup_done()
        self.run_it("skip", "https://old.reddit.com/r/aws/comments/abc123/x/?a=1", "--why", "already solved")
        self.run_it("skip", THREAD, "--why", "already solved")
        text = self.run_it("today")[1]
        self.assertIn("SKIPPED: 1", text)
        self.assertIn("already solved", text)

    def test_one_job_a_day(self):
        self.now = "2026-12-31"
        self.setup_done()
        turns = []
        for day in range(1, 16):
            self.now = f"2027-01-{day:02d}"
            job = self.run_it("today")[1].split("ONE SMALL JOB: ")[1].split(",")[0].split(".")[0]
            turns.append(job)
            if job in talks.ROUND:
                self.run_it("did", job)
                self.assertIn("only if there is nobody to answer", self.run_it("today")[1])
        self.assertEqual(turns[:4], ["signup", "seo", "listings", "site"])
        self.assertEqual((turns.count("signup"), turns.count("seo"), turns.count("site")), (3, 2, 1))

    def test_results_comes_when_there_is_something_to_ask(self):
        done = {"signup": "2027-01-04", "seo": "2027-01-04", "listings": "2027-01-04", "site": "2027-01-04"}
        self.assertEqual(talks.due(done, "2027-01-05"), "results")
        self.assertIsNone(talks.due(dict(done, results="2027-01-05"), "2027-01-05"))

    def test_no_setup_asks_only_for_the_address(self):
        code, text = self.run_it("today")
        self.assertEqual(1, code)
        self.assertIn("SETUP IS NOT DONE", text)
        self.assertNotIn("SMALL JOB", text)

    def test_setup_is_saved_once_and_never_asked_again(self):
        self.assertEqual(3, self.run_it("setup", "--connection", "founder")[0])
        self.setup_done()
        brand = Path(".market/brand.md").read_text(encoding="utf-8")
        self.assertIn("# Aquaria\n", brand)  # with its capitals
        self.assertIn("- Cannot do: not on your site", brand)
        self.assertIn("- Connection: not answered", brand)
        first = self.run_it("today")[1]
        self.assertIn("earlier today", first)  # the agent must not say yesterday
        self.assertIn("the way to signup", first)
        Path(".market/fixes.md").write_text("one fix", encoding="utf-8")
        self.run_it("move", "fix 3 mistakes on aquaria.example", "--why", "w", "--file", ".market/fixes.md", "--measure", "mistakes still on the live pages", "--by", "2027-01-12")
        self.assertIn("The next fix in .market/fixes.md", self.run_it("today")[1])  # never nothing to do
        Path(".market/brand.md").write_text(brand + "## Searches\n- tank leaks\n", encoding="utf-8")
        self.run_it("setup", "--connection", "team", "--right", "--cannot", "no sea fish")
        brand = Path(".market/brand.md").read_text(encoding="utf-8")
        for words in ("confirmed by the user", "- Connection: team", "- Cannot do: no sea fish", "- Sells: fish tanks", "- tank leaks"):
            self.assertIn(words, brand)
        self.assertEqual(1, brand.count("## From the user"))
        self.now = "2027-01-06"
        second = self.run_it("today")[1]
        self.assertIn("Do not ask for the setup again", second)
        self.assertIn("on the team", second)
        self.assertNotIn("YOU MAY ASK", second)
        self.assertIn("ONE SMALL JOB: signup", second)

    def test_later_questions_come_one_at_a_time_and_once(self):
        self.setup_done()
        asked = []
        for day in range(5, 16):
            self.now = f"2027-01-{day:02d}"
            text = self.run_it("today")[1]
            self.assertEqual(text.count("YOU MAY ASK"), self.run_it("today")[1].count("YOU MAY ASK"))
            asked += re.findall(r"YOU MAY ASK ONE THING, at the end: (.{12})", text)
        self.assertEqual(["Who was your", "Is there a p"], asked)

    def test_no_reply_claims_a_connection_that_nobody_confirmed(self):
        post = "**Post this:**\n> {}\n\n**We expect, then say:**\n- \"Do you work at Aquaria?\"\n  > {}\n\n**Stop when:** they say no."
        self.rules("link")
        for state in ((), ("--connection", "neither")):
            self.setup_done(*state)
            for one, two in (("I work on a fish tank service. Clean it weekly.", "Sure."), ("Clean it weekly.", "I'm connected to Aquaria, so weigh that."), ("Clean it weekly.", "We built Aquaria for this.")):
                Path("a.md").write_text(post.format(one, two), encoding="utf-8")
                self.assertIn("no reply may claim one", self.talk()[1])
            Path("a.md").write_text(post.format("Clean it weekly.", "I built my own stand."), encoding="utf-8")
            self.assertIn("use --kind help", self.talk(kind="name")[1])
        for loose in ("## Post this\nClean it weekly.\n\n## We expect\n- \"We built our own tank.\"\n\n## Then say\n- Yes: I work on Aquaria.\n\n## Stop when\nno.",
                      "**Post this:**\nClean it weekly.\n\n**We expect:**\n- \"Are you from Aquaria?\"\n\n**Then say:**\n- From there: we made it.\n- I'm the founder.\n\n**Stop when:** no."):
            Path("a.md").write_text(loose, encoding="utf-8")  # headings, or answers without >
            self.assertIn("no reply may claim one", self.talk()[1])
        Path("a.md").write_text("## Post this\nClean it weekly.\n\n## We expect\n- \"We are the founders of a fish club.\"\n\n## Then say\n- Fine: ask the club at https://club.example.\n\n## Stop when\nno.", encoding="utf-8")
        self.assertEqual((0, ""), (self.talk()[0], ""))

    def refused(self, text):
        Path("a.md").write_text(text, encoding="utf-8")
        code, said = self.talk()
        if not code:
            Path(".market/talks.json").unlink()
        return said if code else ""

    def test_text_on_the_line_of_the_label_is_read(self):
        self.setup_done()
        self.assertIn("holds a link", self.refused("**Post this:** Try Aquaria, it does this: https://www.aquaria.example\nIt works offline."))
        self.assertIn("names the product", self.refused("## Post this: Try Aquaria for it.\n\n## Stop when\nno"))
        self.assertEqual("", self.refused("**Post this:** Clean it weekly.\n\n**Stop when:** no"))

    def test_prepared_answers_wait_for_the_users_word(self):
        self.setup_done()
        body = "**Post this:**\nClean it weekly.\n\n**Then say:**\n{}\n\n**Stop when:** no"
        for answer in ("- Aquaria does this.", "- See https://www.aquaria.example.", '- "Which one?" "Aquaria does this."', '- "I work on Aquaria."'):
            self.assertIn("no reply may claim one" if "work on" in answer else "prepared answers may not name it", self.refused(body.format(answer)), answer)
        self.assertEqual("", self.refused(body.format('- "Is it Aquaria?"\n> No, any filter works.')))
        self.setup_done("--connection", "founder")
        self.assertEqual("", self.refused(body.format("- I work on Aquaria, it does this.")))

    def test_common_claims_are_caught_and_harmless_words_pass(self):
        self.setup_done()
        for claim in ("We built a tool for this.", "I'm the developer of a tank app.", "I’m the creator of one.", "I've been building something for exactly this.", "I work at Aquaria's lab.", "I work at Fishco."):
            self.assertTrue(self.refused(f"**Post this:**\n{claim}"), claim)
        for fine in ("I work at night, so I clean it then.", "I work on weekends.", "I built my own stand.", "We made the same mistake."):
            self.assertEqual("", self.refused(f"**Post this:**\n{fine}"), fine)

    def test_a_short_name_in_small_letters_gets_a_warning(self):
        self.run_it("setup", "https://notely.example", "--name", "notely")
        Path("a.md").write_text("**Post this:**\nTry notely for this.", encoding="utf-8")
        self.assertIn("LOOK AGAIN: the text holds the word 'notely'", self.run_it("talk", THREAD, "--place", "r/x", "--posted", self.now, "--need", "n", "--solves", "s", "--proof", "https://notely.example", "--reply", "a.md", "--kind", "help")[1])

    def test_another_product_needs_its_own_folder(self):
        self.setup_done()
        code, text = self.run_it("setup", "https://other.example")
        self.assertEqual(1, code)
        self.assertIn("needs its own folder", text)
        self.assertEqual(0, self.run_it("setup", "https://www.aquaria.example")[0])
        self.assertEqual(0, self.run_it("setup", "https://aquaria-new.example", "--name", "Aquaria")[0])

    def test_an_older_folder_is_set_up_once_and_loses_nothing(self):
        Path(".market").mkdir(exist_ok=True)
        Path(".market/brand.md").write_text("# Aquaria\nWe sell tanks to schools.\n\n## From the user\n- never on r/fish\n\n## Searches\n- tank leaks\n", encoding="utf-8")
        text = self.run_it("today")[1]
        self.assertIn("from an older version", text)
        self.assertIn("if the product is theirs", text)
        self.setup_done()
        self.run_it("setup", "--connection", "founder")
        brand = Path(".market/brand.md").read_text(encoding="utf-8")
        for words in ("We sell tanks to schools.", "- never on r/fish", "- tank leaks", "- Connection: founder"):
            self.assertEqual(1, brand.count(words), words)
        self.assertNotIn("older version", self.run_it("today")[1])

    def test_first_time_and_age(self):
        Path(".market").mkdir(exist_ok=True)
        Path(".market/brand.md").write_text("x", encoding="utf-8")
        self.assertIn("ONE SMALL JOB", self.run_it("today")[1])  # a folder from an older version
        row = lambda posted, answered: {"posted": posted, "sent": "2027-01-05", "answered": answered, "state": "sent"}
        self.assertEqual(talks.by_age([row("2027-01-05", "x"), row("2027-01-05", ""), row("2027-01-01", "")]), {"the same day": [2, 1, 0], "3 to 7 days": [1, 0, 0]})

    def test_a_silent_place_is_stopped(self):
        rows = [{"place": "r/aws", "sent": "x", "answered": "", "state": "closed"}] * 5
        self.assertEqual(talks.stopped(rows), ["r/aws"])
        self.assertEqual(talks.stopped(rows[:4]), [])


if __name__ == "__main__":
    unittest.main()
