"""Model images: true terrain with the radials on it, a north-south section, and the mesh. Drawn from the solved model."""
import paths, json, math, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from openems_geo import wires, xy, r3, R, GAP
from openems_model import grid, Ground, radial_paths
SUR = "#fcfcfb"; INK = "#0b0b0b"; INK2 = "#52514e"; GRD = "#dddcd7"; plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRD})
EC = {"10": "#2a78d6", "12": "#eb6834", "17": "#1baf7a", "20": "#eda100", "40": "#e87ba4", "80": "#4a3aa7", "30": "#4a3aa7"}; NM = {"80": "80 m L"}
G = Ground(True); B = math.radians(G.bearing)
W = wires("ab"); x, y, z = grid(W, GAP, r3(R), 60.0, 0.6, True); E = radial_paths(x, y, z, G)
east = lambda u, v: u * math.cos(B) + v * math.sin(B); north = lambda u, v: -u * math.sin(B) + v * math.cos(B)
loc = lambda e, n: (e * math.cos(B) - n * math.sin(B), e * math.sin(B) + n * math.cos(B)); hgt = lambda e, n: G(*loc(np.asarray(e, float), np.asarray(n, float)))
def scene(ax, cfg, half, view):
    g = np.linspace(-half, half, 70); X, Y = np.meshgrid(g, g); Z = hgt(X, Y); ax.computed_zorder = False
    ax.plot_surface(X, Y, Z, color="#b9a88a", alpha=1, linewidth=0, rstride=1, cstride=1, shade=True, lightsource=LightSource(300, 45), zorder=1)
    for i in range(64):
        a = 2 * math.pi * i / 64; r = np.linspace(0, 10, 40); e, n = r * math.sin(a), r * math.cos(a); ax.plot(e, n, hgt(e, n) + 0.05, color="#3b3a37", lw=0.6, zorder=2, label="64 radials on the soil" if i == 0 else None)
    for k, w in wires(cfg).items(): p = np.array(w); ax.plot(east(p[:, 0], p[:, 1]), north(p[:, 0], p[:, 1]), p[:, 2], color=EC[k], lw=2, zorder=3, label=NM.get(k, k + " m"))
    ax.set_xlabel("east (m)"); ax.set_ylabel("north (m)"); ax.set_zlabel("height (m)"); zl = (float(Z.min()), 10); ax.set_zlim(zl); ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_box_aspect((2 * half, 2 * half, zl[1] - zl[0]), zoom=1.15); ax.view_init(*view); ax.legend(frameon=False, fontsize=8.5, loc="upper left")
for cfg, t in (("ab", "As built on the real slope"), ("st", "Stock on the real slope")):
    f = plt.figure(figsize=(8.4, 6.2), facecolor=SUR); ax = f.add_subplot(projection="3d", facecolor=SUR); scene(ax, cfg, 18, (24, -24)); ax.set_title(t + ": soil from LiDAR, radials lying on it"); f.tight_layout(); f.savefig("../figs/oems_%s.png" % cfg, dpi=120, facecolor=SUR); plt.close(f)
# north-south section, equal scales
f, ax = plt.subplots(figsize=(9, 4.6), facecolor=SUR); ax.set_facecolor(SUR); n = np.linspace(-18, 22, 400); h = hgt(0 * n, n); ax.fill_between(n, h, -8, color="#d8ccb4", lw=0); ax.plot(n, h, color="#7a6a4c", lw=1.5)
m = np.abs(n) <= 10; ax.plot(n[m], h[m] + 0.06, color=INK, lw=2.5)
for k, w in W.items(): p = np.array(w); ax.plot(north(p[:, 0], p[:, 1]), p[:, 2], color=EC[k], lw=2)
ax.plot([-10, 10], [0, 0], color="#c0392b", lw=1.2, ls="--"); ax.text(10.4, 0.15, "level radials assumed by NEC-2", color=INK2, fontsize=9); ax.text(4.2, -3.9, "real radials, on the ground", color=INK, fontsize=9, ha="right"); ax.annotate("", (6, float(hgt(0, 6)) - 0.05), (4.3, -3.6), arrowprops=dict(arrowstyle="->", color=INK2)); ax.text(9, 5.3, "80 m leg", color=INK2, fontsize=9)
ax.set_aspect("equal"); ax.set_xlim(-18, 22); ax.set_ylim(-8, 10); ax.set_xlabel("south  ←  metres from the mast  →  north"); ax.set_ylabel("height (m)"); ax.set_title("Section through the mast, true scale"); ax.grid(color=GRD, lw=0.5); f.tight_layout(); f.savefig("../figs/oems_section.png", dpi=120, facecolor=SUR); plt.close(f)
# the mesh itself
f, a = plt.subplots(1, 2, figsize=(13, 5.4), facecolor=SUR, width_ratios=(1, 1.7))
for s in E: a[0].plot([s[0][0], s[1][0]], [s[0][1], s[1][1]], color=INK, lw=0.8)
for q in x[np.abs(x) < 11.5]: a[0].axvline(q, color=GRD, lw=0.35, zorder=0)
for q in y[np.abs(y) < 11.5]: a[0].axhline(q, color=GRD, lw=0.35, zorder=0)
a[0].set_xlim(-11.5, 11.5); a[0].set_ylim(-11.5, 11.5); a[0].set_aspect("equal"); a[0].set_title("Radials as solved, from above"); a[0].set_xlabel("m"); a[0].set_ylabel("m along the 80 m leg")
yc, zc = (y[1:] + y[:-1]) / 2, (z[1:] + z[:-1]) / 2; H = G(0 * yc, yc); H = z[np.abs(z[:, None] - H[None]).argmin(0)]; a[1].pcolormesh(y, z, (zc[:, None] < H[None]).astype(float), cmap=matplotlib.colors.ListedColormap([SUR, "#d8ccb4"]), shading="flat")
for k in ("80",): p = np.array(W[k]); a[1].plot(p[:, 1], p[:, 2], color=EC[k], lw=2)
a[1].set_xlim(-14, 22); a[1].set_ylim(-8, 7); a[1].set_aspect("equal"); a[1].set_title("Cells as solved, section along the 80 m leg (tan = soil)"); a[1].set_xlabel("m along the leg"); a[1].set_ylabel("height (m)")
for q in a: q.set_facecolor(SUR)
f.tight_layout(); f.savefig("../figs/oems_mesh.png", dpi=120, facecolor=SUR); plt.close(f); 
# close-up: plate from above, and the folded tops
import model2 as m2
f = plt.figure(figsize=(12.5, 5.6), facecolor=SUR); gs = f.add_gridspec(1, 4, width_ratios=(1.55, 1, 1, 1)); a = [f.add_subplot(gs[0, i]) for i in range(4)]; t = np.linspace(0, 2 * np.pi, 200)
a[0].fill(90 * np.cos(t), 90 * np.sin(t), color="#e6e4dd", lw=0); a[0].plot(1e3 * R * np.cos(t), 1e3 * R * np.sin(t), color=INK2, ls=":", lw=1)
for k in ("80", "10", "17", "40", "12", "20"): u, v = xy(k); a[0].plot(1e3 * u, 1e3 * v, "o", ms=9, color=EC[k]); a[0].text(1.35e3 * u, 1.35e3 * v, "80 m L\n(stock: 30 m)" if k == "80" else k + " m", ha="center", va="center")
a[0].plot(0, 0, "x", color=INK); a[0].text(5, -9, "pole axis\nand feed", color=INK2, va="top"); a[0].set_xlim(-135, 135); a[0].set_ylim(-135, 135); a[0].set_title("Feed plate from above\n(up = direction of the 80 m leg)"); a[0].set_xlabel("mm from the pole axis"); a[0].set_ylabel("mm from the pole axis")
# Each folded top in its own vertical plane through the pole axis: x is the true distance from the axis, toward the element's hole in the plate.
for q, (k, cfg, zr) in zip(a[1:], (("40", "ab", (6.3, 9.25)), ("30", "st", (5.75, 6.9)), ("20", "ab", (3.55, 4.95)))):
    u, v = xy(k); n = math.hypot(u, v); u, v = u / n, v / n; p = np.array(wires(cfg)[k]); q.plot(1e3 * (p[:, 0] * u + p[:, 1] * v), p[:, 2], color=EC[k], lw=1.8, label="openEMS (follows the mesh)")
    ux, uy = m2.bu(m2.B80 + m2.SLOT[k]); N = m2.element(k, m2.CHART[k][0])
    if N:
        for w in N: q.plot([1e3 * (w[0][0] * ux + w[0][1] * uy), 1e3 * (w[1][0] * ux + w[1][1] * uy)], [w[0][2] - m2.G["gap"] + GAP, w[1][2] - m2.G["gap"] + GAP], color=INK, lw=0.9, ls=(0, (3, 2)), label="NEC" if w is N[0] else None)
    q.axvline(0, color=INK2, lw=0.8, ls="-."); q.axvline(1e3 * R, color=GRD, lw=3, zorder=0); q.set_xlim(-22, 100); q.set_ylim(*zr); q.set_xlabel("mm from the pole axis"); q.set_title("%s m%s" % (k, " (stock)" if k == "30" else ""))
a[1].set_ylabel("height (m), not to the same scale as the width"); a[1].legend(frameon=False, fontsize=8, loc="lower right"); a[1].text(3, 9.12, "over the pole tip,\nabout 6 mm (1/4 in) thick", fontsize=8, color=INK2, va="bottom"); a[1].set_ylim(6.3, 9.45)
a[2].text(1e3 * R - 3, 5.8, "radius of the\nplate holes", fontsize=8, color=INK2, ha="right", va="bottom"); a[2].text(2, 5.8, "pole\naxis", fontsize=8, color=INK2, va="bottom")
f.suptitle("Tops of the folded elements as modelled. 20 and 30 m fold-backs really touch their own wire; openEMS draws them 6 mm apart.", fontsize=10, x=0.63, y=0.995)
for q in a: q.set_facecolor(SUR); q.grid(color=GRD, lw=0.5)
a[0].set_aspect("equal"); f.tight_layout(); f.savefig("../figs/oems_detail.png", dpi=120, facecolor=SUR); plt.close(f); import check_repo; check_repo.write(); print("5 model figures")
