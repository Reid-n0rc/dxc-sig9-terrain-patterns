"""Make mesh edges behave like real insulated wires.

A metal mesh edge acts like a wire of about 0.2 cell radius. Scaling eps (by m) and mu (by 1/m') in the cells that
touch it gives any radius. The factors are found by solving the 2-D field of the wire cross-section ON THE ACTUAL MESH
and matching the exact capacitance of thin wires, for single wires and for close fold-back pairs.
Insulation: capacitance uses the equivalent radius a*(b/a)^(1-1/er), inductance the bare conductor radius a."""
import math, numpy as np
from scipy.optimize import brentq, fsolve
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def patch(L, c, far=6.0):
    i = np.abs(L - c) < far; return L[i]
def cap(u, v, pts, fac):
    """2-D capacitance matrix (units of eps0). fac(i, j) multiplies eps of cell i, j."""
    nu, nv = len(u), len(v); du, dv = np.diff(u), np.diff(v); E = np.ones((nu - 1, nv - 1))
    for (i, j), f in fac.items(): E[i, j] = f
    idx = np.arange(nu * nv).reshape(nu, nv); r, c, g = [], [], []
    P = np.zeros((nu - 1, nv)); P[:, :-1] += E * dv[None] / 2; P[:, 1:] += E * dv[None] / 2; P /= du[:, None]
    Q = np.zeros((nu, nv - 1)); Q[:-1] += E * du[:, None] / 2; Q[1:] += E * du[:, None] / 2; Q /= dv[None]
    for a, b, w in ((idx[:-1], idx[1:], P), (idx[:, :-1], idx[:, 1:], Q)):
        a, b, w = a.ravel(), b.ravel(), w.ravel(); r += [a, b, a, b]; c += [b, a, a, b]; g += [-w, -w, w, w]
    K = coo_matrix((np.concatenate(g), (np.concatenate(r), np.concatenate(c))), shape=(nu * nv,) * 2).tocsr()
    edge = np.zeros((nu, nv), bool); edge[[0, -1]] = True; edge[:, [0, -1]] = True; w = [idx[p] for p in pts]; fix = np.concatenate([idx[edge], w]); free = np.setdiff1d(idx.ravel(), fix); C = []
    for q in w:
        x = np.zeros(nu * nv); x[q] = 1; x[free] = spsolve(K[free][:, free].tocsc(), -(K[free] @ x)); C.append([(K @ x)[p] for p in w])
    return np.array(C)
def box(u, v):
    """a fine, uniformly graded reference box with the same outline gives the exact far boundary: use its Green function"""
    return (u[0], u[-1], v[0], v[-1])
def green(b, p, q, rad):
    """potential coefficient (1/eps0) of line charges in a grounded rectangle, by sine series"""
    W, H = b[1] - b[0], b[3] - b[2]; x, y, X, Y = p[0] - b[0], p[1] - b[2], q[0] - b[0], q[1] - b[2]
    if p == q: X += rad
    lo, hi = min(y, Y), max(y, Y); n = np.arange(1, int(60 * W / max(abs(x - X), abs(y - Y), 1e-9)) + 1); k = n * np.pi / W
    t = np.exp(-k * (hi - lo)) * (1 - np.exp(-2 * k * lo)) * (1 - np.exp(-2 * k * (H - hi))) / (1 - np.exp(-2 * k * H)) / 2
    s = 2 / W * np.sin(k * x) * np.sin(k * X) * t / k; N = len(n); w = np.where(n > N / 2, 0.5 * (1 + np.cos(np.pi * (n - N / 2) / (N / 2))), 1.0); return float((s * w).sum())
def factors(u, v, pts, rad, pair=None):
    """pts: one or two (u, v) wire positions. Returns {cell box: factor} so that the mesh matches radius rad.
    pair = (common-mode radius, line-to-line capacitance / eps0) from pair2d.py replaces the thin-wire target for a close pair,
    so the mesh spacing need not be the real one."""
    c = pts[0]; u, v = patch(u, c[0]), patch(v, c[1]); I = [(int(np.abs(u - p[0]).argmin()), int(np.abs(v - p[1]).argmin())) for p in pts]; b = box(u, v)
    Pm = np.array([[green(b, p, q, rad) for q in pts] for p in pts]); want = np.linalg.inv(Pm); cells = lambda i, j: [(i + a, j + d) for a in (-1, 0) for d in (-1, 0)]
    rect = lambda cs: [((u[i], u[i+1]), (v[j], v[j+1])) for i, j in cs]
    if pair:
        mid = tuple((p + q) / 2 for p, q in zip(*pts)); tot, dif = 1 / green(b, mid, mid, pair[0]), 2 * pair[1]; want = np.array([[tot / 4 + dif / 2, tot / 4 - dif / 2], [tot / 4 - dif / 2, tot / 4 + dif / 2]])
    if len(pts) == 1:
        f = brentq(lambda f: cap(u, v, I, {q: f for q in cells(*I[0])})[0, 0] - want[0, 0], 0.03, 8); return [(rect(cells(*I[0])), f)]
    A, B = (set(cells(*i)) for i in I); gap, out = A & B, (A | B) - (A & B)
    def err(l): C = cap(u, v, I, {**{q: math.exp(l[0]) for q in gap}, **{q: math.exp(l[1]) for q in out}}); return [(C[0, 0] + C[0, 1] + C[1, 0] + C[1, 1]) / want.sum() - 1, (C[0, 0] - C[0, 1]) / (want[0, 0] - want[0, 1]) - 1]
    s, _, ok, msg = fsolve(err, [-0.5, -1.0], full_output=True)
    if ok != 1 or max(map(abs, err(s))) > 1e-3: raise RuntimeError("pair not matched: %s %s" % (msg, err(s)))
    return [(rect(gap), math.exp(s[0])), (rect(out), math.exp(s[1]))]
if __name__ == "__main__":
    L = np.unique(np.concatenate([np.arange(-6, -0.35, 0.1), np.arange(-0.3, 0.301, 0.03), np.arange(0.4, 6.01, 0.1)]).round(4) + 0.0)
    for r in (0.0005, 0.005): print("r = %g m, 30 mm cells: factor %.3f (Noda-Yokoyama %.3f)" % (r, factors(L, L, [(0., 0.)], r)[0][1], 1.471 / math.log(0.03 / r)))
    U = np.unique(np.concatenate([L[(L <= 0)], [0.006], L[L > 0.02] ])); print("6 mm pair:", [round(f, 3) for _, f in factors(U, L, [(0., 0.), (0.006, 0.)], 0.00097)])
