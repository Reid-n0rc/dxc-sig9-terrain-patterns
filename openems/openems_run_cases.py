"""The eight production cases."""
HF = ["80", "40", "30", "20", "17", "15", "12", "10"]
CASES = {"%s_%s_%s" % (c, t, n): (c, t == "slope", b) for c in ("ab", "st") for n, b in (("hf", HF), ("6m", ["6"])) for t in ("slope", "flat")}
FINE = dict(dfar=0.35, dsurf=0.15, drad=0.3, Rb=40.0)
SOURCES = ("openems_model.py", "openems_geo.py", "openems_run_cases.py", "thinwire.py", "pair2d.py", "model2.py", "terr.npz")
def inputs():
    """Fingerprint of everything that defines a case, so results of an older model are never taken for current ones."""
    import hashlib, os
    h = hashlib.sha256(); d = os.path.dirname(os.path.abspath(__file__))
    for f in SOURCES: h.update(open(os.path.join(d, f), "rb").read())
    return h.hexdigest()[:16]
def kwargs(name):
    import openems_geo as g
    c, slope, bands = CASES[name]; bands = [b for b in bands if not (c == "st" and b == "80")]
    return bands, (g.wires(c), [g.F[b] * 1e6 for b in bands], slope), dict(gap=g.GAP, plate=g.r3(g.R), rw=g.A, ae=g.AE, **g.folds(c), **(FINE if bands == ["6"] else {}))
