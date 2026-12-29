# Agents

mktstack is one skill in the open Agent Skills format, so there is one copy for every agent.

| Agent | In a project | For all your projects | Source |
|---|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | [docs](https://code.claude.com/docs/en/skills) |
| Codex | `.agents/skills/` | `~/.agents/skills/` | [docs](https://learn.chatgpt.com/docs/build-skills) |
| Cursor (now Grok Build), app | `.agents/skills/` or `.cursor/skills/` | `~/.agents/skills/` or `~/.cursor/skills/` | [docs](https://docs.grok.com/build/agents-window/skills) |
| Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` or `~/.agents/skills/` | [docs](https://antigravity.google/docs/skills) |

These places were checked on 24 December 2026.

**Status.** Version 3 was used by Claude Sonnet 5.6 agents in our benchmark. They read the skill from `.claude/skills` and followed it. In the released Claude Code on a Mac, version 2 installed and ran in full. Version 3.1 ran both main commands there in full. In Codex it installed and has not been run yet, because the test account did not support the selected model. Nobody has tried it in Cursor or Antigravity yet. Its scripts pass their tests with Python 3.8 and later on Linux.

**The second look and fresh readers** need an agent that can start separate helper agents. Without them, mktstack says so and does the best it can.

**Network.** Some agents block the internet for scripts. If `mkt.py scan` or `mkt.py data` cannot reach a site, run the same command in your own terminal, in the same folder. The agent can read what it saved.

**Codex** may not start the skill from a plain request. Type `$mktstack`.

**Without Node:** copy `skills/mktstack` into the folder in the table.

**As a plugin:** in Claude Code, run `claude plugin marketplace add keshavojha11/mktstack`, then `claude plugin install mktstack@mktstack`. In Codex, run the same two commands as `codex plugin marketplace add` and `codex plugin add`.

## Try it in an agent

Use a project with a live page.

1. `/mktstack <address>` should say how many pages it read, and end with at most eight mistakes, each with both links and the corrected text.
2. `/mktstack` again should look first whether those mistakes are fixed.
3. `/mktstack clarity` should start separate agents, show their words, and end with a new first screen.

Please report what happened, with the agent's version and your operating system.
