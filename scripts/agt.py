"""Average Gain Test: rerun every deck over lossless PEC ground (GN 1),
integrate average power gain -> per-deck normalization constant, and
ground efficiency = avg(real ground)/avg(PEC)."""
import numpy as np, json
from model2 import deck, run, BANDS
from nol import deck_nol
from mesa import parse_grid
from pipeline import avg_gain, to_pec
import sg230

el = json.load(open("final_el.json"))
els = json.load(open("stock_el.json"))

AGT = {}
USED = dict(ab={}, st={}, sg={})
def do(tag, txt, grp, key):
    USED[grp][key] = txt
    g = parse_grid(run("agt_" + tag, to_pec(txt)))
    AGT[tag] = avg_gain(g, True)
    print("%-10s avgPEC=%.3f  (corr %.1f dB)%s" % (tag, AGT[tag], 10*np.log10(AGT[tag]),
          "" if 0.9 <= AGT[tag] <= 1.1 else "  WARNING: outside 0.9-1.1, fix the model"))

if __name__ == "__main__":
    for b, f in BANDS: do("ab" + b, deck(f, el), "ab", b)
    for b, f in BANDS:
        if b != "80": do("st" + b, deck_nol(f, els), "st", b)
    for k, dk in sg230.decks().items(): do(k, dk, "sg", k)
    json.dump(AGT, open("agt.json", "w"), indent=0)
    from provenance import stamp; stamp("agt.json", decks=USED)
    print("saved agt.json,", len(AGT), "entries")
    bad = [k for k, v in AGT.items() if not 0.9 <= v <= 1.1]
    if bad: raise SystemExit("AVERAGE GAIN TEST FAILED: " + ", ".join(bad))
