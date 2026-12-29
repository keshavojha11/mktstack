# seo

Be the answer when a buyer searches or asks an AI.

**Its edge:** live results, volumes and crawler rules.

1. **Can it be read?** `mkt.py look <link>` checks noindex, robots.txt, the sitemap, title, description, headline and structured data. Also open `/llms.txt`, the docs' own sitemap and the pages that a buyer needs. It reads the page's own head and the header. Before you report noindex, search for the page too, as step 4 of the check in SKILL.md says. "Not sure" is not a mistake: it goes under "Only you know". Fix what blocks reading. Ignore the rest.
2. **What do buyers type?** Use customers' words. With a Monid key: `mkt.py data volume "phrase" "phrase" --country us` for 15 to 20 at once (about 1 cent). Without one, look at what ranks and at the suggested searches, and write "volume not known".
3. **Who is shown now?** Search each phrase. Note if lists, forums, rivals or docs win, and if the user is named. With a key: `mkt.py data answer "best way to ..."`. Read what others say about the product in those results. An old or wrong description on another site is often the cheapest thing to fix.
4. **Map each search to a page:** an existing page to improve, or a new one. Look in `.market/site/pages.txt` before you call a page missing. Choose three searches by fit first, then by volume and by how weak the present results are.
5. **Write or skip.** Write a page only if buyers search for it, you can say something that the present results do not, and it is not on the site yet. If one is missing, say "skip" and why. Never make pages in bulk: founders lost their whole place in Google with daily automatic articles. One good page a week is much. If the user has Search Console, ask for its export of searches and start with a page that is already shown and rarely opened.
6. **Write that page now:** title, description, headline, first paragraph that can be quoted alone, and the parts below it.

Search takes weeks or months. Nobody can promise a place.
