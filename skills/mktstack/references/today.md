# today

What plain `/mktstack` does. Finish what is open, find at most three people who need this product now, and do one small job.

**Its edge:** memory of every past talk, the live thread and the live rules of the place.

Run `mkt.py today` first. It says what is known, what is open and which small job comes next. **Setup not done?** Ask for the address and do the first run in SKILL.md. **Setup done?** Read `.market/brand.md` and ask none of it again. A saved step whose date has not come stays open. If the script allows one question, put it at the end.

1. **Open talks first.** For each one, open the thread again. Did they answer? Write the next reply. Ask the user in one question what was posted and who signed up. For a new customer also ask how they heard of the product, and save it in the note. Save each: `mkt.py said t1 answered --note "asked about storage"`.
2. **Learn.** More of the places and needs that brought answers or customers. Leave a place that says STOP. Read `mkt.py quotes` and use what worked. Change "## Searches" in `.market/brand.md`: drop phrases that brought nobody twice, and add the words that real people used.
3. **Find new ones.** No "## Searches" in `.market/brand.md` yet? Write 8 to 12 short phrases there that a person with this need types when they are stuck, in their words. Not the category or the product's name. Then search where the last answers came from, and one new place. Look for a person who asks or complains now. **Newest first: today, then yesterday, then the last 7 days.** An older thread counts only if someone in it still asks. With a Monid key, `mkt.py data threads "words of the need" --recent` gives only the last 7 days, newest first, and `mkt.py data comments <link>` reads a whole thread. Both are free. Always use `--recent` here. Run at least 8 phrases before you say that there is nobody.
4. **Three tests for each person.** Read the whole thread, with all comments. Drop the person if one test fails:
   - **Can it solve this exact need today?** Open the live product, stock, price or documentation page for the very thing that they name: the model, the country, the size. "The same kind of problem" fails. So does a fit that needs a workaround or an account somewhere else, and a price clearly above their budget. If your honest advice would be to use a rival, this test has failed. Do not write a reply that sends a customer to a rival.
   - **Is it still open?** Nobody has solved it, and the person has not chosen something else.
   - **Does a reply add something new?** If a comment already says it, there is nothing to say.

   Save each one that you drop, so that nobody reads it again: `mkt.py skip <link> --why "needs a first client, not testimonials"`.

   **Nobody passed?** Do not lower the tests. Search the web for three buyer questions instead, such as "best way to collect testimonials reddit" and "<rival> alternative". Take a discussion on the first page that lacks a good, current answer: its reader is the next person who searches. Save the reply with `--still-open "on the first page for <question>, <date>"`. Tell the user that the thread is old and that this is slower. If that fails too, there is nobody.
5. **Read the rules of the place** before you write: its own rules page, not an article about it. If it does not open for you, ask the user to open the link and paste the rules. Until then, only a reply that helps, without product name or link. Save: `mkt.py rules "r/example" --words "exact rule" --link <rules page> --allows help`. No AI text allowed there? Give the facts in a list and let the user write.
6. **Write the talk,** one file for each person, `.market/talks/<name>.md`:
   - **They said:** exact words, link, date.
   - **Rules here:** the exact rule, and what it lets us do. Not read? Say so, with the link, and that the user reads them before posting.
   - **Post this:** the reply. Keep this exact label: the script checks the text under it. Your sources go above it. Under 120 words, in the tone of that thread. Where the rules allow the product: "I work on X" in the same sentence, and only if the user said that they are the founder or on the team. Otherwise no reply names the product or claims a connection, also not the prepared answers. The script catches most of it, not all. Only facts that you opened today. The user must be able to say it truthfully: never write "I had this too" for them.
   - **We expect:** the two or three most likely answers, a doubtful one among them.
   - **Then say:** the finished reply to each. Name the product only where the rules allow it and the connection is confirmed. Rules not read? Mark that reply "only if the rules allow it".
   - **Stop when:** they say no, or 7 days of silence. No second message.
7. **Save it.** `mkt.py talk <link> --place "r/example" --posted 2027-01-05 --need "exact words" --solves "what they can do" --proof <live page> --reply .market/talks/a.md --kind help`. If the script refuses, do what it says. Do not change a date or a rule to get past it.

8. **One small job.** The script names it. If it is the next fix from the site check, look on the live page that it is still wrong, and give the text to paste. Otherwise read `references/<job>.md` and do a small, finished piece of it: `signup` tries the way to signup or checkout as a buyer, `seo` writes one page or says why none is worth it, `listings` writes at most three entries, `results` asks what brought customers, `site` is the check in SKILL.md. Save it as a move if a result will follow, then run `mkt.py did signup`, with the name of the job.

**The answer.** The user reads the first lines and acts. Put what they must do at the top:

> **<Name>: <n> thing(s) to do, about <n> minutes**
> What came back from earlier posts, in one or two lines. Leave this out if there is nothing.
>
> **1. Answer this person**
> Who they are and what they need, in their words, with the link and how old it is. "Read the rules first: <link>. They did not open for me." if that is so.
> The text to post, in a quote, ready to copy.
> **If they answer:** the likely answers, each with the reply. Short.
>
> **2. <The small job, as a thing to do>**
> What you found and proved, or made, and the text or link. What is "not sure" is a question under "Only you know", never a mistake and in no count.
>
> I read <n> threads and skipped <n>: <the two most common reasons, in plain words>. Say "why" to see them all.
>
> When it is done, say "posted" or "skipped". **For your next step, type `/mktstack`.**

That last line always stands there. For a fix, say "fixed". Part 2 only if the script names a job for now. Not known if the product is theirs? Add under the reply, once: "It does not name <name>. If it is yours, say so, and I can name it where the rules allow." At most two things. The user says "posted"? Save it with `mkt.py said t1 sent`. "Skipped"? `mkt.py said t1 skipped`. "Why"? Show the table of every thread with its age, reply or skip, and the reason. **Nobody to answer?** Say it in one line, then the small job comes first. There is always one.

**By itself:** if the user has come back on two other days, and the agent can run on a schedule in this folder, offer it once: it prepares the next step each morning, and the user posts.
