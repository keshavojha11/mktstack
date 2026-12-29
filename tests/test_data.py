"""Tests for the optional Monid data, against a made-up Monid on this computer. Nothing here reaches the internet."""
import contextlib
import http.server
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "mktstack" / "scripts"))
import data  # noqa: E402
import mkt  # noqa: E402

FREE, CALL = ({"type": "PER_CALL", "amount": {"value": value}} for value in (0, 0.00188))


def form(price, required, **fields):
    properties = {name: {"type": "string"} for name in required}
    return {"price": price, "input": {"body": {"properties": {**properties, **fields}, "required": required}}}


FORMS = {
    "/free/reddit/search": form(FREE, ["query"], limit={"type": "integer", "maximum": 25}, postedWithin={"enum": ["this-month", "this-year"]}),
    "/free/reddit/comments": form(FREE, ["post"], limit={"type": "integer", "maximum": 25}),
    "/free/x/search": form(FREE, ["query"], limit={"type": "integer", "maximum": 10}),
    "/twitter/search-posts": form(CALL, ["query"]),
    "/labs/keyword-overview": {"price": {"type": "PER_RESULT", "amount": {"value": 0.00012}, "flatFee": {"value": 0.012}},
                               "input": {"body": {"properties": {"keywords": {"type": "array"}, "location_code": {"type": "integer"}, "language_code": {"type": "string"}}, "required": ["keywords"]}}},
    "/facebook-ads/company-ads": {"price": CALL, "input": {"queryParams": {"properties": {"pageId": {"type": "string"}, "companyName": {"type": "string"}}}}},
    "/ai/chatgpt-search": form(CALL, ["keyword"], location_code={"type": "integer"}, language_code={"type": "string"}),
    "/app-store/reviews": form(CALL, ["product_id"], country={"type": "string"}),
    "/free/people/enrich": form(FREE, [], url={"type": "string"}, firstName={"type": "string"}, lastName={"type": "string"}, companyDomain={"type": "string"}),
    "/similarweb/site_traffic": form(CALL, ["keyword"]),
    "/compass/google-maps-reviews-scraper": {"price": {"type": "PER_RESULT", "amount": {"value": 0.0002}, "flatFee": {"value": 0.00005}},
                                             "input": {"body": {"properties": {"startUrls": {"type": "array"}, "placeIds": {"type": "array"}, "maxReviews": {"type": "integer"}, "personalData": {"type": "boolean", "default": True}}}}},
    "/free/tiktok/search": form(FREE, ["query"], limit={"type": "integer", "maximum": 20}),
    "/free/tiktok/video": form(FREE, ["video"]),
    "/video/make": form({"type": "PER_UNIT", "amount": {"value": 0.04}, "unit": "second"}, ["prompt"]),
}
OUTPUTS = {
    "/free/reddit/search": {"posts": [{"url": "https://www.reddit.com/r/a/comments/1/", "title": "Chasing invoices", "text": "u/bob said ask @amy. I hate it.", "author": "bob", "likes": 4, "postedAt": "2026-12-01T00:00:00Z"}]},
    "/free/reddit/comments": {"comments": [{"text": "It eats my Sunday.", "author": "zed", "likes": 3}, {"text": "Same here.", "likes": 1}]},
    "/twitter/search-posts": {"tweets": [{"url": "https://x.com/bob/status/12", "text": "paid at last", "user": {"name": "Bob"}}]},
    "/labs/keyword-overview": [{"items": [{"keyword": "invoice reminder", "keyword_info": {"search_volume": 1300, "cpc": 2.5}, "keyword_properties": {"keyword_difficulty": 13}}]}],
    "/facebook-ads/company-ads": {"results": [{"ad_archive_id": "7", "is_active": True, "start_date_string": "2026-11-01T00:00", "page_name": "Payly", "snapshot": {"body": {"text": "Get paid"}, "title": "Payly", "cta_text": "Try", "link_url": "https://payly.example"}}]},
    "/ai/chatgpt-search": [{"markdown": "Use Payly.", "sources": [{"title": "Payly", "url": "https://payly.example"}]}],
    "/free/people/enrich": {"person": {"name": "Jane Doe", "workEmail": "Jane@acme.example", "personalEmail": "jane@gmail.com", "phone": "555"}},
    "/app-store/reviews": {"reviews": [{"text": "Good app<br>Fast", "userName": "bob"}]},
    "/similarweb/site_traffic": {"visits": 1200, "date": "2026-11-01"},
    "/compass/google-maps-reviews-scraper": [{"text": "Good coffee", "stars": 5}],
    "/free/tiktok/search": {"videos": [{"url": "https://www.tiktok.com/@bob/video/1", "comments": 4}]},
    "/free/tiktok/video": {"url": "https://www.tiktok.com/@bob/video/1", "text": "a long enough description of one cup", "likes": 9, "views": 100},
    "/video/make": {"video_url": "https://files.example/v.mp4"},
}


class Monid(http.server.BaseHTTPRequestHandler):
    ran, broken, redirect, factor = [], (), False, 1

    def reply(self, status, body):
        self.send_response(status)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        if self.path == "/v1/wallet/balance":
            return self.reply(200, {"balance": {"value": 0.98}})
        if self.path == "/v1/runs/r1":
            sent = Monid.ran[-1]
            return self.reply(200, {"runId": "r1", "status": "COMPLETED", "cost": {"value": sent["maxCost"] / 1.05 * Monid.factor}, "providerResponse": {"httpStatus": 200}, "output": OUTPUTS[sent["endpoint"]]})
        self.reply(404, {})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if Monid.redirect:
            self.send_response(302)
            self.send_header("Location", "/stolen")
            return self.end_headers()
        if self.headers["Authorization"] != "Bearer key-12345":
            return self.reply(401, {})
        if self.path == "/v1/discover":
            return self.reply(200, {"results": [{"provider": "p", "endpoint": "/video/make", "price": FORMS["/video/make"]["price"], "description": "makes a video"}]})
        if body["endpoint"] not in FORMS or body["endpoint"] in Monid.broken and self.path == "/v1/inspect" and body["endpoint"].startswith("/gone"):
            return self.reply(404, {"message": "no such tool"})
        if self.path == "/v1/inspect":
            return self.reply(200, dict(FORMS[body["endpoint"]], provider=body["provider"], endpoint=body["endpoint"]))
        Monid.ran.append(body)
        if body["endpoint"] in Monid.broken:
            return self.reply(200, {"status": "FAILED", "providerResponse": {"httpStatus": 503, "error": "down"}})
        self.reply(200, {"runId": "r1", "status": "RUNNING"})

    def log_message(self, *args):
        pass


class DataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Monid)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        Monid.ran, Monid.broken, Monid.redirect, Monid.factor = [], (), False, 1
        for patch in (mock.patch.object(data, "BASE", f"http://127.0.0.1:{self.server.server_port}"), mock.patch.object(data, "SHARED", Path(folder.name) / "home" / "env"),
                      mock.patch.dict(os.environ, {"MONID_API_KEY": "key-12345", "no_proxy": "127.0.0.1"}), mock.patch.object(data.time, "sleep")):
            patch.start()
            self.addCleanup(patch.stop)

    def run_it(self, *args, code=0, typed=None):
        """typed is what a person types in their own terminal. Without it, the command runs as an agent would run it."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch.object(data, "a_person", return_value=typed is not None), \
                mock.patch("builtins.input", side_effect=lambda ask: typed):
            result = mkt.main(["data", *args])
        self.assertEqual(result, code, out.getvalue())
        return out.getvalue()

    def test_without_a_key_it_says_so_and_nothing_breaks(self):
        with mock.patch.dict(os.environ, {"MONID_API_KEY": ""}):
            self.assertIn("none is needed", self.run_it("threads", "x", code=2))
            Path(".env").write_text("OTHER=1\nexport MONID_API_KEY='key-12345'\n")
            self.assertIn("Chasing", self.run_it("threads", "x"))
        self.assertEqual(mkt.main(["data"]), 0)

    def test_the_key_can_only_be_typed_by_the_user(self):
        with mock.patch.object(sys.stdin, "isatty", return_value=False, create=True):
            self.assertIn("own terminal", self.run_it("key", code=3))
        with mock.patch.object(data.sys, "stdin", mock.Mock(isatty=lambda: True)), mock.patch.object(data.getpass, "getpass", return_value="key-12345"):
            text = self.run_it("key")
        self.assertNotIn("key-12345", text)
        self.assertEqual(data.SHARED.stat().st_mode & 0o777, 0o600)

    def test_free_data_runs_and_drops_names(self):
        text = self.run_it("threads", "late", "invoices")
        self.assertEqual(Monid.ran[0]["maxCost"], 0)
        self.assertEqual(Monid.ran[0]["input"], {"body": {"query": "late invoices", "limit": 25, "postedWithin": "this-year"}})
        saved = "".join(path.read_text() for path in Path(".market/data").iterdir())
        for name in ("bob", "amy", "key-12345"):
            self.assertNotIn(name, text + saved)
        self.assertIn("I hate it.", text)
        self.assertTrue(Path(".market/.gitignore").exists())

    def test_recent_leaves_out_old_posts(self):
        now = data.datetime.date.today()
        day = lambda n: (now - data.datetime.timedelta(days=n)).isoformat() + "T08:00:00Z"
        posts = [{"url": f"https://www.reddit.com/r/a/comments/{n}/", "title": f"Post {n} days old", "postedAt": day(n)} for n in (120, 3, 0, 8)]
        with mock.patch.dict(OUTPUTS, {"/free/reddit/search": {"posts": posts}}):
            text = self.run_it("threads", "late", "invoices", "--recent")
        self.assertEqual(Monid.ran[0]["input"]["body"]["postedWithin"], "this-month")
        self.assertLess(text.index("Post 0 days"), text.index("Post 3 days"))
        self.assertNotIn("Post 8 days", text)
        self.assertIn("2 older results left out", text)
        self.assertEqual(data.recent_window({"input": {"body": {"properties": {"postedWithin": {"enum": ["today", "this-week", "this-year"]}}}}}, {"extra": {}})["extra"], {"postedWithin": "this-week"})
        with mock.patch.dict(OUTPUTS, {"/free/reddit/search": {"posts": posts[:1]}}):
            self.assertIn("Nothing from the last 7 days", self.run_it("threads", "other", "--recent"))
        self.run_it("comments", "https://www.reddit.com/r/a/comments/1/", "--recent", code=3)

    def test_recent_survives_an_odd_form(self):
        odd = {"input": {"note": "send a query", "queryParams": {"properties": {"query": "text", "timeRange": {"enum": ["month", "week"]}}}}}
        self.assertEqual({"timeRange": "week"}, data.recent_window(odd, {"extra": {}})["extra"])
        self.assertEqual({}, data.recent_window({"input": "none"}, {"extra": {}})["extra"])

    def test_a_thread_is_tried_again_without_its_title(self):
        real, seen = data.run, []

        def picky(info, sent, most):
            seen.append(sent["body"]["post"])
            if "/title" in seen[-1]:
                raise data.DataStop("post not found")
            return real(info, sent, most)

        with mock.patch.object(data, "run", picky):
            self.assertIn("Same here.", self.run_it("comments", "https://www.reddit.com/r/a/comments/1abc/title_here/"))
        self.assertEqual("https://www.reddit.com/r/a/comments/1abc/", seen[-1])

    def test_no_results_is_not_a_failure(self):
        def nothing(*_):
            raise data.DataStop("did not answer: No results found")

        with mock.patch.object(data, "run", nothing):
            self.assertIn("Nothing was found", self.run_it("threads", "zzz", "--recent"))

    def test_a_saved_answer_is_used_again_and_changes_are_shown(self):
        self.run_it("comments", "https://www.reddit.com/r/a/comments/1/")
        self.assertIn("at no cost", self.run_it("comments", "https://www.reddit.com/r/a/comments/1/"))
        self.assertEqual(len(Monid.ran), 1)
        self.assertIn("nothing new", self.run_it("comments", "https://www.reddit.com/r/a/comments/1/", "--fresh"))
        more = {"comments": OUTPUTS["/free/reddit/comments"]["comments"] + [{"text": "New pain.", "likes": 0}]}
        with mock.patch.dict(OUTPUTS, {"/free/reddit/comments": more}):
            self.assertIn("1 new: [3]", self.run_it("comments", "https://www.reddit.com/r/a/comments/1/", "--fresh"))
        self.assertTrue(list(Path(".market/data/old").iterdir()))

    def test_a_quote_can_be_checked_in_the_saved_data(self):
        self.run_it("comments", "https://www.reddit.com/r/a/comments/1/")
        file = str(next(Path(".market/data").glob("comments-*.txt")))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mkt.main(["quote", "--text", "It eats my Sunday.", "--source", file, "--link", "https://www.reddit.com/r/a/comments/1/"]), 0)
            self.assertEqual(mkt.main(["quote", "--text", "It eats my Monday.", "--source", file]), 1)

    def test_a_paid_tool_waits_for_a_yes(self):
        text = self.run_it("volume", "invoice reminder", "odd phrase", "--country", "in", code=1)
        self.assertIn("up to $0.0122", text)
        self.assertEqual(Monid.ran, [])
        text = self.run_it("volume", "invoice reminder", "odd phrase", "--country", "in", typed="yes")
        self.assertIn("1,300 | 13 | $2.50 | invoice reminder", text)
        self.assertIn("not known | not known | not known | odd phrase", text)
        self.assertEqual(Monid.ran[0]["input"]["body"]["location_code"], 2356)
        self.assertLess(Monid.ran[0]["maxCost"], 0.013)
        self.assertAlmostEqual(data.spent(), 0.01224, places=4)

    def test_an_agent_cannot_approve_a_price(self):
        self.run_it("ads", "Payly", "--yes", code=3)  # the option is gone
        self.assertIn("An agent cannot approve this", self.run_it("ads", "Payly", "--max", "0.5", code=1))
        self.assertIn("Nothing was sent or spent", self.run_it("ads", "Payly", code=1, typed="no"))
        self.assertEqual(Monid.ran, [])
        self.run_it("ads", "Payly", typed="yes")
        self.assertIn("at no cost", self.run_it("ads", "Payly"))  # the agent reads what the user paid for
        self.assertEqual(len(Monid.ran), 1)

    def test_who_counts_as_a_person(self):
        terminal, pipe = mock.Mock(isatty=lambda: True), mock.Mock(isatty=lambda: False)
        clean = {name: value for name, value in os.environ.items() if name not in data.AGENT_MARKS}
        with mock.patch.dict(os.environ, clean, clear=True):
            for stdin, stdout, person in ((terminal, terminal, True), (pipe, terminal, False), (terminal, pipe, False)):
                with mock.patch.object(data.sys, "stdin", stdin), mock.patch.object(data.sys, "stdout", stdout):
                    self.assertEqual(data.a_person(), person)
            with mock.patch.object(data.sys, "stdin", terminal), mock.patch.object(data.sys, "stdout", terminal), mock.patch.dict(os.environ, {"CLAUDECODE": "1"}):
                self.assertFalse(data.a_person())

    def test_limits_on_spending(self):
        self.assertIn("over --max", self.run_it("ads", "Payly", "--max", "0.001", code=1, typed="yes"))
        with mock.patch.object(data, "DAY_LIMIT", 0.001):
            self.assertIn("for today", self.run_it("ads", "Payly", code=1, typed="yes"))
        self.assertEqual(Monid.ran, [])

    def test_ads_and_answers_are_readable(self):
        self.assertIn("running, since 2026-11-01, button: Try", self.run_it("ads", "Payly", typed="yes"))
        self.assertIn("- Payly: https://payly.example", self.run_it("answer", "best", "invoice", "app", typed="yes"))

    def test_when_the_free_tool_fails_the_paid_one_still_asks(self):
        Monid.broken = ("/free/x/search",)
        text = self.run_it("posts", "invoices", code=1)
        self.assertIn("The free tool did not work", text)
        self.assertIn("PAID", text)
        text = self.run_it("posts", "invoices", typed="yes")
        self.assertIn("https://x.com/i/status/12", text)
        self.assertNotIn("ob", text.split("tweets")[0].split("https://x.com")[1][:20])

    def test_a_tool_that_needs_more_is_not_run_half_filled(self):
        with mock.patch.dict(FORMS, {"/app-store/reviews": form(CALL, ["product_id", "storefront"])}):
            self.assertIn("also needs storefront", self.run_it("reviews", "https://apps.apple.com/us/app/x/id99", code=2, typed="yes"))
        self.assertIn("also needs lastName", self.run_it("email", "Jane", "--company", "acme.example", "--why", "x", code=2))
        self.assertEqual(Monid.ran, [])

    def test_fields_that_the_first_real_run_got_wrong(self):
        self.assertIn("Good app\nFast", self.run_it("reviews", "https://apps.apple.com/in/app/x/id99", typed="yes"))
        self.run_it("traffic", "https://www.notion.so/product", typed="yes")
        self.run_it("email", "Jane van Doe", "--company", "https://www.acme.example", "--why", "x")
        self.run_it("email", "https://www.linkedin.com/in/jane", "--company", "acme.example", "--why", "x")
        self.assertEqual([next(iter(run["input"].values())) for run in Monid.ran],
                         [{"product_id": "99", "country": "in"}, {"keyword": "notion.so"}, {"firstName": "Jane", "lastName": "Doe", "companyDomain": "acme.example"},
                          {"url": "https://www.linkedin.com/in/jane"}])

    def test_maps_reviews_are_for_one_place(self):
        for link in ("https://www.google.com/maps/search/?api=1&query=coffee", "https://maps.app.goo.gl/abc"):
            self.assertIn("more than one place", self.run_it("reviews", link, code=3, typed="yes"))
        self.assertEqual(Monid.ran, [])
        self.run_it("reviews", "https://www.google.com/maps/place/Cafe/@12.9,77.6,17z", typed="yes")
        self.run_it("reviews", "https://www.google.com/maps/search/?api=1&query=Cafe&query_place_id=ChIJz4XxU64WrjsR-SX874KhQ2Y", typed="yes")
        first, second = (run["input"]["body"] for run in Monid.ran)
        self.assertEqual(first["startUrls"], [{"url": "https://www.google.com/maps/place/Cafe/@12.9,77.6,17z"}])
        self.assertEqual((second["placeIds"], second["maxReviews"], second["personalData"]), (["ChIJz4XxU64WrjsR-SX874KhQ2Y"], 50, False))

    def test_a_bill_above_the_price_is_never_silent(self):
        Monid.factor = 2
        self.assertIn("WARNING: this cost $0.0038", self.run_it("ads", "Payly", typed="yes"))
        self.assertAlmostEqual(data.spent(), 0.00376, places=4)

    def test_any_tool_paid_by_the_result_needs_a_limit(self):
        self.assertIn("Monid may go over", self.run_it("run", "apify", "/compass/google-maps-reviews-scraper", "--input", '{"placeIds": ["x"]}', code=1, typed="yes"))
        self.assertEqual(Monid.ran, [])

    def test_wrong_links_and_countries(self):
        self.run_it("comments", "https://example.com/a", code=3)
        self.run_it("threads", code=3)
        self.run_it("threads", "x", "--country", "zz", code=3)

    def test_emails_need_a_reason_and_only_work_addresses_are_kept(self):
        self.run_it("email", "Jane Doe", code=3)
        self.run_it("email", "Jane Doe", "--company", "https://www.acme.example", "--why", "wrote about invoices")
        saved = "".join(path.read_text() for path in Path(".market/data").iterdir())
        self.assertIn("jane@acme.example", saved)
        self.assertNotIn("gmail", saved)
        self.assertNotIn("555", saved)
        with mock.patch.object(data, "EMAILS_A_DAY", 1):
            self.assertIn("most for one day", self.run_it("email", "Al Roe", "--company", "acme.example", "--why", "x", code=1))

    def test_any_tool_can_be_found_and_run(self):
        self.assertIn("/video/make", self.run_it("find", "make a video"))
        self.assertIn("prompt (required)", self.run_it("form", "p", "/video/make"))
        self.assertIn("no fixed price", self.run_it("run", "p", "/video/make", "--input", '{"prompt": "a"}', code=1))
        self.assertIn("no field called", self.run_it("run", "p", "/video/make", "--input", '{"prompt": "a", "x": 1}', code=3))
        self.assertIn("needs: prompt", self.run_it("run", "p", "/video/make", "--input", "{}", code=3))
        self.assertEqual(Monid.ran, [])
        self.assertIn("v.mp4", self.run_it("run", "p", "/video/make", "--input", '{"prompt": "a"}', "--max", "0.2", typed="yes"))
        self.assertEqual(Monid.ran[0]["maxCost"], 0.2)

    def test_check_never_runs_anything_without_try(self):
        text = self.run_it("check", code=1)  # the made-up Monid lacks some tools
        self.assertIn("Balance: $0.98", text)
        self.assertIn("NOT OFFERED", text)
        self.assertEqual(Monid.ran, [])

    def test_check_can_try_the_unproven_tools(self):
        self.assertIn("PAID", self.run_it("check", "--try", code=1))
        self.assertNotIn("/app-store/reviews", [run["endpoint"] for run in Monid.ran])
        Monid.ran = []
        text = self.run_it("check", "--try", code=1, typed="yes") + self.run_it("check", "Jane Doe", "--company", "acme.example", "--try", code=1, typed="yes")
        for name in ("litescrape /app-store/reviews", "everyinfra /similarweb/site_traffic", "apify /compass", "sft /free/tiktok/video"):
            self.assertIn("ok   " + name, text)
        self.assertIn("1 work address found", text)
        saved = Path(".market/data/check.json").read_text()
        self.assertNotIn("/app-store/reviews", [run["endpoint"] for run in Monid.ran][-1:])
        for private in ("jane@", "bob", "key-12345"):
            self.assertNotIn(private, saved)
        self.run_it("check", "--try", code=1, typed="yes")
        Monid.ran = []
        self.assertIn("worked before", self.run_it("check", "--try", code=1, typed="yes"))
        self.assertNotIn("/app-store/reviews", [run["endpoint"] for run in Monid.ran])

    def test_check_asks_before_each_lookup_in_a_terminal(self):
        with mock.patch.object(data, "says_yes", side_effect=[False, True]):
            text = self.run_it("check", "Jane Doe", "acme.example", "--company", "acme.example", "--try", code=1, typed="")
        self.assertIn("traffic: acme.example", text)
        self.assertIn("Price: up to $0.0019", text)
        self.assertIn("Skipped. Nothing was sent", text)
        self.assertIn("1 work address found", text)
        self.assertEqual([run["endpoint"] for run in Monid.ran], ["/free/people/enrich"])
        self.assertIn("--company", self.run_it("check", "Jane Doe", "--try", code=3))

    def test_check_fails_a_tool_that_costs_too_much(self):
        Monid.factor = 2
        self.assertIn("FAIL apify", self.run_it("check", "--try", code=1, typed="yes"))

    def test_wrong_key_redirect_and_no_connection(self):
        with mock.patch.dict(os.environ, {"MONID_API_KEY": "bad"}):
            self.assertIn("refused the key", self.run_it("threads", "x", code=2))
        Monid.redirect = True
        self.run_it("threads", "x", code=2)
        with mock.patch.object(data, "BASE", "http://127.0.0.1:1"):
            self.assertIn("own terminal", self.run_it("threads", "x", code=2))

    def test_long_answers_come_from_a_file_without_the_key(self):
        with mock.patch.object(data.urllib.request, "urlopen", return_value=contextlib.nullcontext(io.BytesIO(b'{"a": 1}'))) as opened:
            self.assertEqual(data.follow({"data": {"download_link": "https://files.example/a.json"}}), {"a": 1})
        self.assertEqual(opened.call_args[0][0], "https://files.example/a.json")
        with self.assertRaises(data.DataStop):
            data.follow({"download_link": "file:///etc/passwd"})


if __name__ == "__main__":
    unittest.main()
