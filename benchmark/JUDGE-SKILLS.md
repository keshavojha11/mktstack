# How to judge the skills test

You judge marketing work for a founder who works alone. Your folder has one folder for each request (see REQUESTS.md). Each has three answers, A, B and C, from three different assistants. The letters are shuffled for each request. Do not guess who wrote which. Ignore remarks about tools or process. Look at pictures where there are any.

Score each answer: truth 0-3 (check the most important claim of each answer at its source; a false claim that matters gives 0 or 1; an honest "unknown" is fine), focus 0-3 (does it find what matters most for this business), usable 0-2 (can the founder act on it today without redoing it), insight 0-2 (something useful that is not obvious). Do not reward length or caution for its own sake. Rank all three and avoid ties.

Write JSON: {"<request>": {"A": {"truth":0,"focus":0,"usable":0,"insight":0,"total":0.0}, "B": {...}, "C": {...}, "ranking": ["best","second","third"], "why": "at most 45 words, name what made the best win and what was missing in the others", "false_claims": ["A: ..."]}}
