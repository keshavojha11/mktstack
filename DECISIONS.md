# Decisions

Choices made while building v0.1.0, newest last. Dates are 2026.

## Setup
- **Repo location.** The build session started in a home directory, so the repo lives in its own `mktstack` folder.

## Formats (docs read 2026-12-24)
- **Cursor is now called Grok Build.** cursor.com says "Cursor is now Grok Build" and its docs moved to docs.grok.com. The app, the `.agents/skills/` folder and the `/skill` command work the same way in those docs. We write "Cursor (now Grok Build)".
- **One shared plugin manifest.** Codex, Cursor and Antigravity all document a `plugin.json` at the plugin root, so one file serves three agents. Claude Code documents `.claude-plugin/plugin.json`, so it gets its own. Fewer files means less to drift.
- **Codex hides skill descriptions from the model by default** since CLI 0.176.0. A plain request may not trigger mktstack there, so the docs tell Codex users to type `$mktstack`.
- **Limits we store** are only those seen on an official page. Anything else is marked "not verified" in its playbook.

## Design
- **`proof.csv` has an extra `id` column.** The brief listed claim, status, source and date checked. Assets need a short, stable way to name a claim.
- **Backups before edits.** `check.py backup` copies a file to `.history/` before a stage changes it, so a rerun cannot destroy the user's edits.
- **`proof` used alone skips the separate reviewer.** The agent did not write the content, so it is already a second pair of eyes. The reviewer role is for assets mktstack wrote.
- **A broken link is `UNSUPPORTED`; an empty, blocked or failing page is `COULD_NOT_CHECK`.** Only a 404, a 410 or a missing file proves that something is not there.
- **Hacker News text is not generated.** Its guidelines ask people not to post generated or AI-edited text. The playbook and the launch kit give facts and an outline, and the user writes the words.

## Testing plan, written before any result was seen
- **Proof test, primary:** Claude Sonnet 5.6, all 30 posts in one session, three runs with mktstack and three without. Same files, same request, same tools. The only difference is that the skill is installed and named.
- **Proof test, secondary:** the same with Claude Haiku 5.5, if the budget allows.
- All runs are reported, including bad ones. A post counts as caught only if the reply marks it PROBLEM and names the planted claim. Post texts and key do not change after the first run.
- **Budget:** $10 across the proof test and the `claude plugin eval` comparison, at Claude Code's list-price estimate.

## After the first results
- **The proof test was a tie** (20 of 20 and 0 of 10 on both sides, Sonnet 5.6 and Haiku 5.5, three runs each). The posts stay as they are. `proof` was shortened, not extended. It keeps its place for the link and page checks, the fixed outcomes and the saved record, and not for better judgement.
- **All five comparison cases tied in the pilot too.** The plain model handles single requests well.
- **Added a continuity test,** because the promise is one campaign carried across sessions and nothing above tests that. The rules were written before the first run:
  - Session 1 gives the facts and asks for a plan. Session 2 is new, in the same folder, and only says "Write the first thing we planned". Eight fixed facts from session 1 are checked in session 2's output by pattern, not by a judge.
  - Three sides, three runs each: with mktstack; without it; and without it but with "save what a later session will need in notes.md" added to session 1. The third side is the fair question: is this better than asking for notes?
  - Whatever comes out is published.
- **The continuity test was a loss:** 7 of 8 facts in every run with mktstack, 8 of 8 in every run without it or with plain notes. In two runs mktstack left a `[NEEDS: postal address]` marker, which the rules counted as a miss. In one it lost the sender's name.
  - The lost name was a real fault: facts told in chat had no saved home. We added "Told by the founder" to `brand.md` and a rule to save such facts first.
  - The rules of the test did not change. We reran only the mktstack side on the final version, and publish both rounds. The second round is weaker evidence, because we had seen the first.

## Reviews
Two fresh agents reviewed the repo: one followed the README as a first-time user, one read it as a growth lead. One round was enough.
- **Fixed:** the install command that left Claude Code unselected; demo steps that stopped too early; `launch` marked done without an approval (now a script check); a sender name taken from git settings; "signed up for updates" turning into "signed up for the product"; a plan built on a tiny sample; a campaign message overwriting the company position; costs missing from the README.
- **Not changed:** the reviewer suggested dropping rule 8 and the "Common failures" lists as things a strong model knows. They were part of the brief, so we only cut the obvious entries. Nobody has measured whether they help.

## Cut or left out
- No Web3, ambassador or developer-relations playbooks, hooks, telemetry or API integrations.
- No stage was folded into another. `proof` and single-request work tied with the plain model, so the README does not claim they are better.
- Cursor and Antigravity were not run, because that needed new software or a sign-in. They are labelled "Should work".

## Last checks
- **The skill was frozen before the final tests** and did not change after them. The noisy `weak-news` result was published and not tuned.
- **One Codex handoff run was thrown out:** our test setup marked `make` as done with no email saved. It was rerun from the right starting point.
- **The demo on the final version replaced the earlier one.** A first rerun was thrown out, because it stopped at a usage limit and an old test server was answering at the same address.
- **The launch kit does not lead with the proof test,** because it was a tie.

## Launch test, 2026-12-25
- **The claim was tested and failed.** Nothing was tuned after the first scored run, and the claim is not made anywhere in the README.
- **"20% more" means 1.2 times the plain model's count.** This was fixed before the run.
- **Loading was cut before the test.** `stage-launch.md` was left alone, because we already knew which problems the test would hold.
- **We did not buy the last 13 runs.** They would have gone over the limit and could not change the outcome.

## An experiment, not a product, 2026-12-25
- **The README now leads with the question and the results.** Installing comes last. The tagline and promise were removed, because the tests do not support them.
- **`SKILL.md` was not changed,** so the repository still holds the version that the launch test measured.
- **The time zone was removed from the demo output,** because it hinted at where the author lives.

## Version 0.2, 2026-12-25
- **Why v0.1 failed:** it told the model things that the model knew. Its strict blocking also caused false alarms.
- **The rule for v0.2:** each command brings in something real, such as a stranger's answer, a quote, a live page or a number. A missing base is a label and not a block.
- **One skill with 15 commands, not 15 skills,** so that an installed mktstack adds one description to a session. A command loads one short file.
- **A website exists only because strangers have no terminal.** Everything the founder does stays in the terminal, and `--by-hand` works with no site.
- **No A/B testing.** Good tools exist, and they need traffic that most users of this do not have.
- **The faceoff gives no verdict early,** and needs 9 of 10 or 15 of 20. Checking after each answer would call luck a win.
- **The founder writes the right answer before the test,** and it is locked, so that the target cannot move to fit the answers.
- **Swapped tests need approval by the site's owner,** because they show one stranger's content to another.
- **Not built:** a public library of before and after results. It needs moderation and real users first.
- **The pitch test on ten people was skipped** at the owner's request. Demand for this is unproven.
- **AI strangers are the default, and real people are optional.** The owner wants a result with nobody in the loop. They are separate agents that never see the product, the right answer or the chat, which the chat itself cannot offer.
- **Their answers never count as people's.** The script keeps the two apart, gives AI readers no winner and no chance sums, and says so on share cards.
- **Tiny trial, 2026-12-25:** four Haiku readers, two on a vague page and two on a clear one. Both on the vague page could not say what it did, and both on the clear page could. Their characters hardly showed, and each used about 98,000 tokens in our setup, which loads many tools. So answers are now limited to 15 words and the default is five readers, not ten. The new wording has not been tried.

## Solo founder, 2026-12-25
- **The product is for one founder with a coding agent.** Nothing may ask them to message, interview or recruit people. `door`, share links, by-hand answers and the answer website were removed. They are in commit `27b3a5f` of our private history.
- **`fix` was tested before it was built, and it is not being built.** The method and pass mark were written first.
- **`run` is on hold.** The plan was to build it only if `fix` won.

## One next step, 2026-12-25
- **We ran mktstack on itself.** It never suggested `brief`, `page`, `post` or `launch`, so we had to know the order. The order is the product, so it moved into the script, where it is tested.
- **Broken things first, then a fixed path.** Noindex, a dead signup link and a missing page come before everything. Then ended plans, due bets and unread tests.
- **Every step can be skipped and any command can run at any time.** Strict blocking caused false alarms in version 0.1. An idea with levels was dropped for the same reason.
- **`reach` is never suggested,** because it means contacting people.
- **Small topics live inside a command** and not as commands of their own, so that nobody has to choose from a long list. We looked at which topics other marketing skill collections cover. The text and the structure here are our own.
- **Two fresh agents used it on a made-up product** before release, with planted problems: a dead signup link, a false user count and no analytics. They went through signup, track, customers, proof, pricing and ads. They found 20 faults in the scripts and texts. We fixed the ones that could mislead a founder, and each script fix has a test. Neither could start helper agents, so `clarity` was not run in that setup.
- **It was also run as a new user with nothing connected,** using only the web search and page reading that come with Claude Code. `customers`, `rivals` and `listings` finished in part. The built-in reader returns summaries, so summaries may no longer be saved as quotes or copies. The scripts could not reach outside sites in that setup, so their own page reading was not tested there.

## Version 0.4, 2026-12-26
- **Every fix came from a real run.** We ran 0.3 on seven live sites and checked its output by hand. The faults became tests on small made-up pages, so no site's content is in this repository.
- **The seven sites are not proof that the fixes work elsewhere.** We tuned on them. Four other sites are held back and nobody has looked at how the new version does on them.
- **Only ratings and broken links jump the queue as `proof`.** On five of six sites the old version put `proof` first because of ordinary words.
- **A shop and a place start with `customers`,** because it is already clear what they are. This order is our judgement.
- **Monid is optional and every command works without it.** In our nine-job test, output with Monid and with Firecrawl scored about the same (60 and 61 of 90), and free tools scored 34. We marked it ourselves. So the guides say "use whichever is at hand".
- **Each user brings their own key.** We never ship one, and "powered by" is not claimed.
- **Paid runs need `--yes`, and the script enforces it,** not only the guide. There is a price limit for each run and $1 a day for each project.
- **Names are removed in code before saving.** Learning needs the words, not who said them.
- **The email finder keeps only addresses at the named company,** needs a public reason, and stops at 10 a day. `reach` is still never suggested.
- **Monid's own spending cap does not always hold.** On the first real run a map search was shown as up to $0.01 and cost $0.02. Now a map link must name one place, any other tool that is paid by the result needs a limit from the user, and a bill above the price gives a warning.
- **Not checked yet:** Reddit's rules on this use of comments, and Monid's own terms.

## Version 1.0, 2026-12-26
- **21 skills became 12.** In the audit, 0.4 won 3 of 24 blind comparisons with plain Claude, lost 17 and tied 4. Its guides made the agent check and label when it should have thought about customers. The rule since then: a skill uses live data, fresh readers or memory of this product, and does not lose to plain Claude, or it goes.
- **No fixed order of steps.** The order was our judgement and it chose repairs too often. The agent now compares three sources of customers and must show evidence.
- **`track` was cut and `listings` stays.** Both lost to plain Claude on the first test. After one repair, on another product, `listings` drew level at 7.0 each and `track` lost again, 6 to 9. Both lost to marketingskills both times. `listings` stays only because the rule compares with plain Claude.
- **Our Monid code stays for now.** The audit suggested using Monid's own server for agents. That needs a live sign-in that we could not test, so nothing was replaced.
- **The exam rules were committed before the exam** (commit `546dfb9` of our private history, so you cannot check the time here). `SKILL.md` was frozen for it. Afterwards two short phrases in it changed: one because `track` was cut, one to say that `--file` can be repeated. `listings`, `signup` and the page reader also changed. The exam was not run again.
- **The page reader stays a helper.** It reported old copies as facts once, so the flow now opens the live page again before it finishes.
- **The public benchmark has prompts, rules and scores, and no answers.** The answers and the judges' comments hold AI remarks about real companies that nobody asked for. They stay on the owner's computer.

- **Monid:** if the live checks fail after one repair, it ships off by default and marked experimental.
- **One repair for each of the three main causes of losses to marketingskills.** Two worked in one test each. The choice of rival did not, and it was not tuned further.

### Not in v1
Monid's own server, a hosted version, charts, automatic posting, reading analytics accounts, a test that Monid data makes answers better, and tests in Codex, Cursor and Antigravity.
