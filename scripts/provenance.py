"""Record which decks and inputs produced each result file, so validate.py can
prove that the published grids belong to the current model.

stamp(out, decks=..., inputs=...) is called by every script that writes a result."""
import hashlib, json, os
FILE = "provenance.json"

def _sha(b): return hashlib.sha256(b).hexdigest()[:16]
def decks_hash(decks): return _sha(json.dumps(decks, sort_keys=True).encode())
def content(path):
    """line-ending-proof for JSON, raw bytes for everything else"""
    if path.endswith(".json"):
        with open(path) as fh: return _sha(json.dumps(json.load(fh), sort_keys=True).encode())
    with open(path, "rb") as fh: return _sha(fh.read())

def load(): return json.load(open(FILE)) if os.path.exists(FILE) else {}
def stamp(out, decks=None, inputs=(), keep=False):
    """keep=True: out was modified in place, so carry its deck hash forward"""
    P = load(); old = P.get(out, {})
    P[out] = dict(content=content(out), inputs={f: content(f) for f in inputs},
                  decks=decks_hash(decks) if decks else (old.get("decks") if keep else None))
    with open(FILE, "w") as fh: json.dump(P, fh, indent=1, sort_keys=True)

def expected():
    """deck text behind each solved file, from the current generators and lengths"""
    from model2 import deck, BANDS
    from nol import deck_nol
    from mesa import mesa_deck
    import sg230, doublet, southfix
    el, els = json.load(open("final_el.json")), json.load(open("stock_el.json"))
    ab = {b: deck(f, el) for b, f in BANDS}
    st = {b: deck_nol(f, els) for b, f in BANDS if b != "80"}
    me = {"ab_" + b: mesa_deck(ab[b], f) for b, f in BANDS}
    me.update({"st_" + b: mesa_deck(st[b], f) for b, f in BANDS if b != "80"})
    sg = sg230.decks()
    return {"patterns_final.npz": ab, "stock_grids.npz": st, "mesa_grids.npz": me, "sg230_grids.npz": sg,
            "agt.json": dict(ab=ab, st=st, mesa=me, sg=sg),
            "doublet_refined.npz": dict(db=doublet.decks(), south=southfix.decks())}

def check():
    """list of problems; empty = every result belongs to the current model"""
    P, bad = load(), []
    for f, d in expected().items():
        if f not in P: bad.append("%s has no provenance stamp" % f)
        elif P[f]["decks"] != decks_hash(d): bad.append("%s was not solved from the current decks" % f)
    for f, r in P.items():
        if not os.path.exists(f): bad.append("%s is stamped but missing" % f); continue
        if content(f) != r["content"]: bad.append("%s changed after it was stamped" % f)
        bad += ["%s was built from a different %s" % (f, i) for i, h in r["inputs"].items()
                if not os.path.exists(i) or content(i) != h]
    return bad
