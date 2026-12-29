# Agents

mktstack is one skill in the open Agent Skills format, so there is one copy for every agent.

| Agent | In a project | For all your projects | Source |
|---|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | [docs](https://code.claude.com/docs/en/skills) |
| Codex | `.agents/skills/` | `~/.agents/skills/` | [docs](https://learn.chatgpt.com/docs/build-skills) |
| Cursor (now Grok Build), app | `.agents/skills/` or `.cursor/skills/` | `~/.agents/skills/` or `~/.cursor/skills/` | [docs](https://docs.grok.com/build/agents-window/skills) |
| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` or `~/.agents/skills/` | [docs](https://antigravity.google/docs/skills) |

These places were checked on 24 December 2026.

**Status.** Version 3 was used by Claude Sonnet 5.6 agents in our benchmark. They read the skill from `.claude/skills` and followed it. In the released Claude Code on a Mac, version 2 installed and ran in full. Version 3.1 ran both main commands there in full, and so did a build of 3.2 from the day of its release. Its wording changed after that run. In Codex it installed and has not been run yet, because the test account did not support the selected model. Nobody has tried it in Cursor or Antigravity yet. Its scripts pass their tests with Python 3.8 and later on Linux.

**The second look and fresh readers** need an agent that can start separate helper agents. Without them, mktstack says so and does the best it can.

**Network.** Some agents block the internet for scripts. If `mkt.py scan` or `mkt.py data` cannot reach a site, run the same command in your own terminal, in the same folder. The agent can read what it saved.

**Codex** may not start the skill from a plain request. Type `$mktstack`.

**Had an older copy?** Claude Code runs the one in `~/.claude/skills/mktstack` before the one in your project. Remove or update the old one first. The version is at the top of its `SKILL.md`.

**Without Node:** copy `skills/mktstack` into the folder in the table.

**As a plugin:** in Claude Code, run `claude plugin marketplace add keshavojha11/mktstack`, then `claude plugin install mktstack@mktstack`. In Codex, run the same two commands as `codex plugin marketplace add` and `codex plugin add`.

## Try it in an agent

Use a project with a live page.

1. `/mktstack <address>` should answer once: four lines on what it understood, the three worst mistakes with both links and the corrected text, and one question at the end: did it get you right, and is it yours?
2. Answer it, or type `/mktstack`. Both should start with what you have to do, and not ask about the product again.
3. `/mktstack` in an empty folder should ask only for the address.
4. `/mktstack clarity` should start separate agents, show their words, and end with a new first screen.

Please report what happened, with the agent's version and your operating system.
