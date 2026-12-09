"""Full-wave model of the antenna on the real ground (openEMS, 3-D FDTD).

Why: NEC-2 has one flat, infinite ground. Here the soil is a solid shaped by the LiDAR, and
64 radials lie on its surface and follow the slope. Nothing is raised and no results are blended.

How it works
  mesh      graded: ~3 cm at wires and wire ends, 0.35 m over the radials, 0.6 m further out
  soil      every cell below the LiDAR surface gets eps_r, sigma (surface snapped to the mesh)
  wires     metal edges. eps and mu are scaled in the cells touching each wire, and each close fold-back
            pair, so that they act like the real insulated wire (see thinwire.py)
  source    one broadband pulse at a 50 ohm port between the radial plate and the feed plate
  edges     8-cell absorbing layers (PML) on all sides
  far field fields on a closed box, combined by reciprocity with a plane wave over flat ground
            at the mean height outside the box in that direction (see gain())
Lengths in metres, +y = bearing of the 80 m leg, z = 0 at the antenna base."""
import h5py, math, os, pickle, time, numpy as np
from thinwire import factors
C0 = 299792458.0; EPS0 = 8.8541878e-12; MU0 = 4e-7 * np.pi; ETA = MU0 * C0
FACES = ("xm", "xp", "ym", "yp", "zm", "zp")

def mesh(fixed, size):
    """Lines through every fixed point, spaced by the local target size(v)."""
    fixed = sorted({round(float(v), 4) for v in fixed}); out = [fixed[0]]
    for a, b in zip(fixed[:-1], fixed[1:]):
        t = np.linspace(a, b, 4001); d = 1 / size(t); c = np.concatenate([[0], np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(t))])
        n = max(1, int(math.ceil(c[-1] - 1e-6))); out += list(np.interp(np.arange(1, n + 1) * c[-1] / n, c, t))
    return np.round(np.array(out), 5)

def near(points, d0, q=0.25):
    p = np.array(sorted(set(points)), float)
    return lambda v: d0 + q * np.abs(np.asarray(v)[:, None] - p[None]).min(1)

class Ground:
    def __init__(self, terrain, file="terr.npz"):
        T = np.load(file); self.g, self.Z, self.bearing, self.on = T["g"], T["Z"], float(T["b"]), terrain
    def __call__(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        if not self.on: return np.zeros(x.shape)
        u, v = (np.clip(q - self.g[0], 0, len(self.g) - 1.001) for q in (x, y)); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; Z = self.Z
        return (1-a)*(1-b)*Z[i, j] + a*(1-b)*Z[i+1, j] + (1-a)*b*Z[i, j+1] + a*b*Z[i+1, j+1]
    def outside(self, az, r0=60, r1=150):
        """mean ground height beyond the box toward compass azimuth az"""
        a = math.radians(az - self.bearing); r = np.arange(r0, r1 + 1.0); return float(self(r * math.sin(a), r * math.cos(a)).mean())

def grid(wires, gap, plate, Rb, dfar, terrain, dwire=0.03, dend=0.01, drad=0.35, zbot=-22.0, ztop=14.0, dsurf=0.2):
    P = [p for w in wires.values() for p in w]; pad = 12 * dfar; far = Rb + pad
    ax = []
    for q in (0, 1):
        pts = {0.0, -plate, plate} | {p[q] for p in P}; s = near(pts, dwire)
        ax.append(mesh(pts | {-far, -Rb, Rb, far, -10.5, 10.5}, lambda v, s=s: np.minimum(s(v), np.where(np.abs(v) <= 10.5, drad, np.minimum(dfar, drad + 0.15 * (np.abs(v) - 10.5))))))
    pts = {0.0, gap} | {p[2] for p in P}; s = near(pts, dend, 0.2); lo = -5.6 if terrain else -1.0
    def sz(v):
        soil = np.where(v >= lo, dsurf, np.where(v >= (-14.5 if terrain else -2), 1.5 * dsurf, np.minimum(0.8, 1.5 * dsurf + 0.15 * ((-14.5 if terrain else -2) - v))))
        air = np.where(v <= 9.2, 0.15, np.minimum(dfar, 0.15 + 0.15 * (v - 9.2))); return np.minimum(s(v), np.where(v < 0, soil, air))
    ax.append(mesh(pts | {zbot - pad, zbot, ztop, ztop + pad, lo}, sz)); return ax

def radial_paths(x, y, z, ground, n=64, length=10.0):
    """Each radial as steps along mesh edges on the soil surface."""
    pick = lambda L, v: float(L[np.abs(L - v).argmin()]); edges = set()
    for i in range(n):
        a = 2 * math.pi * i / n; P = [(0.0, 0.0, 0.0)]
        for r in np.arange(0, length + 0.01, 0.05):
            px, py = pick(x, r * math.sin(a)), pick(y, r * math.cos(a)); pz = pick(z, float(ground(px, py))); q = P[-1]
            for t in ((px, q[1], q[2]), (px, py, q[2]), (px, py, pz)):
                if t != P[-1]: P.append(t)
        edges |= {tuple(sorted(e)) for e in zip(P[:-1], P[1:])}
    return edges

def build(path, wires, freqs, terrain, gap=0.051, plate=0.084, rw=0.00055, ae=0.00097, eps=13.0, sig=0.008, Rb=60.0, dfar=0.6, nrad=64,
          engine="gpu", end=1e-6, setup_only=False, pairs={}, loops={}, steps=None, sliver=0.005, **kw):
    """wires: {name: points}, each starting on the feed plate rim. freqs in Hz. Returns impedance and power per frequency.
    pairs: {name: pair2d.pair()} for long fold-backs, drawn as two wires at any convenient spacing.
    loops: {name: (length, pair2d.pair())} for short end loops, drawn as one wire whose last piece has the pair's two radii."""
    from openEMS import openEMS
    from CSXCAD import ContinuousStructure
    cwd, path = os.getcwd(), os.path.abspath(path); os.makedirs(path, exist_ok=True); G = Ground(terrain); freqs = np.array(freqs, float)
    x, y, z = L3 = grid(wires, gap, plate, Rb, dfar, terrain, **kw)
    small = min(np.diff(v).min() for v in L3)
    if small < sliver: raise ValueError("sliver cell of %.4f m: round the geometry so lines coincide" % small)
    xc, yc, zc = ((v[1:] + v[:-1]) / 2 for v in L3)
    H = G(xc[:, None], yc[None, :]); H = z[np.abs(z[:, None] - H.ravel()[None]).argmin(0)].reshape(H.shape)
    fn = path + "/soil.h5"
    with h5py.File(fn, "w") as o:
        o.attrs["Version"] = np.int32(2)
        s = o.create_dataset("DiscData", data=(zc[None, None] < H[:, :, None]).astype("uint8").transpose(2, 1, 0), compression="gzip")
        for k, v in dict(DB_Size=np.int32(2), epsR=np.array([1., eps]), kappa=np.array([0., sig]), density=np.array([0., 1000.]), Name=np.bytes_("air,soil")).items(): s.attrs[k] = v
        for k, v in zip("xyz", L3): w = v.copy(); w[0] -= 1; w[-1] += 1; o["mesh/" + k] = w
    F = openEMS(NrTS=steps or 2000000, EndCriteria=end); f0, f1 = freqs.min(), freqs.max(); F.SetGaussExcite((f0 + f1) / 2, max((f1 - f0) / 2 * 1.15, f0 * 0.4)); F.SetBoundaryCond(["PML_8"] * 6)
    CS = ContinuousStructure(); F.SetCSX(CS); g = CS.GetGrid(); g.SetDeltaUnit(1.0)
    for k, v in zip("xyz", L3): g.SetLines(k, v)
    CS.AddDiscMaterial("soil", filename=fn).AddBox([v[0] for v in L3], [v[-1] for v in L3], priority=1)
    pec = CS.AddMetal("pec"); line = lambda a, b: pec.AddBox(list(a), list(b), priority=10) if tuple(a) != tuple(b) else None; n = 0; runs, report = [], []
    for name, w in wires.items():
        line((0, 0, gap), (w[0][0], 0, gap)); line((w[0][0], 0, gap), (w[0][0], w[0][1], gap))
        for a, b in zip(w[:-1], w[1:]):
            d = [q for q in range(3) if a[q] != b[q]]
            if len(d) != 1: raise ValueError("%s: wires must follow the mesh axes" % name)
            line(a, b); d = d[0]
            if abs(a[d] - b[d]) > 0.05: runs.append((d, [a[q] for q in range(3) if q != d], *sorted((a[d], b[d])), name))
    for (d, p, lo, hi, n1), other in [(q, [o for o in runs if o is not q and o[0] == q[0] and 0 < math.dist(o[1], q[1]) < 0.02]) for q in runs]:
        u, v = [L3[q] for q in range(3) if q != d]; parts = [(lo, hi, [p])]
        for o in other:
            a, b = max(lo, o[2]), min(hi, o[3])
            if b > a: parts = [(lo, a, [p])] * (a > lo) + [(a, b, [p, o[1]])] + [(b, hi, [p])] * (hi > b)
        tip = wires[n1][-1]; lp = loops.get(n1)
        if lp and tip[d] in (lo, hi) and [tip[q] for q in range(3) if q != d] == p:         # the looped end is the wire's last piece
            if abs(hi - lo - lp[0]) > 0.0015: raise ValueError("last piece of %s is %.3f m, its loop %.3f m" % (n1, hi - lo, lp[0]))
            parts = [(lo, hi, [p, None])]
        for a, b, pts in parts:
            if pts[-1] is None:
                fe, fm = (factors(u, v, [tuple(p)], lp[1][k]) for k in ("rc", "rm"))
                for (cells, e), (_, mm) in zip(fe, fm):
                    mat = CS.AddMaterial("wire%d" % n, epsilon=e, mue=1 / mm); n += 1
                    for (u0, u1), (v0, v1) in cells: A, B = [u0, v0], [u1, v1]; A.insert(d, a); B.insert(d, b); mat.AddBox(A, B, priority=5)
                report.append((n1, "loop", round(b - a, 3), [round(q[1], 3) for q in fe], [round(q[1], 3) for q in fm])); continue
            if len(pts) == 2 and pts[0] > pts[1]: continue          # each pair once
            if len(pts) == 2 and n1 not in pairs: raise ValueError("no pair2d data for the fold-back on %s" % n1)
            pe, pm = ((pairs[n1]["rc"], pairs[n1]["cd"]), (pairs[n1]["rm"], pairs[n1]["cv"])) if len(pts) == 2 else (None, None)
            fe, fm = (factors(u, v, [tuple(q) for q in pts], rad, pr) for rad, pr in ((ae, pe), (rw, pm)))
            for (cells, e), (_, m) in zip(fe, fm):
                mat = CS.AddMaterial("wire%d" % n, epsilon=e, mue=1 / m); n += 1
                for (u0, u1), (v0, v1) in cells:
                    A, B = [u0, v0], [u1, v1]; A.insert(d, a); B.insert(d, b); mat.AddBox(A, B, priority=5)
            report.append((n1, "pair" if len(pts) == 2 else "single", round(b - a, 2), [round(q[1], 3) for q in fe], [round(q[1], 3) for q in fm]))
    folds = [n for n, w in wires.items() if len(w) > 3]; bad = [n for n in folds if not any(q[0] == n and q[1] == "pair" for q in report) and n != "80"] + [n for n in loops if not any(q[0] == n and q[1] == "loop" for q in report)]
    if bad: raise ValueError("fold-back not matched as a pair: %s" % bad)
    for i in np.flatnonzero(np.abs(xc) < plate):
        for j in np.flatnonzero(np.hypot(xc[i], yc) <= plate):
            for zz in (0.0, gap): pec.AddBox([x[i], y[j], zz], [x[i+1], y[j+1], zz], priority=10)
    R = radial_paths(x, y, z, G, nrad)
    for a, b in R: line(a, b)
    port = F.AddLumpedPort(1, 50, [0, 0, 0], [0, 0, gap], "z", 1.0, priority=20)
    c = [(v[np.abs(v - a).argmin()], v[np.abs(v - b).argmin()]) for v, a, b in ((x, -Rb, Rb), (y, -Rb, Rb), (z, kw.get("zbot", -22.0), kw.get("ztop", 14.0)))]
    for q, k in enumerate("xyz"):
        for e, sg in ((0, "m"), (1, "p")):
            lo, hi = [v[0] for v in c], [v[1] for v in c]; lo[q] = hi[q] = c[q][e]
            for t, dt in (("E", 10), ("H", 11)):
                d = CS.AddDump(t + k + sg, dump_type=dt, dump_mode=1, file_type=1, frequency=list(freqs)); d.SetOverSampling(4); d.AddBox(lo, hi)      # default 1 folds energy above the pulse's band edge onto the top frequency
    cells = len(x) * len(y) * len(z); print("%s: mesh %d x %d x %d = %.1f M cells, %d radial edges" % (os.path.basename(path), len(x), len(y), len(z), cells / 1e6, len(R)), flush=True)
    M = dict(freqs=freqs, eps=eps, sig=sig, terrain=terrain, mesh=L3, wires=wires, radials=sorted(R), cells=cells, gap=gap, plate=plate)
    for q in report: print("  wire %s %s %.2f m: eps factor %s, 1/mu factor %s" % q)
    if not setup_only:
        t = time.time()
        # exact_endcriteria: test the remaining energy at fixed timesteps, so the run stops at the same step on any machine
        err = F.Run(path, engine=engine, exact_endcriteria=True); os.chdir(cwd); M["seconds"] = time.time() - t
        if err: raise RuntimeError("openEMS setup failed with code %s" % err)
        if steps: return M                                                  # timing test only
        port.CalcPort(path, freqs); M["Z"] = port.uf_tot / port.if_tot; M["P"] = 0.5 * np.real(port.uf_tot * np.conj(port.if_tot))
        M["tail"] = tail(path, freqs); print("%s: accepted power change if stopped 10%% earlier (dB): %s" % (os.path.basename(path), np.round(M["tail"], 3)), flush=True)
        fs = np.arange(np.ceil(f0 * 0.9 / 2e4), f1 * 1.05 / 2e4) * 2e4; port.CalcPort(path, fs); M["sweep"] = (fs, port.uf_tot / port.if_tot)
        print("%s: solved in %.0f s" % (os.path.basename(path), M["seconds"]), flush=True)
    pickle.dump(M, open(path + "/model.pkl", "wb")); return M

def settled(path):
    """Raises unless the port voltage and current are finite, have died away, and are no longer growing at the end of the run."""
    for q in ("ut", "it"):
        v = np.abs(np.loadtxt("%s/port_%s_1" % (path, q), comments="%", usecols=1)); n = len(v)
        if not np.isfinite(v).all(): raise RuntimeError("UNSTABLE %s: port %s is not finite" % (path, q))
        a, b, top = v[int(.8 * n):int(.9 * n)].max(), v[int(.9 * n):].max(), v.max()
        if top == 0: raise RuntimeError("BAD PROBE %s: port %s is zero throughout" % (path, q))
        if b > 1e-2 * top: raise RuntimeError("NOT SETTLED %s: port %s still at %.1e of its peak" % (path, q, b / top))
        if b > 1.2 * a and b > 1e-5 * top: raise RuntimeError("UNSTABLE %s: port %s is growing at the end (%.1e to %.1e of its peak)" % (path, q, a / top, b / top))

def tail(path, freqs, part=0.9):
    """Has the run settled? Change in accepted power (dB) per frequency if the port record is cut to its first 90%."""
    def power(n):
        s = []
        for q in ("ut", "it"): t, v = np.loadtxt("%s/port_%s_1" % (path, q), comments="%", usecols=(0, 1), unpack=True); k = t <= n * t[-1]; s.append(np.exp(-2j * np.pi * freqs[:, None] * t[k]) @ v[k])
        return np.real(s[0] * np.conj(s[1]))
    return 10 * np.log10(power(part) / power(1.0))

def load(path, i):
    """Box-surface fields at frequency number i."""
    M = pickle.load(open(path + "/model.pkl", "rb")); S = {}
    for n in FACES:
        r = []
        for t in "EH":
            with h5py.File("%s/%s%s.h5" % (path, t, n)) as o: ax = [np.array(o["Mesh/" + k]) for k in "xyz"]; a = np.array(o["FieldData/FD/f%d" % i])
            assert a.shape == (3, *map(len, ax)), a.shape; r.append(a.reshape(3, -1))
        w = [np.gradient(v) if len(v) > 1 else np.ones(1) for v in ax]
        for v, q in zip(w, ax):
            if len(q) > 1: v[:] = 0; v[:-1] += np.diff(q) / 2; v[1:] += np.diff(q) / 2
        S[n] = (np.stack([v.ravel() for v in np.meshgrid(*ax, indexing="ij")]), *r, (w[0][:, None, None] * w[1][None, :, None] * w[2]).ravel() * (1 if n[1] == "p" else -1))
    return dict(S=S, f=M["freqs"][i], P=M["P"][i], eps=M["eps"], sig=M["sig"])

def gain(D, el, az, zext=0.0):
    """Gain in dBi (total) at elevation el, azimuth az clockwise from +y. By reciprocity the far field is the
    surface integral of E x Hw - Ew x H, where w is a plane wave arriving from that direction over
    flat ground at height zext. This is exact if the ground outside the box is flat at zext."""
    om = 2 * np.pi * D["f"]; k = om / C0; ec = D["eps"] - 1j * D["sig"] / (om * EPS0); th = math.radians(90 - el); a = math.radians(az); st, ct, sx, sy = math.sin(th), math.cos(th), math.sin(a), math.cos(a)
    up = np.array([st*sx, st*sy, ct]); dn = up * [1, 1, -1]; q = np.sqrt(ec - st**2); pv = np.array([-sy, sx, 0.0]); tot = 0.0
    ks = k * np.array([st*sx, st*sy, q]); Y = k / (om * MU0)
    for e1, e2, R, vert in ((np.array([ct*sx, ct*sy, -st]), np.array([-ct*sx, -ct*sy, -st]), (ec*ct - q) / (ec*ct + q), True), (pv, pv, (ct - q) / (ct + q), False)):
        h1, h2 = -Y * np.cross(up, e1), -Y * np.cross(dn, e2); I = 0
        if vert: hs = h1 + R * h2; es = np.cross(ks, hs) / (om * EPS0 * ec)
        else: es = pv * (1 + R); hs = -np.cross(ks, es) / (om * MU0)
        for n, (P, E, H, dS) in D["S"].items():
            z = P[2] - zext; lat = np.exp(1j * k * st * (sx * P[0] + sy * P[1])); pi, pr = lat * np.exp(1j * k * ct * z), R * lat * np.exp(-1j * k * ct * z); tr = lat * np.exp(1j * k * q * np.minimum(z, 0)); s = z < -1e-6
            W = lambda a1, a2, a3, c: np.where(s, a3[c] * tr, a1[c] * pi + a2[c] * pr)
            d = "xyz".index(n[0]); u, v = (d + 1) % 3, (d + 2) % 3
            I += ((E[u] * W(h1, h2, hs, v) - E[v] * W(h1, h2, hs, u) - W(e1, e2, es, u) * H[v] + W(e1, e2, es, v) * H[u]) * dS).sum()
        tot += (k * ETA / (4 * np.pi) * abs(I))**2 / (2 * ETA)
    return 10 * math.log10(max(4 * np.pi * tot / D["P"], 1e-12))
