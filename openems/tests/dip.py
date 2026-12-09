"""A 10 m centre-fed wire in free space on the 0.35 m production cells, straight or stepped. CPU engine.
dip.py: for each direction (azimuth, tilt) prints resonance, resistance and reactance slope. fe, fm scale eps and 1/mu in the cells touching the wire."""
import _paths
import math, os, shutil, sys, numpy as np
from openEMS import openEMS
from CSXCAD import ContinuousStructure
h = .35; n = 34; x = np.arange(-n, n + 1) * h; HALF = 5.
def path(az, tilt):
    a, t = math.radians(az), math.radians(tilt); d = np.array([math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), math.sin(t)]); s = [(0, 0, 0)]
    for r in np.arange(0, HALF + 1e-9, .01):
        p = tuple(int(round(v / h)) for v in r * d)
        for q in range(3):
            c = list(s[-1])
            while c[q] != p[q]: c[q] += 1 if p[q] > c[q] else -1; s.append(tuple(c))
    up = list(zip(s[:-1], s[1:])); return d, up, [(tuple(-v for v in a), tuple(-v for v in b)) for a, b in up]
def solve(az, tilt, fe, fm, tag):
    """odd symmetry about the centre: the feed is the first edge on one side plus the first on the other, two ports in series"""
    d, up, dn = path(az, tilt); F = openEMS(NrTS=60000, EndCriteria=1e-5); F.SetGaussExcite(14e6, 9e6); F.SetBoundaryCond(["PML_8"] * 6); CS = ContinuousStructure(); F.SetCSX(CS); g = CS.GetGrid(); g.SetDeltaUnit(1.)
    for k in "xyz": g.SetLines(k, x)
    pec = CS.AddMetal("pec"); P = lambda p: [v * h for v in p]; cells = set()
    for e in up[1:] + dn[1:]: pec.AddBox(P(e[0]), P(e[1]), priority=10)
    for a, b in up + dn:
        q = [i for i in range(3) if a[i] != b[i]][0]; lo = [min(u, v) for u, v in zip(a, b)]; o = [i for i in range(3) if i != q]
        for i in (-1, 0):
            for j in (-1, 0): c = list(lo); c[o[0]] += i; c[o[1]] += j; cells.add(tuple(c))
    if (fe, fm) != (1, 1):
        m = CS.AddMaterial("w", epsilon=fe, mue=1 / fm)
        for c in cells: m.AddBox(P(c), P([v + 1 for v in c]), priority=5)
    a, b = up[0]; q = "xyz"[[i for i in range(3) if a[i] != b[i]][0]]; p1 = F.AddLumpedPort(1, 25, P(a), P(b), q, 1., priority=20); p2 = F.AddLumpedPort(2, 25, P(dn[0][1]), P(dn[0][0]), q, 1., priority=20)
    w = os.path.abspath("runs/" + tag); os.makedirs(w, exist_ok=True); cwd = os.getcwd(); e = F.Run(w, engine="cpu", verbose=0, exact_endcriteria=True, numThreads=3); os.chdir(cwd)
    if e: raise RuntimeError("setup failed %s" % e)
    f = np.arange(6e6, 24e6, 2e4); p1.CalcPort(w, f); p2.CalcPort(w, f); Z = p1.uf_tot / p1.if_tot + p2.uf_tot / p2.if_tot
    if not np.isfinite(Z).all(): raise RuntimeError("bad result " + tag)
    i = [i for i in range(len(f) - 1) if Z[i].imag < 0 <= Z[i + 1].imag]
    if len(i) < 1: raise RuntimeError("%s: %d resonances" % (tag, len(i)))
    i = i[0]; end = np.array(up[-1][1]) * h; shutil.rmtree(w); return dict(f=f[i] / 1e6 + .02 * -Z[i].imag / (Z[i + 1].imag - Z[i].imag), R=Z[i].real, slope=(Z[i + 10].imag - Z[i - 10].imag) / .4, reach=float(np.linalg.norm(end)), path=len(up) * h, k=float(abs(d).sum()))
if __name__ == "__main__":

    for a in ((0, 0), (22.5, 0), (45, 0), (0, 22), (45, 22)):
        for f in ((1, 1),):
            r = solve(*a, *f, "a%g_%g" % a); print("az %4.1f tilt %2.0f  factors %s: resonance x length %.2f MHz m (resonance %.3f MHz) R %.1f slope %.1f ohm/MHz, half: reach %.2f path %.2f k %.2f" % (*a, f, r["f"] * 2 * r["reach"], r["f"], r["R"], r["slope"], r["reach"], r["path"], r["k"]), flush=True)
