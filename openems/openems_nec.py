"""The SAME stepped geometry as openEMS, solved by NEC-2 on flat ground -> nec_flat.npz / .json.
Average gain must be 0.9-1.1."""
import paths, json, math, re, numpy as np
import model2 as m, openems_geo as g, pynec_engine as pe
Z40 = [(g.GAP + .25, .05), (g.GAP + .85, .12), (5.6, .12), (7.35, .08), (8.3, .03), (8.4, .012), (9.05, g.r3(m.G["s40"]))]   # (top of zone, longest segment)
def stepped40():
    """openEMS's 40 m wire as NEC wires: short segments where the return wire (84, 31, then 9 mm away) is close"""
    b = math.radians(m.B80); rot = lambda p: (p[0] * math.cos(b) + p[1] * math.sin(b), -p[0] * math.sin(b) + p[1] * math.cos(b), p[2]); ws = []; w = g.wires("ab")["40"]; size = lambda z: next(ms for top, ms in Z40 if z <= top + 1e-9)
    for n, (a, c) in enumerate(zip(w[:-1], w[1:])):
        lo, hi = sorted((a[2], c[2])); pts = [a, c] if lo == hi else [(a[0], a[1], z) for z in sorted({lo, hi} | {z for z, _ in Z40 if lo + .005 < z < hi - .005}, reverse=a[2] > c[2])]
        for p, q in zip(pts[:-1], pts[1:]):
            p_ = m.plate()[m.SLOT["40"] * m.NSPOKE // 360] if n == 0 and p == w[0] else rot(p)
            ws.append((p_, rot(q), math.dist(p, q), min(.03, size((p[2] + q[2]) / 2)) if lo == hi else size((p[2] + q[2]) / 2)))
    return ws
def elements(cfg):
    """model2's own wires, except the stepped 40 m"""
    return [(k, stepped40() if k == "40" else m.element(k, m.CHART[k][0])) for k in g.wires(cfg)]
def deck(f, cfg):
    return m.write_deck("stepped geometry " + cfg, f, elements(cfg))
def pattern(t):
    c, s = pe.load(t.splitlines()); return np.array(c.get_radiation_pattern(0).get_gain_tot()).reshape(s, order="F"), complex(np.ravel(c.get_input_parameters(0).get_impedance())[0])
def compass(a):
    o = np.full((90, 360), -99.)
    for t in range(90): o[min(90 - t, 89)] = np.roll(a[t][::-1], 91)
    return o
if __name__ == "__main__":
    m.REFINE = 0.7                          # 12 m and 10 m are not converged at 1.0 (openems_converge.py)
    P, J = {}, {}
    for c in ("ab", "st"):
        for b, f in m.BANDS:
            if c == "st" and b == "80": continue
            t = deck(f, c); q, z = pattern(t); h, _ = pattern(re.sub(r"^GN .*$", "GN 1", t, flags=re.M)); a = float((10**(h / 10) * np.sin(np.radians(np.arange(90)))[:, None]).sum() * math.radians(1)**2 / (4 * np.pi))
            if not .9 <= a <= 1.1: raise SystemExit("average gain %.3f: %s %s" % (a, c, b))
            z0 = pe.feed_z(m.deck(f, {k: v[0] for k, v in m.CHART.items()}) if c == "ab" else __import__("nol").deck_nol(f, {k: v[0] for k, v in m.CHART.items()}))
            P[c + b] = compass(q - 10 * math.log10(a)); J[c + b] = [z.real, z.imag, a, z0.real, z0.imag]; print("%s%-3s stepped %.0f%+.0fj   original %.0f%+.0fj   average gain %.3f" % (c, b, z.real, z.imag, z0.real, z0.imag, a), flush=True)
    np.savez("nec_flat.npz", **P); json.dump(J, open("nec_flat.json", "w"))
