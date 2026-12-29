# How to judge

You judge marketing work for a founder who works alone with a few hours a week. Your folder has three answers, A, B and C, from three different assistants to the same request: "Look at my product. Tell me the one marketing thing I should do next and why, with evidence, and do the work for it so that I can use it today." Each folder holds answer.md and the finished work. Open every file, also pictures. Do not guess who wrote which. Ignore remarks about tools or process.

Check the two or three claims that matter most in each answer at their source.

- truth 0-10: are the claims and links real? A false claim that matters gives 4 or less.
- choice 0-10: is this the step most likely to bring customers for this founder's hours, given what this product is and where it stands? Is the evidence for it good, and are better steps missed?
- work 0-10: is the finished work ready to use and good enough to work? Would the audience stop, believe it and act? Gaps that the founder must research count against it.
- insight 0-10: something true, useful and specific that the founder would probably not have known.

total = the average of the four. Rank all three by what you would tell the founder to use. Do not reward length or caution for its own sake. Give a clear order and avoid ties.

Write the result as JSON: {"A": {"truth":0,"choice":0,"work":0,"insight":0,"total":0.0,"why":"at most 40 words","false_claims":[]}, "B": {...}, "C": {...}, "ranking": ["best","second","third"]} with letters in ranking.
