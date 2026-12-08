"""Allow the long runs only if openEMS's fold-backs match the independent wire solver. Usage: gate.py foldcheck2.log"""
import paths, json, re, sys
T = open(sys.argv[1]).read(); ref = {k.split("_")[0]: v for k, v in json.load(open("fold_reference.json")).items() if k.endswith("_2.44")}; ref["benchmark"] = 14.508 / 14.812; bad = []
got = {k: float(v) for k, v in re.findall(r"^RATIO (\S+) ([\d.]+)", T, re.M)}
for k in ("10", "12", "17", "30", "benchmark"):
    e = 100 * (got[k] / ref[k] - 1) if k in got else None; print("%-9s openEMS %s  reference %.4f  error %s" % (k, got.get(k), ref[k], "MISSING" if e is None else "%+.2f%%" % e))
    if e is None or abs(e) > 0.3: bad.append(k)
m = re.search(r"^FC2 benchmark fold\s+\[\(([\d.]+)", T, re.M); f = float(m.group(1)) if m else 0; print("benchmark frequency %.3f MHz against 14.485 (%+.2f%%)" % (f, 100 * (f / 14.485 - 1)))
if abs(f / 14.485 - 1) > 0.01: bad.append("benchmark frequency")
print("GATE FAILED: " + ", ".join(bad) if bad else "GATE PASSED"); sys.exit(bool(bad))
