"""64 radials on flat soil, the whole fan turned on the mesh. Names: R25_t0, R25_t14 (1.40625 deg), R25_t28 (2.8125 deg).
The fan repeats every 5.625 deg and the mesh is mirror-symmetric, so 0 to 2.8125 deg covers every distinct position.
Antenna and mesh as ref_oems.py (bare 0.8 mm vertical). Fields sampled at 4x. Writes rot_CASE.json with gain rings. Rerun-safe."""
import _paths
import json, math, os, sys, numpy as np, openems_model as om
EL = (5, 10, 20, 30, 45, 60, 75); F = {"R7": (10.1, 7.025), "R14": (5.05, 14.025), "R25": (2.83, 24.895)}; pick = lambda L, v: float(L[np.abs(L - v).argmin()])
for c in sys.argv[1:]:
    if os.path.exists("rot_%s.json" % c): print("DONE", c, "(already solved)"); continue
    b, t = c.split("_"); H, f = F[b]; rot = {"t0": 0., "t14": 1.40625, "t28": 2.8125}[t]
    def paths(x, y, z, g, n, rot=rot):
        E = set()
        for i in range(n):
            a = math.radians(rot) + 2 * math.pi * i / n; P = [(0., 0., 0.)]
            for r in np.arange(0, 10.01, .05):
                p = (pick(x, r * math.sin(a)), pick(y, r * math.cos(a)), 0.); q = P[-1]
                for s in ((p[0], q[1], 0.), p):
                    if s != P[-1]: P.append(s)
            E |= {tuple(sorted(e)) for e in zip(P[:-1], P[1:])}
        return E
    om.radial_paths = paths; fr = np.array([.85, 1., 1.15]) * f * 1e6; p = "runs/rot_" + c
    M = om.build(p, {"v": [(0., 0., .05), (0., 0., H)]}, fr, False, gap=.05, plate=.03, rw=.0008, ae=.0008, Rb=12.5, zbot=-8., ztop=16., dfar=.6); om.settled(p)
    if not np.isfinite(np.concatenate([M["Z"].view(float), M["P"], M["tail"]])).all() or M["P"].min() <= 0 or np.abs(M["tail"]).max() > .3: raise RuntimeError("BAD RESULT %s" % c)
    g = [[[om.gain(om.load(p, i), e, a) for a in range(0, 360, 15)] for e in EL] for i in range(3)]
    if not np.isfinite(g).all(): raise RuntimeError("BAD GAIN %s" % c)
    json.dump(dict(f=list(fr), Z=[[z.real, z.imag] for z in M["Z"]], el=EL, ring=g, tail=list(map(float, M["tail"])), seconds=M["seconds"]), open("rot_%s.json" % c, "w"))
    print("DONE %s Z %s mean gain at 10 deg %s (%.0f s)" % (c, np.round(M["Z"], 1), np.round(np.mean(g, 2)[:, 1], 2), M["seconds"]), flush=True)
