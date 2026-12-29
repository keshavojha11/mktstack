# Changelog

## 3.2.0

- One thing to remember. `/mktstack <address>` once, then `/mktstack` whenever you want your next step. `/mktstack today` still works.
- The first answer comes in one reply: what it understood from your site, the three worst mistakes with the fix, and one question at the end. The answer to it starts the search for people.
- Every later answer starts with what you have to do. There is always a next step, and the skipped threads are one line.
- What it learned is saved by the new `mkt.py setup`. Nobody is asked twice. Two more questions are optional and come on later days, one at a time.
- No reply may name the product or claim a connection before the user says that they are the founder or on the team. The script catches the common cases, also in the prepared answers. It cannot catch every wording, so read a reply before you post it.
- The check of a reply now works from the first day. Before, it knew the product only after `mkt.py look`, so it could let a product name or link through. It reads only the text to post, and it asks for "I work on X" when the product is named.
- Search tags are read only from the page's own head. A test run had called a home page hidden from Google because of a robot check embedded in it. noindex now needs the server's HTML, the header and a search to agree. Otherwise it is "not sure". What is not sure stands under "Only you know", never among the mistakes or in their count.
- A finding is not a mistake when the two pages may be about different products, or when an answer from the founder could make it disappear.
- `/mktstack` drops a person whom the product does not fit on price, and writes no reply that recommends a rival.
- A shorter README. All skills and the Monid key have their own page in `docs`.

## 3.1.0

From a real run by the owner: the skill found the right kind of person and then stopped.

- New `/mktstack today`, made to run each day. It goes back to open conversations first, learns which places answer, then finds at most three new people.
- For each person it checks that the product solves that exact need today, reads the rules of the place, writes the reply, the likely answers and the reply to each.
- The script refuses a thread that was used before, a product name where the rules forbid it or nobody has read them, a question older than 7 days and a fourth talk in a day.
- `mkt.py data threads "..." --recent` brings only the last 7 days, newest first. Before, 9 of 459 results in a real run were that new.
- `today` has a short setup for the first time, shows every thread that it read with the reason, and says if quick replies work better for you.
- `today` also does one job each day that founders forget: signup or checkout, one page for search, links and directories, what brought customers, and the site check.
- `seo` says "skip" when a page is not worth it. `listings` looks for pages that name you without a link.
- When nobody asks today, it looks for one old thread that people still reach by search. It remembers each thread that it skipped.
- The scan follows a 308 redirect on older Python, such as the one on a Mac. It reads more of the manual and fewer copies of one page, and says when there is no privacy policy, terms or refund rule.
- `customers` no longer stops at a quote.
- New: what 2,600 posts by indie founders say that they need, in `research`.

## 3.0.0

A new main job. In our tests, telling a model how to choose a marketing step did not beat the model alone. Finding mistakes was what it did better.

- `/mktstack <address>` finds what a site gets wrong and writes the corrected text.
- New `mkt.py scan`: reads up to 100 pages, finds the sentences about price, plans, refunds, shipping, data and claims, and lines up those that should agree. It also finds dates that have passed, dead links and unfinished text. The next scan says what changed.
- Every mistake is opened again live and attacked before it is reported.
- Last test, on three real sites: 14 real mistakes and 2 false alarms, against 14 and 3 for plain Claude, for about 2.4 times the tokens.
- The old main job, one next step with the work done, is now `/mktstack next`.

## 2.1.0 - not released, not tested yet

From one comparison on a real product, where plain Claude chose the better step.

- It looks for what already worked best for the founder, and where that interest was lost.
- It settles the one fact that could make the step wrong before it does the work.
- If the customer reader would not act, the step itself is changed, and the answer says so at the top.
- The README says what to do about an older copy, because Claude Code runs a personal skill before a project one.

## 2.0.0 - not released yet

Built after version 1 failed its final exam against plain Claude. In practice runs it came first on 3 of 6 products, about level with plain Claude and marketingskills, for roughly five times the tokens.

- `/mktstack` now works like a small team where the agent can start helper agents. Three scouts each look at one source of customers. One agent chooses and does the work. Then one fresh agent checks every fact on its official page, and another reads the work as the customer.
- A fact about the founder's own product may only come from the founder's own live pages. In the exam, an old price from a forum got into a finished post.
- It reads the founder's newest public posts first, and never sets a price, deadline or promise for them.
- Without helper agents, the same steps run one after another, and the answer says that nobody else checked it.

## 1.0.0 - not released yet

Built after an audit in which version 0.4 lost to plain Claude on 17 of 24 requests.

- `/mktstack <address>` gives one next step with evidence and the finished work. It compares three sources of customers first. The fixed order of steps is gone.
- It remembers. `mkt.py move` saves a step, `mkt.py result` saves what came of it, and `mkt.py status` asks for an open result before the next choice.
- 12 skills instead of 21. `brief`, `page`, `post`, `email`, `media` and `launch` are now `write`. `pricing` is in `rivals`, `faceoff` in `clarity` and `bet` in `results`.
- `track` is cut. It lost to plain Claude twice.
- Each skill names what it has that plain chat does not. A test checks this.
- `check.py` says `OK`, `PROBLEM` or `NOT_CHECKED`.
- `look` no longer calls missing analytics a problem, checks up to three more pages for them, and calls a product a developer tool only if its own page says so.
- The [benchmark](benchmark) is in the repository: prompts, rules, scores and losses.
- `--yes` is gone from `mkt.py data`. An agent could add it without asking. A paid lookup now runs only in the user's own terminal, after a typed yes.
- `data check --try` asks before each lookup when a person runs it, and can try your own details.
- Removed: `done`, `skip`, `found`, `bet`, `settle`, `bets`, `plan`, `sample`, `budget` and `card` in `mkt.py`, and the old `fix` test. They are in commit `ca4dcbf` of our private history.

## 0.4.0 - 2026-12-26

Built from the faults that we found by running 0.3 on seven real sites.

- `look` works out the kind of business (shop, app, place, developer tool, software) and what success means there. `--kind` corrects it.
- It reads only what a visitor can see. Buttons without links, popups and app store badges count. Banners and contests do not.
- Claims are printed as whole sentences. A rating is compared with the linked app store. Customers' own words and phrases such as "the best way" are no longer called claims.
- `mkt.py found` saves something learned, and it can change the next step. A serious risk is shown first.
- The site's page list and text are saved, so that a page is not called missing when it is only blocked.
- Analytics is also looked for in script files and in the privacy policy. "Free on the App Store" counts as a price.
- A robot check is no longer read as the page.
- Two apps in one store are two rivals. Quotes can be checked in a page's data.
- The cost of AI strangers is shown before they start. Using a customer's words in a draft gives a permission warning.
- Optional: `mkt.py data`, with your own Monid key. Free tools first, a price and a yes before a paid one.

## 0.3.0 - 2026-12-25

- `/mktstack` looks at the live page and the project, then names one next step with a reason. Broken things come first.
- Seven new commands: `pricing`, `media`, `listings`, `seo`, `ads`, `reach`, `track`. That makes 21 in seven jobs.
- `strangers` is now `clarity`. The agents that read the page are still called AI strangers. Old tests still open.
- The default is three AI strangers, not five, because their answers were nearly the same.
- Finished and skipped steps are saved, so they are not suggested again.
- A quote taken from a saved copy keeps its web address.

## 0.2.0 - 2026-12-25

Rebuilt. Version 0.1 gave the model advice it already had. This version gives it information it cannot have.

- 14 commands in seven jobs replace the eight stages and 14 channel playbooks.
- AI readers: separate agents that see only the page. Nothing asks the founder to contact people.
- `mkt.py`: quotes checked against their source, locked bets and plans, rival snapshots, verdicts and share pictures.
- Page pictures at phone size through the browser you already have.
- Results no longer block work. Each one says what it is based on.
- Removed: campaign state files, the old test harnesses and the demo. They are in the `v0.1.0` tag.

## 0.1.0 - 2026-12-24

First version. An experiment, not a product: it showed no advantage over plain Claude in our tests.
