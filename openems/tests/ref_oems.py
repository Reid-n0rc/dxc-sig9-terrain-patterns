"""Reference checks: one plain bare vertical (radius 0.8 mm, fed in its lowest 50 mm) on soil 13 / 0.008. Usage: ref_oems.py CASE | all
  R7 R14 R25        quarter-wave verticals on 64 radials of 10 m lying on the soil, meshed as in production
  ..._rad20 _rad10  finer mesh over the radials (0.35 m -> 0.20, 0.10 m): thinner radials, finer staircase
  ..._box           box edge 25 m instead of 12.5 m
  ..._soil          soil cells half as deep
  E4                2.83 m vertical with 4 straight radials of 3 m, all held 1 m above the soil: tests soil and far field without
                    any staircase or soil contact
Rerun-safe: finished cases (ref_CASE.json) are skipped. Exit 0 only if every requested case succeeded."""
import _paths
import json, os, sys, numpy as np, openems_model as om
EL = (5, 10, 20, 30, 45, 60, 75); A = .0008; F = {"R7": (10.1, 7.025), "R14": (5.05, 14.025), "R25": (2.83, 24.895), "E4": (2.83, 24.895)}
VAR = {"": {}, "rad20": dict(drad=.2), "rad10": dict(drad=.1), "box": dict(Rb=25.), "soil": dict(dsurf=.1)}
ALL = ["E4", "R25", "R14", "R7", "R25_rad20", "R25_rad10", "R14_rad20", "R14_rad10", "R25_box", "R25_soil", "E4_box"]
path0, grid0 = om.radial_paths, om.grid; call0 = om.Ground.__call__
def straight(x, y, z, g, n): return {tuple(sorted(((0., 0., 0.), p))) for p in ((3., 0., 0.), (-3., 0., 0.), (0., 3., 0.), (0., -3., 0.))}
def lifted(*a, **k):
    L = grid0(*a, **k); put = lambda v, pts: np.unique(np.round(np.concatenate([v[np.abs(v[:, None] - np.array(pts)).min(1) > .06], pts]), 5)); return [put(L[0], [-3., 3.]), put(L[1], [-3., 3.]), put(L[2], [-1.])]
for c in ALL if sys.argv[1:] == ["all"] else sys.argv[1:]:
    if os.path.exists("ref_%s.json" % c): print("DONE", c, "(already solved)"); continue
    b, v = (c.split("_") + [""])[:2]; H, f = F[b]; up = b == "E4"; zg = -1. if up else 0.
    om.radial_paths, om.grid = (straight, lifted) if up else (path0, grid0); om.Ground.__call__ = (lambda s, x, y: np.full(np.broadcast(np.asarray(x), np.asarray(y)).shape, -1.)) if up else call0
    kw = {**dict(Rb=12.5, zbot=-8., ztop=16., dfar=.6), **VAR[v]}; fr = np.array([.85, 1., 1.15]) * f * 1e6
    M = om.build("runs/ref_" + c, {"v": [(0., 0., .05), (0., 0., H)]}, fr, False, gap=.05, plate=.03, rw=A, ae=A, engine=os.environ.get("ENGINE", "gpu"), **kw)
    g = [[om.gain(om.load("runs/ref_" + c, i), e, 0., zg) for e in EL] for i in range(3)]; x = M["mesh"][0]
    json.dump(dict(f=list(fr), Z=[[z.real, z.imag] for z in M["Z"]], el=EL, gain=g, tail=list(map(float, M["tail"])), radial_cell=float(np.diff(x)[np.abs(x[:-1] - 5).argmin()]), cells=M["cells"], seconds=M["seconds"]), open("ref_%s.tmp" % c, "w")); os.replace("ref_%s.tmp" % c, "ref_%s.json" % c)
    print("DONE %-10s Z %.1f%+.1fj gain at %s %s (%.1f M cells, %.0f s)" % (c, M["Z"][1].real, M["Z"][1].imag, EL, np.round(g[1], 2), M["cells"] / 1e6, M["seconds"]), flush=True)
