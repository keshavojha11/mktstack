# clarity

Find out what a stranger takes from a page, or which of two they would choose.

**Its edge:** separate helper agents that know nothing. You know the product, so you cannot un-know it.

1. Write the right answer first: what it does and for whom.
2. One page, or two versions of your own: `mkt.py test clarity home --show <link> --expect "Reminds clients to pay, for freelancers"`. A version can also be `--show "text: headline | second line | button"`.
   Us or a rival: `mkt.py test faceoff vs-acme --show <ours> --show <theirs>`. Take the rival that the same buyer would pick for the same job. Search in the buyer's words to find it. A product that only looks alike is the wrong test.
3. Look at the pictures. Take a new one if a cookie banner or a loading screen covers the page.
4. Give each printed prompt to its own helper agent, word for word, on a small model. Save the replies in one file: `mkt.py save home <file>`, then `mkt.py mark home --got 1 --missed 2`. Two readers are enough to find a problem. More rarely say something new.
5. Always finish with the answer that the user asked for: what a stranger understands or chooses, the words on the page that cause it, and the new first screen written out. The readers find unclear words. You still have to judge what the page fails to sell.

No helper agents: follow what the script prints. Do not stop at "not tested".
