"""Are the openEMS images current, and do this folder and scripts/model2.py still describe the same antenna?
The two ground models differ on purpose: openEMS lays the radials on the LiDAR surface as bare mesh edges, NEC-2 holds them G["hr"] above
flat Sommerfeld ground. So the antenna (wires, segments, loads, feed, frequency) must match card for card, and the soil and radial settings are
compared value by value. One number is exempt: the radius of the NEC feed wire. openEMS feeds through a port across the gap and has no such wire. openems_figs.py calls write(). rebuild.py runs this file and stops if it fails. No solving: a few seconds."""
import paths, ast, hashlib, importlib.util, inspect, json, math, os, re, sys
FIGS = ["section", "ab", "st", "detail", "mesh"]
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def state():
    from openems_run_cases import inputs
    return dict(model=inputs(), drawn_by=sha("openems_figs.py"), figures={f: sha("../figs/oems_%s.png" % f) for f in FIGS})
def write():
    with open("figs.json", "w") as fh: json.dump(state(), fh, indent=1)
def module(path):
    s = importlib.util.spec_from_file_location("m_" + str(abs(hash(path))), path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def cards(deck): return [l.split() for l in deck.splitlines() if l.strip()]
def antenna(deck, hr=0.0):
    """every antenna card: wires lowered by hr, radials left out. Pattern and ground cards are not antenna."""
    r = re.search(r"^CM RADIALS (\d+) (\d+)$", deck, re.M); a, b = map(int, r.groups()) if r else (0, -1); out = []
    for p in cards(deck):
        if p[0] == "GW":
            if a <= int(p[1]) <= b: continue
            v = [float(q) for q in p[3:]]; v[2] -= hr; v[5] -= hr; v[6] = 0.0 if p[1] == "1" else v[6]; out.append(("GW", p[1], p[2]) + tuple(round(q, 5) + 0.0 for q in v))
        elif p[0] not in ("CM", "CE", "GE", "GN", "RP", "PT", "XQ", "EN") or p[:2] == ["CM", "GAP"]: out.append(tuple(p))
    return out
def radials_of(deck, hr):
    """count, length, wire radius outside the plate, and problems, read from the NEC wires themselves"""
    r = re.search(r"^CM RADIALS (\d+) (\d+)$", deck, re.M)
    if not r: return None, ["no radial wires in the NEC deck"]
    a, b = map(int, r.groups()); W = [[float(q) for q in p[3:]] for p in cards(deck) if p[0] == "GW" and a <= int(p[1]) <= b]; end = max(math.hypot(w[3], w[4]) for w in W); tips = [w for w in W if abs(math.hypot(w[3], w[4]) - end) < 1e-4]
    bad = [] if all(abs(w[2] - hr) < 1e-6 and abs(w[5] - hr) < 1e-6 for w in W) else ["NEC radials are not level at G['hr']"]
    az = sorted(math.degrees(math.atan2(w[3], w[4])) % 360 for w in tips)
    if any(abs((q - p) % 360 - 360 / len(az)) > .01 for p, q in zip(az, az[1:] + az[:1])): bad.append("NEC radials are not evenly spaced")
    return (len(tips), round(end, 3), {w[6] for w in tips}), bad
def openems_ground():
    """soil and radials that build() really uses: its defaults, after checking that no case passes anything else"""
    import openems_model as o
    d = {k: v.default for f in (o.build, o.radial_paths) for k, v in inspect.signature(f).parameters.items()}; bad = []
    from openems_run_cases import CASES, kwargs
    for c in CASES:
        _, a, k = kwargs(c)
        if len(a) > 3 or set(k) & {"eps", "sig", "nrad"}: bad.append("%s sets its own soil or radials: update check_repo.py" % c)
    calls = [c for c in ast.walk(ast.parse(open("openems_model.py").read())) if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "radial_paths"]
    if [[ast.unparse(x) for x in c.args[4:]] + [k.arg for k in c.keywords] for c in calls] != [["nrad"]]: bad.append("openems_model.py places its radials differently: update check_repo.py")
    return dict(eps=d["eps"], sig=d["sig"], nr=d["nrad"], lr=d["length"]), bad
def same_antenna(a, b):
    """a: openems/model2.py, b: scripts/model2.py"""
    if a.BANDS != b.BANDS or a.CHART != b.CHART: return ["bands or cut lengths differ between openems/model2.py and scripts/model2.py"]
    bad = ["%s: %s in openems/model2.py, %s in scripts/model2.py" % (k, a.G[k], b.G.get(k)) for k in a.G if a.G[k] != b.G.get(k)]; el = {k: v[0] for k, v in b.CHART.items()}; hr = b.G["hr"]; want = b.G["nr"], b.G["lr"], {b.G["rr"]}
    for n, f in b.BANDS:
        p, q = a.deck(f, el), b.deck(f, el); u, v = antenna(p), antenna(q, hr)
        if u != v: bad.append("%s m: antenna cards differ, first %s" % (n, next(((x, y) for x, y in zip(u, v) if x != y), "number of cards %d and %d" % (len(u), len(v)))))
        got, e = radials_of(q, hr); bad += ["%s m: %s" % (n, x) for x in e]
        if got != want: bad.append("%s m: NEC radials (number, length, wire radius) are %s, not %s" % (n, got, want))
        gp, gq = [[c for c in cards(t) if c[0] == "GN"] for t in (p, q)]
        if len(gq) != 1 or gq[0][1:3] != ["2", "0"] or [float(x) for x in gq[0][5:7]] != [b.G["eps"], b.G["sig"]]: bad.append("%s m: NEC ground card is %s" % (n, gq))
        if [float(x) for x in gp[0][5:9]] != [b.G["eps"], b.G["sig"], b.G["lr"], b.G["rr"]] or int(gp[0][2]) != b.G["nr"]: bad.append("%s m: soil or radials in openems/model2.py are %s" % (n, gp))
    s, e = openems_ground(); return bad + e + ["openEMS uses %s = %s, NEC uses %s" % (k, v, b.G[k]) for k, v in s.items() if v != b.G[k]]
def results(model):
    """the published openEMS results: solved with this model, compared with the NEC data now in ../data, and drawn from that comparison"""
    if not os.path.exists("openems_results.json"): return []            # nothing published yet
    bad = []; O, C, F = (json.load(open(f)) for f in ("openems_results.json", "../data/slope_compare.json", "slope_figs.json"))
    if O["inputs"] != model: bad.append("openems_results.json is from model %s: solve the cases again and run openems_results.py" % O["inputs"])
    bad += ["%s changed since slope_compare.py ran" % f for f, h in C["made_from"].items() if sha(f) != h]
    if F["drawn_from"] != sha("../data/slope_compare.json") or F["drawn_by"] != sha("slope_figs.py"): bad.append("data/slope_compare.json or slope_figs.py changed since the result figures were drawn: run slope_figs.py")
    bad += ["figs/oems_%s.png is not the image slope_figs.py drew" % k for k, h in F["figures"].items() if sha("../figs/oems_%s.png" % k) != h]
    return bad
if __name__ == "__main__":
    bad = []; old, new = json.load(open("figs.json")), state()
    bad += ["%s changed since the images were drawn: run openems_figs.py" % k for k in ("model", "drawn_by") if old[k] != new[k]]
    bad += ["figs/oems_%s.png is not the image openems_figs.py drew" % f for f in FIGS if old["figures"].get(f) != new["figures"][f]]
    bad += same_antenna(module("model2.py"), module("../scripts/model2.py"))
    if sha("pair2d.py") != sha("../scripts/pair2d.py"): bad.append("pair2d.py differs from scripts/pair2d.py")
    bad += results(new["model"])
    for m in bad: print("FAIL", m)
    print("intended differences, not checked: openEMS radials are bare mesh edges on the soil (no wire radius), NEC radials are round wires held above it; the NEC feed wire has a radius, the openEMS port has none")
    print("openEMS folder: %d problems (model %s)" % (len(bad), new["model"])); sys.exit(bool(bad))
