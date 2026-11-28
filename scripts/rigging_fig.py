"""Rigging diagram: center support of the T1-T3 flat-top via tensioned catenary."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
BLUE="#2a78d6"; ORANGE="#eb6834"; VIOLET="#4a3aa7"; GREEN="#0f7a3d"; BROWN="#8a6d3b"; GRAY="#b9b7b0"
plt.rcParams.update({"font.size":9.5,"text.color":INK,"font.family":"DejaVu Sans"})

fig, ax = plt.subplots(figsize=(12.0, 6.6), facecolor=SUR)
ax.set_facecolor(SUR); ax.set_xlim(-24, 24); ax.set_ylim(-4.5, 22); ax.axis("off")

# ground: rises slightly to the right (T3 side is up the hill)
gx = np.linspace(-24, 24, 100)
gy = np.interp(gx, [-24, -16, 10, 24], [0, 0, 1.6, 2.2])
ax.fill_between(gx, -4.5, gy, color="#eceae4", lw=0)
ax.plot(gx, gy, color=GRAY, lw=1.2)

# trees
ax.plot([-19, -19], [0, 16], color=BROWN, lw=7, solid_capstyle="round", alpha=0.6)
ax.add_patch(Circle((-19, 16), 2.4, color="#5c7a4c", alpha=0.5, lw=0))
ax.text(-19, -1.6, "T1 — NW corner 60-ft tree\n(16 m usable)", ha="center", fontsize=8, color=INK2)
ax.plot([19, 19], [2.0, 20], color=BROWN, lw=7, solid_capstyle="round", alpha=0.6)
ax.add_patch(Circle((19, 20), 2.4, color="#5c7a4c", alpha=0.5, lw=0))
ax.text(19, -1.6, "T3 — front-yard 60-ft tree\n(18 m usable; ground +8 m)", ha="center", fontsize=8, color=INK2)

# anchor heights (ASL roughly equalized by terrain)
yL, yR = 15.2, 17.4      # anchor points on trees
yC = 14.6                # loaded center height

# catenary ropes (sagging slightly to the center plate)
tL = np.linspace(-19, -5.15, 30)
ax.plot(tL, yL + (yC+0.55-yL)*((tL+19)/13.85)**1.15, color=GRAY, lw=1.6)
tR = np.linspace(5.15, 19, 30)
ax.plot(tR, (yC+0.55) + (yR-(yC+0.55))*((tR-5.15)/13.85)**1.15, color=GRAY, lw=1.6)
ax.text(-15.5, 15.8, "3/16″ UV Dacron catenary", fontsize=8.5, color=INK2, rotation=-3, ha="center")

# flat-top: two halves meeting at center plate
ax.plot([-5.15, -0.5], [yC+0.55, yC], color=VIOLET, lw=2.8)
ax.plot([0.5, 5.15], [yC, yC+0.55], color=VIOLET, lw=2.8)
ax.text(0, yC+1.6, "10.3 m flat-top — rides at ~15 m loaded\n(hang 0.7 m high; sag ≈ W·L/4T ≈ 0.7 m at 30 kgf)",
        ha="center", fontsize=8.5, color=VIOLET)

# center plate
ax.add_patch(Rectangle((-0.5, yC-1.1), 1.0, 1.25, facecolor="#efede7", edgecolor=INK, lw=1.2))
ax.annotate("T-plate center insulator —\nstrain on the plate, never on solder",
            xy=(0.5, yC-0.5), xytext=(6.5, yC-2.0), fontsize=8, color=INK2,
            arrowprops=dict(arrowstyle="->", color=INK2, lw=0.9))

# ladder line drop + messenger cord
ax.plot([-0.22, -0.22], [yC-1.1, 2.6], color=INK, lw=1.4)
ax.plot([0.22, 0.22], [yC-1.1, 2.6], color=INK, lw=1.4)
for y in np.arange(3.4, yC-1.2, 1.3):
    ax.plot([-0.22, 0.22], [y, y], color=GRAY, lw=0.7)
ax.plot([0.9, 0.75, 0.9], [yC-1.0, (yC+2)/2, 3.6], color=GREEN, lw=1.1, ls=(0,(5,3)))
ax.annotate("slack messenger cord —\ncarries the line’s weight\nfor the first few metres",
            xy=(0.85, 9.5), xytext=(5.5, 8.2), fontsize=8, color=GREEN,
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
# drip loop + tuner
ax.plot([ -0.22, -0.9, -1.4, -0.9, 0.4], [2.6, 2.1, 1.35, 0.75, 1.0], color=INK, lw=1.3)
ax.annotate("drip loop", xy=(-1.35, 1.3), xytext=(-7.5, 3.2), fontsize=8, color=INK2,
            arrowprops=dict(arrowstyle="->", color=INK2, lw=0.9))
ax.add_patch(Rectangle((1.2, 0.15), 5.4, 1.7, facecolor="#e8eff9", edgecolor=INK2, lw=1.2))
ax.text(3.9, 1.0, "SG-230 + relay box", ha="center", va="center", fontsize=8)

# fixed tie-off at T1
ax.plot([-19.6, -19], [yL-0.5, yL], color=INK, lw=1.4)
ax.text(-22.9, yL-1.6, "fixed tie-off\n(marked for\nstretch checks)", fontsize=7.5, color=INK2, ha="center")

# pulley + counterweight at T3
ax.add_patch(Circle((19, yR), 0.45, facecolor="#efede7", edgecolor=INK, lw=1.3))
ax.plot([19, 19], [yR-0.45, 6.4], color=INK, lw=1.1)
ax.add_patch(Rectangle((18.45, 4.6), 1.1, 1.8, facecolor="#55565c", edgecolor=INK, lw=1.0))
ax.annotate("pulley + 10–15 lb counterweight —\nconstant tension through tree sway\n(a rigid tie-off snaps wire in storms)",
            xy=(19, 5.5), xytext=(6.0, 4.6), fontsize=8, color=INK2,
            arrowprops=dict(arrowstyle="->", color=INK2, lw=0.9))

ax.set_title("Supporting the flat-top center — tensioned catenary, no mast needed", fontsize=12.5, color=INK, pad=12)
fig.tight_layout()
fig.savefig("figs/rigging.png", dpi=116, facecolor=SUR)
print("wrote figs/rigging.png")
