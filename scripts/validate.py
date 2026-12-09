"""VALIDATION GATE - run before every publish. Exits non-zero on any failure.

Catches the silent-failure classes that actually bit this study:
  1. stale grids at the wrong azimuth resolution
  2. stale raw_*/backup files feeding normalisation
  3. missing cells / NaN anywhere above the horizon row
  4. AGT factors missing or implausible -> wrong absolute gains
  5. ground efficiency outside physical bounds (the 5x integral bug)
  6. zenith discontinuity in the polar cuts
  7. splice seams exceeding the raw patterns' own gradients
  8. any published table row, summary or explorer grid disagreeing with the grids,
     including the lowest-to-highest ranges and the leg-bearing table
  9. unreplaced %PLACEHOLDER% tokens in the built pages
 10. figures older than the data they depict
 11. site pages missing
 12. results from other decks (provenance.json), or any result, figure or page edited, left over,
     or made by code that has since changed (manifest.json)
 13. an antenna deck without Sommerfeld ground and 64 explicit radials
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
             "corrected.npz", "stock_corrected.npz", "bearing_grids.npz"]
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
for fn in ["refined.npz", "doublet_refined.npz", "sg230_refined.npz", "bearing_grids.npz"]:
    z = np.load(fn)
    for k in z.files:
        g = np.asarray(z[k], dtype=float)
        if np.isnan(g).any(): fail("%s:%s contains NaN" % (fn, k))
        rows = set(np.nonzero(g <= -98)[0].tolist())
        if rows - {0}: fail("%s:%s has missing cells above the horizon row: %s" % (fn, k, sorted(rows - {0})[:5]))
if not any("NaN" in x or "missing cells" in x for x in FAIL): ok("published grids: no NaN, no missing cells above el=0")

print("4. AGT COVERAGE")
if not os.path.exists("agt.json"): fail("agt.json missing")
else:
    A = json.load(open("agt.json"))
    v = np.array(list(A.values()))
    BN = ["80", "40", "30", "20", "17", "15", "12", "10", "6"]
    want = {"ab" + b for b in BN} | {"st" + b for b in BN[1:]} | {"w" + w + b for w in "ABC" for b in ("80", "160")}
    if set(A) != want: fail("AGT factors missing or unexpected: %s" % sorted(set(A) ^ want))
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
        # A vertical has a true null overhead, where decibels differ wildly but nothing radiates.
        # Compare at the -21 dBi floor that every plot uses.
        g = np.clip(np.asarray(z[k]), -21, None)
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
D = np.load("doublet_refined.npz"); W = np.load("sg230_refined.npz"); nf = len(FAIL); nrow = 0
CF, CS = np.load("corrected.npz"), np.load("stock_corrected.npz"); BN = ["80", "40", "30", "20", "17", "15", "12", "10", "6"]
KEYS = [("EU10", 10, 40), ("JA10", 10, 325), ("SA10", 10, 150), ("VK10", 10, 250), ("EU5", 5, 40), ("JA5", 5, 325), ("SA5", 5, 150), ("VK5", 5, 250)]
num = lambda t: float(t.replace("\u2212", "-"))
def close(a, b): return abs(a - b) <= 0.0501 + 1e-9
def table(page, heading):
    """rows (plain-text cells) of every table between this h2/h3 heading and the next h2"""
    t = open(page, encoding="utf-8").read(); i = t.find(heading)
    if i < 0: fail("%s: section '%s' not found" % (page, heading)); return []
    j = t.find("<h2", i + 5); t = t[i:j if j > 0 else None]
    return [[re.sub("<.*?>", "", c).strip() for c in re.findall(r"<td.*?>(.*?)</td>", r, re.S)] for r in re.findall(r"<tr>(.*?)</tr>", t, re.S) if "<td" in r]
def rows_match(page, heading, want, col):
    """want: {row label: list of numbers}; col: first numeric column, or a list of columns"""
    global nrow
    got = {}
    for r in table(page, heading):
        if r: got.setdefault(r[0], r)        # the main table comes first; later ones reuse the band names
    for lab, vals in want.items():
        if lab not in got: fail("%s: row '%s' missing under '%s'" % (page, lab, heading)); continue
        try: shown = [num(got[lab][c]) for c in (col if isinstance(col, list) else range(col, col + len(vals)))]
        except (ValueError, IndexError): fail("%s: row '%s' has a missing or non-numeric gain" % (page, lab)); continue
        nrow += 1
        if len(shown) != len(vals) or not all(close(a, float(b)) for a, b in zip(shown, vals)): fail("%s: row '%s' shows %s but the grids say %s" % (page, lab, shown, [round(float(v), 1) for v in vals]))
for cfg, flat, pages, head, sm in (("ab", CF, ("report.html", "site_index.html"), "<h2>Band summary", "summary.json"),
                                   ("st", CS, ("report.html", "site_stock.html"), "<h2>Stock 10", "stock_summary.json")):
    bs = BN if cfg == "ab" else BN[1:]; J = {r["band"]: r for r in json.load(open(sm))}
    if set(J) != set(bs): fail("%s does not cover every band" % sm)
    for b in J:
        g = R[cfg + "_" + b]; f = flat[b + "_flat"]; pk = np.unravel_index(np.argmax(f), f.shape)
        if any(not close(J[b][k], float(g[e, a])) for k, e, a in KEYS) or not close(J[b]["pk"], float(f[pk])) or J[b]["pkel"] != pk[0]: fail("%s: band %s disagrees with the grids" % (sm, b))
        for p in pages:
            if not any(r[0] == b + " m" and len(r) > 2 and r[2] == "%.1f @ %d\u00b0" % (f[pk], pk[0]) for r in table(p, head)): fail("%s: wrong or missing flat-ground peak for %s m" % (p, b))
    for p in pages: rows_match(p, head, {b + " m": [R[cfg + "_" + b][e, a] for k, e, a in KEYS[:4]] for b in bs}, [3, 5, 7, 8])
six = lambda g: [g[10, 40], g[5, 40], g[10, 325], g[5, 325], g[10, 150], g[10, 250]]
for p in ("report.html", "site_upgrades.html"):
    rows_match(p, "<h2>Lowering the 20", {"Vertical, as built": six(R["ab_20"]), "Vertical, stock": six(R["st_20"])}, 1)
    rows_match(p, "<h2>Ladder line", {**{b + " m": six(D["db_" + b]) for b in ("40", "30", "17", "15", "10")}, "20 m (the dipole itself)": six(D["db_20"]),
               "80 m @ 3.525": six(D["tm_80"]), "160 m @ 1.820": six(D["tm_160"])}, 2)
    rows_match(p, "<h2>Appendix: standalone", {"DXC 80 m inverted-L (as built)": six(R["ab_80"]), "SG-230 L \u2014 16 m up T1 + 22 m @ az 30\u00b0": six(W["C80"]),
               "T1 \u2192 T2 span (55 m total)": six(W["A80"]), "T1 \u2192 T3 span (58 m total)": six(W["B80"]), "L, 16 m + 22 m (38 m total)": six(W["C160"]),
               "T1 \u2192 T2 span (55 m)": six(W["A160"]), "T1 \u2192 T3 span (58 m)": six(W["B160"])}, 2)
avg = lambda g: float((10 ** (g / 10) * np.sin(np.radians(np.arange(90)))[:, None]).sum() * np.radians(1) ** 2 / (4 * np.pi))
for b, d in json.load(open("efficiency.json"))["bands"].items():
    for cfg, v in d.items():
        a = avg(P["t" + b] if cfg == "ab" else S[b])
        if abs(a - v) > 0.0015: fail("efficiency.json %s/%s is %.3f but the grid gives %.3f" % (b, cfg, v, a))
for p in ("report.html", "site_explorer.html"):
    E = re.search(r'id="expdata">(.*?)</script>', open(p, encoding="utf-8").read(), re.S)
    if not E: fail("%s: explorer data missing" % p); continue
    E = json.loads(E.group(1))["grids"]; want = {**{k: R[k] for k in R.files}, **{k: D[k] for k in D.files}}
    if set(E) != set(want): fail("%s: explorer patterns differ from the grids" % p)
    for k in set(E) & set(want):
        if np.abs(np.array(E[k]) - np.clip(want[k][::2], -21, 12)).max() > 0.0501: fail("%s: explorer pattern %s differs from its grid" % (p, k))
SN = json.load(open("sensitivity.json"))
for k in R.files:
    for n, a in (("EU", 40), ("JA", 325), ("SA", 150), ("VK", 250)):
        lo, hi = SN[k]["all"][n]
        if not lo - 0.1 <= R[k][10, a] <= hi + 0.1: fail("sensitivity range for %s %s does not contain the published gain" % (k, n))
# lowest to highest: every varied input except soil and segment size, plus the gain at the model's best match
OF, BG = json.load(open("onfreq.json")), np.load("bearing_grids.npz"); from model2 import B80; import sensitivity
def extremes(k, n):
    miss = set(sensitivity.CASES) - set(SN[k])
    if miss: fail("sensitivity.json: %s lacks %s" % (k, sorted(miss)))
    v = [x for g in sensitivity.CASES if g not in ("soil", "mesh") and g in SN[k] for x in SN[k][g][n]] + ([OF[k][n]] if k in OF else []); return [min(v), max(v)]
for cfg, pages, head in (("ab", ("report.html", "site_index.html"), "<h2>Band summary"), ("st", ("report.html", "site_stock.html"), "<h2>Stock 10")):
    for p in pages:
        T = {}
        for r in table(p, head): T.setdefault(r[0], r)
        for b in BN if cfg == "ab" else BN[1:]:
            for n, c in (("EU", 4), ("JA", 6)):
                want = extremes(cfg + "_" + b, n)
                try: got = [num(x) for x in T[b + " m"][c].split(" to ")]
                except (KeyError, IndexError, ValueError): fail("%s: no %s range for %s m" % (p, n, b)); continue
                if len(got) != 2 or not (close(got[0], want[0]) and close(got[1], want[1])): fail("%s: %s range for %s m is %s but the data say %s" % (p, n, b, got, want))
                if len(got) == 2 and not got[0] - 0.001 <= num(T[b + " m"][c - 1]) <= got[1] + 0.001: fail("%s: nominal %s gain for %s m is outside its own range" % (p, n, b))
BQ = sorted(set(sensitivity.BEARINGS)); bear = lambda b, q: R["ab_" + b] if q == B80 else BG["ab_%s_%g" % (b, q)]
if set(BG.files) != {"ab_%s_%g" % (b, q) for b in BN for q in BQ}: fail("bearing_grids.npz does not hold every band and bearing")
for b in BN:
    for n, a in (("EU", 40), ("JA", 325)):
        v = [float(bear(b, q)[10, a]) for q in BQ + [B80]]; s = SN["ab_" + b]["bearing"][n]
        if not (abs(min(v) - s[0]) <= 0.09 and abs(max(v) - s[1]) <= 0.09): fail("bearing range for %s m %s is %s but the grids give %.2f to %.2f" % (b, n, s, min(v), max(v)))
for p in ("report.html", "site_index.html"):
    rows_match(p, '<h3 class="srch">If the 80 m leg', {b + " m": [bear(b, q)[10, a] for a in (40, 325) for q in (BQ[0], B80, BQ[-1])] for b in BN}, 1)
if len(FAIL) == nf: ok("%d table rows, the ranges, both summaries, efficiencies, explorer data and sensitivity ranges agree with the grids" % nrow)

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
OEMS = ("section", "ab", "st", "detail", "mesh", "terrain", "ring")
import base64
for p in ("report.html", "site_method.html"):
    t = open(p, encoding="utf-8").read(); miss = [k for k in OEMS if base64.b64encode(open("figs/oems_%s.png" % k, "rb").read()).decode() not in t]
    if miss: fail("%s does not show the current openEMS image(s): %s" % (p, ", ".join(miss)))
    else: ok("%s shows the %d current openEMS images" % (p, len(OEMS)))
if os.path.exists("refined.npz"):
    dt = os.path.getmtime("refined.npz")
    SCHEMATIC = {"rigging.png", "tmode_diagram.png", "modeswitch.png",        # concept drawings
                 "siting.png", "horizon.png"} | {"oems_%s.png" % k for k in OEMS}   # terrain only (analyze.py draws horizon.png before
                                                                                  # refine.py writes the grids); openEMS model (openems/check_repo.py)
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
if not bad: ok("%d stamped results belong to the current decks; %d files match the build manifest" % (len(provenance.load()), len(json.load(open(provenance.MANIFEST)))))

print("13. GROUND AND RADIALS IN THE DECKS")
from model2 import G; import mesa; nf = len(FAIL)
D13 = {**mesa.sources(), **{"bearing " + k: v for k, v in sensitivity.bearing_decks().items()}}
for f in glob.glob("bundle/nec/*.inp"):
    t = open(f).read(); gn = re.findall(r"^GN\s+(-?\d+)\s+(\d+)", t, re.M)
    if gn != [("2", "0")]: fail("%s: ground card is %s, not Sommerfeld ground without a radial screen" % (f, gn))
for k, t in D13.items():
    m = re.search(r"^CM RADIALS (\d+) (\d+)$", t, re.M); a, b = map(int, m.groups()) if m else (0, -1)
    W = [[float(v) for v in l.split()[3:9]] for l in t.splitlines() if l.startswith("GW") and a <= int(l.split()[1]) <= b]; tip = sum(abs(math.hypot(w[3], w[4]) - G["lr"]) < 1e-3 for w in W)
    if tip != G["nr"] or G["nr"] != 64: fail("%s: %d radials reach %g m, not 64" % (k, tip, G["lr"]))
    if re.findall(r"^GN\s+(-?\d+)\s+(\d+)", t, re.M) != [("2", "0")]: fail("%s: wrong ground card" % k)
if len(FAIL) == nf: ok("%d antenna decks have 64 explicit radials; every published deck uses Sommerfeld ground" % len(D13))

print()
print("=" * 60)
if FAIL:
    print("VALIDATION FAILED: %d problem(s), %d warning(s)" % (len(FAIL), len(WARN)))
    sys.exit(1)
print("VALIDATION PASSED (%d warnings)" % len(WARN))
