"""Fails if the manifests, the command list, the files and the script drift apart."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "mktstack"
sys.path.insert(0, str(SKILL / "scripts"))
import mkt  # noqa: E402

TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")
FRONT = re.match(r"---\n(.*?)\n---\n", TEXT, re.S).group(1)
COMMANDS = re.findall(r"(?m)^\| [A-Za-z]* ?\| `([a-z]+)` \|", TEXT)


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class AdapterTest(unittest.TestCase):
    def test_header_is_valid_yaml(self):
        """A colon and a space inside a plain value stops the installer from finding the skill."""
        text = (Path(__file__).resolve().parent.parent / "skills/mktstack/SKILL.md").read_text(encoding="utf-8")
        for line in text.split("---")[1].strip().splitlines():
            value = line.split(":", 1)[1].strip()
            if value and value[0] not in "\"'":
                self.assertNotIn(": ", value, line[:60])
                self.assertNotIn(" #", value, line[:60])

    def test_versions_match(self):
        version = re.search(r'version: "([^"]+)"', FRONT).group(1)
        self.assertEqual({load("plugin.json")["version"], load(".claude-plugin/plugin.json")["version"]}, {version})
        self.assertIn(f"## {version}", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_manifests_agree(self):
        shared, claude = load("plugin.json"), load(".claude-plugin/plugin.json")
        shared.pop("$schema")
        self.assertEqual(shared, claude)
        market = load(".claude-plugin/marketplace.json")["plugins"]
        self.assertEqual([(p["name"], p["source"], p["description"]) for p in market], [("mktstack", "./", claude["description"])])

    def test_every_command_has_a_file_and_is_in_the_docs(self):
        self.assertEqual(len(COMMANDS), 14)
        self.assertEqual(sorted(COMMANDS), sorted(path.stem for path in (SKILL / "references").glob("*.md")))
        self.assertEqual(COMMANDS, mkt.COMMANDS)
        listed = re.findall(r"(?m)^\| (?:\*\*\w+\*\*)? ?\| `(/?[a-z]+)` \|", (ROOT / "docs" / "skills.md").read_text(encoding="utf-8").replace("`/mktstack` |", "`today` |"))
        self.assertEqual(listed, COMMANDS)

    def test_skill_shape(self):
        self.assertLess(len(TEXT.splitlines()), 200)
        self.assertLessEqual(set(re.findall(r"(?m)^([a-z-]+):", FRONT)), {"name", "description", "license", "compatibility", "metadata"})
        self.assertLessEqual(len(re.search(r"description: (.*)", FRONT).group(1)), 1024)

    def test_script_examples_in_the_skill_are_real(self):
        """Every mkt.py example with options must be accepted by the script's own parser."""
        parser, seen = mkt.build(), 0
        for path in SKILL.rglob("*.md"):
            for line in re.findall(r"`mkt\.py ([a-z]+ [^`]+)`", path.read_text(encoding="utf-8")):
                if "..." in line and "--" not in line:
                    continue
                words = [word.strip('"\'').replace('<command>', 'write') for word in re.findall(r'"[^"]*"|\'[^\']*\'|<[^>]*>|\S+', line)]
                with self.subTest(file=path.name, line=line):
                    parser.parse_args(words)
                seen += 1
        self.assertGreaterEqual(seen, 20)

    def test_every_skill_names_its_edge(self):
        """Something that plain chat does not have: live data, fresh readers or memory of this product."""
        for command in COMMANDS:
            text = (SKILL / "references" / f"{command}.md").read_text(encoding="utf-8")
            self.assertRegex(text, r"\*\*Its edge:\*\* .*(live|fresh|separate|opens|tried|past|own facts)", command)
            self.assertLess(len(text.split()), {"next": 1400, "today": 1350}.get(command, 400), command)

    def test_names_no_single_agent_features(self):
        for path in SKILL.rglob("*.md"):
            self.assertIsNone(re.search(r"\$ARGUMENTS|CLAUDE_|AskUserQuestion|WebFetch|TodoWrite|allowed_tools|\$\{", path.read_text(encoding="utf-8")), path.name)

    def test_stored_limits_have_a_source_and_date(self):
        for name, rule in load("skills/mktstack/assets/limits.json").items():
            if name != "no-fixed-limit":
                self.assertRegex(rule["source"], r"^https://")
                self.assertRegex(rule["checked"], r"^\d{4}-\d\d-\d\d$")


if __name__ == "__main__":
    unittest.main()
