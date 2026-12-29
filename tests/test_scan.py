"""Tests for the site scan. Run: python3 -m unittest discover tests"""
import contextlib
import datetime
import http.server
import io
import json
import os
import sys
import tempfile
import threading
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "mktstack" / "scripts"))
import mkt  # noqa: E402
import scan  # noqa: E402

NAV = "<nav><p>Tidepay is for people who send invoices</p></nav>"
SITE = {
    "https://tide.test/": NAV + "<title>Tidepay</title><p>Start your 14-day free trial today.</p><p>Free for 3 projects, then $9 per month.</p><p>Your files never leave your computer.</p><a href='/pricing'>Prices</a><a href='/lost'>Lost</a>",
    "https://tide.test/pricing": NAV + "<p>Pro costs $12 per month.</p><p>Every plan has a 30-day free trial.</p><p>Free covers 5 projects for one person.</p>",
    "https://tide.test/privacy": NAV + "<p>We store your files on our servers for 90 days.</p>",
    "https://tide.test/offer": NAV + "<p>Half price until 5 January 2024, for new customers.</p><p>Hello [your name], welcome to the club.</p>",
    "https://tide.test/blog/old": NAV + "<p>The sale ends on 1 March 2023 for all.</p><p>The free trial is 7-day free trial.</p>",
}


class Scan(unittest.TestCase):
    def setUp(self):
        self.old = os.getcwd()
        self.folder = tempfile.TemporaryDirectory()
        os.chdir(self.folder.name)
        self.save(SITE)

    def tearDown(self):
        os.chdir(self.old)
        self.folder.cleanup()

    def save(self, site):
        Path("copies").mkdir(exist_ok=True)
        names = {}
        for index, (url, body) in enumerate(site.items()):
            names[url] = f"{index}.html"
            Path("copies", names[url]).write_text(f"<html><body>{body}</body></html>", encoding="utf-8")
        Path("copies", "pages.json").write_text(json.dumps(names), encoding="utf-8")

    def scan(self, **more):
        return scan.scan("https://tide.test/", copies="copies", today=datetime.date(2026, 12, 27), **more)

    def test_the_same_thing_with_two_numbers_is_lined_up(self):
        found = dict(self.scan()["compare"])
        self.assertEqual({"14", "30"}, set(found["day free trial"]))
        self.assertEqual({"3", "5"}, set(found["project"]))

    def test_an_old_post_may_keep_its_old_date_and_number(self):
        result = self.scan()
        self.assertEqual(["https://tide.test/offer"], [link for link, _ in result["old"]])
        self.assertNotIn("7", dict(result["compare"])["day free trial"])

    def test_unfinished_text_and_the_menu(self):
        result = self.scan()
        self.assertEqual(1, len(result["leftover"]))
        self.assertLessEqual(scan.report(result).count("people who send invoices"), 1)

    def test_promises_about_data_stand_together(self):
        said = " ".join(self.scan()["topics"]["data and privacy"])
        self.assertIn("never leave your computer", said)
        self.assertIn("on our servers", said)

    def test_both_prices_are_shown(self):
        said = " ".join(self.scan()["topics"]["prices"])
        self.assertIn("$9", said)
        self.assertIn("$12", said)

    def test_a_large_folder_does_not_fill_the_list(self):
        pages = [f"https://tide.test/blog/{number}" for number in range(100)] + ["https://tide.test/pricing", "https://tide.test/team/us"]
        taken = scan.choose(pages, 12)
        self.assertEqual("https://tide.test/pricing", taken[0])
        self.assertIn("https://tide.test/team/us", taken)

    def test_one_template_does_not_hide_the_manual(self):
        root = "https://gpu.test"
        pages = [f"{root}/gpu/mi300x/price/{n}" for n in range(300)] + [f"{root}/gpu/card{n}" for n in range(200)] + [f"{root}/blog/{n}" for n in range(50)]
        pages += [f"{root}/features/{n}" for n in range(14)] + [f"https://docs.gpu.test/docs/a/{n}" for n in range(60)] + [f"{root}/{w}" for w in ("pricing", "terms", "teams", "run")]
        pages += [f"{root}/{n}-alternatives" for n in range(70)]
        taken = scan.choose(pages, 100)
        self.assertEqual(100, len(set(taken)))
        self.assertLessEqual(sum("/price/" in page for page in taken), 20)
        self.assertEqual(14, sum("/features/" in page for page in taken))
        self.assertGreaterEqual(sum("docs." in page for page in taken), 20)
        self.assertTrue({f"{root}/pricing", f"{root}/terms", f"{root}/teams"} <= set(taken))

    def test_history_is_not_an_offer_that_ended(self):
        today = scan.datetime.date(2026, 12, 29)
        pages = {"https://a.test/": "NVIDIA announced it on March 22, 2022 and said it would be available starting in the third quarter.\nPrices are shown until we have two weeks of data, stored since 6 October 2026.\nThe launch offer ends on October 1, 2026."}
        self.assertEqual(["The launch offer ends on October 1, 2026."], [sentence for _, sentence in scan.old_dates(pages, today)])

    def test_missing_policies(self):
        known = {"https://a.test/terms": "Terms"}
        self.assertEqual(["privacy policy", "refunds or cancelling"], scan.missing(known, {"x": "It costs $5 a month."}))
        self.assertEqual([], scan.missing(dict(known, **{"https://a.test/x": "Privacy"}), {"x": "It costs $5. We give a refund in 14 days."}))

    def test_a_308_is_followed_on_every_python(self):
        class Server(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200 if self.path == "/www" else 308)
                self.send_header("Location", "/www")
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<html><body><p>Hello there</p></body></html>" if self.path == "/www" else b"")

            def log_message(self, *_):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            address = f"http://127.0.0.1:{server.server_port}/"
            refuse = lambda self, req, fp, code, msg, headers, newurl: None if code == 308 else scan.look.urllib.request.Request(newurl)
            with unittest.mock.patch.object(scan.look.urllib.request.HTTPRedirectHandler, "redirect_request", refuse):  # what an old Python does
                self.assertEqual("ok", scan.read(address)[0])
        finally:
            server.shutdown()
            server.server_close()

    def test_it_follows_links_from_inner_pages_and_names_the_shop_outside(self):
        class Server(http.server.BaseHTTPRequestHandler):
            pages = {"/": "<p>Welcome to this small shop</p><a href='/about'>About</a><a href='https://shop.gumroad.com/l/x'>Buy</a><a href='/ja/about'>JA</a>",
                     "/about": "<p>We are two people here</p><a href='/refunds'>Refunds</a><a href='/lost'>Old page</a>", "/refunds": "<p>We give refunds for 60 days.</p>", "/ja/about": "<p>x y z</p>"}

            def do_GET(self):
                body = self.pages.get(self.path)
                self.send_response(200 if body else 404)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(f"<html><body>{body}</body></html>".encode() if body else b"")

            def log_message(self, *_):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            root = f"http://127.0.0.1:{server.server_port}"
            result = scan.scan(root + "/")
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual({root + "/", root + "/about", root + "/refunds"}, set(result["read"]))
        self.assertEqual([root + "/lost"], [link for link, _ in result["gone"]])
        self.assertEqual(["https://shop.gumroad.com/l/x"], result["outside"])

    def test_the_second_scan_says_what_changed(self):
        run = lambda: mkt.main(["scan", "https://tide.test/", "--copies", "copies"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, run())
        self.save({**SITE, "https://tide.test/pricing": "<p>Pro costs $9 per month, as on the home page.</p>"})
        with contextlib.redirect_stdout(io.StringIO()) as out:
            run()
        self.assertIn("SINCE THE LAST SCAN: https://tide.test/pricing changed", out.getvalue())

    def test_a_site_that_does_not_open_is_said_plainly(self):
        self.save({"https://other.test/": "<p>x</p>"})
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(2, mkt.main(["scan", "https://tide.test/", "--copies", "copies"]))
        self.assertIn("did not open", err.getvalue())


if __name__ == "__main__":
    unittest.main()
