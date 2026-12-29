# mktstack

**Your home page says €64. Your store says €69. Nobody told you.**

mktstack reads your website, finds where it contradicts itself, and writes the fix. Then it finds people who need your product and writes the reply. You press send.

Marketing for founders who would rather be building. It works inside Claude Code. Free, MIT license, no account and no API key.

![A terminal: /mktstack reads a site and reports three mistakes, with the fix for each](docs/demo.gif)

## Start

```
npx skills add keshavojha11/mktstack -a claude-code
```

Open Claude Code in your product's folder and type your address:

```
/mktstack https://your-product.com
```

It tells you what it understood, shows the three worst mistakes on your site with the fix, and asks if it got you right. Answer "yes, it's mine" and it looks for people who need your product.

**After that, type `/mktstack` whenever you want your next step.** That is the only thing to remember.

You need [Node.js](https://nodejs.org) to install it, and Python 3.8 or later.

## What you get

From our test on a real Mac app. It found 8 mistakes, and all 8 were real. We are not part of the app, so we left its name out. Three of them:

**1. The home page and the store show different prices**
- Home page: "€64 / license"
- Store: "1 Pro License", €69
- **Fix:** €69 / license. Or change the store. You decide.

**2. The help page turns away buyers that the app supports**
- Help page: "we currently require iPhone 15 or newer"
- App Store: iPhone 13 or newer
- **Fix:** You need an iPhone 13 or newer.

**3. Three public pages still show template text**
- On the pages: "Feature A", "Add Text", "Placeholder text"
- **Fix:** Take them down until they are ready.

## How you use it

**The first time: `/mktstack <your site>`**
It reads up to 100 pages and finds prices, limits and promises that contradict each other, offers that have ended and links that lead nowhere. It opens each page again before it tells you, then writes the corrected text.

**From then on: `/mktstack`**
It remembers your product. It tells you the one or two things to do next, with the text ready to paste. First it looks through the last 7 days for people who need your product now, three at most. It checks the rules of that community, or gives you the link when it cannot open them, and writes the reply, the answers to expect and what to say next. Some days there is nobody. Then you get a small job that is easy to forget, such as the next fix for your site or a test of your signup.

**Finding people works best with a Monid key**
Without a key, your agent uses its normal web search. That often cannot open Reddit, so it finds fewer fresh posts. With [your own Monid key](docs/monid.md), mktstack searches Reddit and X from the last 7 days and reads the comments. Those searches are free, with daily limits. A paid lookup shows its price first and needs your yes. The website check needs no key.

**When you need one thing: just ask**
"Check my rivals' prices." "Write my launch post." "Why does nobody finish signup?" [See everything it can do](docs/skills.md).

It remembers what you tried and what came of it, so next week does not start from zero.

## Before you install

- **It does not post, send or pay.** It prepares the work and stops. You do the rest.
- **Your work stays with you.** It is plain text in `.market/` in your project, and Git ignores that folder. mktstack has no tracking. The AI model behind your agent sees the pages it reads, as always. The installer collects anonymous usage data unless you set `DISABLE_TELEMETRY=1`.
- **You can read all of it.** Short text files and Python scripts, with nothing else to download.
- **It takes a few minutes and uses tokens.** Our latest check of a large site took about 5 minutes. A check of 21 to 30 pages took about 316,000 tokens in our test. A larger site can take more.
- **It can be wrong.** 2 of its 18 findings in our test were not mistakes. Open both links before you change a page.
- **To remove it:** `npx skills remove mktstack`

## Does it beat plain Claude?

**At finding mistakes, about level.** On three real sites both found 14 that matter. mktstack raised 2 false alarms and plain Claude 3, and mktstack used about 2.4 times the tokens. We have not measured yet if its replies bring customers.

Use it if you want the routine: what to check, what you tried and who to answer next, without writing the prompt each time. [Every test, with the losses](benchmark).

## Why we built it this way

We read 1,152 threads, almost all on Reddit. 109 named a clear marketing need, and the most common was getting the first customers, in 39. So after the site check, `/mktstack` looks for people who need you. [What founders said](research/what-indie-founders-want.md)

## More

**Agents:** tested in Claude Code on a Mac. It installs in Codex, but nobody has run it there yet. [Cursor, Antigravity and others](docs/agents.md)<br>
**Something wrong?** [Open an issue](https://github.com/keshavojha11/mktstack/issues) with what you typed and what you got.

[All skills](docs/skills.md) · [Benchmark](benchmark) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)
