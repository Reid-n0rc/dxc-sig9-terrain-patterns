"""Average Gain Test: rerun every deck over lossless PEC ground (GN 1),
integrate average power gain -> per-deck normalization constant, and
ground efficiency = avg(real ground)/avg(PEC)."""
import numpy as np, re, json
from model2 import deck, run, BANDS
from nol import deck_nol
from mesa import mesa_deck
import sg230
from model2 import AZ
AZ["80"] = 341.2; AZ["30"] = 341.2

el = json.load(open("final_el.json"))
els = json.load(open("stock_el.json"))

def parse_grid(txt):
    g = np.full((90, 72), -99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+", txt, re.M):
        it = int(round(float(mm.group(1)))); ip = int(round(float(mm.group(2)) / 5))
        if 0 <= it < 90 and 0 <= ip < 72: g[it, ip] = float(mm.group(5))
    return g

def avg_gain(g):
    th = np.radians(np.arange(90))
    G = 10 ** (g / 10.0)
    return float((G * np.sin(th)[:, None]).sum() * np.radians(1) * np.radians(5) / (4 * np.pi))

def to_pec(txt):
    return re.sub(r"^GN .*$", "GN 1", txt, flags=re.M)

AGT = {}
def do(tag, txt):
    g = parse_grid(run("agt_" + tag[:6], to_pec(txt)))
    AGT[tag] = avg_gain(g)
    print("%-10s avgPEC=%.3f  (corr %.1f dB)" % (tag, AGT[tag], 10*np.log10(AGT[tag])))

for b, f in BANDS: do("ab" + b, deck(f, el))
for b, f in BANDS:
    if b != "80": do("st" + b, deck_nol(f, els))
for b, f in BANDS: do("Mab" + b, mesa_deck(deck(f, el), f))
for b, f in BANDS:
    if b != "80": do("Mst" + b, mesa_deck(deck_nol(f, els), f))
for name, path in [("A", sg230.A), ("B", sg230.B)]:
    for band, f in [("80", 3.525), ("160", 1.820)]:
        do("w%s%s" % (name, band), sg230.wire_deck(f, path, mesa=False))
        do("Mw%s%s" % (name, band), sg230.wire_deck(f, path, mesa=True))
json.dump(AGT, open("agt.json", "w"), indent=0)
print("saved agt.json,", len(AGT), "entries")
