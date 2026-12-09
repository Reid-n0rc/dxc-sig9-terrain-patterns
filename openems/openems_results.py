"""Far fields from the finished runs -> openems_results.json. Azimuths are compass degrees.
Local terrain is in the model. Loss over the distant horizon is NOT included; openems_report.py subtracts
the same knife-edge loss from NEC and openEMS alike."""
import paths, json, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from openems_model import load, gain, Ground
from openems_run_cases import inputs
from model2 import B80 as B
DX = {"EU": 40, "JA": 325, "SA": 150, "VK": 250}; ELS = list(range(2, 31)) + list(range(33, 91, 3)); AZS = list(range(0, 360, 5))
def one(a):
    run, i, b = a; D = load("runs/" + run, i); G = Ground("slope" in run); z = lambda az: G.outside(az) if G.on else 0.0
    cuts = {n: [gain(D, e, az - B, z(az)) for e in ELS] for n, az in DX.items()}; ring = [gain(D, 10, az - B, z(az)) for az in AZS]
    sens = {n: [gain(D, 10, az - B, z(az) + d) for d in (-2, 2)] for n, az in DX.items()} if G.on else {}
    return run, b, dict(cuts=cuts, ring=ring, outside=sens)
if __name__ == "__main__":
    J = []; R = {}
    for r in sorted(os.listdir("runs")):
        if os.path.exists("runs/%s/done" % r):
            d = json.load(open("runs/%s/done" % r))
            if not paths.current(r, d["inputs"]): raise SystemExit("%s was solved with a different model" % r)
            J += [(r, i, b) for i, b in enumerate(d["bands"])]; c, g, _ = r.split("_")
            for b in d["bands"]: R["%s_%s_%s" % (c, g, b)] = dict(Z=d["Z"][b], tail_db=d["tail_db"][b], cells=d["cells"], seconds=d["seconds"])
    with ProcessPoolExecutor(4) as p:
        for run, b, o in p.map(one, J): c, g, _ = run.split("_"); R["%s_%s_%s" % (c, g, b)].update(o)
    json.dump(dict(els=ELS, azs=AZS, dx=DX, r=R), open("openems_results.json", "w")); print(len(R), "band results")
