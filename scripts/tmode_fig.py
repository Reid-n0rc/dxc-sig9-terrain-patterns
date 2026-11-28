"""Explainer diagram: doublet mode vs strapped T-mode on the same ladder-line flat-top."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrow, Rectangle
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
BLUE="#2a78d6"; ORANGE="#eb6834"; VIOLET="#4a3aa7"; GREEN="#0f7a3d"; GRAY="#b9b7b0"
plt.rcParams.update({"font.size":9.5,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})

fig, axes = plt.subplots(1, 2, figsize=(11.6, 6.4), facecolor=SUR)

def scene(ax, title):
    ax.set_facecolor(SUR)
    ax.set_xlim(-11, 11); ax.set_ylim(-2.4, 19.5)
    ax.axis("off")
    ax.set_title(title, fontsize=11, color=INK, pad=10)
    # ground
    ax.fill_between([-11, 11], -2.4, 0, color="#eceae4", lw=0)
    ax.axhline(0, color=GRAY, lw=1.2)
    # trees
    for x, h, lbl in [(-9, 17, "60-ft tree (T1)"), (9, 18.5, "60-ft tree (T3)")]:
        ax.plot([x, x], [0, h], color="#8a6d3b", lw=5, solid_capstyle="round", alpha=0.65)
        ax.add_patch(plt.Circle((x, h), 2.0, color="#5c7a4c", alpha=0.55, lw=0))
        ax.text(x, -1.6, lbl, ha="center", fontsize=8, color=INK2)
    # flat-top at 15 m: two halves from center
    ax.plot([-8.6, -0.25], [15, 15], color=VIOLET, lw=2.6)
    ax.plot([0.25, 8.6], [15, 15], color=VIOLET, lw=2.6)
    ax.plot([-8.6, -9], [15, 16.4], color=GRAY, lw=1, ls=":")  # rope to tree
    ax.plot([8.6, 9], [15, 16.6], color=GRAY, lw=1, ls=":")
    ax.text(0, 16.1, "10.3 m flat-top @ 15 m", ha="center", fontsize=8.5, color=VIOLET)
    # ladder line: two conductors from flat-top center down
    ax.plot([-0.25, -0.25], [15, 2.2], color=INK, lw=1.6)
    ax.plot([0.25, 0.25], [15, 2.2], color=INK, lw=1.6)
    for y in range(3, 15, 2):
        ax.plot([-0.25, 0.25], [y, y], color=GRAY, lw=0.8)
    ax.text(1.0, 8.5, "ladder\nline", fontsize=8.5, color=INK2)
    # tuner box
    ax.add_patch(Rectangle((-1.6, 0.4), 3.2, 1.8, facecolor="#efede7", edgecolor=INK2, lw=1.2))
    ax.text(0, 1.3, "SG-230", ha="center", va="center", fontsize=8.5, color=INK)

def arrow(ax, x, y, dy, color, w=0.22):
    ax.add_patch(FancyArrow(x, y, 0, dy, width=w*0.35, head_width=w, head_length=0.55,
                            color=color, length_includes_head=True))

# ---- Panel 1: doublet mode ----
ax = axes[0]
scene(ax, "Doublet mode (40–10 m) — through a 1:1 choke balun")
# opposite currents in feeder
for y in (5, 9, 13):
    arrow(ax, -0.25, y-0.8, 1.6, BLUE)
    arrow(ax, 0.25, y+0.8, -1.6, ORANGE)
# flat-top currents: both halves same direction (left to right)
ax.add_patch(FancyArrow(-6.5, 15.55, 3.5, 0, width=0.07, head_width=0.35, head_length=0.6, color=GREEN))
ax.add_patch(FancyArrow(2.0, 15.55, 3.5, 0, width=0.07, head_width=0.35, head_length=0.6, color=GREEN))
ax.text(0, 13.4, "equal & opposite currents:\nthe line does NOT radiate", ha="center", fontsize=8.5, color=INK2)
ax.text(0, 17.6, "flat-top radiates — broadside lobes on EU / VK", ha="center", fontsize=9, color=GREEN)
ax.text(0, -0.9, "balun between tuner and line · no radials needed", ha="center", fontsize=8, color=INK2)

# ---- Panel 2: strapped T-mode ----
ax = axes[1]
scene(ax, "Strapped T-mode (80 / 160 m) — both conductors tied together")
# strap at bottom
ax.plot([-0.25, 0.25], [2.25, 2.25], color=GREEN, lw=3)
ax.text(2.0, 2.3, "strap", fontsize=8.5, color=GREEN)
# in-phase currents up both conductors
for y in (5, 9, 13):
    arrow(ax, -0.25, y-0.8, 1.6, GREEN)
    arrow(ax, 0.25, y-0.8, 1.6, GREEN)
# flat-top currents: outward both ways -> cancel
ax.add_patch(FancyArrow(-1.2, 15.55, -3.5, 0, width=0.07, head_width=0.35, head_length=0.6, color=GRAY))
ax.add_patch(FancyArrow(1.2, 15.55, 3.5, 0, width=0.07, head_width=0.35, head_length=0.6, color=GRAY))
ax.text(0, 17.6, "flat-top currents oppose & cancel —\nit becomes a capacity hat, barely radiating", ha="center", fontsize=8.5, color=INK2)
ax.text(3.6, 8.5, "both conductors carry current\nIN PHASE: the ladder line IS\na fat 15 m vertical radiator", fontsize=8.8, color=GREEN)
# radials
for dx in (-7, -4.6, 4.6, 7):
    ax.plot([0, dx], [0.1, 0.1], color=BLUE, lw=1.1)
ax.text(-5.6, 0.7, "8 × 10 m radials", fontsize=8, color=BLUE)
ax.text(0, -0.9, "fed as ONE wire against ground — the SG-230's native mode, no balun", ha="center", fontsize=8, color=INK2)

fig.suptitle("One wire, two antennas: how the strapped T works", fontsize=13, color=INK)
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig("figs/tmode_diagram.png", dpi=115, facecolor=SUR)
print("wrote figs/tmode_diagram.png")
