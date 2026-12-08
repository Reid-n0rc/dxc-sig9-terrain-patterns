"""Account for openEMS's 'Unused primitive' warnings: find every metal piece that owns no mesh edge, and check that
each edge it spans is metal anyway (so nothing is missing from the model). Compare the count with the run log."""
import paths, sys, numpy as np, itertools
from openems_model import grid, Ground, radial_paths
import openems_geo as g
def account(cfg, ter, **kw):
    W = g.wires(cfg); pl = g.r3(g.R); L = grid(W, g.GAP, pl, kw.pop("Rb", 60.), kw.pop("dfar", .6), ter, **kw); x, y, z = L; xc, yc = ((v[1:] + v[:-1]) / 2 for v in (x, y)); B = []
    def ix(q, v):
        i = int(np.abs(L[q] - v).argmin())
        if abs(L[q][i] - v) > 1e-9: raise SystemExit("piece off the mesh: axis %d at %r" % (q, v))
        return i
    def box(kind, a, b):
        lo, hi = zip(*[sorted((ix(q, a[q]), ix(q, b[q]))) for q in range(3)]); E = set()
        for d in range(3):
            r = [range(lo[q], hi[q] + (q != d)) for q in range(3)]; E |= {(d, *t) for t in itertools.product(*r)}
        if E: B.append((kind, E))
    for w in W.values():
        box("spoke", (0, 0, g.GAP), (w[0][0], 0, g.GAP)); box("spoke", (w[0][0], 0, g.GAP), (w[0][0], w[0][1], g.GAP))
        for a, b in zip(w[:-1], w[1:]): box("wire", a, b)
    for i in np.flatnonzero(np.abs(xc) < pl):
        for j in np.flatnonzero(np.hypot(xc[i], yc) <= pl):
            for zz in (0.0, g.GAP): box("plate", (x[i], y[j], zz), (x[i+1], y[j+1], zz))
    for a, b in radial_paths(x, y, z, Ground(ter), 64): box("radial", a, b)
    out = {}
    for rule in ("first", "last"):
        own = {}
        for n, (_, E) in (enumerate(B) if rule == "last" else reversed(list(enumerate(B)))):
            for e in E: own[e] = n
        idle = set(range(len(B))) - set(own.values()); out[rule] = len(idle), {k: sum(B[n][0] == k for n in idle) for k in ("spoke", "wire", "plate", "radial")}
    return out
if __name__ == "__main__":
    for c, t in (("ab", True), ("ab", False), ("st", True), ("st", False)): print(c, "slope" if t else "flat", account(c, t), flush=True)
    print("quick flat case", account("ab", False, Rb=30., dend=.03))
