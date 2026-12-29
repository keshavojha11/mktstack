"""Conversations with possible customers: who, where, what the place allows, what was said and what came of it.

mkt.py calls this. It never posts anything. It refuses a talk that breaks a rule which code can check.
"""
import datetime
import re

AGE = 30          # days that saved rules stay good
FRESH = 7         # days after which a public question is old
A_DAY = 3         # new talks a day
STATES = ("ready", "sent", "answered", "won", "closed", "skipped")
KINDS = {"help": "help only, no product name and no link", "name": "names the product and says who is writing", "link": "links to the product and says who is writing"}


# job: days between two turns, then what it is for. Each is a need that founders named. The order is the order of the first turns.
ROUND = {"signup": (7, "does signup or checkout still work?"), "seo": (7, "one page that buyers search for, or none"), "listings": (7, "directories and links, a few at a time"),
         "results": (7, "which work brought customers"), "site": (30, "what the site gets wrong now")}


def due(done, now):
    """The one job for today: never done first, then the one that is most late. None if nothing is due."""
    if now in done.values():
        return None
    late = [(name not in done, days(done[name], now) - gap if name in done else 0, -place, name) for place, (name, (gap, _)) in enumerate(ROUND.items()) if name not in done or days(done[name], now) >= gap]
    return max(late)[3] if late else None


def key(link):
    """The same thread, however its address was written."""
    link = re.sub(r"^https?://(www\.|old\.|new\.|m\.)?", "", link.strip().lower())
    thread = re.match(r"(reddit\.com/r/[^/]+/comments/[a-z0-9]+)", link)
    if thread:
        reply = re.match(r"/[^/]*/([a-z0-9]{5,})/?(?:[?#]|$)", link[thread.end():])
        return thread.group(1) + ("/" + reply.group(1) if reply else "")
    if link.startswith("news.ycombinator.com"):
        return link.split("#")[0]
    return re.split(r"[?#]", link)[0].rstrip("/")


def place_key(place):
    return re.sub(r"\s+", " ", place.strip().lower())


def days(since, now):
    try:
        return (datetime.date.fromisoformat(now) - datetime.date.fromisoformat(since)).days
    except ValueError:
        return 9999


def rules_for(rules, place, now):
    """(row or None, what is wrong with it)"""
    row = rules.get(place_key(place))
    if not row:
        return None, f"Nobody has read the rules of {place} yet."
    if days(row["read"], now) > AGE:
        return row, f"The rules of {place} were read on {row['read']}, more than {AGE} days ago."
    return row, ""


def allowed(row):
    """What a reply may do there. A guide's summary is not the rules, so it never allows a product."""
    if row["by"] == "guide" or row["allows"] == "help":
        return ("help",)
    return ("help", "name") if row["allows"] == "name" else ("help", "name", "link")


def refuse(talk, talks, rules, now):
    """The reason that this talk may not be saved, or an empty string."""
    twin = next((t for t in talks if key(t["link"]) == key(talk["link"])), None)
    if twin:
        return f"This is already {twin['id']}, {twin['state']}. Do not answer the same thread twice. Find another."
    row, wrong = rules_for(rules, talk["place"], now)
    if wrong and talk["kind"] != "help":
        return wrong + f' Open its rules, or ask the user to paste them. Then: mkt.py rules "{talk["place"]}" --words "the exact rule" --link <rules page> --allows help|name|link'
    if not wrong and talk["kind"] not in allowed(row):
        return f"{talk['place']} allows: {' or '.join(allowed(row))}. This reply is '{talk['kind']}'. Rewrite it as {KINDS[allowed(row)[-1]]}, or leave this one out."
    old = days(talk["posted"], now)
    if old < 0:
        return "That date is in the future. Give the day on which the person wrote."
    if old > FRESH and not talk["still_open"]:
        return f"The person wrote {old} days ago. Most have moved on. Take a newer one, or show that it is still open with --still-open \"what the person wrote lately, and when\"."
    if sum(t["made"] == now for t in talks) >= A_DAY:
        return f"{A_DAY} new talks are ready for today. That is the limit. A few good answers beat many."
    return ""


def place_scores(talks):
    """Per place: sent, answered, won."""
    out = {}
    for t in talks:
        if t["sent"]:
            row = out.setdefault(place_key(t["place"]), [t["place"], 0, 0, 0])
            row[1] += 1
            row[2] += bool(t["answered"])
            row[3] += t["state"] == "won"
    return sorted(out.values(), key=lambda row: (-row[3], -row[2], row[1]))


def by_age(talks):
    """Do quick replies work better for this product? Its own numbers say it."""
    out = {}
    for t in talks:
        if t["sent"]:
            old = days(t["posted"], t["sent"])
            row = out.setdefault("the same day" if old <= 0 else "1 to 2 days" if old <= 2 else "3 to 7 days" if old <= 7 else "older", [0, 0, 0])
            row[0] += 1
            row[1] += bool(t["answered"])
            row[2] += t["state"] == "won"
    return out


def stopped(talks):
    """Five sent and not one answer: this place does not work for this product."""
    return [row[0] for row in place_scores(talks) if row[1] >= 5 and not row[2]]


def report(talks, rules, now):
    lines = [f"Today is {now}."]
    live = [t for t in talks if t["state"] in ("ready", "sent", "answered")]
    lines.append("\nFIRST, THE OPEN TALKS:" if live else "\nNo open talks.")
    for t in live:
        unread = rules_for(rules, t["place"], now)[1] if t["state"] == "ready" else ""
        ago = days(t["sent"] or t["made"], now)
        do = {"ready": "Ask the user once: was it sent? Then: mkt.py said {id} sent, or skipped.",
              "sent": f"Sent {ago} days ago. Open the link. Did the person answer? If yes, write the next reply and save it. "
                      + ("If no, close it. Do not chase." if ago >= 7 else "If no, leave it alone."),
              "answered": "They answered. Is the next reply out? Did they sign up or buy? Ask the user if the page cannot show it."}[t["state"]]
        lines.append(f"  {t['id']} {t['place']} [{t['state']}] {t['link']}\n     need: {t['need']}\n     " + do.format(**t) + (f"\n     BEFORE IT IS POSTED: {unread} Ask the user to paste them." if unread else "") + (f"\n     last: {t['notes'][-1]}" if t["notes"] else ""))
    scores = place_scores(talks)
    if scores:
        lines.append("\nWHAT WORKED (sent, answered, customers):")
        lines += [f"  {name}: {sent}, {answered}, {won}" for name, sent, answered, won in scores]
    ages = by_age(talks)
    if len(ages) > 1:
        lines.append("\nBY AGE OF THE QUESTION WHEN YOU REPLIED (sent, answered, customers):")
        lines += [f"  {name}: {sent}, {answered}, {won}" for name, (sent, answered, won) in ages.items()]
    for name in stopped(talks):
        lines.append(f"  STOP {name}: 5 or more sent and no answer. Look somewhere else.")
    lines.append("\nRULES OF EACH PLACE:" if rules else "\nNo rules read yet. Read a place's rules before you write a reply for it.")
    for row in rules.values():
        _, wrong = rules_for(rules, row["place"], now)
        lines.append(f"  {row['place']}: " + (f"READ AGAIN. {wrong}" if wrong else f"{' or '.join(allowed(row))}. \"{row['words'][:160]}\""
                     + (" (from a guide, not from the place itself: ask the user to paste the real rules)" if row["by"] == "guide" else "")))
    left = max(0, A_DAY - sum(t["made"] == now for t in talks))
    lines.append(f"\nTHEN, NEW ONES: room for {left} today. {len(talks)} threads used before. The script refuses those.")
    return "\n".join(lines)
