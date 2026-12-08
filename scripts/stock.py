"""Stock antenna (no L, 30 m element): cut-chart lengths -> stock_el.json, patterns -> stock_grids.npz"""
import numpy as np, json
from nol import deck_nol
from model2 import run, getZ, BANDS, CHART
from mesa import parse_grid
from provenance import stamp
el = {k: CHART[k][0] for k in ["40", "30", "20", "17", "12", "10"]}; json.dump(el, open("stock_el.json", "w"))
G = {}; DECKS = {}
for b, f in BANDS:
    if b == "80": continue
    DECKS[b] = deck_nol(f, el); txt = run("nol" + b, DECKS[b]); G[b] = parse_grid(txt)
    print("stock %3sm Z=%7.1f%+7.1fj" % ((b,) + getZ(txt)), flush=True)
np.savez("stock_grids.npz", **G); stamp("stock_grids.npz", decks=DECKS)
