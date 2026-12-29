# mktstack

**Fix what your website gets wrong. Then find people who need your product.**

A free marketing skill for solo founders, inside Claude Code or Codex. Two commands do most of the work:

- **`/mktstack <your site>`** reads your whole site, shows where two pages contradict each other or a promise is not true, and writes the corrected text.
- **`/mktstack today`** does one forgotten job each day, and looks for people who ask for what you sell, checks the rules of that community, and writes the reply, the answers to expect and what to say next.

It never posts, sends or pays. You do.

```
npx skills add keshavojha11/mktstack -a claude-code
claude
/mktstack https://your-product.com
```

![A terminal: /mktstack reads a site and reports three mistakes with the fix for each](docs/demo.gif)

*Shortened from our test on a real Mac app. We are not part of it and left its name out.*

## Your site: what it looks for

- **Two pages that cannot both be true:** price, plans, limits, refunds, shipping, what happens to data.
- **A promise that the small print takes back.**
- **Something that has ended:** an offer, a date, a product, a version.
- **A fact that is wrong** when you open the official source.
- **A step that a buyer cannot finish:** a dead link, a page of template text, a plan that nobody can buy.

First a script reads up to 100 pages and puts sentences about the same thing side by side. Then the agent judges them, opens the live pages again, and a second agent tries to prove each mistake wrong. What survives reaches you, at most eight, worst first. Run it again next month and it says what changed.

It does not report style, taste or typing errors. If your site is fine, it says so.

## Your customers: `/mktstack today`

The first time, it reads your site and asks three questions. After that it goes back to your open conversations first, then looks through the last 7 days for at most three people who need your product now. It shows every thread that it read, and why it said reply or skip. For each one it checks that you can solve that exact need today, reads the rules of the community, and writes the reply, the answers to expect, and what to say next. It remembers every thread, and drops a place that never answers. You post. It also does **one job each day** that founders forget. Each comes from a need in [our research](research/what-indie-founders-want.md):

| Job | How often | What you get |
|---|---|---|
| Signup or checkout | weekly | Where a buyer gets stuck, up to the account, and the fix |
| SEO | weekly | One page, or "skip" with the reason. Never pages in bulk |
| Directories and links | weekly | Up to three entries, ready for you to submit |
| What brought customers | weekly | Which place to repeat and which to stop |
| The whole site | monthly | The check above, and what changed |

**This part is new.** We tried it on two real products. For a cloud service it read 11 threads from the last 7 days and found two people worth answering. For the other it found nobody, but it found a signup button that promised something else than the help page. Some days there is nobody, and it says so. We do not know yet if it brings customers. It works best when your buyers ask questions in public.

## Why these two

We read 2,600 posts and comments by people who build and sell their own products. Their biggest need, by far, was the first customers. Many said that they lose hours looking for the right conversation, and nobody asked for more automatic posts. [What we found, and its limits](research/what-indie-founders-want.md)

![Threads for each need: first customers 39, SEO that brings buyers 15, backlinks 14, broken signup 12, keeping marketing going 10, bans on Reddit 9, finding fresh conversations 8, knowing which channel works 7](docs/research.png)

Nobody in those posts asked for a check of contradicting pages. We keep it because it found real mistakes on every site that we tested.

## Is it better than plain Claude?

**About level at finding mistakes, with one false alarm fewer, for about 2.4 times the tokens.** We asked both for the same thing on three real sites that we had not opened before. A fresh judge opened the live pages for every finding, without knowing whose it was.

| Site | mktstack: real, false | Plain Claude: real, false | Higher score |
|---|---|---|---|
| A Mac app | **8**, 0 | 5, 0 | mktstack |
| A shop for stationery | 4, 0 | 4, 1 | mktstack |
| An AI chat app | 2, 2 | **5**, 2 | Plain Claude |
| **All** | **14, 2** | **14, 3** | 12 to 11 |

"Real" means that it is true and a customer or the law would care. The score is real minus false. mktstack passed the bar that we wrote down before the test, 2 of 3 sites and the higher total, by one point. One other judgement would change that, so do not read it as proof. It was one run on each side, and the judges are AI models.

So why install it? You do not have to know what to ask for. It checks its list before you see it, keeps it, and compares the next visit with the last one. If you like to write your own prompt, [take the one that we gave plain Claude](benchmark/RULES.md#version-3-the-last-test). It is good, and it is free.

Our older versions tried to choose your next marketing step. They did not beat plain Claude, and one failed its final exam. [Every test, with the losses](benchmark).

## 14 more skills, 6 jobs

Ask for one when you want it, such as `/mktstack rivals`. These come from the older versions. Most were tested once or twice, and `next`, the old main job, was about level with plain Claude.

| Job | Skill | Use it for | What plain chat does not have |
|---|---|---|---|
| **Understand** | `customers` | What buyers say, in exact words | Live posts and reviews, checked word for word |
| | `rivals` | Promises, prices and what changed | Live pages, compared with your last visit |
| **Decide** | `today` | Each day: who needs you now, the rules there, the reply, and what to say next | Memory of every past talk, live threads and rules |
| | `next` | The one step to do now, finished | Three scouts, two fresh checkers and memory |
| | `plan` | The next month | The results of what you already tried |
| **Create** | `write` | A page, post, email, launch text, picture or video plan | Your saved customer words, facts and results |
| **Test** | `clarity` | Does a stranger get it? Which of two is better? | Fresh readers who know nothing about you |
| | `proof` | Is it true? Do the links work? | Live checks of each source and link |
| **Grow** | `signup` | Where people get stuck before they sign up or buy | A fresh visitor on your live page |
| | `seo` | Google and AI answers | Live results and crawler rules |
| | `listings` | Directories | What they say about you today |
| | `ads` | A small paid test | Rivals' live ads |
| | `reach` | Creators, partners, press, email | Live, public contact points |
| **Learn** | `results` | What worked, and what now | Every past step with its number |

A **fresh reader** is a separate agent that sees only your page. It is a model, not a customer. It finds unclear words and does not predict sales.

## Install

You need [Node.js](https://nodejs.org) for the installer and Python 3.8 or later. Chrome, Edge or Brave is used to open pages if you have it. No account and no API key is needed.

| Agent | Install | Then type | Status |
|---|---|---|---|
| Claude Code | `npx skills add keshavojha11/mktstack -a claude-code` | `/mktstack` | Version 3.1 installed and ran both main commands in full on a Mac |
| Codex | `npx skills add keshavojha11/mktstack -a codex` | `$mktstack` | **Installs, not yet run** |
| Cursor (now Grok Build) | `npx skills add keshavojha11/mktstack -a cursor` | `/mktstack` | **Untested** |
| Antigravity | `npx skills add keshavojha11/mktstack -a antigravity` | `/mktstack` | **Untested** |

Run it in your product's folder, or in an empty one. [More about agents](docs/agents.md).

**Had an older copy?** Claude Code runs the one in `~/.claude/skills/mktstack` before the one in your project. Remove or update the old one first. The version is at the top of its `SKILL.md`.

## Works with Monid

Every skill works without a key. With your own [Monid](https://monid.ai) key, the same skills can also read what a coding agent usually cannot reach. You pay Monid for what you use. mktstack gets nothing from it and is not part of Monid.

| What it adds | Price seen on 26 December 2026 |
|---|---|
| Reddit, X, YouTube and TikTok posts, comments and transcripts | Free, with daily limits |
| How many people search for a phrase in a month | About 1 cent for 20 phrases |
| Ads that a rival runs on Facebook and Instagram | $0.002 for each company |
| What ChatGPT answers a buyer | $0.004 for each question |
| Reviews on app stores and Google Maps, pages that do not open | A few cents or less, shown first |
| Website visits, and one work email address for a person you name | Shown first. The email address is free |

```
python3 <skill folder>/scripts/mkt.py data key      # paste the key in your own terminal, not in the chat
python3 <skill folder>/scripts/mkt.py data check    # shows each tool and its price. Runs nothing
```

In Claude Code the skill folder is `.claude/skills/mktstack`, in the others `.agents/skills/mktstack`. A paid lookup shows its price and runs only after you type yes in your own terminal. The agent has no option that skips this. An agent that set out to trick the script still could, because it runs as you, so keep only a small balance at Monid. mktstack starts no lookup that would pass $1 a day in a project. A bill can still be higher than the price shown. We saw that once, and it warns you when it happens. **We repaired App Store reviews, website visits and the email finder after they failed, and have not run them live since.** We have not tested if a key makes the answers better.

## What it cannot do

- **It cannot see your sales or your analytics.** You tell it the number.
- **It cannot tell from outside if signups are counted.** We cut that skill, because it lost to plain Claude twice.
- **It uses about 2.4 times the tokens of plain Claude** for the main check: about 316,000 against 129,000 for each site in our test. `next` uses roughly five times as many.
- **It can be wrong.** 2 of its 18 findings were not mistakes. Open both links before you change a page.
- **It reads what a visitor can read.** Pages behind a login, and sites that block scripts, need your help.
- **It never publishes, sends or spends.**

## Your data

What it saves is plain text in `.market/` in your project. The finished work is in the files that it names. Git ignores that folder. mktstack sends nothing home. With a Monid key, your searches go to Monid and the tool that it runs. The installer, `npx skills`, collects anonymous usage data unless you set `DISABLE_TELEMETRY=1`.

[Benchmark](benchmark) · [Agents](docs/agents.md) · [Contributing](CONTRIBUTING.md) · [Decisions](DECISIONS.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)
