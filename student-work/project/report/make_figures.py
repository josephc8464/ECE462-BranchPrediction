"""Generate report figures from results/all_results.csv into report/fig/."""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "results", "all_results.csv")
OUT = os.path.join(HERE, "fig")
os.makedirs(OUT, exist_ok=True)

# Reference categorical palette (slots 1-4) + neutral ink.
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
GRAY = "#9a9994"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#dcdbd6"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 7.5, "axes.titlesize": 7.5, "axes.labelsize": 7.5,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.linewidth": 0.6, "savefig.dpi": 300,
})

rows = list(csv.DictReader(open(CSV)))
D = {(r["config"], r["bench"], r["phase"]): r for r in rows}
ISP = ["gain", "vfilter", "downscale", "bgmodel", "detect"]
BPB = ["pattern", "thr_br", "thr_bl", "bsearch", "towers", "qsort", "interp"]


def get(cfg, bench, phase, key):
    r = D.get((cfg, bench, phase))
    return int(r[key]) if r else None


def speedup(cfg, bench, phase):
    b, c = get("BaselineConfig", bench, phase, "cycles"), \
        get(cfg, bench, phase, "cycles")
    return b / c if (b and c) else None


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- Fig. 1
# Speedup of the default predictor (BPFullConfig) per phase, both benchmarks.
labels, vals = [], []
for b, phases in (("isp_bench", ISP), ("bp_bench", BPB)):
    for p in phases:
        s = speedup("BPFullConfig", b, p)
        if s:
            labels.append(f"{p}")
            vals.append(s)
fig, ax = plt.subplots(figsize=(3.5, 2.35))
y = list(range(len(labels)))[::-1]
ax.barh(y, [v - 1 for v in vals], left=1, height=0.62, color=BLUE)
for yi, v in zip(y, vals):
    ax.text(v + 0.006, yi, f"{v:.2f}×", va="center", fontsize=6.5,
            color=INK)
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.axvline(1, color=INK2, linewidth=0.6)
ax.set_xlim(1, max(vals) + 0.07)
ax.set_xlabel("Speedup over BaselineConfig (cycles$_{base}$ / cycles)")
ax.axhline(len(BPB) - 0.5, color=GRID, linewidth=0.8)
ax.text(max(vals) + 0.065, len(BPB) + 2, "isp_bench", ha="right",
        fontsize=6.5, color=INK2, style="italic")
ax.text(max(vals) + 0.065, 3, "bp_bench", ha="right", fontsize=6.5,
        color=INK2, style="italic")
style(ax)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(OUT, "fig1_speedup.png"))
plt.close(fig)

# ---------------------------------------------------------------- Fig. 2
# Cycles saved vs. misprediction events removed (BPFullConfig vs baseline).
fig, ax = plt.subplots(figsize=(3.5, 2.2))
pts = {}
for b, phases, col, mk in (("isp_bench", ISP, BLUE, "o"),
                           ("bp_bench", BPB, ORANGE, "s")):
    xs, ys = [], []
    for p in phases:
        if not D.get(("BPFullConfig", b, p)):
            continue
        dm = (get("BaselineConfig", b, p, "bp_dir_ms") +
              get("BaselineConfig", b, p, "bp_tgt_ms")) - \
             (get("BPFullConfig", b, p, "bp_dir_ms") +
              get("BPFullConfig", b, p, "bp_tgt_ms"))
        dc = get("BaselineConfig", b, p, "cycles") - \
            get("BPFullConfig", b, p, "cycles")
        xs.append(dm / 1000)
        ys.append(dc / 1000)
        pts[(b, p)] = (dm, dc)
        off = {"vfilter": (4, 2), "detect": (-30, 3), "gain": (4, -8),
               "bsearch": (-34, 2)}
        if p in off:
            ax.annotate(p, (dm / 1000, dc / 1000), fontsize=6, color=INK2,
                        xytext=off[p], textcoords="offset points")
    ax.scatter(xs, ys, s=16, color=col, marker=mk, label=b, zorder=3,
               edgecolors="white", linewidths=0.6)
mx = max(v[0] for v in pts.values()) / 1000 * 1.05
ax.plot([0, mx], [0, 3 * mx], color=INK2, linewidth=0.7, linestyle="--")
ax.text(mx * 0.30, 3 * mx * 0.30 + 14, "slope = 3 cycles / event",
        fontsize=6.5, color=INK2)
ax.set_xlabel("Misprediction events removed (thousands)")
ax.set_ylabel("Cycles saved (thousands)")
ax.legend(frameon=False, loc="lower right")
style(ax)
ax.grid(axis="y", color=GRID, linewidth=0.5)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(OUT, "fig2_penalty.png"))
plt.close(fig)

# ---------------------------------------------------------------- Fig. 3
# Direction-misprediction events for the direction-predictor variants.
variants = [("BPHist1Config", "1 history bit", GRAY),
            ("BPFullConfig", "default (1-bit, 3 hist. bits)", BLUE),
            ("BPFull2bitConfig", "2-bit counters", ORANGE),
            ("BPHist6Config", "6 history bits", AQUA)]
phases = [p for p in ("vfilter", "downscale", "bgmodel", "detect")
          if all(D.get((v[0], "isp_bench", p)) for v in variants)]
fig, ax = plt.subplots(figsize=(3.5, 2.05))
w = 0.8 / len(variants)
for i, (cfg, lab, col) in enumerate(variants):
    xs = [j + (i - (len(variants) - 1) / 2) * w for j in range(len(phases))]
    vs = [get(cfg, "isp_bench", p, "bp_dir_ms") for p in phases]
    ax.bar(xs, vs, width=w * 0.9, color=col, label=lab)
ax.set_xticks(range(len(phases)))
ax.set_xticklabels(phases)
ax.set_ylabel("Direction mispred. events")
ax.legend(frameon=False, ncol=2, fontsize=6.3, loc="upper left",
          bbox_to_anchor=(0, 1.18))
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color=GRID, linewidth=0.5)
ax.set_axisbelow(True)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(OUT, "fig3_direction.png"))
plt.close(fig)

# ---------------------------------------------------------------- Fig. 4
# Branchy vs branch-free threshold kernel, with and without a predictor.
cfgs = [("BaselineConfig", "No predictor", GRAY),
        ("BPFullConfig", "Default predictor", BLUE)]
fig, ax = plt.subplots(figsize=(3.5, 1.6))
kern = [("thr_br", "branchy (thr_br)"), ("thr_bl", "branch-free (thr_bl)")]
for i, (cfg, lab, col) in enumerate(cfgs):
    ys = [k + (0.18 if i == 0 else -0.18) for k in range(len(kern))][::-1]
    vals = [get(cfg, "bp_bench", k, "cycles") / 1000 for k, _ in kern]
    ax.barh(ys, vals, height=0.34, color=col, label=lab)
    for yv, v in zip(ys, vals):
        ax.text(v + 1, yv, f"{v:.0f}k", va="center", fontsize=6.5, color=INK)
ax.set_yticks(range(len(kern)))
ax.set_yticklabels([k[1] for k in kern][::-1])
ax.set_xlabel("Cycles (thousands)")
ax.set_xlim(0, 150)
ax.legend(frameon=False, loc="lower center", fontsize=6.5, ncol=2,
          bbox_to_anchor=(0.5, 1.0))
style(ax)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(OUT, "fig4_ifconv.png"))
plt.close(fig)

print("figures ->", OUT, "phases in fig3:", phases)
