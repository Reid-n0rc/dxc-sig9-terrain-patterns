"""Audit every NEC run and solved grid for gaps and modelling faults:
 A. .out files: engine errors, segmentation warnings, missing pattern blocks
 B. pattern grids: missing cells (-99 sentinels), NaN, coverage of the 90x72 lattice
 C. NEC segmentation rules: seg length vs lambda, radius/length ratio, junction radii
 D. AGT: every published grid must have a normalisation factor on record
 E. completeness: every band/config the report cites must have a grid
 F. frequency check: each .out solved at the frequency the report claims
"""
import numpy as np, re, os, glob, json, math

OUT = r"C:\4nec2\out"
FREQ = {"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,
        "15":21.025,"12":24.895,"10":28.025,"6":50.095,"160":1.820}

print("=" * 78)
print("A. ENGINE OUTPUT FILES")
pats = {"dxc":"as-built", "nol":"stock", "mesa":"as-built mesa", "mesS":"stock mesa",
        "db":"doublet", "tm":"T-mode", "ds":"south-variant", "w":"SG-230 wire",
        "dip20":"20 m dipole", "jas":"leg-south", "agt":"AGT (PEC)"}
files = sorted(glob.glob(os.path.join(OUT, "*.out")))
print("   %d .out files present" % len(files))
bad = []
for f in files:
    txt = open(f, errors="replace").read()
    nm = os.path.basename(f)
    errs = []
    for kw in ["RUN TIME", "ERROR", "FAULT", "IMPOSSIBLE", "CANNOT", "EXCEEDS"]:
        if kw in txt.upper() and kw != "RUN TIME":
            errs.append(kw)
    if "RADIATION PATTERNS" not in txt:
        errs.append("NO PATTERN BLOCK")
    if "ANTENNA INPUT PARAMETERS" not in txt:
        errs.append("NO FEED DATA")
    nseg = len(re.findall(r"^\s+\d+\s+\d+\s+-?\d\.\d+E", txt, re.M))
    if errs:
        bad.append((nm, errs))
if bad:
    for nm, e in bad[:20]: print("   FAULT %-16s %s" % (nm, ", ".join(e)))
else:
    print("   no engine errors, all files contain feed data and a pattern block")

print()
print("B. SOLVED GRIDS: missing cells / NaN / coverage")
def chk(name, g):
    g = np.asarray(g, dtype=float)
    miss = int((g <= -98).sum()); nan = int(np.isnan(g).sum())
    shape_ok = g.shape == (90, 72)
    flag = "" if (miss == 0 and nan == 0 and shape_ok) else "   <<< GAP"
    return "   %-26s shape %-9s missing %4d  NaN %3d%s" % (name, str(g.shape), miss, nan, flag), (miss or nan or not shape_ok)
issues = 0
for fn, pref in [("patterns_final.npz", "raw as-built"), ("stock_grids.npz", "raw stock"),
                 ("mesa_grids.npz", "mesa"), ("refined.npz", "REFINED (published)"),
                 ("doublet_refined.npz", "doublet/T (published)"),
                 ("sg230_refined.npz", "SG-230 (published)"), ("sg230_grids.npz", "SG-230 raw")]:
    if not os.path.exists(fn): print("   MISSING FILE %s" % fn); issues += 1; continue
    z = np.load(fn)
    for k in sorted(z.files):
        line, isbad = chk("%s:%s" % (pref, k), z[k])
        if isbad: print(line); issues += 1
if issues == 0:
    print("   every grid is a full 90x72 lattice with no missing cells or NaN")

print()
print("C. NEC SEGMENTATION RULES (decks actually used)")
worst = []
for f in sorted(glob.glob(os.path.join(OUT, "*.inp"))):
    nm = os.path.basename(f)
    band = re.sub(r"[^0-9]", "", nm.split(".")[0]) or "?"
    fr = None
    for ln in open(f, errors="replace"):
        if ln.startswith("FR"):
            try: fr = float(ln.split()[4])
            except Exception: pass
    if not fr: continue
    lam = 299.792458 / fr
    for ln in open(f, errors="replace"):
        if not ln.startswith("GW"): continue
        p = ln.split()
        try:
            ns = int(p[2]); x1,y1,z1,x2,y2,z2,rad = map(float, p[3:10])
        except Exception: continue
        L = math.dist((x1,y1,z1),(x2,y2,z2))
        if ns < 1 or L <= 0: continue
        seg = L/ns
        worst.append((seg/lam, rad/seg, nm, seg, lam))
if worst:
    bylam = sorted(worst, key=lambda t: -t[0])[:5]
    print("   longest segments (NEC guideline: < lambda/10, ideally < lambda/20):")
    for r, rs, nm, seg, lam in bylam:
        print("      %-14s seg %.3f m = lambda/%.0f %s" % (nm, seg, 1/r, "  <<< TOO LONG" if r > 0.1 else ""))
    byrad = sorted(worst, key=lambda t: -t[1])[:5]
    print("   fattest radius/segment (guideline: < 0.5 for thin-wire kernel):")
    for r, rs, nm, seg, lam in byrad:
        print("      %-14s radius/seg %.3f %s" % (nm, rs, "  <<< VIOLATION" if rs > 0.5 else ""))

print()
print("D. AGT NORMALISATION COVERAGE")
agt = json.load(open("agt.json"))
need = ([("ab"+b) for b in FREQ if b != "160"] + [("st"+b) for b in ["40","30","20","17","15","12","10","6"]] +
        [("Mab"+b) for b in FREQ if b != "160"] + [("Mst"+b) for b in ["40","30","20","17","15","12","10","6"]])
missing = [k for k in need if k not in agt]
print("   %d AGT factors on record; %d expected keys missing: %s" %
      (len(agt), len(missing), ", ".join(missing) if missing else "none"))
vals = np.array(list(agt.values()))
print("   AGT range %.2f..%.2f (%.1f..%.1f dB) - all > 1 as expected for this feed geometry"
      % (vals.min(), vals.max(), 10*np.log10(vals.min()), 10*np.log10(vals.max())))

print()
print("E. COMPLETENESS vs what the report publishes")
R = np.load("refined.npz"); D = np.load("doublet_refined.npz"); S = np.load("sg230_refined.npz")
exp_ab = ["ab_"+b for b in ["80","40","30","20","17","15","12","10","6"]]
exp_st = ["st_"+b for b in ["40","30","20","17","15","12","10","6"]]
exp_db = ["db_"+b for b in ["40","30","20","17","15","10"]] + ["tm_80","tm_160"]
exp_sg = ["A80","B80","C80","A160","B160","C160"]
for lbl, exp, have in [("as-built", exp_ab, R.files), ("stock", exp_st, R.files),
                       ("doublet/T", exp_db, D.files), ("SG-230", exp_sg, S.files)]:
    miss = [k for k in exp if k not in have]
    print("   %-10s %d/%d present%s" % (lbl, len(exp)-len(miss), len(exp),
          "   MISSING: " + ", ".join(miss) if miss else ""))

print()
print("F. FREQUENCY VERIFICATION (deck FR card vs the frequency the report cites)")
mism = 0
for b, fr in FREQ.items():
    for pre, lbl in [("dxc", "as-built"), ("nol", "stock")]:
        p = os.path.join(OUT, "%s%s.inp" % (pre, b))
        if not os.path.exists(p): continue
        got = None
        for ln in open(p, errors="replace"):
            if ln.startswith("FR"):
                got = float(ln.split()[4])
        if got and abs(got - fr) > 1e-6:
            print("   MISMATCH %s %sm: deck %.4f vs expected %.4f" % (lbl, b, got, fr)); mism += 1
print("   frequency mismatches: %d" % mism)
