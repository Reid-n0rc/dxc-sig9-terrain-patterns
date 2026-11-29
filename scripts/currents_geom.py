"""EZNEC-style current-on-geometry plots: wire frame in the vertical plane
containing the 80 m L (bearing 346), current envelope offset perpendicular."""
import numpy as np, re, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model2 import elem_path, AZ
AZ.setdefault("80", 345.6)

el = json.load(open("final_el.json"))
BANDS = [("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
         ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]
B = math.radians(345.6)
SB, CB = math.sin(B), math.cos(B)

def wire_element_map():
    wires = [("feed", 0.35)]
    for key in ["10","12","17","20"]:
        for p0,p1,d in elem_path(key, el[key]): wires.append((key+"m", d))
    pp = elem_path("40", el["40"]); tot=0
    for p0,p1,d in pp:
        if p1[2] <= 9.0+1e-6: wires.append(("40m", d)); tot+=d
        else:
            t=(9.0-p0[2])/(p1[2]-p0[2]); wires.append(("40m", d*t)); tot+=d*t; break
    if el["40"]-tot > 0.05: wires.append(("40m", el["40"]-tot))
    pp = elem_path("80", el["80"]); tot=0
    for p0,p1,d in pp:
        if p1[2] <= 5.0+1e-6: wires.append(("80m L", d)); tot+=d
        else: break
    wires.append(("80m L", el["80"]-tot))
    return wires
WMAP = wire_element_map()

def parse(path, lam):
    txt = open(path).read()
    m = re.search(r"- - - CURRENTS AND LOCATION - - -.*?\n\s*SEG.*?\n(.*?)\n\s*\n", txt, re.S)
    rows = []
    for ln in m.group(1).splitlines():
        p = ln.split()
        if len(p) >= 9 and p[0].isdigit():
            rows.append((int(p[1]), float(p[2])*lam, float(p[3])*lam, float(p[4])*lam, float(p[8])))
    return rows  # tag, x, y, z (m), |I|

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
EC = {"10m":"#2a78d6","12m":"#eb6834","17m":"#1baf7a","20m":"#eda100",
      "40m":"#e87ba4","80m L":"#4a3aa7","feed":"#8a887f"}
plt.rcParams.update({"font.size":9,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})

fig, axes = plt.subplots(3, 3, figsize=(11.5, 10.2), facecolor=SUR)
K = 3.2   # metres of envelope offset per unit I/I0
for (b,f), ax in zip(BANDS, axes.flat):
    ax.set_facecolor(SUR)
    lam = 299.792458 / f
    rows = parse(r"C:\4nec2\out\dxc%s.out" % b, lam)
    i0 = rows[0][4]
    bytag = {}
    for tag,x,y,z,mag in rows: bytag.setdefault(tag, []).append((x*SB+y*CB, z, mag))
    # ground line
    ax.axhline(0, color="#b9b7b0", lw=1.0)
    ax.fill_between([-4, 23], -1.2, 0, color="#eceae4", lw=0)
    imax = max(mag for _,_,_,_,mag in [(0,0,0,0,r[4]) for r in rows]) / i0
    for tag in sorted(bytag):
        lbl = WMAP[tag-1][0] if tag-1 < len(WMAP) else "?"
        pts = bytag[tag]
        us = np.array([p[0] for p in pts]); vs = np.array([p[1] for p in pts])
        Is = np.array([p[2] for p in pts]) / i0
        # wire line
        ax.plot(us, vs, color="#55565c", lw=1.1, zorder=3)
        if lbl == "feed": continue
        # wire direction -> perpendicular normal in (u,z) plane
        du, dv = us[-1]-us[0], vs[-1]-vs[0]
        nrm = math.hypot(du, dv) or 1.0
        nu, nv = -dv/nrm, du/nrm
        if nu < 0: nu, nv = -nu, -nv            # envelopes to +u side for verticals
        if abs(dv) < 0.3*abs(du) and nv < 0: nu, nv = -nu, -nv   # above horizontal wires
        sc = K / max(imax, 1.0)
        eu = us + nu*Is*sc; ev = vs + nv*Is*sc
        ax.plot(eu, ev, color=EC[lbl], lw=1.7, zorder=4)
        for j in range(0, len(us), max(1, len(us)//10)):
            ax.plot([us[j], eu[j]], [vs[j], ev[j]], color=EC[lbl], lw=0.5, alpha=0.45, zorder=2)
    ax.set_title("%s m — %.3f MHz" % (b, f), fontsize=9.5, color=INK)
    ax.set_xlim(-4, 23); ax.set_ylim(-1.2, 13.5)
    ax.set_aspect("equal")
    ax.grid(color=GRID, lw=0.4, alpha=0.6)
    for sp in ["top","right"]: ax.spines[sp].set_visible(False)
axes[2,1].set_xlabel("metres along bearing 346° (the 80 m L plane) — view from the side")
axes[1,0].set_ylabel("height (m)")
handles = [plt.Line2D([0],[0], color=EC[k], lw=2.4, label=k) for k in ["10m","12m","17m","20m","40m","80m L"]]
fig.legend(handles=handles, ncol=6, loc="lower center", frameon=False, fontsize=9)
fig.suptitle("Current on the wires — envelope height ∝ |I|, normalized per band (as built, CW frequencies)",
             color=INK, fontsize=12)
fig.tight_layout(rect=[0, 0.04, 1, 0.97])
fig.savefig("figs/currents_geom.png", dpi=112, facecolor=SUR); plt.close(fig)
print("wrote figs/currents_geom.png")
