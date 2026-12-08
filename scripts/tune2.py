"""As-built lengths -> final_el.json, then solve every band (dxc*.out, read by parse2.py)"""
import json
from model2 import deck, run, getZ, BANDS
from tune import tune
el, none = tune(deck, ["80", "40", "20", "17", "12", "10"], dict(BANDS))
json.dump(el, open("final_el.json", "w")); json.dump({"asbuilt": none}, open("untuned.json", "w"))
for b, f in BANDS: print("FINAL %3sm Z=%7.1f%+7.1fj" % ((b,) + getZ(run("dxc" + b, deck(f, el)))))
