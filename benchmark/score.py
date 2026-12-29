"""Count the scores of a round: python3 score.py exam (also dev1, dev2, skills, retest, fix, final, final-skills)."""
import json
import sys
from collections import defaultdict
from pathlib import Path

SIDES = ("mktstack", "plain", "marketingskills")
name = sys.argv[1] if len(sys.argv) > 1 else "exam"
data = [row for row in json.loads((Path(__file__).parent / "scores.json").read_text(encoding="utf-8")) if row["round"] == name]
if not data:
    sys.exit(f"No scores for {name}")
tasks = defaultdict(lambda: defaultdict(list))
for row in data:
    tasks[row["product"], row["request"]][row["side"]].append(row["total"])
mean = {task: {side: sum(v) / len(v) for side, v in sides.items()} for task, sides in tasks.items()}
print(f"{'average of all runs':28}" + "".join(f"{side:>17}" for side in SIDES))
for (product, request), sides in mean.items():
    print(f"{product + ', ' + request:28}" + "".join(f"{sides[side]:>17.2f}" for side in SIDES))
print(f"{'average':28}" + "".join(f"{sum(m[side] for m in mean.values()) / len(mean):>17.2f}" for side in SIDES))
print("mktstack best of three:", sum(all(m["mktstack"] > m[o] for o in SIDES[1:]) for m in mean.values()), "of", len(mean))
for other in SIDES[1:]:
    gap = [m["mktstack"] - m[other] for m in mean.values()]
    print(f"against {other}: {sum(g >= 0.5 for g in gap)} won, {sum(g <= -0.5 for g in gap)} lost, {sum(abs(g) < 0.5 for g in gap)} closer than 0.5")
runs = sorted({row["run"] for row in data})
if len(runs) > 1:
    print("\nevery run: mktstack / plain / marketingskills")
    for (product, request), sides in tasks.items():
        margin = mean[product, request]["mktstack"] - max(mean[product, request][o] for o in SIDES[1:])
        verdict = "lost" if margin <= 0 else f"won by {margin:.2f}" + (", narrow" if margin < 0.5 else "")
        print(f"{product + ', ' + request:28}" + "   ".join(" / ".join(f"{v:.2f}" for v in run) for run in zip(*(sides[o] for o in SIDES))) + f"   {verdict}")
