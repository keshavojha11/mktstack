"""Tests for skills/mktstack/scripts/check.py. Run: python3 -m unittest discover tests"""
import contextlib
import http.server
import io
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "mktstack" / "scripts"))
import check  # noqa: E402

GOOD = "<html><body><h1>Hello</h1><p>" + "real words here " * 10 + "</p></body></html>"


class Handler(http.server.BaseHTTPRequestHandler):
    PAGES = {
        "/ok": (200, GOOD),
        "/empty": (200, ""),
        "/blocked": (403, "Access denied"),
        "/limited": (429, "slow down"),
        "/down": (500, "oops"),
        "/shell": (200, "<html><body><div id=root></div><script src=a.js></script></body></html>"),
        "/broken-html": (200, "<html><body><p>" + "words " * 30 + "<a href='/ok'>ok<div></span"),
        "/links": (200, GOOD.replace("</body>", "<a href='/ok'>a</a><a href='/missing'>b</a><a href='/blocked'>c</a>"
                                                "<a href='/empty'>d</a><a href='#nowhere'>e</a><a href='/logout'>f</a></body>")),
    }

    def do_GET(self):
        status, body = self.PAGES.get(self.path, (404, "not found"))
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass


class CheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.old = os.getcwd()
        self.temp = tempfile.TemporaryDirectory()
        os.chdir(self.temp.name)

    def tearDown(self):
        os.chdir(self.old)
        self.temp.cleanup()

    def run_check(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = check.main(list(args))
        return code, out.getvalue()

    # Pages
    def test_good_page_is_read(self):
        code, out = self.run_check("page", self.base + "/ok")
        self.assertEqual(code, 0)
        self.assertIn("real words here", out)

    def test_pages_nobody_could_read_never_pass(self):
        for path in ("/empty", "/blocked", "/limited", "/down", "/shell"):
            with self.subTest(path):
                code, out = self.run_check("page", self.base + path)
                self.assertEqual(code, 2)
                self.assertIn("NOT_CHECKED", out)

    def test_unreachable_site_could_not_be_checked(self):
        for url in ("http://127.0.0.1:1/", "http://nope.invalid/", "http://"):
            with self.subTest(url):
                self.assertEqual(self.run_check("page", url)[0], 2)

    def test_missing_page_is_a_problem(self):
        self.assertEqual(self.run_check("page", self.base + "/missing")[0], 1)
        self.assertEqual(self.run_check("page", "missing.html")[0], 1)

    def test_malformed_html_still_gives_text(self):
        code, out = self.run_check("page", self.base + "/broken-html")
        self.assertEqual(code, 0)
        self.assertIn("words words", out)

    def test_empty_and_binary_files(self):
        Path("empty.html").write_text("")
        Path("bytes.html").write_bytes(bytes(range(128, 256)))
        self.assertEqual(self.run_check("page", "empty.html")[0], 2)
        self.assertIn(self.run_check("page", "bytes.html")[0], (0, 2))

    # Links
    def test_each_link_gets_the_right_outcome(self):
        code, out = self.run_check("links", self.base + "/links")
        self.assertEqual(code, 1)
        for path, outcome in (("/ok", "OK"), ("/missing", "PROBLEM"), ("/blocked", "NOT_CHECKED"),
                              ("/empty", "NOT_CHECKED"), ("#nowhere", "PROBLEM"), ("/logout", "NOT_CHECKED")):
            self.assertRegex(out, rf"(?m)^{outcome}\s+link {path} ")

    def test_page_without_links_is_not_a_pass(self):
        self.assertEqual(self.run_check("links", self.base + "/ok")[0], 2)

    def test_markdown_links(self):
        Path("a.md").write_text("[here](b.md) and [gone](c.md)")
        Path("b.md").write_text("hello")
        code, out = self.run_check("links", "a.md")
        self.assertEqual(code, 1)
        self.assertRegex(out, r"OK\s+link b.md")
        self.assertRegex(out, r"PROBLEM\s+link c.md")

    def test_a_placeholder_address_is_broken(self):
        for link, outcome in (("mailto:hi@tidepay.example", check.BAD), ("mailto:hi@example.com?subject=a", check.BAD),
                              ("mailto:hi@bestexample.com", check.UNKNOWN), ("mailto:a@test.io", check.UNKNOWN)):
            self.assertEqual(check.check_link(link, "https://x.test", set(), {})[0], outcome, link)

    # Lengths
    def test_every_headline_of_an_ad_is_checked(self):
        Path("ad.md").write_text("---\nchannel: google-ads\nheadline: " + "a" * 31 + "\nheadline: short\ndescription: fine\n---\nnotes")
        code, out = self.run_check("asset", "ad.md")
        self.assertEqual(code, 1)
        self.assertIn("31 of 30", out)
        self.assertIn("5 of 30", out)

    def test_x_length_rules(self):
        self.assertEqual(check.x_length("a" * 280), 280)
        self.assertEqual(check.x_length("https://example.com/" + "a" * 200), 23)
        self.assertEqual(check.x_length("\U0001F47E"), 2)
        self.assertEqual(check.x_length("\U0001F468\u200d\U0001F469\u200d\U0001F467\u200d\U0001F466"), 2)
        self.assertEqual(check.x_length("\u65e5\u672c"), 4)

    def test_limits(self):
        Path("p.md").write_text("a" * 281)
        self.assertEqual(self.run_check("asset", "p.md", "--channel", "x")[0], 1)
        self.assertEqual(self.run_check("asset", "p.md", "--channel", "linkedin")[0], 0)
        self.assertEqual(self.run_check("asset", "p.md", "--channel", "carrier-pigeon")[0], 2)

    def test_channel_without_a_limit_is_not_a_failed_check(self):
        Path("e.md").write_text("Hello " * 900)
        self.assertEqual(self.run_check("asset", "e.md", "--channel", "email")[0], 0)

    def test_needs_marker_fails(self):
        Path("p.md").write_text("We have [NEEDS: number] users")
        code, out = self.run_check("asset", "p.md", "--channel", "x")
        self.assertEqual(code, 1)
        self.assertIn("[NEEDS: number]", out)

    def test_a_customers_words_need_permission(self):
        with tempfile.TemporaryDirectory() as folder:
            bank = Path(folder) / "quotes.csv"
            bank.write_text('id,quote,who,source,date\nq1,"I hate chasing people for money every single month, it eats my Sunday",a designer,x,2026-12-01\n')
            self.assertEqual(check.borrowed_words("Ana says: \u201ci hate chasing people for money every single month\u201d", bank), [("q1", "a designer")])
            self.assertEqual(check.borrowed_words("Stop chasing people for money.", bank), [])

    def test_fields_written_in_the_text_are_measured(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ph.md"
            path.write_text("# Launch\n\n**Tagline:** " + "x" * 61 + "\nDescription: fine\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                check.check_asset(path, check.Report(), "product-hunt")
            self.assertRegex(out.getvalue(), r"PROBLEM +ph.md: tagline length - 61 of 60")
            self.assertRegex(out.getvalue(), r"OK +ph.md: description length")

    def test_bad_usage(self):
        for args in ((), ("dance",), ("page",), ("page", "a", "b")):
            with self.subTest(args):
                self.assertEqual(self.run_check(*args)[0], 3)


if __name__ == "__main__":
    unittest.main()
