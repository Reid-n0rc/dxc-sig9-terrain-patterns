"""The bluff: the same antenna, with the far ground DH metres lower.

The antenna and its radials lie on the earth at the top of the bluff, so the currents are those of
the ground-mounted solution. Only the reflection changes: low-angle rays bounce off ground DH m
below the base. lower_ground() adds the direct ray from every segment, radials included, to its Fresnel
reflection from that lower plane. The radials lie on the local soil, so they alone keep reflecting from it.
Lowering the ground under them too would hang them in the air; sensitivity.py shows what that changes.
With no drop the sum must reproduce NEC's own pattern over Sommerfeld ground; verify() enforces that.
(An earlier version raised the antenna DH m on eight wires hanging in the air, which is not the
antenna that exists.)"""
import json, re, numpy as np
DH = 8.0            # bluff height, m
CHECK_DB = 0.2      # largest allowed disagreement with NEC when the drop is zero

def parse_grid(txt):
    g = np.full((90, 360), -99.)
    for mm in re.finditer(r"^\s+(\d+\.\d\d)\s+(\d+\.\d\d)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+(-?\d+\.\d\d|-999\.99)\s+", txt, re.M):
        it = int(round(float(mm.group(1)))); ip = int(round(float(mm.group(2))))
        if 0 <= it < 90 and 0 <= ip < 360: g[it, ip] = float(mm.group(5))
    return g

def feed(txt):
    """voltage, current and impedance at the source"""
    m = re.search(r"ANTENNA INPUT PARAMETERS.*?\n(?:.*\n){3}\s*\d+\s+\d+\s+(.*)", txt)
    n = [float(v) for v in re.findall(r"-?\d\.\d+E[+-]\d+", m.group(1))]
    return complex(*n[:2]), complex(*n[2:4]), complex(*n[4:6])

def segments(deck, txt):
    """centre (m), vector (m) and complex current of every segment"""
    P, V, f, soil = [], [], None, None
    for ln in deck.splitlines():
        p = ln.split()
        if not p: continue
        if p[0] == "GW":
            n = int(p[2]); w = np.array([float(v) for v in p[3:9]]).reshape(2, 3)
            for k in range(n): P.append(w[0] + (w[1] - w[0]) * (k + .5) / n); V.append((w[1] - w[0]) / n)
        elif p[0] == "FR": f = float(p[5])
        elif p[0] == "GN": soil = float(p[5]), float(p[6])
    P, V = np.array(P), np.array(V); lam = 299.792458 / f
    m = re.search(r"- - - CURRENTS AND LOCATION - - -.*?\n\s*SEG.*?\n(.*?)\n\s*\n", txt, re.S)
    C = np.array([[float(v) for v in l.split()[2:8]] for l in m.group(1).splitlines() if l.split() and l.split()[0].isdigit()])
    if len(C) != len(P) or np.abs(C[:, :3] * lam - P).max() > 0.002: raise RuntimeError("current table does not match the deck")
    return P, V, C[:, 4] + 1j * C[:, 5], f, soil

def local(deck):
    """1 for each segment that reflects from the lower ground, 0 for radials, which lie on local soil"""
    r = re.search(r"^CM RADIALS (\d+) (\d+)", deck, re.M); a, b = map(int, r.groups()) if r else (0, -1)
    return np.concatenate([np.full(int(l.split()[2]), 0. if a <= int(l.split()[1]) <= b else 1.) for l in deck.splitlines() if l.startswith("GW")])

def lower_ground(deck, txt, drop=DH, radials_too=False):
    """raw [theta, phi] total gain with the reflecting ground `drop` m below the base"""
    dz = drop * (1. if radials_too else local(deck)[:, None])
    P, V, I, f, (er, sig) = segments(deck, txt); k = 2 * np.pi * f / 299.792458; J = I[:, None] * V
    v, i, _ = feed(txt); pin = .5 * (v * i.conjugate()).real
    ec = er - 1j * sig / (2 * np.pi * f * 1e6 * 8.854e-12); ph = np.radians(np.arange(360)); c, s = np.cos(ph), np.sin(ph)
    out = np.empty((90, 360)); O = np.ones(360)
    for it in range(90):
        st, ct = np.sin(np.radians(it)), np.cos(np.radians(it))
        rh = np.stack([st * c, st * s, ct * O]); tv = np.stack([ct * c, ct * s, -st * O]); pv = np.stack([-s, c, 0 * O])
        ti = np.stack([-ct * c, -ct * s, -st * O])            # image: vertical current kept, horizontal reversed
        direct = np.exp(1j * k * P @ rh); bounce = direct * np.exp(-2j * k * (P[:, 2:] + dz) * ct)
        q = np.sqrt(ec - st ** 2); Rv = (ec * ct - q) / (ec * ct + q); Rh = (ct - q) / (ct + q)
        Et = ((J @ tv) * direct).sum(0) + Rv * ((J @ ti) * bounce).sum(0)
        Ep = ((J @ pv) * direct).sum(0) + Rh * ((J @ pv) * bounce).sum(0)
        U = (abs(Et) ** 2 + abs(Ep) ** 2) * (k * 376.73 / (4 * np.pi)) ** 2 / (2 * 376.73)
        out[it] = 10 * np.log10(4 * np.pi * U / pin)
    return out

def verify(deck, txt):
    """worst disagreement with NEC at 5-15 deg elevation for zero drop, nulls excluded; raises if large"""
    n, h = parse_grid(txt)[75:86], lower_ground(deck, txt, 0.0)[75:86]
    d = float(np.abs(n - h)[n > n.max() - 10].max())
    if d > CHECK_DB: raise RuntimeError("reflection model is %.2f dB from NEC with no drop" % d)
    return d

def bluff(deck, txt, radials_too=False):
    verify(deck, txt); return lower_ground(deck, txt, radials_too=radials_too)

def sources():
    """every deck behind mesa_grids.npz"""
    from model2 import deck, BANDS
    from nol import deck_nol
    el, els = json.load(open("final_el.json")), json.load(open("stock_el.json"))
    D = {"ab_" + b: deck(f, el) for b, f in BANDS}
    D.update({"st_" + b: deck_nol(f, els) for b, f in BANDS if b != "80"}); return D

if __name__ == "__main__":
    from model2 import read_out
    from provenance import stamp
    M, D, W = {}, sources(), []
    for k, dk in D.items():
        txt = read_out({"ab": "dxc", "st": "nol"}[k[:2]] + k[3:], dk)
        W.append(verify(dk, txt)); print("%-6s zero-drop check against NEC: %.2f dB" % (k, W[-1]), flush=True); M[k] = lower_ground(dk, txt)
    json.dump(dict(worst_db=max(W)), open("mesa_check.json", "w"))
    np.savez("mesa_grids.npz", **M); stamp("mesa_grids.npz", decks=D)
