"""The Monid lookups for idea A. Run it in your own terminal. Free ones run at once. Each paid one shows its price and waits for you to type yes.

python3 lookups.py --list shows the plan and runs nothing. Running it again costs nothing for answers that are already saved.
"""
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "skills" / "mktstack" / "scripts"
OUT = Path.home() / "mkt-exam" / "small" / "data"
sys.path.insert(0, str(SCRIPTS))
import data  # noqa: E402

# Product: Reddit topic, search phrases, buyer's question, rival whose ads we read, web address
PLAN = {
    "plausible": ("google analytics alternative", ["google analytics alternative", "privacy friendly analytics", "cookieless analytics", "simple web analytics", "ga4 alternative", "open source web analytics", "self hosted analytics", "gdpr compliant analytics", "website analytics tool", "plausible analytics"],
                  "What is the best Google Analytics alternative for a small website?", "Fathom Analytics", "plausible.io"),
    "cal": ("calendly alternative", ["calendly alternative", "open source calendly", "free scheduling software", "scheduling tool for teams", "appointment scheduling app", "round robin scheduling", "calendly pricing", "self hosted scheduling", "booking page free", "cal.com"],
            "What is the best Calendly alternative for a small team?", "Calendly", "cal.com"),
    "scrimba": ("learn to code online course", ["learn to code", "frontend developer course", "learn react", "coding bootcamp online", "codecademy alternative", "interactive coding course", "learn javascript", "ai engineer course", "is scrimba worth it", "scrimba"],
                "What is the best online course to become a frontend developer?", "Codecademy", "scrimba.com"),
    "bearaby": ("weighted blanket recommendation", ["weighted blanket", "knitted weighted blanket", "chunky knit weighted blanket", "cooling weighted blanket", "organic weighted blanket", "weighted blanket for adults", "best weighted blanket", "weighted blanket fsa eligible", "gravity blanket", "bearaby"],
                "What is the best weighted blanket that does not get hot?", "Gravity Blankets", "bearaby.com"),
}
MOST = {"volume": "0.02", "answer": "0.01", "ads": "0.005", "traffic": "0.002"}  # a price above this is refused


def lookup(product, job, *asked):
    limit = ["--max", MOST[job]] if job in MOST else []
    print(f"\n=== {product}: {job} {', '.join(asked)[:90]}", flush=True)
    code = subprocess.call([sys.executable, str(SCRIPTS / "mkt.py"), "data", job, *asked, *limit], cwd=REPO)
    saved = REPO / data.place(job, list(asked), "us")
    (OUT / product).mkdir(parents=True, exist_ok=True)
    if saved.with_suffix(".txt").exists():
        shutil.copy(saved.with_suffix(".txt"), OUT / product / f"{saved.name}.txt")
        return saved.with_suffix(".txt").read_text(encoding="utf-8")
    print(f"No answer (code {code}). Going on.")
    return ""


def main():
    if "--list" in sys.argv:
        for product, (topic, phrases, question, rival, site) in PLAN.items():
            print(f"{product}\n  free  threads: {topic}\n  free  comments: the first 2 of those threads\n  paid  volume: {', '.join(phrases)}\n  paid  answer: {question}\n  paid  ads: {rival}\n  paid  traffic: {site}")
        return
    if not data.a_person():
        sys.exit("Only the user can run this, in their own terminal.")
    import re
    for product, (topic, phrases, question, rival, site) in PLAN.items():
        links = list(dict.fromkeys(re.findall(r"https://www\.reddit\.com/r/\S+?/comments/\S+", lookup(product, "threads", topic))))
        for link in links[:2]:
            lookup(product, "comments", link)
        lookup(product, "volume", *phrases)
        lookup(product, "answer", question)
        lookup(product, "ads", rival)
        lookup(product, "traffic", site)
    print(f"\nDone. Saved in {OUT}")


if __name__ == "__main__":
    main()
