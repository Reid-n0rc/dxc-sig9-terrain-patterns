"""Per-band current distributions (which element carries the band) and
hemisphere-average efficiency for as-built and stock configs."""
import numpy as np, re, json, math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mesa import segments
from model2 import asbuilt_elements, B80, deck, read_out

el = json.load(open("final_el.json"))
BANDS = [("80",3.525),("40",7.025),("30",10.110),("20",14.025),("17",18.080),
         ("15",21.025),("12",24.895),("10",28.025),("6",50.095)]

def wire_element_map():
    """element label of each wire, in deck order: feed, elements. Later tags are the plate and radials."""
    name = lambda k: "80m L" if k == "80" else k + "m"
    return ["feed"] + [name(k) for k, ws in asbuilt_elements(el) for w in ws]
WMAP = wire_element_map()

def parse_currents(txt):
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

def moments_of(dk, txt):
    """current moment per element. Currents within 0.3 m are added as vectors first, because the two
    sides of a fold-back carry opposing currents and barely radiate."""
    P, V, I, _, _ = segments(dk, txt); tags = [int(l.split()[1]) for l in dk.splitlines() if l.startswith("GW") for _ in range(int(l.split()[2]))]
    cell = {}
    for t, p, v, i in zip(tags, P, V, I):
        if 1 < t <= len(WMAP): k = (WMAP[t-1],) + tuple(np.floor(p / 0.3).astype(int) * np.array([0, 0, 1]) + np.array([int(np.hypot(p[0], p[1]) / 0.3), 0, 0])); cell[k] = cell.get(k, 0) + i * v
    out = {}
    for k, m in cell.items(): out[k[0]] = out.get(k[0], 0) + float(np.linalg.norm(m))
    return out

SHARE = {}
fig, axes = plt.subplots(3, 3, figsize=(10.5, 8.6), facecolor=SUR)
for (b,f), ax in zip(BANDS, axes.flat):
    ax.set_facecolor(SUR)
    lam = 299.792458 / f
    dk = deck(f, el); out = read_out("dxc"+b, dk); rows = parse_currents(out)
    # group segments by wire tag; map tag->element
    bytag = {}
    for seg, tag, sl, mag in rows: bytag.setdefault(tag, []).append((sl, mag))
    i0 = bytag[1][0][1]  # feed current
    # accumulate distance along each element across its wires
    elems = {}
    for tag in sorted(bytag):
        lbl = WMAP[tag-1] if tag-1 < len(WMAP) else "feed"
        elems.setdefault(lbl, [])
        elems[lbl] += bytag[tag]
    for lbl, segs_ in elems.items():
        if lbl == "feed": continue
        d = 0; xs=[]; ys=[]
        for sl, mag in segs_:
            d += sl * lam; xs.append(d); ys.append(mag / i0)
        ax.plot(xs, ys, color=EC[lbl], lw=1.8, label=lbl)
    moments = moments_of(dk, out)
    tot = sum(moments.values())
    dom = max(moments, key=moments.get)
    SHARE[b] = {l: round(100*v/tot, 1) for l, v in moments.items()}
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
json.dump(SHARE, open("current_share.json", "w"), indent=1)
print("wrote figs/currents.png")

