"""Looks at a live page and the project folder, and says what is there. Standard library only.

It reports facts. It never guesses: something it could not open is listed as not checked.
"""
import datetime
import html
import json
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path

import browser
import check

TRACKERS = {
    "Databuddy": r"databuddy", "Klaviyo": r"klaviyo\.com", "Elevar": r"elevar", "Shopify analytics": r"cdn\.shopify\.com|/cdn/shop/|ShopifyAnalytics",
    "TikTok pixel": r"analytics\.tiktok\.com", "Hotjar": r"hotjar\.com", "Triple Whale": r"triplewhale",
    "PostHog": r"posthog\.(com|init|capture)|posthog-(js|node)", "Google Analytics": r"google-analytics\.com|gtag/js|googletagmanager\.com/gtag",
    "Google Tag Manager": r"googletagmanager\.com/(gtm|ns)|\bGTM-[A-Z0-9]{5,}", "Plausible": r"plausible\.io|plausible\.js", "Umami": r"umami\.(is|dev|track)|data-website-id|@umami/",
    "Fathom": r"usefathom\.com", "Mixpanel": r"mixpanel\.(com|init|track)|mixpanel-browser|cdn\.mxpnl", "Amplitude": r"amplitude\.com|@amplitude/", "Segment": r"segment\.(com|io)/|@segment/",
    "Vercel Analytics": r"_vercel/insights|vercel/analytics|_vercel/speed-insights", "Cloudflare": r"cloudflareinsights\.com",
    "Microsoft Clarity": r"clarity\.ms", "Meta pixel": r"connect\.facebook\.net/.*fbevents|fbq\(", "Simple Analytics": r"simpleanalytics(cdn)?\.com",
}
# Crawlers that decide if a page can appear in search or in an AI answer. Names checked in December 2026.
SEARCH_BOTS = {"Googlebot": "Google", "Bingbot": "Bing", "OAI-SearchBot": "ChatGPT search",
               "Claude-SearchBot": "Claude search", "PerplexityBot": "Perplexity"}
# What a business calls the thing that it wants visitors to do.
GOALS = {"shop": "orders", "app": "installs", "local": "bookings", "devtool": "signups", "software": "signups"}
KIND_NAMES = {"shop": "an online shop", "app": "a phone app", "local": "a place people visit", "devtool": "a tool for developers", "software": "software or an online service"}
STORES = re.compile(r"https?://(?:apps\.apple\.com/[^\s\"'<>\\]*id\d+|play\.google\.com/store/apps/details\?id=[\w.]+)", re.I)
# The words on a main button, best first, for each kind of business.
START = r"sign ?up|get started|start( (for )?(free|now|trial|your|trading|building|today|a|my).*| here)?$|try .{0,30}(free|now|it)|free trial|create (an |your |my )?account|open (an |your )?account|join( now| free| the (waitlist|waiting list|beta))|get early access|early access|request (access|an invite)|waitlist|(launch|open) (the )?app$|^[a-z]+ (now|today)$"
BUTTONS = {
    "shop": [r"^(buy|shop|order)( now| all| the .{0,25}| .{0,20})?( \+)?$|add to (cart|bag|basket)", r"^(view|see|explore) .{0,20}(products|collection|menu|range)|subscribe (and|&) save"],
    "app": [r"app store|google play|get (it on|the app)|download|install", START],
    "local": [r"^(book (now|online|here|a|an|your|tickets?|the)\b|reserve|order|register|rsvp|buy tickets?|get tickets?|plan (your|a) visit).{0,25}$", r"^events$|directions|visit us|find us|contact us|call us|whatsapp|see events|upcoming events"],
    "devtool": [START, r"^(download|install)\b.{0,25}$|read the docs|book a (demo|call)|talk to (us|sales)"],
    "software": [r"^download\b.{0,25}$|^install\b.{0,25}$|" + START, r"^(buy|get) .{0,20}$|book a (demo|call)|talk to (us|sales)|subscribe"],
}
NOT_MAIN = re.compile(r"competition|contest|giveaway|webinar|newsletter|privacy|cookie|terms|log ?in|sign ?in|blog|read more|learn more|event:|%|\boff\b", re.I)
SIGNUP_LINK = re.compile(r"/(sign-?up|register|join|waitlist|start|download|install|get-started|onboarding)\b", re.I)
PRICE = re.compile(r"[$€£₹¥]\s?\d|\bRs\.?\s?\d|\d\s?(USD|EUR|INR|GBP)\b|\b(free (forever|plan|tier|to (use|download|start|try)|on (the )?(app store|google play|ios|android|iphone)|and open|download)"
                   r"|(100%|completely|always|totally) free|open[- ]source|for free)\b|\bfree\s?[·•|]", re.I)
# Claims a reader can check, strongest first. A rating can be compared with a public page, so it comes before the rest.
RATING = re.compile(r"\b[0-5][.,]\d\+?\s*(★|⭐|stars?\b|/\s?5|out of 5|rating|rated|on (the )?(app store|google play|trustpilot|g2))"
                    r"|\b(rated|rating( of)?|stars?:?)\s*[0-5][.,]\d\b|[★⭐]\s*[0-5][.,]\d|\b\d[\d,.]*\s?[km]?\+?\s+(\S+ )?(reviews|ratings)\b", re.I)
NUMBER_CLAIM = re.compile(r"\d[\d,.]*\s?(k|m|million|lakh|crore)?\+?\s+(happy |active |paying |satisfied |monthly |daily |registered )?(users|customers|teams|companies|businesses|founders|freelancers|developers|people|subscribers|downloads|members|clients)\b"
                          r"|\b(trusted|used|loved|chosen) by\b(?! (anyone|everyone who|default|the way))|\d+(\.\d+)?[x%] (faster|more|less|cheaper|better|fewer)\b", re.I)
BEST_CLAIM = re.compile(r"(^|\W)#1\b|\bnumber one\b|\b(the|world['’]s|india['’]s|america['’]s) (only|fastest|cheapest|largest|biggest|leading|most (popular|trusted|loved|advanced|accurate|secure))\s+[a-z]{3,}"
                        r"|\b(the|world['’]s|india['’]s) (best|first)\s+(?!(of|time|times|way|ways|step|steps|day|days|thing|things|month|months|year|years|week|place|part|one|two|three|few|\d|to|and|is|are|for|in|on|from|possible|version|page|row|line|run|launch)\b)[a-z-]+ ?[a-z-]* ?(app|tool|platform|software|browser|service|company|brand|shop|store|coffee|product|marketplace|exchange|tracker|agent|system|solution)s?\b", re.I)
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DATES = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+(20\d\d)\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d\d)\b", re.I)
SKIP = {"node_modules", ".git", ".next", "dist", "build", "out", "vendor", ".venv", "venv", "__pycache__", ".market", "coverage"}
CODE = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro", ".html", ".py", ".rb", ".php", ".go", ".mdx"}
SIGNUP_EVENT = re.compile(r"(capture|track|logEvent|gtag|plausible|umami\.track|trackEvent)\s*\([^)\n]{0,80}(sign[ _-]?up|register|account[ _-]?created|waitlist|install)", re.I)


class Head(HTMLParser):
    """Collects the parts of a page that search engines and link previews use.

    Title, description, robots and canonical count only in the page's own head, as in a browser.
    """

    HEAD = {"html", "head", "title", "meta", "link", "script", "style", "base", "noscript", "template"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.h1, self.data = {}, [], [], []
        self.title = self.canonical = self.lang = ""
        self.email_field = self.waitlist = False
        self.buttons, self.scripts, self.types = [], [], set()
        self.open, self.svg, self.quiet = [], 0, 0
        self.in_head, self.noscript, self.late = True, 0, set()  # late: named in the body, where scripts may still move it from

    def feed(self, data):
        super().feed(check.own(data))

    def handle_starttag(self, tag, attrs):
        attrs = {name: value or "" for name, value in attrs}
        if tag == "noscript":
            self.noscript += 1
        elif tag not in self.HEAD and not self.noscript and not self.quiet:
            self.in_head = False
        mine = self.in_head and not self.noscript and not self.quiet
        if tag == "svg":
            self.svg += 1
        elif tag in ("script", "style", "template"):
            self.quiet += 1
        elif tag == "html":
            self.lang = self.lang or attrs.get("lang", "")
        elif tag == "meta":
            name = (attrs.get("name") or attrs.get("property") or "").lower()
            if name and not mine:
                self.late.add(name)
            elif name:
                self.meta.setdefault(name, attrs.get("content", "").strip())
        elif tag == "link" and "canonical" in attrs.get("rel", "").lower():
            if mine:
                self.canonical = self.canonical or attrs.get("href", "")
        elif tag == "input" and attrs.get("type", "").lower() == "email":
            self.email_field = True
        if attrs.get("itemtype"):
            self.types.add(attrs["itemtype"].rsplit("/", 1)[-1])
        if tag == "script" and attrs.get("src"):
            self.scripts.append(attrs["src"])
        if tag == "button" or attrs.get("role") == "button" and tag != "a":
            self.open.append([tag, "", attrs.get("aria-label", "")])
        if tag == "a" and attrs.get("href"):
            self.open.append(["a", attrs["href"].strip(), attrs.get("aria-label", "")])
        elif tag in ("title", "h1") and not self.svg:  # an svg icon can hold its own <title>
            if tag == "h1" or mine:
                self.open.append([tag, "", ""])
            elif not self.quiet:
                self.late.add(tag)
        elif tag == "script" and attrs.get("type", "").lower() == "application/ld+json":
            self.open.append(["script", "", ""])

    def handle_data(self, data):
        for item in self.open:
            if not self.quiet or item[0] == "script":
                item[2] += data

    def handle_endtag(self, tag):
        if tag == "noscript":
            self.noscript = max(0, self.noscript - 1)
        elif tag == "head" and not self.quiet:
            self.in_head = False
        if tag == "svg":
            self.svg = max(0, self.svg - 1)
        elif tag in ("script", "style", "template"):
            self.quiet = max(0, self.quiet - 1)
        for index in range(len(self.open) - 1, -1, -1):
            if self.open[index][0] == tag:
                _, href, text = self.open.pop(index)
                text = re.sub(r"\s+", " ", text).strip()
                if tag == "a":
                    self.links.append((href, text))
                elif tag == "h1":
                    self.h1.append(once(text))
                elif tag == "script":
                    self.data.append(text)
                elif tag != "title":
                    self.buttons.append(text)
                elif not self.title:
                    self.title = text
                break


def once(text):
    """A headline drawn twice for an effect is one headline."""
    parts = text.split()
    half = len(parts) // 2
    return " ".join(parts[:half]) if half and parts[:half] == parts[half:] else " ".join(parts)


def get(url):
    """Return (status, headers, text). Status 0 means that nothing answered."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; mktstack-check)", "Accept": "*/*"})
    try:
        with check.open_url(request) as reply:
            return reply.status, reply.headers, reply.read(check.MAX_BYTES).decode(reply.headers.get_content_charset() or "utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.headers, ""
    except (OSError, ValueError, LookupError):
        return 0, {}, ""


def words(page_html):
    page = check.Page()
    page.feed(page_html)
    return page.text()


def is_local(url):
    host = urllib.parse.urlsplit(url).hostname or ""
    return host in ("localhost", "127.0.0.1", "::1") or host.endswith((".local", ".test", ".localhost"))


def look_at_page(url, notes=None, kind=""):
    """Return (facts, problems, unknown). A problem is (command, urgent, text).

    A dict passed as notes is filled with kind, goal, text and pages. kind is the person's own answer, and wins over a guess.
    """
    notes = {} if notes is None else notes
    facts, problems, unknown = [], [], []
    status, headers, raw = get(url)
    requests, shown, parts = [], "", {}
    try:
        opened, shown = browser.visit(url, seen=requests, parts=parts)
        status = opened or status
    except browser.NoBrowser as err:
        unknown.append(f"how the page looks after its scripts run: {err}")
    except (OSError, ValueError, KeyError, StopIteration) as err:
        unknown.append(f"the page in a browser: {err}")
    if status in (404, 410):
        return facts, [("page", True, f"{url} answers {status}. There is no page there.")], unknown
    if shown and is_wall(words(shown)):
        shown, parts = "", {}
        status = status if raw and not is_wall(words(raw)) else 403
    body = shown if shown and status < 400 else raw
    if status == 0 or status >= 400 or not body.strip() or is_wall(words(body)):
        unknown.append(f"{url}: " + ("nothing answered" if status == 0 else "it showed a robot check in place of the page" if is_wall(words(body or raw)) or status == 403
                                     else f"it answered {status}" if status >= 400 else "the page is empty")
                       + ("" if status == 0 else ". If you can open it, its text can be saved and read from a file"))
        return facts, problems, unknown
    head = Head()
    head.feed(body)
    text = parts.get("text") or words(body)
    records = structured(head)
    kind, reason = (kind, "you said so") if kind else find_kind(url, head, text, body, records)
    notes.update(kind=kind, goal=GOALS[kind], text=text, title=head.title)
    facts.append(f"page opens: {url}")
    facts.append(f"kind of business: {KIND_NAMES[kind]} ({reason}), so success means {GOALS[kind]}")
    facts.append(f"title: {head.title or 'none'}")
    headlines = [once(line) for line in parts.get("h1") or []] or list(filter(None, head.h1))
    facts.append(f"main headline: {' / '.join(dict.fromkeys(headlines)) or 'none'}")

    pressed = find_main_button(url, kind, head, parts, facts, problems, unknown)
    if kind in ("software", "devtool") and any(re.search(r'main button: "(download|install)', fact, re.I) for fact in facts):
        notes["goal"] = "downloads"
        facts[:] = [fact.replace("so success means signups", "so success means downloads") for fact in facts]
    gaps = check.NEEDS.findall(text)
    if gaps:
        problems.append(("page", True, "The page still shows unfinished text: " + ", ".join(dict.fromkeys(gaps))))
    check_claims(text, parts.get("said"), records, sorted(set(STORES.findall(html.unescape(body)))), facts, problems, unknown)
    find_trackers(url, body, requests, head, facts, unknown, notes["goal"])
    if PRICE.search(text) or any(price_in(record) for record in records) or any(re.search(r"pric|plans", href + label, re.I) for href, label in head.links):
        facts.append("price: mentioned on the page or linked")
    else:
        problems.append(("pricing", False, "The page does not mention a price or that it is free."))
    if kind == "local":
        check_dates(text, facts, problems)
    names = sorted(types_of(records) & {"Organization", "WebSite", "SoftwareApplication", "MobileApplication", "WebApplication", "Product", "FAQPage", "LocalBusiness", "Article", "VideoObject", "Offer"})
    facts.append("structured data: " + (", ".join(names) if names else "none seen on this page"))
    check_search(url, headers, head, raw, text, facts, problems, unknown, notes, bool(headlines))
    broken = broken_links(url, head, pressed)
    if broken:
        problems.append(("proof", False, "Broken links on the page: " + ", ".join(broken[:5])))
    return facts, problems, unknown


def is_wall(text):
    return len(text.split()) < 150 and bool(check.ROBOT_WALL.search(text))


def structured(head):
    """Every record in the page's structured data (JSON-LD), as one flat list."""
    found, stack = [], []
    for block in head.data:
        try:
            stack.append(json.loads(block))
        except ValueError:
            continue
    while stack and len(found) < 2000:
        item = stack.pop()
        if isinstance(item, dict):
            found.append(item)
            stack += item.values()
        elif isinstance(item, list):
            stack += item
    return found


def types_of(records):
    names = set()
    for record in records:
        kinds = record.get("@type", "")
        names |= set(map(str, kinds if isinstance(kinds, list) else [kinds]))
    return names - {""}


def price_in(record):
    return any(str(record.get(name, "")).strip() not in ("", "None") for name in ("price", "lowPrice"))


def find_kind(url, head, text, body, records):
    """Return (kind, reason). A guess from what is on the page. The person can correct it with --kind."""
    types = types_of(records) | head.types
    links = " ".join(href for href, _ in head.links)
    count = lambda pattern, where: len(re.findall(pattern, where, re.I))
    first = " ".join([head.title, head.meta.get("description", ""), " ".join(head.h1)])
    if count(r"/(cart|basket|checkout)\b", links) or count(r"add to (cart|bag|basket)", text) or re.search(r"cdn\.shopify\.com|/cdn/shop/|woocommerce", body, re.I):
        return "shop", "it has a cart"
    places = types & {"LocalBusiness", "Restaurant", "CafeOrCoffeeShop", "Store", "BookStore", "Hotel", "Dentist", "HealthClub", "BeautySalon", "FoodEstablishment", "EventVenue", "MedicalClinic"}
    maps = count(r"google\.[a-z.]+/maps|maps\.google|goo\.gl/maps|maps\.app\.goo\.gl", body)
    hours = count(r"opening hours|open (daily|today|every day)|visit us|get directions|\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\s?[-–to]+\s?(mon|tue|wed|thu|fri|sat|sun)", text)
    if places or maps and (hours or len(DATES.findall(text)) >= 2):
        return "local", "it is marked as a place" if places else "it shows a map with opening hours or event dates"
    # A web product can have an app too. Then its own signup page is the main way in.
    joins = any(SIGNUP_LINK.search(urllib.parse.urlsplit(href).path) and not STORES.search(href) for href, _ in head.links)
    if types & {"MobileApplication"} or STORES.search(html.unescape(body)) and not joins:
        return "app", "it links to an app store"
    told = bool(re.search(r"\b(SDKs?|APIs?|CLI|developers?|engineers?|TypeScript|Python)\b", first, re.I))  # many products have docs, so the page itself must say it
    signs = sum([bool(re.search(r"github\.com/[\w-]+/[\w.-]+", links)), bool(re.search(r"(^|[/.])docs\b", links)),
                 bool(re.search(r"\b(npm|npx|pip|brew|cargo|curl) (install|add|create|-)", text))])
    if told and signs:
        return "devtool", "it has docs, code or an API"
    return "software", "no cart, no map and not only an app store"


def find_main_button(url, kind, head, parts, facts, problems, unknown):
    """Report the button that matters most for this kind of business. Return its address so that it is not reported twice."""
    press = parts.get("press")
    if not press:
        press = [{"label": label, "href": href, "top": place, "area": 1} for place, (href, label) in enumerate(head.links)]
        press += [{"label": label, "href": "", "top": place, "area": 1} for place, label in enumerate(head.buttons)]
    home, best = urllib.parse.urlsplit(url), []
    for item in press:
        label, href = re.sub(r"[\s\ue000-\uf8ff]+", " ", item["label"]).strip(), item["href"]  # icon fonts use private letters
        if kind == "app" and STORES.search(href):
            best.append(((0, 0, 0, item["top"]), label or "app store", href))
            continue
        if not label or len(label) > 45 or NOT_MAIN.search(label):
            continue
        rank = next((place for place, pattern in enumerate(BUTTONS[kind], start=1) if re.search(pattern, label, re.I)), 0)
        if rank:
            times = sum(other["label"].strip().lower() == item["label"].strip().lower() for other in press)
            best.append(((rank, -min(times, 3), 0 if item["area"] >= 2500 or item["area"] == 1 else 1, item["top"]), label, href))
    if not best:
        linked = [(href, label) for href, label in head.links if SIGNUP_LINK.search(urllib.parse.urlsplit(href).path)
                  and urllib.parse.urlsplit(href).netloc in ("", home.netloc) and not NOT_MAIN.search(label) and len(label) <= 45]
        best = [((9,), label, href) for href, label in linked[:1]]
    if head.email_field and not (best and best[0][2]):
        facts.append("main action: an email field on the page")
    if not best:
        if not head.email_field:
            unknown.append(f"the main button: none was recognised for {KIND_NAMES[kind]}. Look at the page and find it")
        return ""
    _, label, href = min(best, key=lambda item: item[0])
    others = [other for other in dict.fromkeys(name for _, name, _ in sorted(best, key=lambda item: item[0])) if other != label]
    if others:
        facts.append("other buttons like it: " + ", ".join(f'"{other}"' for other in others[:3]))
    if not href or href.startswith(("#", "javascript:")):
        facts.append(f'main button: "{label}" ' + ("goes to a part of the same page" if len(href) > 1 and href.startswith("#") else "is a button without a link. Press it to see what happens"))
        return href
    if href.startswith(("mailto:", "tel:")):
        facts.append(f'main button: "{label}" opens {href.split(":")[0]}')
        return href
    full = lambda link: urllib.parse.urljoin(url, link).rstrip("/")
    login = [name for link, name in head.links if re.fullmatch(r"(log|sign) ?in", name.strip(), re.I) and full(link) == full(href)]
    joins = [link for link, name in head.links if re.search(r"^sign ?up|create (an )?account", name.strip(), re.I) and full(link) != full(href)]
    if login and joins:
        problems.append(("signup", False, f'The main button "{label}" goes to the same address as "{login[0]}", and "Sign up" goes to {joins[0]}. Press it as a new visitor.'))
    outcome, why = check.check_link(href, url, set(), {})
    if outcome == check.BAD:
        problems.append(("signup", True, f'The main button "{label or href}" is broken: {why}.'))
    elif outcome != check.OK:
        unknown.append(f'the main button "{label or href}": {why}')
    elif kind in ("shop", "app"):
        facts.append(f'main button: "{label or href}" opens')
    else:
        look_at_signup(urllib.parse.urljoin(url, href), label or href, facts, problems, unknown)
    return href


def check_claims(text, said, records, stores, facts, problems, unknown):
    """List claims with their whole sentence. A customer's own words are not the site's claim."""
    said = " ".join(re.sub(r"\s+", " ", part) for part in said or [])
    ratings, others = [], []
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        if not line or line[0] in "“\"'‘" or len(line) > 25 and line in said and not RATING.search(line):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", line):
            sentence = sentence.replace('"', "'").strip()
            if len(sentence.split()) > 45:
                match = RATING.search(sentence) or NUMBER_CLAIM.search(sentence) or BEST_CLAIM.search(sentence)
                sentence = sentence[max(0, match.start() - 60):match.end() + 60].strip() if match else ""
            if RATING.search(sentence):
                ratings.append(sentence)
            elif NUMBER_CLAIM.search(sentence) or BEST_CLAIM.search(sentence):
                others.append(sentence)
    for record in records:
        value = record.get("ratingValue")
        if value and record.get("@type") == "AggregateRating":
            ratings.append(f"rating {float_or(value)} in the page's data for search engines")
    ratings, others = list(dict.fromkeys(ratings)), list(dict.fromkeys(others))
    shown = store_ratings(stores, facts, unknown) if stores else []
    own = {float_or(match) for line in ratings for match in re.findall(r"(?<![\d.])[0-5][.,]\d+", line)} - {None}
    wrong = [f"{name} shows {value} from {count or 'an unknown number of'} ratings" for name, value, count in shown if own and all(abs(value - mine) >= 0.1 for mine in own)]
    if wrong:
        problems.append(("proof", False, f"A rating on the page does not match: the page says {' and '.join(map(str, sorted(own)))}, but " + ", and ".join(wrong) + "."))
    elif ratings and not (shown and own):
        problems.append(("proof", False, "The page shows a rating or review count to check: " + "; ".join(f'"{line}"' for line in ratings[:4])))
    if others:
        problems.append(("proof", False, "The page makes claims that need a source: " + "; ".join(f'"{line}"' for line in others[:6])))


def float_or(value, default=None):
    try:
        return round(float(str(value).replace(",", ".")), 1)
    except ValueError:
        return default


def store_ratings(stores, facts, unknown):
    """Read the rating on the linked store pages: [(store, rating, count)]."""
    found = []
    for name, place in (("Google Play", "play.google.com"), ("The App Store", "apps.apple.com")):
        address = next((link for link in stores if place in link.lower()), None)
        if not address:
            continue
        status, _, page = get(address)
        head = Head()
        head.feed(page)
        value = count = None
        for record in structured(head):
            if record.get("ratingValue"):
                value, count = float_or(record["ratingValue"]), record.get("ratingCount") or record.get("reviewCount")
        if value is None:
            plain = re.sub(r"\s+", " ", words(page))
            match = re.search(r"([0-5][.,]\d)\s*(?:out of 5|•|★)", plain)
            total = re.search(r"([\d.,]+[KM]?) ratings\b", plain, re.I)
            value, count = float_or(match[1]) if match else None, total[1] if total else None
        if value:
            found.append((name, value, count))
            facts.append(f"{name} listing: {value} from {count or 'an unknown number of'} ratings ({address})")
        else:
            unknown.append(f"the rating on {name}: {address} " + ("showed none" if status == 200 else "did not open for this check"))
    return found


def check_dates(text, facts, problems):
    """A venue that shows only old dates looks closed."""
    found = []
    for day, month, year, month2, day2, year2 in DATES.findall(text):
        try:
            found.append(datetime.date(int(year or year2), MONTHS.index((month or month2)[:3].lower()) + 1, int(day or day2)))
        except ValueError:
            continue
    if not found:
        return
    coming = sorted(date for date in found if date >= datetime.date.today())
    if coming:
        facts.append(f"next date on the page: {coming[0].isoformat()} ({len(set(coming))} dates still to come)")
    else:
        problems.append(("page", False, f"Every date on the page has passed. The newest is {max(found).isoformat()}."))


def look_at_signup(address, label, facts, problems, unknown):
    """A page that opens is not yet a page where somebody can join."""
    status, headers, body = get(address)
    if status != 200 or not check.looks_like_html(body, str(headers.get("Content-Type") or "")):
        facts.append(f"main button: \"{label}\" opens")
    elif check.NEEDS.search(words(body)):
        problems.append(("signup", True, f"The signup page \"{label}\" is unfinished: {check.NEEDS.search(words(body)).group(0)}."))
    elif re.search(r"<(input|button|form|iframe|script)\b", body, re.I):
        facts.append(f"main button: \"{label}\" opens. Nobody has tried it")
    else:
        unknown.append(f"if anyone can join: \"{label}\" opens, but no form or button was seen there")


def find_trackers(url, body, requests, head, facts, unknown, goal):
    """Look for analytics in the page, its requests, its script files and, last, its privacy policy."""
    named = lambda code: [name for name, pattern in TRACKERS.items() if re.search(pattern, code, re.I)]
    found, where = named(body + "\n".join(requests)), "on the page"
    if not found:
        scripts = dict.fromkeys(urllib.parse.urljoin(url, link) for link in head.scripts + [link for link in requests if re.search(r"\.m?js(\?|$)", link)])
        for address in list(scripts)[:12]:
            found = named(get(address)[2])
            if found:
                where = "in the site's scripts"
                break
    if found:
        facts.append(f"analytics {where}: " + ", ".join(found) + f". This does not show that {goal} are counted")
        return
    # A site can load its tools on some pages only, so look at the price page and one more.
    home = urllib.parse.urlsplit(url)
    near = dict.fromkeys(urllib.parse.urljoin(url, href).split("#")[0] for href, label in head.links if re.search(r"pric|plans|docs|sign-?up|register|products/", href, re.I))
    for address in [link for link in near if urllib.parse.urlsplit(link).netloc == home.netloc and link.rstrip("/") != url.rstrip("/")][:3]:
        found = named(get(address)[2])
        if found:
            facts.append(f"analytics on {urllib.parse.urlsplit(address).path}, but not seen on this page: " + ", ".join(found) + f". Check that {goal} are counted from the first visit")
            return
    policy = next((href for href, label in head.links if re.search(r"privacy", href + label, re.I)), None)
    if policy:
        text = words(get(urllib.parse.urljoin(url, policy))[2])
        said = [name for name in TRACKERS if name not in ("Segment", "Cloudflare") and re.search(rf"\b{re.escape(name)}\b", text)]
        if said:
            facts.append("analytics: none seen on the page, but the privacy policy names " + ", ".join(said) + f". Check that it runs and counts {goal}")
            return
    unknown.append(f"analytics: this check recognised none. Many tools load later or have other names, so do not tell the user that {goal} are not counted. Ask")


def robots_of(head):
    return head.meta.get("robots", ""), head.meta.get("googlebot", "")


def may_list(*rules):
    """May search engines list the page? False for noindex, True where the page says so itself, None if it says nothing."""
    said = set(re.split(r"[\s,:]+", re.sub(r"max-image-preview:\s*none", "", ",".join(rules).lower())))
    return False if said & {"noindex", "none"} else True if said & {"index", "all"} else None


def check_search(url, headers, head, raw, text, facts, problems, unknown, notes, headline):
    if is_local(url):
        unknown.append("search checks: this page is only on your computer")
        return
    sent = Head()
    sent.feed(raw)
    listed = {"the X-Robots-Tag header": may_list(str(headers.get("X-Robots-Tag") or "")), "the server's HTML": may_list(*robots_of(sent)), "the page after its scripts run": may_list(*robots_of(head))}
    blocks = [place for place, answer in listed.items() if answer is False]
    server = [place for place in blocks if "scripts" not in place]
    against = [place for place, answer in listed.items() if answer is True] + (["the page after its scripts run"] if blocks == ["the server's HTML"] else [])
    if server and not against:
        problems.append(("seo", True, f"The server tells search engines not to list this page: noindex, in {' and in '.join(server)}. Search for the page before you report it. If it is shown, you are not sure: put it under 'Only you know'."))
    elif blocks:
        unknown.append(f"noindex: not sure. It stands in {' and in '.join(blocks)}, but not in {' and in '.join(against or ['what the server sends'])}. Put it under 'Only you know', not among the mistakes")
    root = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(url))
    status, _, robots = get(root + "/robots.txt")
    maps = []
    if status == 200 and "<html" not in robots[:300].lower():
        parser = urllib.robotparser.RobotFileParser()
        parser.parse(robots.splitlines())
        blocked = [bot for bot in SEARCH_BOTS if not parser.can_fetch(bot, url)]
        if "Googlebot" in blocked:
            problems.append(("seo", True, "robots.txt blocks Google from this page."))
        others = [SEARCH_BOTS[bot] for bot in blocked if bot != "Googlebot"]
        if others:
            problems.append(("seo", False, "robots.txt blocks: " + ", ".join(others) + "."))
        if not blocked:
            facts.append("search and AI search crawlers are allowed")
        maps = parser.site_maps() or []
    elif status in (200, 404, 410):
        facts.append("search and AI search crawlers are allowed (no robots.txt)")
    else:
        unknown.append("robots.txt: it did not open for this check")
    status, _, sitemap = get(maps[0] if maps else root + "/sitemap.xml")
    if status not in (200, 404, 410):
        unknown.append("the sitemap: it did not open for this check")
    elif not re.search(r"<(urlset|sitemapindex)", sitemap):
        problems.append(("seo", False, "No sitemap was found."))
    else:
        notes["pages"] = pages_in(sitemap)
        facts.append(f"the sitemap lists {len(notes['pages']):,} pages. Search .market/site/pages.txt before you suggest a new page")
    missing = [name for name, value in (("title", head.title), ("description", head.meta.get("description")),
                                        ("main headline (h1)", headline), ("preview picture (og:image)", head.meta.get("og:image"))) if not value]
    names = {"title": "title", "description": "description", "preview picture (og:image)": "og:image"}
    late = [name for name in missing if names.get(name) in head.late]
    if late:
        unknown.append(f"{', '.join(late)}: not sure. Found in the body and not in the head. Scripts may move it")
    missing = [name for name in missing if name not in late]
    if missing:
        problems.append(("seo", False, "The page has no " + ", ".join(missing) + "."))
    for block in head.data:
        try:
            json.loads(block)
        except ValueError:
            problems.append(("seo", False, "The page's structured data (JSON-LD) is broken."))
            break
    if raw.strip() and len(words(raw).split()) < 20 <= len(text.split()):
        problems.append(("seo", False, "The text appears only after scripts run. Some AI crawlers may see an empty page."))


def pages_in(sitemap):
    """The addresses in a sitemap. A sitemap of sitemaps is followed one level, up to 10 files."""
    places = [html.unescape(place.strip()) for place in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]]+)", sitemap)]
    if "<sitemapindex" not in sitemap:
        return places
    pages = []
    for place in places[:10]:
        pages += re.findall(r"<loc>\s*(?:<!\[CDATA\[)?([^<\]]+)", get(place)[2])
    return [html.unescape(page.strip()) for page in pages]


def broken_links(url, head, signup):
    host, cache, broken = urllib.parse.urlsplit(url).netloc, {}, []
    seen = set()
    for href, label in head.links:
        full = urllib.parse.urljoin(url, href).split("#")[0]
        if urllib.parse.urlsplit(full).netloc != host or full in seen or href.startswith("#") or href == signup:
            continue
        seen.add(full)
        if len(seen) > 15:
            break
        if check.check_link(href, url, set(), cache)[0] == check.BAD:
            broken.append(label or href)
    return broken


def look_at_folder(folder="."):
    """Return (facts, live address or ''). Reads only a project folder, not a home folder full of files."""
    root = Path(folder)
    marks = ("package.json", "pyproject.toml", "Cargo.toml", "go.mod", "index.html", "composer.json", "Gemfile")
    if not any((root / name).exists() for name in marks):
        return [], ""
    facts, address = ["the product's code is in this folder"], ""
    package = {}
    try:
        package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if isinstance(package, dict) and str(package.get("homepage", "")).startswith("https://"):
        address = package["homepage"]
    readme = next((path for path in sorted(root.iterdir()) if path.name.lower().startswith("readme")), None)
    facts.append(f"README: {readme.name}" if readme else "README: none")
    trackers, event, count = set(), "", 0
    for path in project_files(root):
        count += 1
        if count > 1500:
            break
        try:
            if path.stat().st_size > 400_000:
                continue
            code = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        trackers |= {name for name, pattern in TRACKERS.items() if re.search(pattern, code, re.I)}
        if not event and SIGNUP_EVENT.search(code):
            event = path.relative_to(root).as_posix()
    if trackers:
        facts.append("analytics in the code: " + ", ".join(sorted(trackers)))
    if event:
        facts.append(f"a signup event is sent in {event}")
    try:
        log = subprocess.run(["git", "log", "--since=14.days", "--oneline", "-100"], cwd=root, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=10)
        if log.returncode == 0:
            facts.append(f"commits in the last 14 days: {len(log.stdout.splitlines())}")
    except (OSError, subprocess.SubprocessError):
        pass
    return facts, address


def project_files(root):
    stack = [root]
    while stack:
        try:
            items = sorted(stack.pop().iterdir())
        except OSError:
            continue
        for path in items:
            if path.is_symlink():
                continue
            if path.is_dir():
                if path.name not in SKIP and not path.name.startswith("."):
                    stack.append(path)
            elif path.suffix.lower() in CODE or path.name == "package.json":
                yield path
