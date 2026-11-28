"""Per-band current distributions (which element carries the band) and
hemisphere-average efficiency for as-built and stock configs."""
import numpy as np, re, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model2 import elem_path, AZ
AZ.setdefault("80", 341.2)

el = json.load(open("final_el.json"))
BANDS = [("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
         ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]

def wire_element_map():
    """Replicate deck() wire order -> element label, with per-wire lengths."""
    wires = [("feed", 0.35)]
    for key in ["10","12","17","20"]:
        for p0,p1,d in elem_path(key, el[key]):
            wires.append((key+"m", d))
    # 40m: up wires capped at z=9 + foldback
    pp = elem_path("40", el["40"]); tot=0; n=0
    for p0,p1,d in pp:
        if p1[2] <= 9.0+1e-6:
            wires.append(("40m", d)); tot+=d
        else:
            t=(9.0-p0[2])/(p1[2]-p0[2]); dd=d*t
            wires.append(("40m", dd)); tot+=dd
            break
    if el["40"]-tot > 0.05: wires.append(("40m", el["40"]-tot))
    # 80m: vertical part to z=5 + horizontal
    pp = elem_path("80", el["80"]); tot=0
    for p0,p1,d in pp:
        if p1[2] <= 5.0+1e-6: wires.append(("80m L", d)); tot+=d
        else: break
    wires.append(("80m L", el["80"]-tot))
    return wires

WMAP = wire_element_map()

def parse_currents(path):
    txt = open(path).read()
    m = re.search(r"- - - CURRENTS AND LOCATION - - -.*?\n\s*SEG.*?\n(.*?)\n\s*\n", txt, re.S)
    block = m.group(1)
    rows = []
    for ln in block.splitlines():
        p = ln.split()
        if len(p) >= 9 and p[0].isdigit():
            rows.append((int(p[0]), int(p[1]), float(p[5]), float(p[8])))  # seg, tag, seglen, |I|
    return rows

SUR="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; GRID="#dddcd7"
EC = {"10m":"#2a78d6","12m":"#eb6834","17m":"#1baf7a","20m":"#eda100",
      "40m":"#e87ba4","80m L":"#4a3aa7","feed":"#8a887f"}
plt.rcParams.update({"font.size":9,"text.color":INK,"axes.edgecolor":GRID,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"font.family":"DejaVu Sans"})

fig, axes = plt.subplots(3, 3, figsize=(10.5, 8.6), facecolor=SUR)
for (b,f), ax in zip(BANDS, axes.flat):
    ax.set_facecolor(SUR)
    lam = 299.792458 / f
    rows = parse_currents(r"C:\4nec2\out\dxc%s.out" % b)
    # group segments by wire tag; map tag->element
    bytag = {}
    for seg, tag, sl, mag in rows: bytag.setdefault(tag, []).append((sl, mag))
    i0 = bytag[1][0][1]  # feed current
    # accumulate distance along each element across its wires
    elems = {}
    for tag in sorted(bytag):
        lbl = WMAP[tag-1][0] if tag-1 < len(WMAP) else "?"
        elems.setdefault(lbl, [])
        elems[lbl] += bytag[tag]
    for lbl, segs_ in elems.items():
        if lbl == "feed": continue
        d = 0; xs=[]; ys=[]
        for sl, mag in segs_:
            d += sl * lam; xs.append(d); ys.append(mag / i0)
        ax.plot(xs, ys, color=EC[lbl], lw=1.8, label=lbl)
    moments = {l: sum(m*sl for sl,m in s_)*lam for l,s_ in elems.items() if l!="feed"}
    tot = sum(moments.values())
    dom = max(moments, key=moments.get)
    ax.set_title("%s m — %s: %.0f%% of current moment" % (b, dom, 100*moments[dom]/tot),
                 fontsize=9.5, color=INK)
    ax.set_xlim(0, 21); ax.set_ylim(0, None)
    ax.grid(color=GRID, lw=0.5)
    for s in ["top","right"]: ax.spines[s].set_visible(False)
axes[2,1].set_xlabel("distance along element from feed (m)")
axes[1,0].set_ylabel("|I| relative to feed current")
handles = [plt.Line2D([0],[0], color=EC[k], lw=2.4, label=k) for k in ["10m","12m","17m","20m","40m","80m L"]]
fig.legend(handles=handles, ncol=6, loc="lower center", frameon=False, fontsize=9)
fig.suptitle("Current distribution by band — as built (80 m L attached), CW frequencies", color=INK, fontsize=12)
fig.tight_layout(rect=[0, 0.045, 1, 0.97])
fig.savefig("figs/currents.png", dpi=110, facecolor=SUR); plt.close(fig)
print("wrote figs/currents.png")

