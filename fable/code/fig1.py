import pandas as pd, matplotlib; matplotlib.use("pdf")
import matplotlib.pyplot as plt
import engine as E
plt.rcParams.update({"font.size": 8, "font.family": "serif", "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
w = pd.read_csv(E.ROOT + "/experiments/H9_recipe/results/h9_paysim_windows.csv.gz")
g = lambda a: w[(w.arm == a) & (w.seed == 5) & (w.magnitude == 200)]
K, R = "#0072B2", "#D55E00"
fig, ax = plt.subplots(figsize=(3.5, 2.15))
ax.axvspan(20.5, 22.5, color="#e9e9e9", lw=0)
ax.text(21.5, 0.215, "reference\nrebuilt here", ha="center", va="bottom", fontsize=6.5, color="#444")
a, b = g("RECIPE"), g("-keep")
ax.plot(b.window_id, b.recall, color=R, lw=1.6, ls=(0, (4, 1.5)), marker="s", ms=3.2)
ax.plot(a.window_id, a.recall, color=K, lw=1.6, marker="o", ms=3.2)
ax.axvline(20, color="#777", lw=.8, ls=":"); ax.text(19.8, 0.35, "scheduled\nretrain", ha="right", va="center", fontsize=6.5, color="#444")
ax.annotate("attack starts;\nkept alarm fires", (21, .44), (22.9, .33), fontsize=6.5, color="#222", arrowprops=dict(arrowstyle="-", lw=.6, color="#555"))
ax.text(25.7, .965, "reference kept", fontsize=6.5, ha="center", color="#222")
ax.text(24.6, .53, "reference reset", fontsize=6.5, ha="center", color="#222")
ax.set(xlim=(14, 30.3), ylim=(.2, 1.02), xlabel="Day", ylabel="Fraud recall", xticks=range(14, 31, 2))
fig.tight_layout(pad=.3); fig.savefig("paper/figures/fig1_trace.pdf")
