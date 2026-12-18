"""Figure 2: share of attacks missed by start day, per trigger and label delay (F1)."""
import pandas as pd, matplotlib; matplotlib.use("pdf")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 8, "font.family": "serif", "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
r = pd.read_csv("results/f1_runs.csv")
K, R = "#0072B2", "#D55E00"
T = [("OURS", "Gated recall test"), ("HDDM_A-fraud", "HDDM-A"), ("DDM-fraud", "DDM"), ("ADWIN-fraud", "ADWIN")]
fig, axs = plt.subplots(2, 4, figsize=(7.16, 2.85), sharex=True, sharey=True)
for i, d in enumerate((0, 2)):
    for j, (t, name) in enumerate(T):
        ax = axs[i, j]
        ax.axvspan(0.5 - d, 2.5, color="#e9e9e9", lw=0)
        ax.axvline(0, color="#777", lw=.8, ls=":")
        for mode, c, ls, mk in (("reset", R, (0, (4, 1.5)), "s"), ("keep", K, "-", "o")):
            m = r[(r.d == d) & (r.trigger == t) & (r["mode"] == mode)].groupby("offset").miss.mean()
            ax.plot(m.index, m.values, color=c, lw=1.5, ls=ls, marker=mk, ms=3, clip_on=False, zorder=3)
        ax.set(ylim=(0, 1.02), xticks=range(-2, 7, 2), yticks=[0, .5, 1])
        if i == 0: ax.set_title(name, fontsize=8, pad=3)
        if j == 0: ax.set_ylabel(f"Attacks missed\nlabels {d} days late" if d else "Attacks missed\nlabels on time")
a = axs[0, 0]
a.text(3.1, .93, "reference reset", fontsize=6.5, color="#222", va="center")
a.text(3.1, .09, "reference kept", fontsize=6.5, color="#222", va="center")
a.text(-0.15, .5, "scheduled retrain", fontsize=6, color="#444", rotation=90, ha="right", va="center")
axs[1, 0].annotate("next scheduled\nretrain is day 7", (6, 1.0), (2.9, .62), fontsize=6, color="#222", arrowprops=dict(arrowstyle="-", lw=.6, color="#555"))
fig.supxlabel("Attack start (days after the scheduled retrain)", fontsize=8)
fig.tight_layout(pad=.3, w_pad=.8, h_pad=.8); fig.savefig("paper/figures/fig2_offsets.pdf")
