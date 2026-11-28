"""Polar elevation cuts + 3D patterns for the upgrade antennas:
doublet (dipole) bands and strapped T-mode 80/160."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

D = np.load("doublet_refined.npz")
SETS = [
    ("160", np.array(D["tm_160"]), 1.820,  "strapped T"),
    ("80",  np.array(D["tm_80"]),  3.525,  "strapped T"),
    ("40",  np.array(D["db_40"]),  7.025,  "doublet @ 15 m"),
    ("30",  np.array(D["db_30"]),  10.110, "doublet @ 15 m"),
    ("20",  np.load("dip20_refined.npy"), 14.025, "doublet @ 15 m"),
    ("17",  np.array(D["db_17"]),  18.080, "doublet @ 15 m"),
    ("15",  np.array(D["db_15"]),  21.025, "doublet @ 15 m"),
    ("10",  np.array(D["db_10"]),  28.025, "doublet @ 15 m"),
]
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
BLUE="#2a78d6"; ORANGE="#eb6834"
plt.rcParams.update({"font.size":10,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
FLOOR, TOP = -21.0, 12.0
els = np.arange(90)

def cut(g, az):
    col = np.clip(g[:, az // 5], FLOOR, None)
    zen = np.clip(g[89].mean(), FLOOR, None)   # zenith is single-valued
    return np.append(col, zen)

for b, g, f, kind in SETS:
    fig = plt.figure(figsize=(7.0, 4.6), facecolor=SUR)
    ax = fig.add_subplot(projection="polar", facecolor=SUR)
    ax.set_theta_zero_location("E"); ax.set_theta_direction(1)
    ax.set_thetamin(0); ax.set_thetamax(180)
    th_r = np.radians(np.arange(91)); th_l = np.radians(180 - np.arange(91))
    for (azf, azb), c, lab in [((40, 220), BLUE, "EU plane (40°/220°)"),
                               ((325, 145), ORANGE, "JA plane (325°/145°)")]:
        ax.plot(th_r, cut(g, azf), color=c, lw=2.0, label=lab)
        ax.plot(th_l, cut(g, azb), color=c, lw=2.0)
    ax.text(np.radians(8), TOP + 5.5, "→ az 40° (EU)", fontsize=7.5, color=BLUE)
    ax.text(np.radians(172), TOP + 5.5, "az 220° ←", fontsize=7.5, color=BLUE, ha="right")
    ax.text(np.radians(24), TOP + 5.5, "→ az 325° (JA)", fontsize=7.5, color=ORANGE)
    ax.text(np.radians(156), TOP + 5.5, "az 145° ←", fontsize=7.5, color=ORANGE, ha="right")
    rings = list(range(-21, 13, 3))
    ax.set_rlim(FLOOR, TOP); ax.set_rgrids(rings, ["%+d" % r if r % 6 == 0 else "" for r in rings], fontsize=6.5)
    ax.plot(np.radians(np.linspace(0, 180, 91)), [0]*91, color=INK2, lw=0.9, alpha=0.8)
    ax.set_thetagrids(range(0, 181, 15), [("%d°" % t if t <= 90 else "%d°" % (180 - t)) for t in range(0, 181, 15)], fontsize=7)
    ax.set_title("%s m — %.3f MHz   %s — elevation cuts (dBi)" % (b, f, kind), color=INK, fontsize=10.5, pad=14)
    ax.grid(color=GRID, lw=0.6)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), frameon=False, fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig("figs/upel_%s.png" % b, dpi=110, facecolor=SUR); plt.close(fig)

    az = np.arange(0, 365, 5)
    G = np.hstack([g, g[:, :1]])
    G = np.vstack([G, np.full((1, G.shape[1]), G[89].mean())])   # close the apex
    Gc = np.clip(G, FLOOR, None) - FLOOR
    EL, AZ = np.meshgrid(np.radians(np.arange(91)), np.radians(90 - az), indexing="ij")
    X = Gc * np.cos(EL) * np.cos(AZ); Y = Gc * np.cos(EL) * np.sin(AZ); Z = Gc * np.sin(EL)
    fig = plt.figure(figsize=(7.4, 5.8), facecolor=SUR)
    ax = fig.add_subplot(projection="3d", facecolor=SUR)
    norm = plt.Normalize(FLOOR, TOP)
    ax.plot_surface(X, Y, Z, facecolors=cm.jet(norm(np.clip(G, FLOOR, TOP))),
                    rstride=2, cstride=1, linewidth=0, antialiased=True, shade=False)
    rmax = TOP - FLOOR
    ax.quiver(0, 0, 0, 0, rmax*1.15, 0, color=INK2, lw=1.2, arrow_length_ratio=0.05)
    ax.text(0, rmax*1.25, 0, "N", color=INK, fontsize=10)
    ax.quiver(0, 0, 0, rmax*1.15, 0, 0, color=INK2, lw=1.2, arrow_length_ratio=0.05)
    ax.text(rmax*1.25, 0, 0, "E", color=INK, fontsize=10)
    m = cm.ScalarMappable(cmap="jet", norm=norm); m.set_array([])
    cb = fig.colorbar(m, ax=ax, shrink=0.55, pad=0.02); cb.set_label("gain (dBi)", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    ax.set_box_aspect((1, 1, 0.5))
    ax.set_xlim(-rmax, rmax); ax.set_ylim(-rmax, rmax); ax.set_zlim(0, rmax)
    ax.axis("off"); ax.view_init(elev=24, azim=-135)
    ax.set_title("%s m — %s — 3-D pattern" % (b, kind), color=INK, fontsize=10.5, y=0.98)
    fig.tight_layout()
    fig.savefig("figs/up3d_%s.png" % b, dpi=105, facecolor=SUR); plt.close(fig)
    print(b, kind, "done")
print("upgrade pattern figures written")
