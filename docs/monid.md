# Optional: live data with your own Monid key

Every skill works without a key. With your own [Monid](https://monid.ai) key, the same skills can also read what a coding agent usually cannot reach. You pay Monid for what you use. mktstack gets nothing from it and is not part of Monid.

| What it adds | Price seen on 26 December 2026 |
|---|---|
| Reddit, X, YouTube and TikTok posts, comments and transcripts | Free, with daily limits |
| How many people search for a phrase in a month | About 1 cent for 20 phrases |
| Ads that a rival runs on Facebook and Instagram | $0.002 for each company |
| What ChatGPT answers a buyer | $0.004 for each question |
| Reviews on app stores and Google Maps, pages that do not open | A few cents or less, shown first |
| Website visits, and one work email address for a person you name | Shown first. The email address is free |

```
python3 <skill folder>/scripts/mkt.py data key      # paste the key in your own terminal, not in the chat
python3 <skill folder>/scripts/mkt.py data check    # shows each tool and its price. Runs nothing
```

In Claude Code the skill folder is `.claude/skills/mktstack`, in the others `.agents/skills/mktstack`. A paid lookup shows its price and runs only after you type yes in your own terminal. The agent has no option that skips this. An agent that set out to trick the script still could, because it runs as you, so keep only a small balance at Monid. mktstack starts no lookup that would pass $1 a day in a project. A bill can still be higher than the price shown. We saw that once, and it warns you when it happens. **We repaired App Store reviews, website visits and the email finder after they failed, and have not run them live since.** We have not tested if a key makes the answers better.
