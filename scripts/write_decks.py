"""Write the published NEC decks (nec/*.inp) from the current generators and
check each one. Needs no NEC engine; run from anywhere.
Usage: write_decks.py [data_dir nec_dir]   (default: the repo's data/ and nec/)"""
import json, os, sys
from check_continuity import check
from model2 import deck, BANDS
from nol import deck_nol

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA, NEC = sys.argv[1:3] if len(sys.argv) > 2 else (os.path.join(ROOT, "data"), os.path.join(ROOT, "nec"))
load = lambda n: json.load(open(os.path.join(DATA, n)))
el, els = load("final_el.json"), load("stock_el.json")

decks = {}
for b, f in BANDS:
    decks["dxc" + b] = deck(f, el)
    if b != "80": decks["stock_" + b] = deck_nol(f, els)
    if b not in ("80", "40", "6"): decks["legsouth_" + b] = deck(f, el, b80=180.0)

bad = 0
for name, text in sorted(decks.items()):
    path = os.path.join(NEC, name + ".inp")
    with open(path, "w", newline="\n") as fh: fh.write(text)
    fails, warns = check(path)
    bad += bool(fails)
    for m in fails + warns: print(name, m)
print("%d decks written, %d broken" % (len(decks), bad))
sys.exit(1 if bad else 0)
