# Small experiment: what does plain Claude miss?

Written on 27 December 2026, before any run. v1 is on hold. Nothing here uses the mktstack guides.

**Question:** does live data, a group of strangers or a memory give a founder something that plain Claude misses? Each idea is tested alone.

**Products:** plausible.io, cal.com, scrimba.com, bearaby.com. We have used all four before.

| Idea | Side with the idea | Plain side |
|---|---|---|
| A. DATA | Web access, and the Monid results from [lookups.py](lookups.py) as files | The same web access |
| B. STRANGERS | 10 separate agents, each a different customer, read the page's text. One Claude turns their replies into findings | One Claude reviews the same text |
| C. MEMORY | A second visit with the history as mktstack saves it: the `status` text and its files | A second visit with the same facts in one `notes.md` |

- **Same for both sides:** Claude Sonnet 5.6, one run, the same request, the same saved pages, and at most 8 findings, so that more agents cannot win by length. Each finding is one fact, its source, and what the founder should do differently.
- **Web calls:** at most 5 for each side in A. None in B and C. A script enforces it.
- **The 10 strangers:** in a hurry on a phone; careful with money; has been burnt by a similar product; expert who knows the rivals; complete beginner; buys for a team or family; worried about privacy and trust; reads English as a second language; happy with what they use now; ready to buy today.
- **The history in C** is a real first visit from our first exam and a result that we made up. Both sides get the same facts, so C tests the way of saving and not whether a history helps.

## Judging

- One fresh judge for each product and idea, 12 in all. The two lists are shuffled into A and B and lose all words about tools, readers and memory. Keys are opened after all judging.
- The judge does not give marks. For each finding it answers: is it **correct** when checked against its source; would it **change what the founder does**; is it **missing** from the other list? A finding counts only with three times yes. The judge also counts **wrong facts** on each side.
- What cannot be checked does not count, and is not a wrong fact.
- Judges in A get at most 6 web calls and the saved pages and data files. Judges in B and C get the pages and the history.

## Pass

An idea passes if it adds **at least 2 counted findings on at least 3 of the 4 products**, and its wrong facts over all 4 products are not more than plain Claude's. We also report what plain Claude found and the idea missed.

## Limits

- **3 million tokens** for all agents, helpers and judges, counting everything: input, output, cache writes, cache reads and the small model that reads web pages. Order: B, C, A. Before each step a script adds the expected cost. If the total would pass 3 million, we stop and report, and an unfinished idea has no result.
- **$3** for lookups. The user runs them and approves each paid one.
- A run that crashes with no answer is repeated once. Nothing else is repeated and no idea is tuned.
- The end is one recommendation: build v2 around the strongest idea that passed, or stop. Ideas that failed are not combined.

Known weak points: 4 products, one run for each side, one judge for each pair, judges of the same model family. In A a judge may guess which list used the data files.
