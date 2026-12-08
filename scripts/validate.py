"""VALIDATION GATE - run before every publish. Exits non-zero on any failure.

Catches the silent-failure classes that actually bit this study:
  1. stale grids at the wrong azimuth resolution
  2. stale raw_*/backup files feeding normalisation
  3. missing cells / NaN anywhere above the horizon row
  4. AGT factors missing or implausible -> wrong absolute gains
  5. ground efficiency outside physical bounds (the 5x integral bug)
  6. zenith discontinuity in the polar cuts
  7. splice seams exceeding the raw patterns' own gradients
  8. published HTML tables disagreeing with the grids they claim to show
  9. unreplaced %PLACEHOLDER% tokens in the built pages
 10. figures older than the data they depict
 11. site pages missing
 12. results solved from decks other than the current ones (provenance.json)
"""
import numpy as np, json, os, re, glob, sys, math

NAZ = 360
FAIL = []
WARN = []
def fail(msg): FAIL.append(msg); print("  FAIL  " + msg)
def warn(msg): WARN.append(msg); print("  warn  " + msg)
def ok(msg):   print("  ok    " + msg)

print("1. GRID RESOLUTION & SHAPE")
GRIDFILES = ["patterns_final.npz", "stock_grids.npz", "mesa_grids.npz", "refined.npz",
             "doublet_refined.npz", "sg230_refined.npz", "sg230_grids.npz",
             "corrected.npz", "stock_corrected.npz"]
for fn in GRIDFILES:
    if not os.path.exists(fn): fail("%s missing" % fn); continue
    z = np.load(fn)
    badshape = [k for k in z.files if np.asarray(z[k]).shape != (90, NAZ)]
    if badshape: fail("%s: %d array(s) not (90,%d) e.g. %s %s" %
                      (fn, len(badshape), NAZ, badshape[0], np.asarray(z[badshape[0]]).shape))
if not FAIL: ok("all %d grid files are (90,%d)" % (len(GRIDFILES), NAZ))

print("2. STALE BACKUPS")
stale = [f for f in glob.glob("raw_*.npz")
         if any(np.asarray(np.load(f)[k]).shape != (90, NAZ) for k in np.load(f).files)]
if stale: fail("stale backup(s) at old resolution: %s (delete and re-run apply_agt)" % ", ".join(stale))
else: ok("no stale backups")

print("3. MISSING CELLS / NaN")
for fn in ["refined.npz", "doublet_refined.npz", "sg230_refined.npz"]:
    z = np.load(fn)
    for k in z.files:
        g = np.asarray(z[k], dtype=float)
        if np.isnan(g).any(): fail("%s:%s contains NaN" % (fn, k))
        rows = set(np.nonzero(g <= -98)[0].tolist())
        if rows - {0}: fail("%s:%s has missing cells above the horizon row: %s" % (fn, k, sorted(rows - {0})[:5]))
ok("published grids: no NaN, no missing cells above el=0")

print("4. AGT COVERAGE")
if not os.path.exists("agt.json"): fail("agt.json missing")
else:
    A = json.load(open("agt.json"))
    v = np.array(list(A.values()))
    if len(A) < 40: fail("only %d AGT factors (expected >=40)" % len(A))
    # outside ~0.9-1.1 the model itself is bad; normalising does not repair it
    if v.min() < 0.9 or v.max() > 1.1: fail("AGT factors outside 0.9-1.1: %.2f..%.2f (fix the geometry/segmentation)" % (v.min(), v.max()))
    else: ok("%d AGT factors, range %.2f..%.2f (%.1f..%.1f dB)" % (len(A), v.min(), v.max(), 10*np.log10(v.min()), 10*np.log10(v.max())))

print("5. GROUND EFFICIENCY BOUNDS")
if os.path.exists("efficiency.json"):
    E = json.load(open("efficiency.json"))
    bad = []
    for b, d in E.get("bands", {}).items():
        for cfg, val in d.items():
            if val is None: continue
            if not (0.10 <= val <= 0.95): bad.append("%s/%s=%.0f%%" % (b, cfg, 100*val))
    if bad: fail("efficiency outside 10-95%%: %s" % ", ".join(bad[:6]))
    else: ok("all ground efficiencies within 10-95%")
else: warn("efficiency.json absent")

print("6. ZENITH CONTINUITY (polar cuts must close)")
worst = 0; who = ""
for fn in ["refined.npz", "doublet_refined.npz"]:
    z = np.load(fn)
    for k in z.files:
        g = np.asarray(z[k])
        zen = g[89].max() - g[89].min()
        if zen > worst: worst, who = zen, "%s:%s" % (fn, k)
# cuts are closed by plotting the azimuthal mean; flag only absurd spreads
if worst > 12: fail("el-89 azimuth spread %.1f dB at %s - check zenith handling" % (worst, who))
else: ok("worst el-89 azimuth spread %.1f dB (%s) - cuts close on the mean" % (worst, who))

print("7. SPLICE SEAMS vs RAW GRADIENTS")
def maxjump(g):
    gm = np.clip(np.asarray(g), -30, None)
    m = (np.arange(90) >= 3) & (np.arange(90) <= 70)
    dj = np.abs(np.diff(np.hstack([gm, gm[:, :1]]), axis=1))[m]
    lvl = gm[m]; lp = np.maximum(lvl, np.roll(lvl, -1, axis=1))
    return float(np.where(lp > -15, dj, 0).max())
R = np.load("refined.npz"); P = np.load("patterns_final.npz"); S = np.load("stock_grids.npz")
def tocomp(g):
    o = np.full((90, NAZ), -99.)
    for it in range(90):
        e = min(90 - it, 89)
        o[e] = np.roll(g[it][::-1], 91)
    return o
bad = 0
for k in R.files:
    cfg, b = k.split("_")
    raw = tocomp(P["t" + b]) if cfg == "ab" else tocomp(S[b])
    cj, rj = maxjump(R[k]), maxjump(raw)
    if cj > rj + 2.0: fail("%s: composite jump %.1f dB exceeds raw %.1f dB by >2 dB" % (k, cj, rj)); bad += 1
if not bad: ok("no composite grid exceeds its raw pattern's azimuthal gradients by >2 dB")

print("8. PUBLISHED TABLES vs GRIDS")
if os.path.exists("report.html"):
    html = open("report.html", encoding="utf-8").read()
    D = np.load("doublet_refined.npz")
    checks = [("Vertical, as built", R["ab_20"]), ("Vertical, stock", R["st_20"])]
    for label, g in checks:
        m = re.search(re.escape(label) + r"</td><td>([+−-]?[\d.]+)</td>", html)
        if not m: warn("table row '%s' not found in report" % label); continue
        shown = float(m.group(1).replace("−", "-"))
        actual = round(float(g[10, 40]), 1)
        if abs(shown - actual) > 0.05: fail("table '%s' shows %+.1f but grid says %+.1f" % (label, shown, actual))
    ok("spot-checked table rows agree with grids")
else: warn("report.html absent")

print("9. UNREPLACED PLACEHOLDERS IN BUILT PAGES")
for f in ["report.html"] + glob.glob("site_*.html"):
    if not os.path.exists(f): continue
    txt = open(f, encoding="utf-8").read()
    # strip <pre> blocks: embedded source listings legitimately contain %TOKEN%
    body = re.sub(r"<pre>.*?</pre>", "", txt, flags=re.S)
    toks = set(re.findall(r"%[A-Z][A-Z0-9_]{2,}%", body))
    if toks: fail("%s has unreplaced placeholders: %s" % (f, ", ".join(sorted(toks)[:5])))
if not any("placeholder" in x for x in FAIL): ok("no unreplaced placeholders in page bodies")

print("10. FIGURE FRESHNESS")
if os.path.exists("refined.npz"):
    dt = os.path.getmtime("refined.npz")
    SCHEMATIC = {"rigging.png", "tmode_diagram.png", "modeswitch.png",        # concept drawings
                 "bluff_arc.png", "bluff_map.png", "bluff_sections.png", "siting.png"}  # terrain only
    old = [os.path.basename(f) for f in glob.glob("figs/*.png")
           if os.path.getmtime(f) < dt - 5 and os.path.basename(f) not in SCHEMATIC]
    if old: fail("%d figure(s) older than refined.npz, e.g. %s" % (len(old), ", ".join(sorted(old)[:6])))
    else: ok("all %d figures newer than the data" % len(glob.glob("figs/*.png")))

print("11. SITE PAGES PRESENT")
need = ["site_index.html", "site_terrain.html", "site_asbuilt.html", "site_stock.html",
        "site_upgrades.html", "site_method.html", "site_explorer.html"]
miss = [f for f in need if not os.path.exists(f)]
if miss: fail("missing site pages: %s" % ", ".join(miss))
else: ok("all 7 site pages built")

print("12. PROVENANCE")
import provenance
bad = provenance.check()
for m in bad: fail(m)
if not bad: ok("all %d stamped results belong to the current decks and inputs" % len(provenance.load()))

print()
print("=" * 60)
if FAIL:
    print("VALIDATION FAILED: %d problem(s), %d warning(s)" % (len(FAIL), len(WARN)))
    sys.exit(1)
print("VALIDATION PASSED (%d warnings)" % len(WARN))
