"""Average Gain Test: rerun every deck over lossless PEC ground (GN 1),
integrate average power gain -> per-deck normalization constant, and
ground efficiency = avg(real ground)/avg(PEC)."""
import numpy as np, re, json
from model2 import deck, run, BANDS
from nol import deck_nol
from mesa import mesa_deck
import sg230

el = json.load(open("final_el.json"))
els = json.load(open("stock_el.json"))

def parse_grid(txt):
    g = np.full((90, 360), -99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+", txt, re.M):
        it = int(round(float(mm.group(1)))); ip = int(round(float(mm.group(2))))
        if 0 <= it < 90 and 0 <= ip < 360: g[it, ip] = float(mm.group(5))
    return g

def avg_gain(g):
    th = np.radians(np.arange(90))
    G = 10 ** (g / 10.0)
    return float((G * np.sin(th)[:, None]).sum() * np.radians(1) * np.radians(1) / (4 * np.pi))

def to_pec(txt):
    return re.sub(r"^GN .*$", "GN 1", txt, flags=re.M)

AGT = {}
USED = dict(ab={}, st={}, mesa={}, sg={})
def do(tag, txt, grp, key):
    USED[grp][key] = txt
    g = parse_grid(run("agt_" + tag[:6], to_pec(txt)))
    AGT[tag] = avg_gain(g)
    print("%-10s avgPEC=%.3f  (corr %.1f dB)%s" % (tag, AGT[tag], 10*np.log10(AGT[tag]),
          "" if 0.9 <= AGT[tag] <= 1.1 else "  WARNING: outside 0.9-1.1, fix the model"))

if __name__ == "__main__":
    for b, f in BANDS: do("ab" + b, deck(f, el), "ab", b)
    for b, f in BANDS:
        if b != "80": do("st" + b, deck_nol(f, els), "st", b)
    for b, f in BANDS: do("Mab" + b, mesa_deck(deck(f, el), f), "mesa", "ab_" + b)
    for b, f in BANDS:
        if b != "80": do("Mst" + b, mesa_deck(deck_nol(f, els), f), "mesa", "st_" + b)
    for k, dk in sg230.decks().items():
        do(("M" if k.endswith("m") else "") + k[:-1], dk, "sg", k)
    json.dump(AGT, open("agt.json", "w"), indent=0)
    from provenance import stamp; stamp("agt.json", decks=USED)
    print("saved agt.json,", len(AGT), "entries")
    bad = [k for k, v in AGT.items() if not 0.9 <= v <= 1.1]
    if bad: raise SystemExit("AVERAGE GAIN TEST FAILED: " + ", ".join(bad))
