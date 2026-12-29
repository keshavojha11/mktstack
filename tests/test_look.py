"""Tests for the look step and the choice of the next step. Run: python3 -m unittest discover tests"""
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
import browser  # noqa: E402
import check  # noqa: E402
import look  # noqa: E402
import mkt  # noqa: E402

TEXT = "<p>" + "Tidepay reminds your clients about unpaid invoices. " * 6 + "</p>"
GOOD = f"""<!doctype html><html lang="en"><head><title>Tidepay</title><meta name="description" content="d">
<meta property="og:image" content="/a.png"><script type="application/ld+json">{{"@type":"Product"}}</script></head>
<body><svg><title>Icon</title></svg><h1>Get <b>paid</b></h1>{TEXT}<p>$9 a month</p><a href="/signup">Start free trial</a><a href="/about">About</a>
<script src="/posthog-js.js"></script></body></html>"""
CHECKING = """<!DOCTYPE html><html lang="de"><head><meta name="robots" content="noindex, nofollow"><title>Checking your Browser</title>
<meta name="description" content="wrong"><link rel="canonical" href="https://other.example/"></head><body><h1>Wait</h1><a href="/wrong">x</a></body></html>"""
BARE = f"<html><body>{TEXT}<a href='/gone'>Sign up</a><a href='/lost'>Docs</a></body></html>"
SHELL = f"<html><body><div id=a></div><script>document.getElementById('a').innerHTML = `<h1>Made by script</h1>{TEXT}<a href='/signup'>Join</a>`</script></body></html>"


class Handler(http.server.BaseHTTPRequestHandler):
    robots = "User-agent: *\nAllow: /\n"
    sitemap = "<urlset></urlset>"
    headers_sent = {}
    blocked = ()

    def do_GET(self):
        if self.path in self.blocked:
            self.send_response(403)
            self.end_headers()
            return
        pages = {"/": GOOD, "/bare": BARE, "/shell": SHELL, "/signup": f"<h1>Sign up</h1>{TEXT}<input>", "/about": f"<h1>About</h1>{TEXT}",
                 "/noindex": GOOD.replace("<title>", '<meta name="robots" content="NOINDEX, follow"><title>'),
                 "/embedded": GOOD.replace("<h1>", f"<div>{CHECKING}</div><h1>"), "/framed": GOOD.replace("<h1>", f"<iframe src='/x'>{CHECKING}</iframe><h1>"),
                 "/badjson": GOOD.replace('{"@type":"Product"}', "{oops"), "/robots.txt": self.robots, "/sitemap.xml": self.sitemap,
                 "/posthog-js.js": "1",
                 "/gap": GOOD.replace("/signup", "/unfinished"), "/unfinished": f"<h1>Join</h1>{TEXT}[NEEDS: the form]",
                 "/still": GOOD.replace("/signup", "/no-form"), "/no-form": f"<h1>Join</h1>{TEXT}",
                 "/claims": GOOD.replace("<h1>", "<p>Trusted by 10,000 freelancers.</p><h1>") + "<p>umami is a taste</p>"}
        body = pages.get(self.path)
        self.send_response(500 if self.path == "/down" else 200 if body is not None else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        for name, value in self.headers_sent.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write((body or "").encode())

    def log_message(self, *args):
        pass


class Base(unittest.TestCase):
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


class Offline(Base):
    def setUp(self):
        super().setUp()
        for patch in (mock.patch.object(look, "is_local", return_value=False),
                      mock.patch.object(browser, "visit", side_effect=browser.NoBrowser("none here"))):
            patch.start()
            self.addCleanup(patch.stop)


class PageTest(Offline):
    def see(self, path):
        facts, problems, unknown = look.look_at_page(self.base + path)
        return "\n".join(facts), problems, "\n".join(unknown)

    def test_a_good_page_has_no_problems(self):
        facts, problems, unknown = self.see("/")
        self.assertEqual(problems, [])
        for part in ("title: Tidepay", "main headline: Get paid", '"Start free trial" opens', "PostHog", "price: mentioned", "crawlers are allowed"):
            self.assertIn(part, facts)
        self.assertIn("none here", unknown)

    def test_a_bare_page(self):
        _, problems, unknown = self.see("/bare")
        text = {command: (urgent, words) for command, urgent, words in problems}
        self.assertEqual(text["signup"], (True, 'The main button "Sign up" is broken: HTTP 404, page not found.'))
        self.assertNotIn("track", text)
        self.assertIn("do not tell the user", unknown)
        self.assertIn("Docs", text["proof"][1])
        self.assertIn("pricing", text)
        self.assertIn("title, description, main headline (h1), preview picture (og:image)", text["seo"][1])

    def test_a_signup_page_must_let_somebody_join(self):
        self.assertEqual(self.see("/gap")[1], [("signup", True, 'The signup page "Start free trial" is unfinished: [NEEDS: the form].')])
        facts, problems, unknown = self.see("/still")
        self.assertEqual(problems, [])
        self.assertNotIn("signup:", facts)
        self.assertIn("no form or button", unknown)

    def test_claims_are_listed_and_ordinary_words_are_not_analytics(self):
        facts, problems, _ = self.see("/claims")
        self.assertEqual(problems, [("proof", False, 'The page makes claims that need a source: "Trusted by 10,000 freelancers."')])
        self.assertNotIn("Umami", facts)

    def test_noindex_is_urgent_in_the_page_and_in_the_header(self):
        _, problems, unknown = self.see("/noindex")
        self.assertTrue(any(kind == "seo" and urgent and "noindex, in the server's HTML" in text and "Search for the page" in text for kind, urgent, text in problems))
        self.assertFalse([line for line in unknown if "noindex" in line])
        with mock.patch.object(Handler, "headers_sent", {"X-Robots-Tag": "none"}):
            self.assertTrue(any(urgent for _, urgent, _ in self.see("/")[1]))
        with mock.patch.object(Handler, "headers_sent", {"X-Robots-Tag": "max-image-preview: none"}):
            self.assertEqual(self.see("/")[1], [])

    def test_embedded_documents_say_nothing_about_the_page(self):
        for path in ("/embedded", "/framed"):
            facts, problems, unknown = self.see(path)
            self.assertEqual([], problems, path)
            self.assertNotIn("noindex", " ".join(facts + unknown))
        for page in (GOOD.replace("<h1>", CHECKING + "<h1>"), GOOD.replace("<h1>", f"<iframe>{CHECKING}</iframe><h1>"), GOOD.replace("<h1>", CHECKING.replace("<!DOCTYPE html>", "") + "<h1>")):
            head = look.Head()
            head.feed(page)
            self.assertEqual(("Tidepay", "d", "", "en", ["Get paid"]), (head.title, head.meta["description"], head.canonical, head.lang, head.h1))
            self.assertNotIn("robots", head.meta)
            self.assertNotIn("/wrong", [link for link, _ in head.links])
            self.assertNotIn("Wait", look.words(page))
            self.assertIn("$9 a month", look.words(page))  # what stands after it is kept

    def test_only_the_head_counts(self):
        head = look.Head()
        head.feed('<html><head><title>Own</title><noscript><meta name="robots" content="noindex"></noscript><link rel="canonical" href="/own"></head><body><meta name="robots" content="noindex"><title>No</title><link rel="canonical" href="/no"></body></html>')
        self.assertEqual(("Own", "/own", {}), (head.title, head.canonical, head.meta))
        head = look.Head()
        head.feed("<html><html><head><title>Twice</title></head><body><h1>Kept</h1></body></html>")  # a tag written twice is no second page
        self.assertEqual(("Twice", ["Kept"]), (head.title, head.h1))

    def test_noindex_is_not_sure_when_the_places_disagree(self):
        plain, blocked, open_ = GOOD, GOOD.replace("<title>", '<meta name="robots" content="noindex"><title>'), GOOD.replace("<title>", '<meta name="robots" content="index, follow"><title>')
        for header, raw, shown, found in (("", plain, blocked, "unknown"), ("", blocked, plain, "unknown"), ("noindex", open_, open_, "unknown"),
                                          ("", blocked, blocked, "problem"), ("noindex", plain, plain, "problem"), ("", open_, open_, "")):
            head, problems, unknown = look.Head(), [], []
            head.feed(shown)
            with mock.patch.object(look, "get", return_value=(404, {}, "")):
                look.check_search("https://tide.example/", {"X-Robots-Tag": header}, head, raw, TEXT, [], problems, unknown, {}, True)
            self.assertEqual(found, "problem" if any("noindex" in row[2] for row in problems) else "unknown" if any("noindex: not sure" in line for line in unknown) else "")

    def test_blocked_crawlers(self):
        with mock.patch.object(Handler, "robots", "User-agent: OAI-SearchBot\nDisallow: /\n\nUser-agent: GPTBot\nDisallow: /\n"):
            self.assertEqual(self.see("/")[1], [("seo", False, "robots.txt blocks: ChatGPT search.")])
        with mock.patch.object(Handler, "robots", "User-agent: *\nDisallow: /\n"):
            self.assertIn(("seo", True, "robots.txt blocks Google from this page."), self.see("/")[1])

    def test_sitemap_and_structured_data(self):
        with mock.patch.object(Handler, "sitemap", "<html>not found</html>"):
            self.assertEqual(self.see("/")[1], [("seo", False, "No sitemap was found.")])
        self.assertEqual(self.see("/badjson")[1], [("seo", False, "The page's structured data (JSON-LD) is broken.")])

    def test_a_page_that_cannot_be_opened_is_unknown_and_not_judged(self):
        for path in ("/down",):
            facts, problems, unknown = self.see(path)
            self.assertEqual((facts, problems), ("", []))
            self.assertIn("500", unknown)
        facts, problems, unknown = look.look_at_page("http://127.0.0.1:1/")
        self.assertEqual((facts, problems), ([], []))
        self.assertIn("nothing answered", "\n".join(unknown))

    def test_a_blocked_check_is_not_a_finding(self):
        with mock.patch.object(Handler, "blocked", ("/robots.txt", "/sitemap.xml")):
            facts, problems, unknown = self.see("/")
        self.assertEqual(problems, [])
        self.assertNotIn("crawlers", facts)
        self.assertIn("robots.txt", unknown)
        self.assertIn("sitemap", unknown)

    def test_a_page_that_opens_only_in_a_browser(self):
        with mock.patch.object(Handler, "blocked", ("/",)), mock.patch.object(browser, "visit", return_value=(200, GOOD)):
            facts, problems, _ = self.see("/")
        self.assertIn("title: Tidepay", facts)
        self.assertEqual(problems, [])

    def test_a_missing_page_is_urgent(self):
        self.assertEqual(self.see("/nope")[1][0][:2], ("page", True))


class BrowserTest(Base):
    def setUp(self):
        super().setUp()
        try:
            browser.find()
        except browser.NoBrowser:
            self.skipTest("no browser on this computer")

    def test_a_page_made_by_scripts_is_read(self):
        with mock.patch.object(look, "is_local", return_value=False):
            facts, problems, _ = look.look_at_page(self.base + "/shell")
        self.assertIn("main headline: Made by script", facts)
        self.assertTrue(any("only after scripts run" in text for _, _, text in problems))

    def test_hidden_text_is_not_read(self):
        page = GOOD.replace("<h1>", "<p style='display:none'>Rated 4.9 stars</p><h1>")
        with mock.patch.dict(sys.modules[__name__].__dict__, {"BARE": page}):
            _, problems, _ = look.look_at_page(self.base + "/bare")
        self.assertNotIn("proof", [command for command, _, _ in problems])

    def test_analytics_is_found_in_the_requests(self):
        facts, _, _ = look.look_at_page(self.base + "/")
        self.assertTrue(any("PostHog" in fact for fact in facts))


KINDS = {
    "shop": '<h1>Fresh coffee</h1>{t}<a href="/app">Get the app</a><a href="/cart">Cart</a><a href="/beans">Buy now</a><p>$9</p>',
    "app": '<h1>Habits</h1>{t}<a href="#x">Get the app</a><a href="https://play.google.com/store/apps/details?id=com.a.b">Google Play</a><p>4.9 stars from happy people</p>',
    "local": '<h1>Book cafe</h1>{t}<a href="https://maps.google.com/?q=x">Get directions</a><p>Open daily</p><p>Poetry, 3 March 2020</p><a href="/r">Reserve a table</a>',
    "devtool": '<h1>Jobs for developers</h1>{t}<a href="https://github.com/a/b">GitHub</a><a href="/docs/start">Docs</a><button>Start building now</button>',
    "software": '<h1>Trading</h1>{t}<a href="/contest">Paper trading competition is live, join now</a><a href="/app">Trade now</a>',
}


class SiteTest(Offline):
    """Each of these fooled an earlier version on a real site."""

    def page(self, body, kind=""):
        notes = {}
        with mock.patch.dict(sys.modules[__name__].__dict__, {"BARE": f"<html><head><title>T</title></head><body>{body.replace('{t}', TEXT)}</body></html>"}), \
                mock.patch.object(check, "check_link", return_value=(check.OK, "")), mock.patch.object(look, "store_ratings", return_value=self.stores):
            facts, problems, unknown = look.look_at_page(self.base + "/bare", notes, kind)
        return "\n".join(facts), problems, "\n".join(unknown), notes

    stores = []

    def test_the_kind_of_business_and_its_main_button(self):
        buttons = {"shop": "Buy now", "app": "Google Play", "local": "Reserve a table", "devtool": "Start building now", "software": "Trade now"}
        for kind, body in KINDS.items():
            facts, _, _, notes = self.page(body)
            self.assertEqual(notes["kind"], kind)
            self.assertIn(f'main button: "{buttons[kind]}"', facts, kind)
        self.assertIn("you said so", self.page(KINDS["shop"], "local")[0])
        self.assertEqual(self.page(KINDS["app"] + '<a href="/signup">Sign up</a>')[3]["kind"], "software")

    def test_a_rating_is_compared_with_the_store(self):
        self.stores = [("Google Play", 4.5, 957)]
        self.assertIn(("proof", False, "A rating on the page does not match: the page says 4.9, but Google Play shows 4.5 from 957 ratings."), self.page(KINDS["app"])[1])
        self.stores = [("Google Play", 4.9, 957)]
        self.assertFalse([text for command, _, text in self.page(KINDS["app"])[1] if command == "proof"])

    def test_a_venue_with_only_old_dates(self):
        self.assertIn(("page", False, "Every date on the page has passed. The newest is 2020-03-03."), self.page(KINDS["local"])[1])

    def test_ordinary_words_and_customers_words_are_not_claims(self):
        body = "<h1>Hi</h1>{t}<p>Join us on 9th July</p><p>This is the best way to start.</p><p>\u201cThe only app I use, 10x better\u201d</p><p>It is the first step.</p><p>The fastest browser on Mac.</p>"
        self.assertEqual([text for _, _, text in self.page(body)[1] if "claims" in text], ['The page makes claims that need a source: "The fastest browser on Mac."'])

    def test_free_counts_as_a_price(self):
        for words in ("Free on the App Store", "Free to download", "Free \u00b7 iPhone", '<script type="application/ld+json">{"@type": "Offer", "price": "0"}</script>'):
            self.assertNotIn("pricing", [command for command, _, _ in self.page("<h1>Hi</h1>{t}<p>" + words + "</p>")[1]], words)

    def test_analytics_in_a_script_file_or_only_in_the_privacy_policy(self):
        get = look.get
        with mock.patch.object(look, "get", side_effect=lambda url: (200, {}, "posthog.init(1)") if url.endswith("main.js") else get(url)):
            self.assertIn("in the site's scripts: PostHog", self.page('<h1>Hi</h1>{t}<script src="/main.js"></script>')[0])
        with mock.patch.object(look, "get", side_effect=lambda url: (200, {}, "<p>We use PostHog.</p>") if url.endswith("privacy") else get(url)):
            facts, problems, _, _ = self.page('<h1>Hi</h1>{t}<a href="/privacy">Privacy</a>')
        self.assertIn("the privacy policy names PostHog", facts)
        self.assertNotIn("track", [command for command, _, _ in problems])

    def test_start_button_that_goes_to_the_login(self):
        links = '<a href="https://app.a.example/">Login</a><a href="https://app.a.example/sign-up">Sign up</a>'
        text = [text for _, _, text in self.page("<h1>Hi</h1>{t}" + links + '<a href="https://app.a.example">Get started</a>' * 2)[1]]
        self.assertTrue(any('goes to the same address as "Login"' in line for line in text), text)

    def test_success_for_a_download_is_a_download(self):
        self.assertIn("so success means downloads", self.page('<h1>Hi</h1>{t}<a href="/d">Download</a>')[0])

    def test_tools_that_were_missed_before(self):
        for code, name in (('<iframe src="https://www.googletagmanager.com/ns.html?id=GTM-ABC123"></iframe>', "Google Tag Manager"), ('<script src="https://static.klaviyo.com/x.js"></script>', "Klaviyo")):
            self.assertIn(name, self.page("<h1>Hi</h1>{t}" + code)[0])

    def test_a_tool_on_the_price_page_only(self):
        get = look.get
        with mock.patch.object(look, "get", side_effect=lambda url: (200, {}, '<script src="/_vercel/insights/script.js"></script>') if url.endswith("/pricing") else get(url)):
            self.assertIn("analytics on /pricing, but not seen on this page: Vercel Analytics", self.page('<h1>Hi</h1>{t}<a href="/pricing">Pricing</a>')[0])

    def test_a_robot_check_is_not_the_page(self):
        facts, problems, unknown, _ = self.page("<h1>Client Challenge</h1><p>JavaScript is disabled in your browser. Please enable it to go on.</p>")
        self.assertEqual((facts, problems), ("", []))
        self.assertIn("robot check", unknown)

    def test_a_headline_drawn_twice_is_one_headline(self):
        self.assertIn("main headline: Canvas browser\n", self.page("<h1><span>Canvas browser </span><span>Canvas browser</span><script>var a</script></h1>{t}")[0])

    def test_the_sitemap_is_kept(self):
        with mock.patch.object(Handler, "sitemap", "<urlset><url><loc>https://a.example/features/multicurrency</loc></url></urlset>"):
            self.assertEqual(self.page("<h1>Hi</h1>{t}")[3]["pages"], ["https://a.example/features/multicurrency"])


class FolderTest(Base):
    def test_a_folder_without_a_project_is_left_alone(self):
        Path("photo.txt").write_text("private")
        Path(".git").mkdir()
        self.assertEqual(look.look_at_folder(), ([], ""))

    def test_a_project(self):
        Path("package.json").write_text(json.dumps({"homepage": "https://tidepay.example", "dependencies": {"posthog-js": "1"}}))
        Path("README.md").write_text("hi")
        Path("src").mkdir()
        Path("src/auth.ts").write_text('posthog.capture("signup_completed")')
        Path("node_modules/x").mkdir(parents=True)
        Path("node_modules/x/a.js").write_text("mixpanel")
        facts, address = look.look_at_folder()
        text = "\n".join(facts)
        self.assertEqual(address, "https://tidepay.example")
        self.assertIn("analytics in the code: PostHog", text)
        self.assertNotIn("Mixpanel", text)
        self.assertIn("src/auth.ts", text)

    def test_damaged_package_file(self):
        Path("package.json").write_text("[1")
        self.assertEqual(look.look_at_folder()[1], "")


class LookTest(Base):
    def test_look_keeps_the_text_and_the_users_answer(self):
        with mock.patch.object(browser, "visit", side_effect=browser.NoBrowser("none")):
            self.run_it("look", self.base + "/bare", "--kind", "local")
            self.assertIn("you said so", self.run_it("look"))
        self.assertIn("Tidepay reminds", Path(".market/site/page.txt").read_text())

    def test_quotes_in_the_data_of_a_page(self):
        page = f"<h1>App</h1>{TEXT}<script>var r = ['It\\u2019s \\\"great\\\" for mornings']</script>"
        with mock.patch.object(browser, "visit", side_effect=browser.NoBrowser("none")), mock.patch.dict(sys.modules[__name__].__dict__, {"BARE": page}):
            self.run_it("quote", "--text", 'It\u2019s "great" for mornings', "--source", self.base + "/bare")
            self.assertIn("in the page's data", self.run_it("quotes"))
            self.assertIn("--link", self.run_it("quote", "--text", "never said this", "--source", self.base + "/bare", code=1))

    def test_two_apps_in_one_store_are_two_rivals(self):
        store = "https://play.google.com/store/apps/details?"
        self.assertNotEqual(mkt.rival_folder(store + "id=com.a"), mkt.rival_folder(store + "id=com.b"))
        self.assertEqual(mkt.rival_folder(store + "id=com.a&hl=en&utm_source=x"), mkt.rival_folder(store + "id=com.a"))

    def test_an_address_without_http(self):
        with mock.patch.object(browser, "visit", side_effect=browser.NoBrowser("none")):
            self.assertIn("seen     page opens: http://127.0.0.1", self.run_it("look", self.base.replace("http://", "")))

    def test_quote_keeps_the_link_of_a_saved_copy(self):
        Path("copy.txt").write_text("it was slow")
        self.run_it("quote", "--text", "it was slow", "--source", "copy.txt", "--link", "https://forum.test/1")
        self.assertIn("https://forum.test/1 (checked in a copy: copy.txt, not on the site)", self.run_it("quotes"))

    def test_a_sub_page_does_not_replace_the_product(self):
        self.run_it("look", self.base + "/")
        self.run_it("look", self.base + "/claims")
        self.assertIn(f"Product: {self.base}/,", self.run_it("status"))
        self.assertIn("Trusted by", Path(".market/site/claims.txt").read_text())

    def test_look_uses_the_address_again_and_names_no_next_step(self):
        self.run_it("look", self.base + "/")
        text = self.run_it("look")
        self.assertIn("title: Tidepay", text)
        self.assertNotIn("NEXT", text)
        self.assertNotIn("you said so", text)
        self.run_it("look", self.base + "/bare")
        self.assertNotIn("you said so", self.run_it("look", self.base + "/"))


if __name__ == "__main__":
    unittest.main()
