# signup

Find where a new visitor gets stuck.

**Its edge:** a fresh visitor, and the live page.

Signup means an order for a shop, an install or a download for an app, a booking for a place.

1. **Walk it.** Send a helper agent that knows nothing: "You heard about <link> and want to <goal>. At each screen say what you expected, what you saw and what you doubted. Stop before anything creates an account, sends or pays." Without one, walk it yourself.
2. Compare what each button promises with where it goes and with the docs: free or card needed, which plan, which product, what the first screen asks. `mkt.py look <link>` says if the main button goes to the login page.
   A fault that you see in the page's code on the way needs the proof in step 4 of the check in SKILL.md, before you report it. Not sure? Then it goes under "Only you know", not among the faults.
3. Follow the quickstart as written and look for the step that fails.
4. For screens behind an account, read the code if you have it. Otherwise ask the user to go through it once.
5. Rank the places where people stop. Fix the first one: the new text, link or code, ready.
