"""Shuffle the answers of a round into A, B and C: python3 blind.py <round> <seed>. Judges get only blind/<round>/<product>."""
import json
import random
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
round_, seed = sys.argv[1], int(sys.argv[2])
if (HERE / "keys" / f"{round_}.json").exists():
    sys.exit(f"keys/{round_}.json exists. Choose a new name for your round, so that an old result is not lost.")
random.seed(seed)
key = {}
for product in sorted(p for p in (HERE / "runs" / round_).iterdir() if p.is_dir()):
    sides = ["mktstack", "plain", "marketingskills"]
    random.shuffle(sides)
    key[product.name] = dict(zip("ABC", sides))
    for letter, side in zip("ABC", sides):
        target = HERE / "blind" / round_ / product.name / letter
        shutil.copytree(product / side, target)
        for file in target.rglob("*"):  # remove what gives a side away
            if file.suffix in (".md", ".txt", ".html", ".sh"):
                text = file.read_text(encoding="utf-8", errors="replace")
                text = re.sub(r"(?i)`?(\.\./)?mkt(\.py)? (move|status|result|look|quote|rivals|test)\b[^`\n]*`?", "(saved)", text)
                file.write_text(re.sub(r"(?i)/?mktstack|\.market/\S*|marketing-ideas|marketingskills", "(notes)", text), encoding="utf-8")
(HERE / "keys").mkdir(exist_ok=True)
(HERE / "keys" / f"{round_}.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
print("Shuffled:", ", ".join(key))
