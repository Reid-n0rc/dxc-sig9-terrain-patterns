"""Schematic: remote strapped-T / doublet mode switching at the SG-230 enclosure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow, Circle
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
BLUE="#2a78d6"; ORANGE="#eb6834"; VIOLET="#4a3aa7"; GREEN="#0f7a3d"; RED="#b23030"; GRAY="#b9b7b0"
plt.rcParams.update({"font.size":9.5,"text.color":INK,"font.family":"DejaVu Sans"})

fig, ax = plt.subplots(figsize=(11.8, 8.2), facecolor=SUR)
ax.set_facecolor(SUR); ax.set_xlim(0, 118); ax.set_ylim(0, 82); ax.axis("off")

def box(x, y, w, h, label, fc="#efede7", ec=INK2, fs=9.5, lc=INK):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.3))
    ax.text(x + w/2, y + h/2, label, ha="center", va="center", fontsize=fs, color=lc)

def wire(pts, color=INK, lw=1.6, ls="-"):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round")

def dot(x, y, c=INK):
    ax.add_patch(Circle((x, y), 0.55, color=c))

# ---------- enclosure ----------
ax.add_patch(Rectangle((22, 6), 74, 62, facecolor="none", edgecolor=GRAY, lw=1.6, ls="--"))
ax.text(23.5, 65.0, "weatherproof enclosure at the base of the ladder line", fontsize=9, color=INK2, style="italic")

# ---------- shack side ----------
box(2, 44, 14, 8, "RADIO\n(shack)")
wire([(16, 48), (28, 48)], INK, 2.2)
ax.text(21, 49.5, "coax", fontsize=8.5, color=INK2)
box(2, 20, 14, 10, "12 V +\nMODE toggle\n(shack)")
wire([(16, 27), (28, 27), (28, 24)], ORANGE, 1.4)
wire([(16, 23), (26, 23), (26, 12), (62, 12)], ORANGE, 1.4, ls="-")
ax.text(18, 28.6, "control pair", fontsize=8, color=ORANGE)

# ---------- SG-230 ----------
box(28, 40, 20, 14, "SG-230\nSmartuner", fc="#e8eff9")
wire([(28, 48), (28, 48)])
# 12V in
wire([(28, 24), (30, 24), (30, 40)], ORANGE, 1.4)
ax.text(31, 36.5, "12 V", fontsize=7.5, color=ORANGE)
# HOT terminal out
dot(48, 50); ax.text(49, 52.0, "HOT", fontsize=8.5, color=RED)
wire([(48, 50), (58, 50)], RED, 2.0)
# GND stud
dot(38, 40); ax.text(34.5, 37.3, "GND stud", fontsize=8, color=INK2)
wire([(38, 40), (38, 9), (20, 9)], INK, 1.8)
ax.text(10, 10.5, "radial plate:\n8 × 10 m on ground", fontsize=8, color=BLUE, ha="center")
for dy in (0, -1.5, -3):
    wire([(20, 9), (6, 9 + dy)], BLUE, 1.0)

# ---------- balun ----------
box(56, 22, 18, 10, "1:1 Guanella\ncurrent choke\n(stacked #31 cores)", fs=8)
# balun input: HOT and GND
wire([(58, 50), (58, 32)], RED, 1.8); ax.text(59, 41, "in-1", fontsize=7.5, color=INK2)
wire([(70, 22), (70, 16), (38, 16)], INK, 1.6); ax.text(66, 17.5, "in-2 → GND", fontsize=7.5, color=INK2)
# balun outputs up to relay throws
wire([(60, 32), (60, 44)], VIOLET, 1.6)
wire([(72, 32), (72, 44)], VIOLET, 1.6)
ax.text(61, 38, "out-1", fontsize=7.5, color=VIOLET)
ax.text(73, 38, "out-2", fontsize=7.5, color=VIOLET)

# ---------- DPDT relay ----------
ax.add_patch(Rectangle((54, 43), 32, 16, facecolor="#f7efdc", edgecolor=INK2, lw=1.2))
ax.text(70, 60.8, "DPDT antenna relay (HV contacts)", fontsize=8.5, color=INK2, ha="center")
# poles (ladder A, B) at top
dot(62, 57); dot(78, 57)
ax.text(60.0, 57.2, "A", fontsize=8.5, ha="right")
ax.text(80.0, 57.2, "B", fontsize=8.5)
# throws: NO (strap bus to HOT) and NC (balun outs)
dot(60, 44, VIOLET); dot(72, 44, VIOLET)                      # NC = balun outs
dot(66, 47, RED); dot(82, 47, RED)                            # NO = strap bus
wire([(66, 47), (82, 47)], RED, 1.4)                          # strap bus
wire([(66, 47), (58, 50)], RED, 1.4)                          # bus to HOT
# armatures drawn in NC (doublet) position
wire([(62, 57), (60, 44.6)], INK, 2.0)
wire([(78, 57), (72, 44.6)], INK, 2.0)
# arrows showing energized position
ax.annotate("", xy=(66.5, 47.8), xytext=(63.5, 53),
            arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.2, ls="--"))
ax.annotate("", xy=(82, 47.8), xytext=(78.8, 53),
            arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.2, ls="--"))
# relay coil
box(62, 8, 12, 6, "relay coil\n+ diode", fs=7.5)
wire([(62, 12), (62, 12)])
wire([(74, 11), (78, 11), (78, 9), (38, 9)], INK, 1.0)
ax.text(76, 6.5, "coil return → GND", fontsize=7, color=INK2)

# ---------- ladder line up ----------
wire([(62, 57), (62, 78)], INK, 1.8)
wire([(78, 57), (78, 78)], INK, 1.8)
for y in range(60, 78, 3):
    wire([(62, y), (78, y)], GRAY, 0.8)
ax.text(70, 79.5, "ladder line → up to the 10.3 m flat-top at 15 m", fontsize=9, ha="center", color=INK)

# ---------- truth table ----------
tt = ("MODE SWITCH (in the shack)\n"
      "────────────────────────────\n"
      "coil OFF  (relay released, NC):\n"
      "   A,B → balun  = DOUBLET\n"
      "   40/30/20/17/15/12/10 m\n\n"
      "coil ON  (relay energized, NO):\n"
      "   A,B → strap bus → HOT\n"
      "   = STRAPPED T  (80 / 160 m)\n"
      "   balun outputs left open")
ax.text(99, 48, tt, fontsize=8.3, family="monospace", va="center",
        bbox=dict(fc="#efede7", ec=GRID, boxstyle="round,pad=0.6"))
notes = ("Build notes: keep HOT pigtails short and well-spaced (doublet-mode\n"
         "line ends can swing kV on 10 m) · bypass the coil leads with 10 nF +\n"
         "ferrite at the box wall · bond SG-230 GND, relay frame, and radial\n"
         "plate at one point · the idle balun stub is negligible below 30 MHz.")
ax.text(59, 2.5, notes, fontsize=8, color=INK2, ha="center")

ax.set_title("Remote strap/doublet switching at the SG-230 enclosure — one DPDT relay", fontsize=12.5, color=INK, pad=12)
fig.tight_layout()
fig.savefig("figs/modeswitch.png", dpi=118, facecolor=SUR)
print("wrote figs/modeswitch.png")
