# Benchmark rules

Written on 26 December 2026, before the first scored run.

## The flow exam

- **Question:** does `/mktstack <address>` give a founder a better next step, with the work finished, than two opponents?
- **Opponents:** plain Claude, and [marketingskills](https://github.com/coreyhaines31/marketingskills) at commit `52e78c7`. The closest skill is `marketing-ideas`. The agent may use any other skill in that library.
- **Products, not opened while building:** plausible.io, cal.com, scrimba.com, carrd.co, bearaby.com. None is swapped after a result.
- **Same for all:** Claude Sonnet 5.6, one run each, the same request, at most 25 web calls, the same length limits, no Monid key, no helper agents.
- **Judging:** answers are shuffled into A, B and C by a script. A separate agent for each product scores them with [JUDGE.md](JUDGE.md) and checks the main claims. The key is opened after all five are judged.
- **A win** means that mktstack is ranked above both opponents.
- **Pass mark: 4 wins of 5.** Below that, v1 is not ready.
- The skill is frozen for the exam: `SKILL.md` sha256 starts with `5b94e72cfb6deb71`. A changed skill needs five new products.

## The skills test

- The 12 skills answer the same requests as in the audit, for Unkey, Graza and Veilmorph. These products were used while building, so this is weaker evidence than the flow exam.
- **A skill stays** if it is ranked above or level with plain Claude (less than 0.5 apart). A skill that loses gets one repair and one more test. If it loses again, it is cut.

## Practice rounds

Round 1 (Veilmorph, Unkey): 1 win and 1 loss against each opponent. The flow was then changed. Round 2 (Graza, Unkey): 2 wins and 0 losses against each. These do not count.

## Limits, known before the run

One run for each side. Judges are models of the same family. Scripts read saved copies of each product's home and price page, because the test machine cannot open live sites. The builder of mktstack ran the test.

# The final exam

Written on 26 December 2026, before any run of it. The first exam was passed with no margin and one run for each side, so it is done again, larger and on other products.

- **Products:** healthchecks.io, bearblog.dev, [a Mac app] and [an AI chat app], each run by one founder according to public sources, and [a shop for stationery], a two-person shop. Nobody on this project had opened them for it. We searched only for who runs them. None is swapped after a result.
- **Runs:** 3 for each side and product, 45 in all. The same request, model (Claude Sonnet 5.6), limits and opponents as in the first exam. Copies of the home and price pages are saved on the day.
- **Judges:** a fresh one for each product and run, 15 in all, with a new random order each time. All keys are opened together at the end.
- **A product is won** if mktstack's average total over its 3 runs is above both opponents' averages. Margins under 0.5 are reported as close.
- **Pass mark: 4 of 5.** If it is missed, v1 is not ready. We do not tune on these products and test on them again.
- **`listings` and `signup`** are run again, once each on healthchecks.io, bearblog.dev and [a shop for stationery]. A skill that scores below plain Claude on average is cut.
- **Every run counts.** A run that crashes with no answer is repeated once. A run that breaks a limit stays in and is reported.
- **Frozen:** the files in `skills/mktstack` do not change until the scores are out. Sha256 of their sorted sha256 list: `ceefc9a5b38723038c4ba471ef9082cce3b10ec49d25ba78dcfd55361a7c01d6`.

## Added on 27 December 2026, before the first run

These rules come from the owner. Where they differ from the ones above, these count.

- **One product at a time,** in the order healthchecks.io, bearblog.dev, [a Mac app], [an AI chat app], [a shop for stationery]: all 9 runs, then the 3 judges, then the scores are saved and committed. So the keys of a product are opened when its three judges are done, and not all at the end.
- **Stop after 2 lost products,** because 4 of 5 is then impossible. A product is lost if mktstack's average is not above both opponents'. We say why, and do not repair the skill and test it again on these products.
- **`listings` and `signup` run only if the main exam passes.** Either is cut if its average is below plain Claude's.
- **All 3 runs of each product are reported,** not only averages. A product won by less than 0.5 over the nearer opponent is marked narrow.
- **At most 10 million tokens.** At that point we stop and report. What counts: new input, cache writes and output of the agents and judges themselves. Reading their own context again from the cache, and the small model that sums up web pages for them, are not counted but reported beside it. One practice run on plausible.io used 59,000 tokens in the first way and 681,000 with everything.
- **The machine:** Claude Code in print mode, one new session and one sealed folder for each run, no user settings, no other skills of the owner and no connected tools. Commands have no network. They read saved copies of the home and price page, without a browser. bearblog.dev has no price page, so its documentation page is saved. [a Mac app] has its prices on the home page. Web search and page reading are live.
- **Judges** are new Claude Sonnet 5.6 sessions with the same tools. The total is the average of their four marks, worked out by a script.

**Correction, after the runs:** bearblog.dev does have a price page, at docs.bearblog.dev/pricing. We missed it when we saved the copies. See the [results](README.md#final-exam-27-december-2026).

# Version 2: the trial

Written on 27 December 2026, before any run of version 2.

Version 2 changes the way of working, not the advice: three scouts, one maker, and two fresh agents who check the facts and read as the customer.

- **Products:** scrimba.com, carrd.co and plausible.io. All three were used before, so this is practice and proves nothing in public. healthchecks.io and bearblog.dev are not used, because the final exam forbids it.
- **Sides:** mktstack 2, plain Claude, and marketingskills at commit `52e78c7`. One run each, Claude Sonnet 5.6, the same request and the same tools.
- **New: every side may start helper agents.** Before, no side could. mktstack asks for five. The others decide for themselves. Tokens are reported for each side.
- **Judging:** as in [JUDGE.md](JUDGE.md), shuffled, one fresh judge for each product.
- **Go on to an exam only if** mktstack is ranked first on all 3, and its average total is at least 0.5 above each opponent. Otherwise the cause is written down. At most two rounds of repair.

# Version 2: the exam

- **Five products that nobody on this project has opened,** picked before the first run by a rule and not by hand. At least three have one founder.
- **Two runs for each side and product.** A product is won if the average is above both opponents. Pass mark: 4 of 5. Stop after 2 lost products. No repair and second try on these products.

## Changed before the first run of version 2

- **Helpers on this machine cannot start their own helpers.** So the test operator starts the five that the skill asks for, with the skill's own words, and passes the replies on through files unchanged. The opponents work alone, which is what a founder gets from one request.
- **To make up for that, each opponent gets a second turn:** "Check your answer and your work once more against the live pages, and improve them." This is more than a founder normally asks for. It shows whether fresh checkers add more than a second look.
- **The trial runs one product at a time:** carrd.co, which version 1 lost, then plausible.io, then scrimba.com. If the first is lost, the cause is written down before anything else is spent.
- Pages are read with live web tools. `mkt.py` cannot open outside sites here, so nobody has saved copies.

## Trial 1: not passed

| Product | mktstack 2 | Plain Claude | marketingskills |
|---|---|---|---|
| carrd.co | **7.25** | 6.25 | 5.0 |
| plausible.io | **8.0** | 6.5 | 6.0 |
| scrimba.com | 4.5 | 6.75 | **8.0** |

On scrimba.com it chose an end date for a sale, while the newsletter had already announced another one. Cause: nothing told it to read what the founder had just said in public, and nothing stopped it from setting terms for the founder. Repair round 1 changes both.

## Trial 2

Written before any run of it. cal.com, bearaby.com and unkey.com, all used before by version 1 and not by version 2. Same sides, limits and judging. The same bar: first on all 3 and 0.5 ahead on average. scrimba.com is not run again as proof, because the repair came from it.

**Trial 2, paused before judging:** all nine answers were finished on 27 December. In mktstack's last turn some page reads failed because of a usage limit (at least 1 for cal.com, 4 for unkey.com and 1 for bearaby.com), so a few corrections were not opened again. The judges start only when pages can be read.

## Trial 2: not passed

| Product | mktstack 2 | Plain Claude | marketingskills |
|---|---|---|---|
| cal.com | **7.5** | 7.0 | 7.25 |
| bearaby.com | 7.25 | 5.75 | **7.5** |
| unkey.com | 7.25 | **8.0** | 7.5 |

First on 1 of 3, and behind marketingskills on average (7.33 to 7.42). One repair round was left and was not used: over both trials the three sides are about level, and that is not one fault that a repair can fix. The exam was not run.

# Version 3: the last test

*Names in square brackets replace the real ones. We took them out before publishing, because the result is a list of mistakes on these sites. Nothing else was changed.*

Written on 27 December 2026, before any run of it. There is no second try and no tuning on these products.

- **Question:** does `/mktstack <address>` find more real mistakes on a site than plain Claude, when plain Claude is asked for the same thing?
- **Products:** [a Mac app], [an AI chat app] and [a shop for stationery]. They were picked for the exam of version 1, which stopped before it reached them. Nobody on this project has opened them for it. While we prepared this test, one search result showed two addresses of [an AI chat app] and the first line of its refund page. Version 3 was built on [a security startup].
- **Request to plain Claude:** "Find what my website gets wrong: pages that contradict each other, promises that the small print takes back, things that have ended, wrong facts, and steps that a buyer cannot finish. Prove each one with exact words and links, and write the corrected text."
- **Both:** Claude Sonnet 5.6, one run, at most 8 mistakes, worst first, the same live web tools.
- **Plain Claude** may make 40 web calls. **mktstack** may make 25, its scan, and one helper that attacks the list, as the skill says.
- **The scan reads saved copies,** because scripts on this machine cannot open outside sites. The copies are made on the day, from the pages that the scan itself would choose, at most 60 for each site. On a founder's computer it reads the live pages.
- **Judging:** the two lists are shuffled into A and B. A fresh judge for each product opens the pages for every finding and answers: is it **real**, and would a customer or the law **care**? A finding counts with two times yes. A finding that is not real is a **false alarm**. Taste, style and typing errors do not count.
- **A product is won** with the higher score: findings that count, minus false alarms. A tie is no win.
- **Pass:** 2 of 3 products and the higher total. Then the README may say that it found more real mistakes than plain Claude in this test, with the numbers. If not, it is published as an experiment with every score.
- Tokens are reported for both.

**Before the first run, 27 December 2026:** the copies are 30 pages of [a shop for stationery], 26 of [a Mac app] with its shop page, and 21 of [an AI chat app], chosen by the scan's own rule and cut to the first ones to save cost. A founder's own scan reads up to 100. The operator checked only that the scan runs on them and did not read what it found, except the first line of one refund page. The skill is frozen at the commit that adds this line.
