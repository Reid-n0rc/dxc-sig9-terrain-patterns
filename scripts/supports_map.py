"""Property map with the GNSS-surveyed support trees, the existing 80 m L leg,
and the candidate flat-top spans with their broadside directions."""
import numpy as np, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, FancyArrow
from matplotlib.path import Path
from scipy.ndimage import distance_transform_edt
from pyproj import Transformer

SX, SY = 340630.2, 4319903.7
D = r"C:\Users\kc0id\Documents\DXC-Sig9-model"
d = np.load("lidar_dem.npz")
dem, x0, y0, res = d["dem"], float(d["x0"]), float(d["y0"]), float(d["res"])
idx = distance_transform_edt(~np.isfinite(dem), return_distances=False, return_indices=True)
demf = dem[tuple(idx)]

TREES = {  # label: (east, north, ground z, note)
    "T1": (-6.0, -5.9, 253.5, "in lot, SW"),
    "T3": (29.7,  8.1, 254.1, "on E line"),
    "T4": (15.6, 17.5, 251.1, "on N line"),
    "T5": ( 8.8, 17.0, 249.7, "in lot, over rim"),
    "T6": ( 4.0, 18.3, 248.2, "in lot, over rim"),
    "T7": ( 0.4, 14.6, 248.5, "carries the 80 m L"),
}
SPANS = [("T3", "T4", "#2a78d6", "EU span  broadside 34°/214°"),
         ("T3", "T5", "#0f7a3d", "all-rounder  23°/203°"),
         ("T1", "T3", "#eb6834", "JA span  159°/339°  (crosses roof)")]

parcel = json.load(open(D + r"\data\parcel_mine.geojson"))["features"][0]["geometry"]
P = [(x - SX, y - SY) for x, y in parcel["coordinates"][0]]
ppath = Path(P)
blds = json.load(open(D + r"\data\buildings_nearby.geojson"))["features"]
streets = json.load(open(D + r"\data\streets_osm.json"))
tf = Transformer.from_crs("EPSG:4326", "EPSG:26915", always_xy=True)

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
plt.rcParams.update({"font.size":10,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})

W = 42
fig, ax = plt.subplots(figsize=(9.6, 9.0), facecolor=SUR)
jx = int((SX - x0) / res); jy = int((SY - y0) / res); w = int(W / res)
sub = demf[jy - w:jy + w, jx - w:jx + w]
ext = [-W, W, -W, W]
gy, gx = np.gradient(sub, res)
azr, alt = math.radians(315), math.radians(45)
slope = np.pi/2 - np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
hs = np.sin(alt)*np.sin(slope) + np.cos(alt)*np.cos(slope)*np.cos(azr - aspect)
ax.imshow(hs, cmap="gray", extent=ext, origin="lower", alpha=0.40)
im = ax.imshow(sub, cmap="viridis", extent=ext, origin="lower", alpha=0.50)
cs = ax.contour(sub, levels=np.arange(244, 258, 1), extent=ext, origin="lower",
                colors="k", linewidths=0.45, alpha=0.55)
ax.clabel(cs, fontsize=6.5, fmt="%d")

# streets
for wy in streets:
    if wy["hw"] in ("residential", "tertiary"):
        pts = [tf.transform(lo, la) for lo, la in wy["pts"]]
        xs = [p[0]-SX for p in pts]; ys = [p[1]-SY for p in pts]
        ax.plot(xs, ys, color="#f0ede4", lw=5, alpha=0.95, zorder=2, solid_capstyle="round")
        ax.plot(xs, ys, color="#9a938a", lw=0.8, alpha=0.9, zorder=3)

# buildings
house = None
for f in blds:
    g = f["geometry"]
    rr = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    pts = [(x - SX, y - SY) for x, y in rr]
    cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
    mine = ppath.contains_point((cx, cy))
    ax.add_patch(MPoly(pts, closed=True, facecolor="#3b3e45" if mine else "#6c7079",
                       edgecolor="#1a1b1e", lw=0.6, alpha=0.9 if mine else 0.55, zorder=4))
    if mine: house = pts
if house:
    hx = [p[0] for p in house]; hy = [p[1] for p in house]
    ax.text(sum(hx)/len(hx), sum(hy)/len(hy), "HOUSE", color="#e8e6df", fontsize=9,
            ha="center", va="center", zorder=5, fontweight="bold")

# parcel
xs, ys = zip(*(P + [P[0]]))
ax.plot(xs, ys, color="#e34948", lw=2.6, zorder=6)
ax.text(-W+3, -W+11, "6362 Payne St  — 0.23 ac", color="#e34948", fontsize=9, ha="left", zorder=7)

# candidate spans
for a, b, col, lab in SPANS:
    ax_, ay_, _, _ = TREES[a]; bx_, by_, _, _ = TREES[b]
    ax.plot([ax_, bx_], [ay_, by_], color=col, lw=2.4, ls=(0, (6, 3)), zorder=7, alpha=0.95)
    mx, my = (ax_+bx_)/2, (ay_+by_)/2
    axis = math.degrees(math.atan2(bx_-ax_, by_-ay_)) % 180
    for s in (1, -1):
        bb = math.radians((axis + 90*s) % 360)
        ax.add_patch(FancyArrow(mx, my, 7*math.sin(bb), 7*math.cos(bb), width=0.25,
                                head_width=1.5, head_length=2.0, color=col, alpha=0.75, zorder=7))

# the existing 80 m L leg (base -> T7)
t7 = TREES["T7"]
ax.plot([0, t7[0]], [0, t7[1]], color="#4a3aa7", lw=3.4, zorder=8)
ax.text(t7[0]/2 - 4.5, t7[1]/2, "80 m L leg\n14.6 m @ 2°", color="#4a3aa7",
        fontsize=8.5, ha="right", va="center", zorder=9)

# trees
for k, (e, n, z, note) in TREES.items():
    ax.add_patch(Circle((e, n), 1.5, facecolor="#5c7a4c", edgecolor="#2f4027", lw=1.2, alpha=0.95, zorder=9))
    ax.text(e, n + 2.6, k, color="#2f4027", fontsize=10, ha="center", fontweight="bold", zorder=10)
    dy = -3.4 if k not in ("T5","T7") else -5.2
    ax.text(e, n + dy, "%.0f m" % z, color=INK2, fontsize=7.5, ha="center", zorder=10)

# antenna
ax.plot(0, 0, marker="*", ms=20, color="#e34948", mec="white", mew=1.4, zorder=11)
ax.text(1.8, -2.4, "DX Commander\n253.3 m", color="#e34948", fontsize=8.5, zorder=11)

# compass + scale
ax.add_patch(FancyArrow(-W+5, W-12, 0, 7, width=0.3, head_width=2.0, head_length=2.2,
                        color=INK2, zorder=11))
ax.text(-W+5, W-3, "N", color=INK, fontsize=12, ha="center", fontweight="bold", zorder=11)
ax.plot([W-15, W-5], [-W+5, -W+5], color=INK, lw=2.5, zorder=11)
ax.text(W-10, -W+6.5, "10 m", color=INK, fontsize=8.5, ha="center", zorder=11)

handles = [plt.Line2D([0],[0], color=c, lw=2.4, ls=(0,(6,3)), label=l) for _,_,c,l in SPANS]
handles.append(plt.Line2D([0],[0], color="#4a3aa7", lw=3.0, label="existing 80 m L leg"))
ax.legend(handles=handles, loc="lower left", fontsize=8.5, frameon=True,
          facecolor="#fcfcfb", edgecolor=GRID, framealpha=0.92)
ax.set_xlim(-W, W); ax.set_ylim(-W, W); ax.set_aspect("equal")
ax.set_xlabel("metres east of the mast"); ax.set_ylabel("metres north of the mast")
ax.set_title("Surveyed supports and candidate spans — 6362 Payne St\n"
             "green = GNSS-surveyed trees (label = ground elevation), dashed = candidate flat-top spans with broadside arrows",
             color=INK, fontsize=10.5)
cb = fig.colorbar(im, ax=ax, shrink=0.62, pad=0.02); cb.set_label("ground elevation (m ASL)", fontsize=8.5)
cb.ax.tick_params(labelsize=7.5)
fig.tight_layout()
fig.savefig("figs/supports_map.png", dpi=120, facecolor=SUR)
print("wrote figs/supports_map.png")
