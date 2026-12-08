"""As built: cut-chart lengths -> final_el.json, then solve every band (dxc*.out, read by parse2.py).
The owner cut the wires to the Signature 9 chart, so nothing is tuned. match.py compares the result
with where the real antenna works."""
import json
from model2 import deck, run, getZ, BANDS, CHART
el = {k: CHART[k][0] for k in ["80", "40", "20", "17", "12", "10"]}; json.dump(el, open("final_el.json", "w"))
for b, f in BANDS: print("as built %3sm Z=%7.1f%+7.1fj" % ((b,) + getZ(run("dxc" + b, deck(f, el)))), flush=True)
