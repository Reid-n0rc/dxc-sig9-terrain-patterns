"""Azimuth polars at 10 deg for the upgrade antennas, with the as-built DX
Commander vertical dashed underneath for direct comparison."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = np.load("doublet_refined.npz"); R = np.load("refined.npz")
SETS = [("160", D["tm_160"], None,          "strapped T"),
        ("80",  D["tm_80"],  R["ab_80"],    "strapped T"),
        ("40",  D["db_40"],  R["ab_40"],    "doublet"),
        ("30",  D["db_30"],  R["ab_30"],    "doublet"),
        ("20",  D["db_20"],  R["ab_20"],    "doublet"),
        ("17",  D["db_17"],  R["ab_17"],    "doublet"),
        ("15",  D["db_15"],  R["ab_15"],    "doublet"),
        ("10",  D["db_10"],  R["ab_10"],    "doublet")]
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":10,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
th = np.radians(np.arange(0, 361, 1))
def w(a): return np.append(a, a[:1])

for b, g, ref, kind in SETS:
    fig = plt.figure(figsize=(5.6, 5.6), facecolor=SUR)
    ax = fig.add_subplot(projection="polar", facecolor=SUR)
    ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    if ref is not None:
        ax.plot(th, w(np.clip(ref[10], -21, None)), color=INK2, lw=1.3, ls="--",
                label="DXC vertical (as built)")
    ax.plot(th, w(np.clip(g[10], -21, None)), color="#eb6834", lw=2.2, label=kind)
    ax.set_ylim(-21, 12)
    rings = list(range(-21, 13, 3))
    ax.set_yticks(rings)
    ax.set_yticklabels(["%+d" % r if r % 6 == 0 else "" for r in rings], fontsize=6.5)
    ax.set_rlabel_position(22.5)
    ax.plot(np.radians(np.arange(0, 361, 2)), [0]*181, color=INK2, lw=0.9, alpha=0.8, zorder=1)
    ax.set_title("%s m — %s — azimuth @ 10° el (dBi)" % (b, kind), color=INK, fontsize=11, pad=16)
    ax.grid(color=GRID, lw=0.6)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.14, -0.13), frameon=False, fontsize=8.5)
    fig.tight_layout(); fig.savefig("figs/uaz_%s.png" % b, dpi=110, facecolor=SUR); plt.close(fig)
print("wrote %d upgrade azimuth figures" % len(SETS))
