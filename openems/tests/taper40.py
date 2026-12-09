"""How much does the shape of the 40 m wire's taper matter? Solved in NEC only (flat ground, explicit radials, the published deck).
The real wire narrows from the spreader radius (84 mm at 7.0 m) to the pole (8 mm at 8.55 m). openEMS must follow its mesh,
so it draws that part as a staircase. Variants: the true slant (as published), the two steps openEMS used so far, and
staircases of N equal steps. The rest of the wire is unchanged; the return down the pole takes up the length difference,
as on the real antenna where the cut length is fixed.
Reports feed impedance near each band, the 15 m series resonance, and the change in the 10-degree ring against the slant."""
import _paths; _paths.nec()
import json, math, os, sys, numpy as np, model2 as m, pynec_engine as pe
from check_continuity import check
from concurrent.futures import ProcessPoolExecutor
EL = json.load(open("../../data/final_el.json")); ORIG = m.element
Z0, R0, Z1, R1 = 7.0, None, 8.55, None

def staircase(p, q, n):
    """n equal steps from p to q: each a vertical rise then a move in toward the pole (openEMS's order)."""
    pts = []
    for i in range(1, n + 1):
        t0, t1 = (i - 1) / n, i / n; z = p[2] + (q[2] - p[2]) * t1
        a = tuple(p[j] + (q[j] - p[j]) * t0 for j in range(2)) + (z,); b = tuple(p[j] + (q[j] - p[j]) * t1 for j in range(2)) + (z,)
        pts += [a, b]
    return pts

def two_step(p, q):
    """openEMS so far: straight up at the spreader radius to 7.6 m, in to the top spreader's radius, up to 8.4 m, in to the pole."""
    u = (p[0] / math.hypot(p[0], p[1]), p[1] / math.hypot(p[0], p[1])); r_top = m.G["spread"][-1][1]; r_q = math.hypot(q[0], q[1])
    at = lambda r, z: (r * u[0], r * u[1], z)
    return [at(math.hypot(p[0], p[1]), 7.6), at(r_top, 7.6), at(r_top, 8.4), at(r_q, 8.4), q]

def variant(kind):
    def element(key, L, b80=m.B80):
        W = ORIG(key, L, b80)
        if key != "40": return W
        P = [W[0][0]] + [w[1] for w in W]; MS = [w[3] for w in W]
        i0 = next(i for i, p in enumerate(P) if abs(p[2] - Z0) < 1e-6); i1 = next(i for i, p in enumerate(P) if abs(p[2] - Z1) < 1e-6)
        if kind == "slant": new = P[i0 + 1:i1 + 1]
        elif kind == "two": new = two_step(P[i0], P[i1])
        else: new = staircase(P[i0], P[i1], int(kind))
        pts = P[:i0 + 1] + new + P[i1 + 1:]
        out = []                                            # every piece cut into segments no longer than 5 times the shortest neighbour allows
        for a, b in zip(pts[:-1], pts[1:]):
            d = math.dist(a, b)
            if d > 1e-6: out.append([a, b, d, min(m.MAXSEG, 0.05 if a[2] > 6.9 else m.MAXSEG)])
        extra = sum(w[2] for w in out) - L                    # fixed cut length: shorten the return down the pole
        a, b, d, ms = out[-1]
        if extra >= d: raise ValueError("variant %s: return too short to absorb %.3f m" % (kind, extra))
        t = (d - extra) / d; out[-1] = [a, tuple(a[j] + (b[j] - a[j]) * t for j in range(3)), d - extra, ms]
        for w in out:                                          # short horizontal steps: keep neighbouring segments within 5:1
            if abs(w[0][2] - w[1][2]) < 1e-9: w[3] = w[2]
        for i in range(1, len(out) - 1):
            s = min(out[i - 1][3] if abs(out[i - 1][0][2] - out[i - 1][1][2]) < 1e-9 else 9, out[i + 1][3] if abs(out[i + 1][0][2] - out[i + 1][1][2]) < 1e-9 else 9)
            if s < 9: out[i][3] = min(out[i][3], 5 * s)
        return [tuple(w) for w in out]
    return element

def job(a):
    kind, f = a; m.element = variant(kind); txt = m.deck(f, EL); p = "taper40_%s_%.3f_%d.inp" % (kind, f, os.getpid()); open(p, "w").write(txt); bad, warn = check(p); os.remove(p)
    if bad or warn: raise ValueError("variant %s fails check_continuity: %s" % (kind, "; ".join(bad + warn)[:300]))
    c, shape = pe.load(txt.splitlines())
    g = np.array(c.get_radiation_pattern(0).get_gain_tot()).reshape(shape, order="F"); z = complex(np.ravel(c.get_input_parameters(0).get_impedance())[0])
    return kind, f, z, [float(g[80, int(round((90 - az) % 360))]) for az in range(0, 360, 5)]

if __name__ == "__main__":
    # 10 and 20 steps fail check_continuity (steps of 4 to 8 mm, a few wire radii): NEC cannot judge them
    K = ["slant", "two", "5"]; F15 = [20.9, 21.0, 21.1, 21.2, 21.3, 21.4]; BANDS = dict(m.BANDS)
    J = [(k, f) for k in K for f in F15] + [(k, BANDS[b]) for k in K for b in ("40", "20", "17", "12", "10")]
    R = {}
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as p:
        for k, f, z, ring in p.map(job, J): R[(k, f)] = (z, ring); print("%-5s %.3f MHz Z %.1f%+.1fj" % (k, f, z.real, z.imag), flush=True)
    out = {}
    for k in K:
        x = np.array([R[(k, f)][0].imag for f in F15]); i = np.where((x[:-1] < 0) & (x[1:] >= 0))[0]
        f0 = float(F15[i[0]] - x[i[0]] * (F15[i[0] + 1] - F15[i[0]]) / (x[i[0] + 1] - x[i[0]])) if len(i) else None
        out[k] = dict(res15=f0, bands={})
        for b in ("15", "40", "20", "17", "12", "10"):
            f = BANDS[b]; zr = R.get((k, f)) or R[(k, min(F15, key=lambda v: abs(v - f)))]; zs = R.get(("slant", f)) or R[("slant", min(F15, key=lambda v: abs(v - f)))]
            d = np.array(zr[1]) - np.array(zs[1]); out[k]["bands"][b] = dict(f=f, Z=[zr[0].real, zr[0].imag], ring_minus_slant_mean=float(d.mean()), ring_minus_slant_max=float(np.abs(d).max()))
        print("%-5s 15 m series resonance %s MHz (%s vs slant) | %s" % (k, "%.3f" % f0 if f0 else "none in sweep", "%+.2f%%" % (100 * (f0 / out["slant"]["res15"] - 1)) if f0 and out["slant"]["res15"] else "-",
              " | ".join("%s m: Z %.0f%+.0fj, ring %+.2f mean, %.2f max" % (b, *v["Z"], v["ring_minus_slant_mean"], v["ring_minus_slant_max"]) for b, v in out[k]["bands"].items())), flush=True)
    json.dump(out, open("taper40.json", "w"), indent=1)
