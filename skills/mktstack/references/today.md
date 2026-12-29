# today

The daily round, in three parts: finish what is open, find at most three people who need this product now, and do one job that founders forget. The user needs about 15 minutes for it.

**Its edge:** memory of every past talk, the live thread and the live rules of the place. Run it each day: the second week is better than the first.

**First time here** (the script says so): do this once, in a few minutes, before you search.
   - Read the product's home, price and signup pages. Write down in one line each: what it does, for whom, what it costs, and **what it cannot do**.
   - Show these lines to the user and ask, in one message: Is this right? What is your connection to it: founder, on the team, or neither? Who was your best customer, and what did they say they needed? Where may you not write, or what may you not promise? If they do not answer, go on with what the pages say, and tell them.
   - Save the answers in `.market/brand.md`. Under "## Searches", write 8 to 12 short phrases that a person with this need types when they are stuck, in their words. Not the product's category, and not its name. Leave out what the product cannot do.
   - Then go on with step 3. The user must get people to talk to on the first day, not only a setup.

1. **Open talks first.** Run `mkt.py today`. For each open one, open the thread again. Did they answer? Write the next reply. Ask the user in one question what was sent and who signed up. They can answer in a line, such as "1 sent, 2 no, 1 signed up". For a new customer also ask how they heard of the product, and save it in the note. Save each: `mkt.py said t1 answered --note "asked about storage"`.
2. **Learn.** More of the places and needs that brought answers or customers. Leave a place that says STOP. Read `mkt.py quotes` and use the words that worked. Change "## Searches" in `.market/brand.md`: drop phrases that brought nobody twice, and add the words that real people used.
3. **Find new ones.** Search where the last answers came from, and one new place. Look for a person who asks or complains now. **Newest first: today, then yesterday, then the last 7 days.** An older thread counts only if someone in it still asks. With a Monid key, `mkt.py data threads "words of the need" --recent` gives only the last 7 days, newest first, and `mkt.py data comments <link>` reads a whole thread. Both are free. Always use `--recent` here: without it most results are months old. Run at least 8 phrases before you say that there is nobody.
4. **Three tests for each person.** Read the whole thread, with all comments. Drop the person if one test fails:
   - **Can it solve this exact need today?** Open the live product, stock, price or documentation page for the very thing that they name: the model, the country, the size. "The same kind of problem" fails.
   - **Is it still open?** Nobody has solved it, and the person has not chosen something else.
   - **Does a reply add something new?** If a comment already says it, there is nothing to say.

   Save each one that you drop, so that nobody reads it again: `mkt.py skip <link> --why "needs a first client, not testimonials"`.

   **Nobody passed?** Do not lower the tests. Look for one good place that people reach by search instead: search the web for three buyer questions, such as "best way to collect testimonials reddit" and "<rival> alternative". Take a discussion on the first page that lacks a good, current answer. Its reader is the next person who searches, not the one who asked. You may not be able to see if it is open for comments: then say so. Check the rules, write the reply and save it with `--still-open "on the first page for <question>, <date>"`. Tell the user that it is an old thread, and that this is slower. If that fails too, say that there is nobody today. The job of the day is then the main part of the answer.
5. **Read the rules of the place** before you write: its own rules page, not an article about it. If it does not open for you, ask the user to open the link and paste the rules. Until then, only a reply that helps, without product name or link. Save: `mkt.py rules "r/example" --words "exact rule" --link <rules page> --allows help`. If the place does not want text written by AI, give the facts in a list and let the user write.
6. **Write the talk,** one file for each person, `.market/talks/<name>.md`:
   - **They said:** exact words, link, date.
   - **Rules here:** the exact rule, and what it lets us do. Not read? Say so, with the link, and that the user reads them before posting.
   - **Post this:** the reply. It answers the question first and is useful to someone who never buys. Under 120 words, in the tone of that thread. Where the rules allow the product: "I work on X" in the same sentence, and only if the user said that they do. Someone with no connection does not name the product as if by chance. Only facts that you opened today. The user must be able to say it truthfully: never write "I had this too" for them.
   - **We expect:** the two or three most likely answers, a doubtful one among them.
   - **Then say:** the finished reply to each. Name the product only where the rules allow it. Rules not read? Mark that reply "only if the rules allow it".
   - **Stop when:** they say no, or 7 days of silence. No second message.
7. **Save it.** `mkt.py talk <link> --place "r/example" --posted 2027-01-05 --need "exact words" --solves "what they can do" --proof <live page> --reply .market/talks/a.md --kind help`. If the script refuses, it says why. Do what it says. Do not change a date or a rule to get past it.

8. **One job.** The script names THE JOB FOR TODAY. Read `references/<job>.md` and do a small, finished piece of it: `signup` tries the way to signup or checkout as a buyer, `seo` writes one page or says why none is worth it, `listings` writes at most three entries, `results` asks what brought customers, `site` is the check in SKILL.md. Use what you read today. Save it as a move if a result will follow, then run `mkt.py did signup`, with the name of the job. Never do two in one day.

**The answer:** what came back since last time. Then a table of every thread that you read in full: reply or skip, how old it is, and the reason in a few words. Then each new person: the link, the text to post, and what to say when they answer. Then the job of the day: what you found or made, and the one thing that the user must do. Nobody today is an honest answer, but never the whole answer. Close with when to come back.

**Each day by itself:** if the agent can run on a schedule, offer to set up `/mktstack today` for each morning in this folder. It prepares. The user posts.
