"""Two insulated wires lying against each other: capacitance and inductance per metre from the real cross-section.

Round conductors (radius a) in round jackets (radius b, er) with centres D apart. Boundary-element solution: charge on both
conductors and both jacket surfaces. Two modes describe the pair completely:
  common  both wires at the same potential. It looks like ONE wire of radius rc (electric) or rm (magnetic) far away
  diff    equal and opposite currents. Cd and Ld between the wires (F/m, H/m), giving Z0 and velocity
At HF the current flows on the conductor surface, so inductance is the er = 1 solution with the jackets removed."""
import numpy as np
EPS0, MU0, C0 = 8.8541878e-12, 4e-7 * np.pi, 299792458.0
def modes(a, b, D, er, n=240):
    """(equivalent common-mode radius, line-to-line capacitance / eps0)"""
    t = (np.arange(n) + .5) * 2 * np.pi / n; u = np.stack([np.cos(t), np.sin(t)], 1); S = [(a, -D / 2, True, 0), (a, D / 2, True, 1)] + ([(b, -D / 2, False, 0), (b, D / 2, False, 1)] if er > 1 else [])
    P = np.concatenate([r * u + [x, 0] for r, x, _, _ in S]); N = np.concatenate([u] * len(S)); R = np.repeat([s[0] for s in S], n); w = R * 2 * np.pi / n; con = np.repeat([s[2] for s in S], n); num = np.repeat([s[3] for s in S], n)
    d = P[:, None] - P[None]; r2 = (d**2).sum(2); same = np.eye(len(P), dtype=bool); r2[same] = 1
    V = -np.log(r2) / (4 * np.pi) * w; V[same] = -(np.log(w / 2) - 1) * w / (2 * np.pi)                   # potential of each strip
    E = (d * N[:, None]).sum(2) / (2 * np.pi * r2) * w; E[same] = w / (4 * np.pi * R)                      # normal field, mean of both sides
    A = np.where(con[:, None], V, E * (er - 1) / (er + 1)); A[~con, :] *= -2; M = A.copy(); i = np.flatnonzero(~con)
    # jacket surface: sigma/2 (er+1) = (er_in - 1) En_mean  ->  sigma - 2 (er-1)/(er+1) En = 0
    M[i, i] += 1
    def q(v1, v2):
        s = np.linalg.solve(M, np.where(con, np.where(num == 0, v1, v2), 0.0)); f = s * w * er                # free charge = er x total charge at the metal
        return f[con & (num == 0)].sum(), f[con & (num == 1)].sum()
    qc = sum(q(1., 1.)); qd = q(.5, -.5); return float(np.exp(-2 * np.pi / qc)), float((qd[0] - qd[1]) / 2)
def pair(a, b, D, er, n=240):
    rc, cd = modes(a, b, D, er, n); rm, cv = modes(a, b, D, 1.0, n); Cd, Ld = cd * EPS0, MU0 / cv; v = 1 / np.sqrt(Ld * Cd)
    return dict(rc=rc, rm=rm, Cd=Cd, Ld=Ld, Z0=float(np.sqrt(Ld / Cd)), vf=float(v / C0), cd=cd, cv=cv)
if __name__ == "__main__":
    a, b = .00055, .00122
    print("bare pair, 20 mm apart: Cd/eps0 %.4f (exact %.4f), rc %.4f mm (thin %.4f)" % (modes(a, b, .02, 1.)[1], np.pi / np.arccosh(.02 / 2 / a), 1e3 * modes(a, b, .02, 1.)[0], 1e3 * np.sqrt(a * .02)))
    print("bare pair, 2.44 mm:     Cd/eps0 %.4f (exact %.4f)" % (modes(a, b, .00244, 1.)[1], np.pi / np.arccosh(.00244 / 2 / a)))
    rc = modes(a, b, 1., 3.5)[0]; print("coated, 1 m apart: equivalent single radius %.4f mm (exact %.4f)" % (1e3 * rc**2 / 1., 1e3 * a * (b / a)**(1 - 1 / 3.5)))
    for n in (60, 120, 240, 480, 960): p = pair(a, b, .00244, 3.5, n); print("touching, n=%-4d" % n, {k: float("%.5g" % v) for k, v in p.items()})
    for er in (3.0, 3.5, 4.5): print("er %.1f" % er, {k: round(v, 4) for k, v in pair(a, b, .00244, er).items() if k in ("Z0", "vf")})
    print("6 mm apart", {k: float("%.4g" % v) for k, v in pair(a, b, .006, 3.5).items()})
