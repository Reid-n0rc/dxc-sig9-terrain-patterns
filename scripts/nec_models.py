"""Pictures of the NEC models, drawn from the same decks that are solved."""
import json, math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model2 import deck, asbuilt_elements, B80, SLOT, plate_r
from nol import deck_nol, stock_elements
from mesa import DH
import doublet
el, els = json.load(open("final_el.json")), json.load(open("stock_el.json"))
SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
EC = {"10":"#2a78d6","12":"#eb6834","17":"#1baf7a","20":"#eda100","40":"#e87ba4","80":"#4a3aa7","30":"#4a3aa7","feed":"#191b1f","radial":"#a09d94","wire":"#4a3aa7"}
NAME = {"80":"80 m L","feed":"feed and plate","radial":"radials","wire":"wire"}
plt.rcParams.update({"font.size":9,"text.color":INK,"font.family":"DejaVu Sans"})
def wires(t):
    for ln in t.splitlines():
        if ln.startswith("GW"):
            p = ln.split(); yield int(p[1]), int(p[2]), np.array(list(map(float, p[3:9]))).reshape(2, 3)
def labels(elements):
    """element name per GW tag: feed, then element wires. Later tags are the plate."""
    return ["feed"] + [k for k, ws in elements for _ in ws]
def draw(ax, t, lab, rest="feed", nodes=True):
    used = []
    for tag, n, w in wires(t):
        k = lab[tag - 1] if tag <= len(lab) else rest
        ax.plot(*w.T, color=EC[k], lw=1.0 if k == "radial" else 2.0, label=None if k in used else NAME.get(k, k + " m")); used.append(k)
        if nodes and k != "radial":
            s = np.linspace(w[0], w[1], n + 1); ax.plot(*s.T, ls="", marker=".", ms=2.2, color=EC[k])
def finish(ax, title, view=(16, -118)):
    L = np.array([ax.get_xlim3d(), ax.get_ylim3d(), ax.get_zlim3d()]); L[2, 0] = min(0, L[2, 0])
    ax.set_xlim(L[0]); ax.set_ylim(L[1]); ax.set_zlim(L[2]); ax.set_box_aspect(L[:, 1] - L[:, 0], zoom=1.15)
    ax.view_init(*view); ax.set_title(title, fontsize=10.5, color=INK)
    ax.set_xlabel("east (m)", color=INK2); ax.set_ylabel("north (m)", color=INK2); ax.set_zlabel("height (m)", color=INK2)
    ax.tick_params(labelsize=7, colors=INK2); ax.legend(frameon=False, fontsize=8, loc="upper left")
    for a in (ax.xaxis, ax.yaxis, ax.zaxis): a.pane.set_facecolor(SUR); a._axinfo["grid"]["color"] = GRID
def screen(ax, n=64):
    for i in range(n):
        a = 2 * math.pi * i / n
        ax.plot([0, 10 * math.sin(a)], [0, 10 * math.cos(a)], [0, 0], color=EC["radial"], lw=0.35, alpha=0.7, label="64 radials (NEC ground card)" if i == 0 else None)
def save(name, t, lab, title, scr=False, **kw):
    fig = plt.figure(figsize=(7.4, 6.2), facecolor=SUR); ax = fig.add_subplot(projection="3d", facecolor=SUR)
    if scr: screen(ax)
    draw(ax, t, lab, **kw); finish(ax, title); fig.tight_layout(); fig.savefig("figs/nec_%s.png" % name, dpi=110, facecolor=SUR); plt.close(fig)
f = 14.025; AB, ST = labels(asbuilt_elements(el)), labels(stock_elements(els))
save("asbuilt", deck(f, el), AB, "As built: 80 m leg on %.0f° (not measured)" % B80, scr=True)
save("stock", deck_nol(f, els), ST, "Stock: 30 m element in place of the L", scr=True)
# the bluff: real ground from the LiDAR, antenna and radials lying on it, reflecting plane DH lower
D = np.load("lidar_dem.npz"); dem, x0, y0, res = D["dem"], float(D["x0"]), float(D["y0"]), float(D["res"]); SX, SY = 340630.2, 4319903.7
def zat(d, az): return float(dem[int(round((SY + d * math.cos(math.radians(az)) - y0) / res)), int(round((SX + d * math.sin(math.radians(az)) - x0) / res))])
r_ = np.arange(-40, 121, 2.0); zg = np.array([zat(q, 325) for q in r_]); zg -= zat(0, 325); ok = np.isfinite(zg)
fig, ax = plt.subplots(figsize=(9.6, 4.6), facecolor=SUR); ax.set_facecolor(SUR)
ax.fill_between(r_[ok], zg[ok], -14, color="#dcd6c8", lw=0); ax.plot(r_[ok], zg[ok], color="#7a705c", lw=1.6, label="ground, 2 m LiDAR")
m = (np.abs(r_) <= 10) & ok; ax.plot(r_[m], zg[m] + .12, color="#b23030", lw=3.2, label="64 radials, lying on the ground")
for tag, n, w in wires(deck(f, el)):
    k = AB[tag - 1] if tag <= len(AB) else "feed"; u = w[:, 0] * math.sin(math.radians(325)) + w[:, 1] * math.cos(math.radians(325)); ax.plot(u, w[:, 2], color=EC[k], lw=1.6)
ax.axhline(-DH, color="#2a6fc4", ls="--", lw=1.4, label="reflecting ground used for the bluff: %.0f m down" % DH)
e = math.radians(10); d = (4 + DH) / math.tan(e)
ax.annotate("", xy=(d, -DH), xytext=(0, 4), arrowprops=dict(arrowstyle="->", color="#2a6fc4", lw=1.2)); ax.annotate("", xy=(d + 45, -DH + 45 * math.tan(e)), xytext=(d, -DH), arrowprops=dict(arrowstyle="->", color="#2a6fc4", lw=1.2))
ax.annotate("", xy=(60, 4 + 60 * math.tan(e)), xytext=(0, 4), arrowprops=dict(arrowstyle="->", color="#2a6fc4", lw=1.2)); ax.text(61, 15, "direct ray, 10°", color="#2a6fc4", va="center"); ax.text(84, -3.2, "reflected ray", color="#2a6fc4")
ax.set_xlim(-40, 120); ax.set_ylim(-14, 19); ax.grid(color=GRID, lw=.5); ax.legend(frameon=False, fontsize=8.5, loc="upper left")
ax.set_xlabel("metres from the mast toward Japan (325°)"); ax.set_ylabel("height above the base (m)"); ax.set_title("The bluff approximation, seen from the side (vertical scale stretched)", fontsize=10.5)
fig.tight_layout(); fig.savefig("figs/nec_bluff.png", dpi=110, facecolor=SUR); plt.close(fig)
save("doublet", doublet.doublet_deck(f), ["wire"], "Flat-top doublet at 15 m (assumed supports)")
save("tmode", doublet.tmode_deck(3.525), ["feed", "wire", "wire", "wire"], "Strapped T on 80/160 m (assumed supports)")
# the plate from above, and how the radius changes with height
fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.4, 5.0), facecolor=SUR, gridspec_kw=dict(width_ratios=[1.25, 1])); seen = set()
for a in (ax, bx): a.set_facecolor(SUR); a.grid(color=GRID, lw=.5)
for dk, lab in ((deck(f, el), AB), (deck_nol(f, els), ST)):
    for tag, n, w in wires(dk):
        k = lab[tag - 1] if tag <= len(lab) else "feed"; u = np.hypot(w[:, 0], w[:, 1]) * 100
        if lab is AB and k == "feed" and tag > 1: ax.plot(w[:, 0] * 100, w[:, 1] * 100, color=EC[k], lw=1.4)
        if k in ("40", "30", "20", "17") and u.max() < 13: bx.plot(u if k != "40" or w[1, 2] > w[0, 2] else -u, w[:, 2], color=EC[k], lw=1.6, label=None if k in seen else k + " m"); seen.add(k)
for k, a in SLOT.items():
    if k == "30": continue
    q = math.radians(B80 + a); ax.plot(100 * plate_r() * math.sin(q), 100 * plate_r() * math.cos(q), "o", ms=7, color=EC[k]); ax.text(11.6 * math.sin(q), 11.6 * math.cos(q), NAME.get(k, k + " m"), color=EC[k], ha="center", va="center", fontweight="bold")
ax.set_xlim(-14, 14); ax.set_ylim(-14, 14); ax.set_aspect("equal"); ax.set_xlabel("east (cm)"); ax.set_ylabel("north (cm)")
ax.set_title("Feed plate from above: where the wires attach\nOrder from the manufacturer's guide", fontsize=10)
bx.set_xlim(-6, 14); bx.set_ylim(0, 9.4); bx.set_xlabel("distance from the pole axis (cm)"); bx.set_ylabel("height (m)"); bx.legend(frameon=False, fontsize=8, loc="lower left")
bx.set_title("Wire positions and fold-backs (heights assumed)\nLeft side: 40 m coming back down the pole", fontsize=10)
fig.tight_layout(); fig.savefig("figs/nec_plate.png", dpi=110, facecolor=SUR); plt.close(fig)
print("wrote 6 NEC model figures")
