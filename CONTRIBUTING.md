# Contributing

Small is a feature. Removing an instruction that changes nothing is as welcome as adding something.

```
python3 -m unittest discover tests
```

- **A skill must use live data, fresh readers or memory of this product,** and must not lose to plain Claude in the [benchmark](benchmark). If it only gives advice, it does not belong here.
- **Counts, locks and verdicts live in the script,** where they can be tested. Reading and writing belong to the agent.
- Everything needed at run time stays in `skills/mktstack/`. Python scripts use the standard library only.
- `SKILL.md` stays under 200 lines. Each skill has one short file, and skills do not load each other's.
- Do not use one agent's tool names in the skill.
- A platform limit needs an official source and the date you checked it.
- Change the version in `SKILL.md`, both `plugin.json` files and `CHANGELOG.md` together. A test checks this.
