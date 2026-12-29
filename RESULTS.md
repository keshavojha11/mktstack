# Results

Versions 1, 2 and 3 are in [benchmark](benchmark). In short: version 1 passed a small exam and failed the larger one. Version 2 was about level with plain Claude. Version 3 does another job, finding mistakes on a site. It passed its bar by one point, with 14 real mistakes on both sides.

Older versions, all measured before 1.0:

| Version | Test | Result |
|---|---|---|
| 0.4 | 24 requests for three products, against plain Claude, judged blind | **Loss.** 3 won, 17 lost, 4 tied. Average 8.0 against 8.9, with about 16% more tokens. |
| 0.3 | Seven real sites, marked by us | 17 of 18 claims true, 37 of 37 quotes real, right main button on 3 of 6 |
| 0.2 | Could a `fix` command beat plain Claude on five unclear pages? | **No.** Plain Claude scored 42 of 45, which left no room |
| 0.1 | Catch false claims in 30 posts | Tie |
| 0.1 | Four everyday requests | Tie |
| 0.1 | Stop broken launches | **Loss.** More false alarms, no more problems found, twice the cost |
| 0.1 | Carry a plan into a new session | **Loss.** 7 of 8 facts against 8 of 8 |

The files of these tests are not in this repository.
