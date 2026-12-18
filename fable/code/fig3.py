"""Fig. 3: F6, recall over onset..onset+4 by policy, per real fraud segment (gated recall alarm)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = pd.read_csv("results/f6_runs.csv")
r["arm"] = r.trigger.astype(str) + "|" + r["mode"]
ARMS = [("OURS|reset", "reset", "#D55E00", "s"), ("OURS|keep", "keep", "#0072B2", "o"), ("OURS|carry", "carry", "#009E73", "D")]
SEGS = [("credit", "Credit cards"), ("debit", "Debit cards"), ("visa", "Visa")]
rng = np.random.default_rng(0)
plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(1, 3, figsize=(3.45, 1.9), sharey=False)
for ax, (seg, title) in zip(axes, SEGS):
    s = r[r.segment == seg]
    base = s[s.arm == "none|keep"].recall.mean()
    ax.axhline(base, color="0.55", lw=0.8, ls=":")
    for i, (arm, lab, c, m) in enumerate(ARMS):
        v = s[s.arm == arm].recall.values
        b = [rng.choice(v, len(v)).mean() for _ in range(5000)]
        lo, hi = np.percentile(b, [2.5, 97.5])
        ax.errorbar(i, v.mean(), yerr=[[v.mean() - lo], [hi - v.mean()]], fmt=m, color=c, ms=4.5, lw=1.2, capsize=2.5,
                    mec="white", mew=0.6)
    ax.set_xticks(range(3)); ax.set_xticklabels([a[1] for a in ARMS], fontsize=6.5, rotation=30, ha="right", rotation_mode="anchor")
    mid = s[s.arm.isin([a[0] for a in ARMS])].groupby("arm").recall.mean()
    c0 = (mid.max() + mid.min()) / 2; ax.set_ylim(c0 - 0.045, c0 + 0.045)  # same span in every panel
    ax.set_xlim(-0.6, 2.6); ax.set_title(title, fontsize=7.5)
    ax.grid(axis="y", color="0.9", lw=0.5); ax.set_axisbelow(True)
    ax.tick_params(length=2)
axes[0].set_ylabel("Fraud recall")
fig.tight_layout(pad=0.4, w_pad=0.6)
fig.savefig("paper/figures/fig3_f6.pdf")
fig.savefig("/private/tmp/claude-501/s/903934157242/scratchpad/fig3.png", dpi=220)
