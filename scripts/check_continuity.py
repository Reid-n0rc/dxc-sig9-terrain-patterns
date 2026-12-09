"""Geometry-continuity check for NEC-2 decks (GW wires only). Standard library only.

    python scripts/check_continuity.py nec/*.inp

NEC joins two wires only where segment ENDS coincide (within 0.001 x segment
length). Wires that merely cross, or stop a millimetre short, are not joined and
the engine says nothing. FAIL = connectivity is wrong or ambiguous; warn = wires
are joined, but the junction is numerically poor. Exits 1 on any FAIL.

Limits: understands GW/GE/GN/EX/FR only (LD loads are ignored). Decks using GM, GS, GX, GR, GA or SP are
rejected rather than silently half-checked. A wire group that is meant to be
isolated (a parasitic element) must be declared with --allow-groups N.
Ground must be GN 2 (Sommerfeld) with every wire above it, or GN 1 for the average gain test. The GN 0
radial-screen shortcut is rejected: it leaves out near-field ground loss.
Two wires meant to run side by side within 10 mm (a fold-back) must be declared in the
deck by tag and gap in metres, "CM GAP 12 14 0.0060"; a smaller actual gap still fails.
"""
import argparse, math, sys

UNSUPPORTED = {"GM", "GS", "GX", "GR", "GA", "GH", "GF", "SP", "SM", "GC"}
MAX_SEG_RATIO = 5.0      # adjacent segment lengths at a junction
MAX_RADIUS_RATIO = 5.0
NEAR_MISS = 0.01         # unjoined ends closer than this are treated as a mistake, unless declared


def parse(path):
    wires, ex, freq, bad, ground, gaps = [], [], None, set(), None, {}
    for ln in open(path):
        p = ln.replace(",", " ").split()
        if not p:
            continue
        k = p[0].upper()
        if k in UNSUPPORTED:
            bad.add(k)
        elif k == "CM" and len(p) == 5 and p[1] == "GAP":
            gaps[frozenset((int(p[2]), int(p[3])))] = float(p[4])
        elif k == "GW":
            c = [float(v) for v in p[3:10]]
            wires.append(dict(tag=int(p[1]), n=int(p[2]), a=tuple(c[:3]), b=tuple(c[3:6]), r=c[6]))
        elif k == "GN":
            ground = None if int(p[1]) == -1 else int(p[1])
        elif k == "EX":
            ex.append((int(p[2]), int(p[3])))
        elif k == "FR":
            freq = float(p[5])
    for w in wires:
        w["L"] = math.dist(w["a"], w["b"])
        w["seg"] = w["L"] / max(w["n"], 1)
    return wires, ex, freq, bad, ground, gaps


def closest(p1, q1, p2, q2):
    """minimum distance between two 3-D line segments"""
    sub = lambda u, v: [u[i] - v[i] for i in range(3)]
    dot = lambda u, v: sum(u[i] * v[i] for i in range(3))
    clip = lambda x: max(0.0, min(1.0, x))
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f = dot(d1, d1), dot(d2, d2), dot(d2, r)
    c, b = dot(d1, r), dot(d1, d2)
    den = a * e - b * b
    s = clip((b * f - c * e) / den) if den > 1e-12 * a * e else 0.0
    t = (b * s + f) / e
    if t < 0:
        t, s = 0.0, clip(-c / a)
    elif t > 1:
        t, s = 1.0, clip((b - c) / a)
    return math.dist([p1[i] + s * d1[i] for i in range(3)], [p2[i] + t * d2[i] for i in range(3)])


def check(path, allow_groups=1):
    fails, warns = [], []
    wires, ex, freq, bad, ground, declared = parse(path)
    if bad:
        return ["unsupported geometry cards: " + ", ".join(sorted(bad))], []
    if not wires:
        return ["no GW wires found"], []
    for w in wires:
        if w["L"] <= 0 or w["n"] < 1:
            fails.append("wire %d has zero length or no segments" % w["tag"])
    if fails:
        return fails, warns
    if len({w["tag"] for w in wires}) != len(wires):
        fails.append("duplicate wire tags")

    parent = list(range(len(wires)))
    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    grounded = []
    if ground == 0:
        fails.append("GN 0 ground: use GN 2 and explicit radials")
    for w in wires:
        for z in (w["a"][2], w["b"][2]):
            if ground is not None and z < -1e-9:
                fails.append("wire %d goes below ground" % w["tag"])
            elif ground is not None and 0 < abs(z) < max(w["r"], 0.01) - 1e-9:
                fails.append("wire %d stops %.4f m above ground: not connected" % (w["tag"], z))
            elif ground == 2 and z == 0:
                fails.append("wire %d touches the GN 2 ground: raise it and use explicit radials" % w["tag"])
            elif ground is not None and z == 0:
                grounded.append(w["tag"])

    for i, u in enumerate(wires):
        for j in range(i + 1, len(wires)):
            v = wires[j]
            pair = "wires %d/%d" % (u["tag"], v["tag"])
            tol = 1e-3 * min(u["seg"], v["seg"])
            gaps = [math.dist(p, q) for p in (u["a"], u["b"]) for q in (v["a"], v["b"])]
            joined = sum(g <= tol for g in gaps)
            touch = u["r"] + v["r"]
            if joined >= 2:
                fails.append(pair + " are duplicates (both ends shared)")
            if joined:
                parent[root(i)] = root(j)
                ratio = max(u["seg"], v["seg"]) / min(u["seg"], v["seg"])
                if ratio > MAX_SEG_RATIO:
                    warns.append("%s: segment lengths differ %.0f:1 at the junction" % (pair, ratio))
                rr = max(u["r"], v["r"]) / min(u["r"], v["r"])
                if rr > MAX_RADIUS_RATIO:
                    warns.append("%s: radius step %.1f:1 at the junction" % (pair, rr))
                continue
            d = closest(u["a"], u["b"], v["a"], v["b"])
            want = declared.pop(frozenset((u["tag"], v["tag"])), None)
            if want is not None:
                if d < want - 1e-4 or d <= touch:
                    fails.append("%s: %.5f m apart, but declared %.5f" % (pair, d, want))
            elif min(gaps) <= max(touch, NEAR_MISS):
                fails.append("%s: ends %.5f m apart but NOT joined" % (pair, min(gaps)))
            elif d <= touch:
                fails.append("%s touch or cross away from their ends: NOT joined" % pair)

    if declared:
        fails.append("GAP declared for joined or missing wires: %s" % sorted(map(sorted, declared)))
    groups = {}
    for i, w in enumerate(wires):
        groups.setdefault(root(i), []).append(w["tag"])
    if len(groups) > allow_groups:
        fails.append("%d electrically separate groups (allowed %d): %s" %
                     (len(groups), allow_groups, sorted(groups.values())))
    tags = {w["tag"]: w for w in wires}
    if not ex:
        fails.append("no EX source")
    for t, s in ex:
        if t not in tags or not 1 <= s <= tags[t]["n"]:
            fails.append("source on missing segment %d of wire %d" % (s, t))
    if freq:
        lam = 299.792458 / freq
        for w in wires:
            if w["seg"] > lam / 10:
                warns.append("wire %d: segment is longer than lambda/10" % w["tag"])
            if w["seg"] < 2 * w["r"]:
                warns.append("wire %d: segment shorter than 2 x radius" % w["tag"])
    return fails, warns


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("decks", nargs="+")
    ap.add_argument("--allow-groups", type=int, default=1)
    a = ap.parse_args()
    nf = 0
    for p in a.decks:
        f, w = check(p, a.allow_groups)
        nf += bool(f)
        print("%-28s %s" % (p, "FAIL" if f else "ok" + (" (%d warnings)" % len(w) if w else "")))
        for m in f: print("    FAIL " + m)
        for m in w: print("    warn " + m)
    sys.exit(1 if nf else 0)
