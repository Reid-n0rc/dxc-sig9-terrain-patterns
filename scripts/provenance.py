"""Prove that every published file belongs to the current model and code.

stamp(out, decks=..., inputs=...)  called by each solving script: which decks and inputs made a grid.
Manifest                           kept by rebuild.py: after every step, the hash of each file it wrote
                                   (grids, tables, figures, CSVs, decks, pages) and of the code it ran.
validate.py checks both inside build/. To check the files installed in the repo:
    python scripts/provenance.py"""
import ast, glob, hashlib, json, os, sys
FILE, MANIFEST = "provenance.json", "manifest.json"

def _sha(b): return hashlib.sha256(b).hexdigest()[:16]
def decks_hash(decks): return _sha(json.dumps(decks, sort_keys=True).encode())
def content(path):
    """line-ending-proof for text, raw bytes for everything else"""
    if path.endswith(".json"):
        with open(path) as fh: return _sha(json.dumps(json.load(fh), sort_keys=True).encode())
    with open(path, "rb") as fh: b = fh.read()
    return _sha(b if path.endswith((".npz", ".npy", ".png")) else b.replace(b"\r\n", b"\n"))

def load(): return json.load(open(FILE)) if os.path.exists(FILE) else {}
def stamp(out, decks=None, inputs=(), keep=False):
    """keep=True: out was modified in place, so carry its deck hash forward"""
    P = load(); old = P.get(out, {})
    P[out] = dict(content=content(out), inputs={f: content(f) for f in inputs},
                  decks=decks_hash(decks) if decks else (old.get("decks") if keep else None))
    with open(FILE, "w") as fh: json.dump(P, fh, indent=1, sort_keys=True)

def code(step, where="."):
    """hash of a script and every local module it imports, directly or not"""
    seen, todo = {}, [step]
    while todo:
        m = todo.pop(); p = os.path.join(where, m + ".py")
        if m in seen or not os.path.exists(p): continue
        with open(p, "rb") as fh: src = fh.read().replace(b"\r\n", b"\n")
        seen[m] = _sha(src)
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.Import): todo += [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module: todo.append(n.module)
    return _sha(json.dumps(seen, sort_keys=True).encode())

def results():
    """every file in the build directory that can be published"""
    pats = ["*.npz", "*.npy", "*.json", "*.csv", "*.html", "reproduction-prompt.txt", "figs/*.png", "bundle/nec/*.inp"]
    return sorted(f.replace(os.sep, "/") for p in pats for f in glob.glob(p) if not f.startswith("raw_") and f not in (FILE, MANIFEST))

def expected():
    """deck text behind each solved file, from the current generators and lengths"""
    import mesa, sg230, doublet, southfix, sensitivity
    me = mesa.sources(); sg = sg230.decks()
    ab, st = [{k[3:]: d for k, d in me.items() if k.startswith(c)} for c in ("ab_", "st_")]
    return {"patterns_final.npz": ab, "stock_grids.npz": st, "mesa_grids.npz": me, "sg230_grids.npz": sg,
            "agt.json": dict(ab=ab, st=st, sg=sg), "bearing_grids.npz": sensitivity.bearing_decks(),
            "doublet_refined.npz": dict(db=doublet.decks(), south=southfix.decks())}

def check():
    """list of problems; empty = every result belongs to the current model and code"""
    P, bad = load(), []
    for f, d in expected().items():
        if f not in P: bad.append("%s has no provenance stamp" % f)
        elif P[f]["decks"] != decks_hash(d): bad.append("%s was not solved from the current decks" % f)
    for f, r in P.items():
        if not os.path.exists(f): bad.append("%s is stamped but missing" % f); continue
        if content(f) != r["content"]: bad.append("%s changed after it was stamped" % f)
        bad += ["%s was built from a different %s" % (f, i) for i, h in r["inputs"].items()
                if not os.path.exists(i) or content(i) != h]
    if not os.path.exists(MANIFEST): return bad + ["no manifest.json: run rebuild.py"]
    M = json.load(open(MANIFEST)); now = {}
    bad += ["%s is not in the manifest: no step made it" % f for f in results() if f not in M]
    for f, r in M.items():
        if not os.path.exists(f): bad.append("%s is in the manifest but missing" % f); continue
        if content(f) != r["content"]: bad.append("%s changed after step %s wrote it" % (f, r["step"]))
        if r["step"] != "source" and now.setdefault(r["step"], code(r["step"])) != r["code"]: bad.append("%s: the code of step %s has changed since" % (f, r["step"]))
    return bad

def installed(f):
    """where rebuild.py --install puts a build file, relative to the repo"""
    if f.startswith("site_") and f.endswith(".html"): return f[5:]
    if f.startswith("bundle/nec/"): return f[7:]
    return f if f.startswith("figs/") or f in ("report.html", "reproduction-prompt.txt") else "data/" + f

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(here, "..")); bad = []
    M = json.load(open("data/" + MANIFEST))
    for f, r in M.items():
        p = installed(f)
        if not os.path.exists(p): bad.append("%s missing" % p)
        elif content(p) != r["content"]: bad.append("%s is not what step %s wrote" % (p, r["step"]))
        elif r["step"] != "source" and code(r["step"], here) != r["code"]: bad.append("%s: scripts/%s.py or a module it uses has changed since" % (p, r["step"]))
    for b in bad: print("FAIL", b)
    print("%d published files checked, %d problems" % (len(M), len(bad))); sys.exit(1 if bad else 0)
