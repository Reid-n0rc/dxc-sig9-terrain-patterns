"""How far do the 10-degree gains move if the real antenna differs a little from the model?
Every element +/-1% long, and (as built) the leg on each bearing the study has used."""
import numpy as np, json
from model2 import deck, run, BANDS, B80
from nol import deck_nol
from mesa import mesa_deck, parse_grid
from agt import avg_gain, to_pec
from doublet import tocomp, shift, els
from terrain_w import w_mesa, kedge
from provenance import stamp
AZ = {"EU": 40, "JA": 325, "SA": 150, "VK": 250}
def gains(dk, f):
    G = []
    for t in (dk, mesa_deck(dk, f)):
        a = avg_gain(parse_grid(run("sensp", to_pec(t))))
        if not 0.9 <= a <= 1.1: raise SystemExit("average gain %.3f out of range" % a)
        G.append(tocomp(parse_grid(run("sens", t)) - 10 * np.log10(a)))
    lam = 299.792458 / f; W = w_mesa(4.0, lam)[10]; K = kedge(lam)[10]; out = {}
    for n, i in AZ.items():
        base = np.interp(10 + shift[i], els, G[0][:, i])
        out[n] = float(W[i] * G[1][10, i] + (1 - W[i]) * base - K[i])
    return out
el, els_ = json.load(open("final_el.json")), json.load(open("stock_el.json")); R = np.load("refined.npz"); res = {}
for cfg, e in (("ab", el), ("st", els_)):
    for b, f in BANDS:
        if cfg == "st" and b == "80": continue
        mk = (lambda q, l=B80: deck(f, q, b80=l)) if cfg == "ab" else (lambda q: deck_nol(f, q))
        nom = gains(mk(e), f)
        bad = {n: (round(v, 2), round(float(R[cfg + "_" + b][10, AZ[n]]), 2)) for n, v in nom.items() if abs(v - R[cfg + "_" + b][10, AZ[n]]) > 0.02}
        if bad: raise SystemExit("nominal case disagrees with refined.npz: %s %s %s" % (cfg, b, bad))
        L = [nom] + [gains(mk({k: v * s for k, v in e.items()}), f) for s in (.99, 1.01)]
        r = {"length": {n: [round(min(q[n] for q in L), 1), round(max(q[n] for q in L), 1)] for n in AZ}}
        if cfg == "ab":
            Q = [nom] + [gains(mk(e, l), f) for l in (323.0, 341.0, 1.6)]
            r["bearing"] = {n: [round(min(q[n] for q in Q), 1), round(max(q[n] for q in Q), 1)] for n in AZ}
        res[cfg + "_" + b] = r; print(cfg, b, r, flush=True)
json.dump(res, open("sensitivity.json", "w"), indent=1)
stamp("sensitivity.json", inputs=["refined.npz", "final_el.json", "stock_el.json"])
