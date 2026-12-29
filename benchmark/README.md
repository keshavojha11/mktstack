# Benchmark

Does mktstack do better marketing work than plain Claude, and than [marketingskills](https://github.com/coreyhaines31/marketingskills)? This folder has the prompts, the rules, the judges' instructions and every score, with the losses.

**Status: about level with plain Claude.** Version 3 passed its own bar by one point. Versions 1 and 2 were not better than plain Claude or marketingskills, and version 1 failed the [final exam](RULES.md#the-final-exam).

## Version 3, the last test, 27 December 2026

A new job: find what a website gets wrong. The [rules](RULES.md#version-3-the-last-test) were written first, and plain Claude was asked for the same thing. One run for each side, no second try. marketingskills was not in this test.

| Site | Side | Findings | Real, and it matters | Real, nobody would care | False | Score |
|---|---|---|---|---|---|---|
| A Mac app | **mktstack** | 8 | 8 | 0 | 0 | **8** |
| | Plain Claude | 5 | 5 | 0 | 0 | 5 |
| A shop for stationery | **mktstack** | 6 | 4 | 2 | 0 | **4** |
| | Plain Claude | 8 | 4 | 3 | 1 | 3 |
| An AI chat app | mktstack | 4 | 2 | 0 | 2 | 0 |
| | **Plain Claude** | 7 | 5 | 0 | 2 | **3** |
| **All** | mktstack | 18 | 14 | 2 | 2 | **12** |
| | Plain Claude | 20 | 14 | 3 | 3 | 11 |

- **What it shows:** both found 14 mistakes that matter. mktstack had one false alarm fewer. That passes the bar of 2 of 3 sites and the higher total. **The gap is one point, so it could be chance.** The rules allowed us to say "found more real mistakes". It did not, so we do not say it.
- **They found different things.** On the AI chat app, plain Claude also caught an offer that had ended, a price that differs between pages and wrong facts about a competitor. mktstack did not report any of the three.
- **One false alarm is open to doubt.** The judge could not find a line that was in the copy of that page from the same day.
- **Tokens for each site:** mktstack about 316,000 with its helper, plain Claude about 129,000, so 2.4 times as many. These are the totals that the test tool reported. The judges are not included.
- **Limits:** one run and one judge for each site. All are Claude Sonnet 5.6. The builder of mktstack ran the test and started its helper by hand. The scan read copies made that day, 21 to 30 pages for each site, where it normally reads up to 100. While searching, two judges also opened files outside their folder. They said that they did not use them.
- **The names are left out here,** because a list of a small company's mistakes is no present for it.

## Version 2, practice runs, 27 December 2026

Three scouts, one maker, a fact checker and a customer reader, against one agent with a second look at its own work. One run and one judge for each product, all on products that version 1 had been tried on.

| Product | mktstack 2 | Plain Claude | marketingskills | First |
|---|---|---|---|---|
| Carrd | **7.25** | 6.25 | 5.0 | mktstack |
| Plausible | **8.0** | 6.5 | 6.0 | mktstack |
| Scrimba | 4.5 | 6.75 | **8.0** | marketingskills |
| Cal.com | **7.5** | 7.0 | 7.25 | mktstack |
| Bearaby | 7.25 | 5.75 | **7.5** | marketingskills |
| Unkey | 7.25 | **8.0** | 7.5 | Plain Claude |
| Average | 6.96 | 6.71 | 6.88 | |

- **It did not reach its bar:** first on all 3 products of a trial, and 0.5 ahead on average. Trial 1 (the first three) was 2 of 3. After one repair, trial 2 (the last three) was 1 of 3. So no new exam was run.
- **Head to head:** 4 to 2 against plain Claude and 3 to 3 against marketingskills. Too few runs to call either a difference.
- **Scrimba:** it set an end date for a sale, and the newsletter had already announced another one.
- **Bearaby:** a correct and ready step that would bring few customers. **Unkey:** the email was too long.
- **Limits:** the test operator started mktstack's helpers by hand. In trial 2 a usage limit stopped some of its last page reads. The operator also wrote version 2. Several runs and one judge went over their web call limits.

## Final exam, 27 December 2026

Each cell shows runs 1, 2 and 3, then the average.

| Product | mktstack | Plain Claude | marketingskills | Result |
|---|---|---|---|---|
| Healthchecks.io | 6.88, 6.25, 7.63: **6.92** | 7.00, 6.88, 8.00: **7.29** | 7.88, 6.38, 7.25: **7.17** | Lost by 0.37 |
| Bear | 7.25, 4.25, 7.25: **6.25** | 6.75, 6.50, 7.00: **6.75** | 6.00, 7.50, 2.50: **5.33** | Lost by 0.50 |

The other three products were not run. Neither were `listings` and `signup`. There was no win, so none was narrow.

- **Healthchecks.io:** the three sides often chose the same step, a comparison page with a rival's old prices. mktstack chose it in all 3 runs and corrected it less completely than plain Claude did. It scored below plain Claude in every run.
- **Bear:** mktstack came first in run 1 and beat plain Claude in run 3. In run 2 it put a price of $5 from an old forum thread in the finished post. The real price is $6. It told the founder to check it, and the judge still marked it as unsafe to publish.
- **A mistake of ours:** the rules say that bearblog.dev has no price page. It has one, on its documentation site, and we did not save a copy. All sides had the same saved pages and could open the live one. Plain Claude opened it in 3 of 3 runs, marketingskills in 2 and mktstack in 1. This may have cost mktstack the product: with more than 5.75 in run 2 it would have won it. The result stands, because the rules allow no second try, and Healthchecks.io was lost without this.
- **Limits:** 7 of the 18 runs made more than 25 web calls, on all three sides. Tokens by the counting rule: about 1.4 million with one practice run for two sides. With everything: 13.8 million.

## First exam, 26 December 2026

The request: one next step with evidence and the finished work. Five products that nobody opened while building. Pass mark: best on 4 of 5.

| Product | mktstack | Plain Claude | marketingskills | Best |
|---|---|---|---|---|
| Bearaby | 8.4 | 8.0 | 6.3 | mktstack |
| Cal.com | 8.1 | 7.5 | 6.25 | mktstack |
| Plausible | 8.3 | 7.8 | 7.5 | mktstack |
| Scrimba | 7.75 | 5.75 | 7.0 | mktstack |
| Carrd | 7.4 | 7.0 | 7.9 | marketingskills |
| Average | 7.99 | 7.21 | 6.99 | **4 of 5** |
| Tokens, all five | 641,000 | 597,000 | 657,000 | |

The scores are for the three assistants' work. They say nothing about the products or their marketing.

## Single requests

20 requests on three products that we had used while building.

| mktstack against | Won | Lost | Closer than 0.5 | Average |
|---|---|---|---|---|
| Plain Claude | 17 | 2 | 1 | 8.80 to 7.55 |
| marketingskills | 10 | 9 | 1 | 8.80 to 8.30 |

It lost to marketingskills on `seo`, `track`, `listings`, `ads`, `plan`, `proof`, `page`, `faceoff` and `results`. The three main causes:

1. **It stopped at the first right answer.** The other side also read page titles, share texts and files for AI readers, and found old or conflicting lines there.
2. **It compared with the wrong thing:** a rival that only looked alike, or small directories in place of the largest ones.
3. **It left the hard number open:** the source of a click price, or the usual number to compare a result with.

Each cause got one repair and one test on a product that we knew. `seo` (10 to 7) and `ads` (8 to 7) then won. `faceoff` lost again (8 to 10). `track` was cut before that, because it lost to plain Claude twice. `listings` drew with plain Claude (7 to 7) and lost to marketingskills (7 to 9).

## Earlier rounds

- Practice round 1: 1 win and 1 loss against each opponent. Round 2, after changes: 2 wins.
- Version 0.4, against plain Claude only: 3 won, 17 lost, 4 tied.

## Limits

- The first exam had one run for each side. Two of its gaps to plain Claude are under 0.5.
- The makers and the judges are the same model, Claude Sonnet 5.6. The builder of mktstack ran the test.
- The scores say which work looks best to a careful reader. Nobody measured which one brings customers.
- No side had helper agents or a Monid key. So fresh readers and Monid data are not tested here.
- A few agents and judges made 1 to 6 web calls too many, on more than one side.
- In practice round 1 and the 0.4 test, one product's saved page was a day old. The exam used fresh copies.
- **Not published:** the answers, the judges' comments and saved web pages. They hold remarks about real companies that AI wrote and nobody asked for. So you can rerun the test, but you cannot check our judges' work.

## Run it again

1. Copy a prompt from [prompts](prompts), put in the address and add [common.md](prompts/common.md). Install the skill in the agent's folder for mktstack and marketingskills. Use a fresh agent for each run. If your machine opens the live sites, leave out the sentence about saved copies.
2. Put each answer in `runs/<round>/<product>/<side>/`. The sides are `mktstack`, `plain` and `marketingskills`.
3. `python3 blind.py <round> <seed>` shuffles them into `blind/<round>/` and saves the key in `keys/`.
4. Give a fresh agent for each product [JUDGE.md](JUDGE.md) and its folder. For single requests use [JUDGE-SKILLS.md](JUDGE-SKILLS.md).
5. Add the scores to [scores.json](scores.json). `python3 score.py exam` prints our numbers.
