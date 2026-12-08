"""Are the modelled wire lengths plausible? The real wires are close to the cut chart, and SWR
below 1.5:1 in each CW segment is the owner's check on length. It says nothing about the
pattern: see sensitivity.py for that. The radial-screen model leaves out near-field ground
loss, so GROUND_R is added to the feed resistance first. It is an allowance, not a measurement."""
import json
from model2 import deck, feed_z, BANDS
from nol import deck_nol
from provenance import stamp
GROUND_R = 10.0; LIMIT = 1.5
def swr(z):
    g = abs((z - 50) / (z + 50)); return (1 + g) / (1 - g)
M = {}
for cfg, fn, f_ in (("ab", deck, "final_el.json"), ("st", deck_nol, "stock_el.json")):
    el = json.load(open(f_))
    for b, f in BANDS:
        if cfg == "st" and b == "80": continue
        z = feed_z(fn(f, el)); s = swr(z + GROUND_R)
        M[cfg + "_" + b] = dict(r=round(z.real, 1), x=round(z.imag, 1), swr=round(s, 1), ok=bool(s < LIMIT))
        print(cfg, b, M[cfg + "_" + b])
json.dump(M, open("match.json", "w"), indent=1); stamp("match.json", inputs=["final_el.json", "stock_el.json"])
