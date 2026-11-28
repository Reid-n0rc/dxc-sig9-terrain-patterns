"""Mesa refinement: re-solve antennas with the far ground plane 8 m below the
antenna base (valley floor), radial screen replaced by 8 explicit elevated
radials at base level. Used for azimuths in the 280-030 bluff arc."""
import math, re, json, numpy as np
from model2 import deck, run, getZ, BANDS, segs
from nol import deck_nol
from model2 import AZ
AZ["80"]=341.2; AZ["30"]=341.2

DH = 8.0  # bluff height: antenna base above far reflecting ground

def mesa_deck(base_deck_text, f):
    lines = base_deck_text.splitlines()
    out = []
    wmax = 0
    for ln in lines:
        if ln.startswith("GW"):
            p = ln.split()
            tag, ns = int(p[1]), int(p[2])
            x1, y1, z1, x2, y2, z2, r = map(float, p[3:10])
            out.append("GW %d %d %.4f %.4f %.4f %.4f %.4f %.4f %.5f" %
                       (tag, ns, x1, y1, z1 + DH, x2, y2, z2 + DH, r))
            wmax = max(wmax, tag)
        elif ln.startswith("GN"):
            out.append("GN 0 0 0 0 13.0 0.008")  # real ground, no screen (radials explicit)
        elif ln.startswith("GE"):
            # insert 8 explicit radials at base level before GE
            ns = segs(10.0, f)
            for i in range(8):
                a = math.radians(i * 45)
                out.append("GW %d %d 0 0 %.4f %.4f %.4f %.4f %.5f" %
                           (wmax + 1 + i, ns, DH,
                            10 * math.sin(a), 10 * math.cos(a), DH, 0.0008))
            out.append(ln)
        else:
            out.append(ln)
    return "\n".join(out) + "\n"

def parse_grid(txt):
    g = np.full((90, 72), -99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+", txt, re.M):
        it = int(round(float(mm.group(1)))); ip = int(round(float(mm.group(2)) / 5))
        if 0 <= it < 90 and 0 <= ip < 72:
            g[it, ip] = float(mm.group(5))
    return g

if __name__ == "__main__":
    el = json.load(open("final_el.json"))
    els = json.load(open("stock_el.json"))
    M = {}
    for b, f in BANDS:
        txt = run("mesa" + b, mesa_deck(deck(f, el), f))
        r, x = getZ(txt); M["ab_" + b] = parse_grid(txt)
        print("mesa asbuilt %3sm Z=%7.1f%+7.1fj" % (b, r, x))
    for b, f in BANDS:
        if b == "80": continue
        txt = run("mesS" + b, mesa_deck(deck_nol(f, els), f))
        r, x = getZ(txt); M["st_" + b] = parse_grid(txt)
        print("mesa stock   %3sm Z=%7.1f%+7.1fj" % (b, r, x))
    np.savez("mesa_grids.npz", **M)
    print("saved mesa_grids.npz")
