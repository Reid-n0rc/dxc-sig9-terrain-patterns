"""Backyard siting analysis: score every point in the parcel by its average
height above the JA/EU low-angle reflection zone (280-030 arc, 30-100 m out)."""
import numpy as np, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import Polygon as MPoly
from scipy.ndimage import distance_transform_edt

D = r"C:\Users\kc0id\Documents\DXC-Sig9-model"
d = np.load("lidar_dem.npz")
dem, x0, y0, res = d["dem"], float(d["x0"]), float(d["y0"]), float(d["res"])
ny, nx = dem.shape; SX, SY = 340630.2, 4319903.7
idx = distance_transform_edt(~np.isfinite(dem), return_distances=False, return_indices=True)
demf = dem[tuple(idx)]
def zat(x, y):
    ix = int(round((x + SX - x0) / res)); iy = int(round((y + SY - y0) / res))
    return demf[iy, ix]

parcel = json.load(open(D + r"\data\parcel_mine.geojson"))["features"][0]["geometry"]
ring = parcel["coordinates"][0]
P = [(x - SX, y - SY) for x, y in ring]
ppath = MPath(P)
blds = json.load(open(D + r"\data\buildings_nearby.geojson"))["features"]
house = None
for f in blds:
    g = f["geometry"]; rr = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    pts = [(x - SX, y - SY) for x, y in rr]
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    if ppath.contains_point((cx, cy)):
        house = pts; break
hx = [p[0] for p in house]; hy = [p[1] for p in house]
hminx, hmaxx, hminy, hmaxy = min(hx), max(hx), min(hy), max(hy)
hpath = MPath(house)
print("house bbox x %.1f..%.1f  y %.1f..%.1f" % (hminx, hmaxx, hminy, hmaxy))

ARC = list(range(280, 360, 10)) + list(range(0, 31, 10))
def bluff_benefit(px, py):
    vals = []
    for b in ARC:
        ux, uy = math.sin(math.radians(b)), math.cos(math.radians(b))
        zs = [zat(px + r * ux, py + r * uy) for r in range(30, 101, 10)]
        vals.append(zat(px, py) - np.mean(zs))
    return float(np.mean(vals))

# grid over parcel
xs = np.arange(min(p[0] for p in P), max(p[0] for p in P), 1.5)
ys = np.arange(min(p[1] for p in P), max(p[1] for p in P), 1.5)
pts = []; score = []
for px in xs:
    for py in ys:
        if not ppath.contains_point((px, py)): continue
        if hpath.contains_point((px, py)): continue
        # FRONT of the house faces EAST toward Payne St -> back yard is the
        # creek side: west of the house, plus the north strip, but never east
        # of the house's east wall.
        backyard = ((px <= hminx + 1.0) or (py >= hmaxy - 1.0)) and (px <= hmaxx)
        def seg_d(p, a, b):
            ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay
            t = max(0, min(1, ((p[0]-ax)*vx + (p[1]-ay)*vy) / (vx*vx + vy*vy + 1e-9)))
            return math.hypot(p[0]-(ax+t*vx), p[1]-(ay+t*vy))
        dh = min(seg_d((px,py), house[i], house[i+1]) for i in range(len(house)-1))
        dl = min(seg_d((px,py), P[i], P[i+1]) for i in range(len(P)-1))
        backyard = backyard and dh >= 4.0 and dl >= 1.5
        B = bluff_benefit(px, py)
        pts.append((px, py, zat(px, py), B, backyard))
cand = [p for p in pts if p[4]]
best = max(cand, key=lambda p: p[3])
cur = [p for p in pts if abs(p[0]) < 1.2 and abs(p[1]) < 1.2]
curB = bluff_benefit(0, 0)
print("current spot: z=%.1f  bluff-benefit=%.2f m" % (zat(0, 0), curB))
print("best backyard spot: (%.1f, %.1f) z=%.1f benefit=%.2f m" % (best[0], best[1], best[2], best[3]))
json.dump(dict(current=dict(x=0.0, y=0.0, z=float(zat(0, 0)), B=float(curB)),
               best=dict(x=float(best[0]), y=float(best[1]), z=float(best[2]), B=float(best[3]))),
          open("siting.json", "w"))

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":10,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})
fig, ax = plt.subplots(figsize=(7.0, 6.2), facecolor=SUR); ax.set_facecolor(SUR)
bx = [p[0] for p in pts]; by = [p[1] for p in pts]; bc = [p[3] for p in pts]
sc = ax.scatter(bx, by, c=bc, s=46, marker="s", cmap="viridis", vmin=min(bc), vmax=max(bc))
xs2, ys2 = zip(*(P + [P[0]]))
ax.plot(xs2, ys2, color="#e34948", lw=2.2)
ax.add_patch(MPoly(house, closed=True, facecolor="#3b3e45", edgecolor="#1a1b1e", alpha=0.9))
ax.plot(0, 0, marker="*", ms=16, color="#e34948", mec="white", mew=1.2, zorder=9)
ax.plot(best[0], best[1], marker="o", ms=11, mfc="none", mec="#eb6834", mew=2.5, zorder=9)
ax.annotate("current", (0, 0), (6, -14), textcoords="offset points", fontsize=8.5, color=INK2)
ax.annotate("best", (best[0], best[1]), (6, 6), textcoords="offset points", fontsize=8.5, color="#eb6834")
ax.set_aspect("equal")
ax.set_xlabel("east (m)"); ax.set_ylabel("north (m)")
ax.axvline(hmaxx, color="#b23030", lw=1.1, ls=":")
ax.text(hmaxx + 1.2, 19, "FRONT YARD\n(Payne St)\nexcluded", fontsize=8.5, color="#b23030", ha="left", va="top")
ax.text(hminx - 1.5, 19, "BACK YARD\n(creek side)\ncandidates", fontsize=8.5, color="#0f7a3d", ha="right", va="top")
ax.set_title("Siting score: mean height above the JA/EU reflection zone\n(280°–030° arc, 30–100 m out) — back-yard candidates only", color=INK, fontsize=10.5)
fig.colorbar(sc, ax=ax, shrink=0.8, label="bluff benefit (m)")
fig.tight_layout(); fig.savefig("figs/siting.png", dpi=115, facecolor=SUR); plt.close(fig)
print("wrote figs/siting.png")
