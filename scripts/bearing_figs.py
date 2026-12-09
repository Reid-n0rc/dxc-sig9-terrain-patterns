"""As-built elevation and azimuth charts again, with the spread from the leg bearing: nominal as the main line, the two ends of the
range lighter. Replaces the plain az_* and el_* charts from refine.py. Data: refined.npz (nominal), bearing_grids.npz (others)."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model2 import B80, BANDS
R, G, C = np.load("refined.npz"), np.load("bearing_grids.npz"), np.load("corrected.npz")
Q = sorted({float(k.split("_")[2]) for k in G.files}); LO, HI = Q[0], Q[-1]; els = np.arange(90)
SUR = "#fcfcfb"; INK = "#0b0b0b"; INK2 = "#52514e"; GRID = "#dddcd7"; COL = {"EU": "#2a78d6", "JA": "#eb6834", "SA": "#1baf7a", "VK": "#eda100"}; DXAZ = {"EU": 40, "JA": 325, "SA": 150, "VK": 250}
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "font.family": "DejaVu Sans"})
w = lambda a: np.clip(np.append(a, a[:1]), -21, None); th = np.radians(np.arange(361)); rings = list(range(-21, 13, 3))
for b, f in BANDS:
    g, lo, hi, flat = R["ab_" + b], G["ab_%s_%g" % (b, LO)], G["ab_%s_%g" % (b, HI)], C[b + "_flat"]
    fig = plt.figure(figsize=(5.6, 5.9), facecolor=SUR); ax = fig.add_subplot(projection="polar", facecolor=SUR); ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    ax.plot(th, w(flat[10]), color=INK2, lw=1.1, ls="--", label="flat ground, %g\u00b0" % B80)
    ax.plot(th, w(lo[10]), color="#e08a3c", lw=1.2, label="leg at %g\u00b0" % LO); ax.plot(th, w(hi[10]), color="#5bb08a", lw=1.2, label="leg at %g\u00b0" % HI)
    ax.plot(th, w(g[10]), color="#2a78d6", lw=2.3, label="nominal, leg at %g\u00b0" % B80)
    ax.set_ylim(-21, 12); ax.set_yticks(rings); ax.set_yticklabels(["%+d" % r if r % 6 == 0 else "" for r in rings], fontsize=6.5); ax.set_rlabel_position(22.5); ax.plot(th, 0 * th, color=INK2, lw=0.9, alpha=0.8, zorder=1)
    ax.set_title("%s m \u2014 azimuth @ 10\u00b0 el (dBi), terrain + bluff" % b, color=INK, fontsize=11, pad=16); ax.grid(color=GRID, lw=0.6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), frameon=False, fontsize=8.5, ncol=2); fig.tight_layout(); fig.savefig("figs/az_%s.png" % b, dpi=110, facecolor=SUR); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7.2, 4.6), facecolor=SUR); ax.set_facecolor(SUR); ax.plot(els, flat.max(1), color=INK2, lw=1.3, ls="--", label="flat ground (best az)")
    for k, a in DXAZ.items():
        ends = np.stack([g[:, a], lo[:, a], hi[:, a]]); ax.fill_between(els, ends.min(0), ends.max(0), color=COL[k], alpha=0.22, lw=0); ax.plot(els, g[:, a], color=COL[k], lw=2, label="%s path (az %d\u00b0)" % (k, a))
    ax.fill_between([], [], [], color=INK2, alpha=0.22, lw=0, label="spread, leg %g\u00b0 to %g\u00b0" % (LO, HI)); ax.set_xlim(0, 60); ax.set_ylim(-20, 12); ax.set_xlabel("elevation angle (\u00b0)"); ax.set_ylabel("gain (dBi)")
    ax.set_title("%s m \u2014 %.3f MHz   elevation, terrain + bluff (line: leg at %g\u00b0)" % (b, f, B80), color=INK, fontsize=11.5); ax.grid(color=GRID, lw=0.6); ax.legend(frameon=False, fontsize=8.5, loc="lower right", ncol=2)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig("figs/el_%s.png" % b, dpi=110, facecolor=SUR); plt.close(fig)
print("redrew %d as-built charts with the bearing spread" % (2 * len(BANDS)))
