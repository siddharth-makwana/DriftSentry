# How published empirical papers are built (openings read 2026-12-18)

| Paper | Opening tension | Turn | Payoff |
|---|---|---|---|
| TESSERACT (arXiv:1807.07838) | "Is Android malware classification a solved problem?" F1 of 0.99 | Results inflated by two named biases | Constraints + metric + tool |
| Are We Really Making Much Progress? (RecSys 2019) | 18 neural methods claim progress | 7 reproducible; 6 of them often beaten by simple heuristics | Call for better practice |
| Deep RL that Matters (arXiv:1709.06560) | Fast progress | Same algorithm, different results | Each section asks one question |
| Why do tree-based models still outperform... (arXiv:2207.08815) | Deep learning wins elsewhere, not on tables | Measure, then ask *why* | Three concrete causes |
| Dasari 2026 | "An online fraud model watches its error rate climb..." | Simple policy wins | Rules for practitioners |

## Pattern used in the new paper
1. A concrete scene a practitioner recognises. 2. A belief that sounds right. 3. It fails, in one picture on page 1.
4. Why, with a mechanism that makes a *new prediction*. 5. Test the prediction. 6. Does it hold on real data?
7. The fix and what it costs. 8. Where it stops working.
Each section answers one question, and its first sentence is the answer. Names for things (the *blind zone*) are fixed once.
