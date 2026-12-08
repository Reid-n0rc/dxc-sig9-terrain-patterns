"""Pictures of the NEC models, drawn from the same decks that are solved."""
import json, math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model2 import deck, asbuilt_elements, B80, PLATE, PLATE_R
from nol import deck_nol, stock_elements
from mesa import mesa_deck, DH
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
    """element name per GW tag: feed, element wires, then plate spokes (deck order)"""
    return ["feed"] + [k for k, ws in elements for _ in ws] + ["feed"] * len(elements)
def draw(ax, t, lab, rest="radial", nodes=True):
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
save("asbuilt", deck(f, el), AB, "As built: 80 m leg on %.0f° (dots = segment ends)" % B80, scr=True)
save("stock", deck_nol(f, els), ST, "Stock: 30 m element in place of the L", scr=True)
save("mesa", mesa_deck(deck(f, el), f), AB, "As built, raised %.0f m for the bluff, on 8 wire radials" % DH)
save("doublet", doublet.doublet_deck(f), ["wire"], "Flat-top doublet at 15 m (assumed supports)")
save("tmode", doublet.tmode_deck(3.525), ["feed", "wire", "wire", "wire"], "Strapped T on 80/160 m (assumed supports)")
# plate close-up, from above
fig, ax = plt.subplots(figsize=(6.2, 6.2), facecolor=SUR); ax.set_facecolor(SUR); seen = set()
for tag, n, w in wires(deck(f, el)):
    k = AB[tag - 1]
    if w[:, 2].min() > 2.5 or tag == 1: continue
    ax.plot(w[:, 0] * 100, w[:, 1] * 100, color=EC[k], lw=3 if k == "feed" else 2)
    if k != "feed" and k not in seen:
        seen.add(k); d = w[1, :2] / np.hypot(*w[1, :2]); ax.text(*(d * 39), NAME.get(k, k + " m"), color=EC[k], ha="center", va="center", fontweight="bold")
t = np.linspace(0, 2 * np.pi, 100); ax.plot(100 * PLATE_R * np.cos(t), 100 * PLATE_R * np.sin(t), color=INK2, ls=":", lw=1)
ax.set_xlim(-46, 46); ax.set_ylim(-46, 46); ax.set_aspect("equal"); ax.grid(color=GRID, lw=.5)
ax.set_xlabel("east (cm)"); ax.set_ylabel("north (cm)")
ax.set_title("Plate from above, up to the 2.5 m spreader\nElement order and 60° spacing are assumed", fontsize=10.5)
fig.tight_layout(); fig.savefig("figs/nec_plate.png", dpi=110, facecolor=SUR); plt.close(fig)
print("wrote 6 NEC model figures")
