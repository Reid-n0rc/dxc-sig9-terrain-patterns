"""Are the openEMS images current, and does this folder's model2.py still describe the same antenna as scripts/model2.py?
openems_figs.py calls write(). rebuild.py runs this file and stops if it fails. No solving: a few seconds."""
import paths, hashlib, importlib.util, json, os, sys
FIGS = ["section", "ab", "st", "detail", "mesh"]
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def state():
    from openems_run_cases import inputs
    return dict(model=inputs(), drawn_by=sha("openems_figs.py"), figures={f: sha("../figs/oems_%s.png" % f) for f in FIGS})
def write():
    with open("figs.json", "w") as fh: json.dump(state(), fh, indent=1)
def module(path):
    s = importlib.util.spec_from_file_location("m_" + str(abs(hash(path))), path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
if __name__ == "__main__":
    bad = []; old, new = json.load(open("figs.json")), state()
    bad += ["%s changed since the images were drawn: run openems_figs.py" % k for k in ("model", "drawn_by") if old[k] != new[k]]
    bad += ["figs/oems_%s.png is not the image openems_figs.py drew" % f for f in FIGS if old["figures"].get(f) != new["figures"][f]]
    a, b = module("model2.py"), module("../scripts/model2.py"); el = {k: v[0] for k, v in b.CHART.items()}
    if a.BANDS != b.BANDS or a.CHART != b.CHART: bad.append("bands or cut lengths differ between openems/model2.py and scripts/model2.py")
    else: bad += ["openems/model2.py and scripts/model2.py give different %s m decks" % n for n, f in b.BANDS if a.deck(f, el) != b.deck(f, el)]
    if sha("pair2d.py") != sha("../scripts/pair2d.py"): bad.append("pair2d.py differs from scripts/pair2d.py")
    for m in bad: print("FAIL", m)
    print("openEMS folder: %d problems (model %s)" % (len(bad), new["model"])); sys.exit(bool(bad))
