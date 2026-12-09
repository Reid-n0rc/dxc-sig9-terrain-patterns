"""Re-solve and rebuild everything from the stored terrain profiles.

    python scripts/rebuild.py            solve, plot, build and validate in build/
    python scripts/rebuild.py --install  the same, then copy results into the repo
    python scripts/rebuild.py --pages    after a text change: rebuild and validate only the pages from the
                                         last build/. Refuses if any solving or plotting code has changed

Starts from an empty build/ holding only source inputs, so no old result can leak into a
new one. Stops at the first error. Every step's full output is kept in build/<step>.log.
NEC_JOBS sets the number of parallel solves (default 8). After an interruption, make sure no worker is still running,
then run it again: it starts over."""
import glob, json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); B = os.path.join(ROOT, "build")
import provenance
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ.setdefault(v, "1")     # each worker is one thread; numpy would start one per CPU
INPUTS = ["lidar_dem.npz", "terrain_profiles.npz", "terrain_profiles.csv", "horizon_profiles.csv", "site_z.json", "siting.json",
          "dem_datum.json", "parcel_mine.geojson", "parcels_nearby.geojson", "buildings_nearby.geojson", "streets_osm.json",
          "slope_compare.json"]            # openEMS results against NEC, written by openems/slope_compare.py; mkreport.py fills its tables from it
OEMS = ["oems_section", "oems_ab", "oems_st", "oems_detail", "oems_mesh",     # drawn by openems/openems_figs.py
        "oems_terrain", "oems_ring"]                                          # drawn by openems/slope_figs.py
FIGS = ["siting", "rigging", "tmode_diagram", "modeswitch"] + OEMS   # terrain only, or drawings: copied, not redrawn
SOLVE = ["asbuilt", "parse2", "stock", "mesa", "sg230", "agt", "apply_agt", "analyze", "stock_an", "refine", "southfix",
         "sg230_refine", "ja_study", "match", "onfreq", "sensitivity", "export_csv"]
PLOT = ["bearing_figs", "bluff_figs", "polar3d", "stock3d", "upgrades3d", "uaz_figs", "currents", "currents_geom", "ja_figs", "planning_map", "nec_models"]
HELPERS = ["model2", "pair2d", "nol", "pipeline", "pynec_engine", "provenance", "check_continuity", "terrain_w", "doublet", "write_decks"]
TERRAIN = ["build_dem2", "profiles"]
EMBED = ["final_el.json", "stock_el.json", "match.json", "onfreq.json", "agt.json", "efficiency.json", "sensitivity.json",
         "summary.json", "stock_summary.json", "ja_variants.json", "horizon_profiles.csv"]
PAGES = ["index", "terrain", "asbuilt", "stock", "upgrades", "method", "explorer"]

ALL = SOLVE + PLOT + ["write_decks", "mkreport", "mksite", "validate"]
MAN, SEEN = {}, {}
def record(name):
    """note every result file that is new or changed, and the code that made it"""
    cwd = os.getcwd(); os.chdir(B)
    for f in provenance.results():
        t = os.stat(f); t = (t.st_mtime_ns, t.st_size)
        if SEEN.get(f) != t: SEEN[f] = t; MAN[f] = dict(content=provenance.content(f), step=name, code=None if name == "source" else provenance.code(name))
    with open(provenance.MANIFEST, "w") as fh: json.dump(MAN, fh, indent=1, sort_keys=True)
    os.chdir(cwd)

def step(name, *args):
    i = ALL.index(name) + 1; t = time.time(); print("== %s: start, step %d of %d, %s" % (name, i, len(ALL), time.strftime("%H:%M:%S")), flush=True)
    with open(os.path.join(B, name + ".log"), "w") as fh:
        r = subprocess.run([sys.executable, "-u", name + ".py", *args], cwd=B, stdout=fh, stderr=subprocess.STDOUT)
    log = open(os.path.join(B, name + ".log"), errors="replace").read()
    if r.returncode: raise SystemExit("%s\nFAILED: %s (exit %d)" % (log[-3000:], name, r.returncode))
    for ln in log.splitlines():
        if ("warn" in ln.lower() and "0 warn" not in ln.lower()) or "ENGINE MESSAGE" in ln: print("   ", ln)
    record(name); print("== %s: done in %.0f s" % (name, time.time() - t), flush=True)

def copy(names, src, dst):
    os.makedirs(dst, exist_ok=True)
    for n in names: shutil.copy(os.path.join(src, n), os.path.join(dst, n))

r = subprocess.run([sys.executable, "check_repo.py"], cwd=ROOT + "/openems", capture_output=True, text=True); print(r.stdout + r.stderr, end="", flush=True)
if r.returncode: raise SystemExit("openems/ is not consistent with the repo")
copy_src = lambda: copy([s + ".py" for s in TERRAIN + HELPERS + SOLVE + PLOT + ["mkreport", "mksite", "validate", "rebuild"]], HERE, B + "/bundle/scripts")
if "--pages" in sys.argv:
    MAN = json.load(open(os.path.join(B, provenance.MANIFEST)))
    old = sorted({r["step"] for r in MAN.values() if r["step"] not in ("source", "mkreport", "mksite") and provenance.code(r["step"], HERE) != r["code"]})
    if old: raise SystemExit("code has changed, run a full rebuild: " + ", ".join(old))
    cwd = os.getcwd(); os.chdir(B); bad = [f for f, r in MAN.items() if r["step"] not in ("mkreport", "mksite") and provenance.content(f) != r["content"]]
    for f in provenance.results(): t = os.stat(f); SEEN[f] = (t.st_mtime_ns, t.st_size)
    os.chdir(cwd)
    if bad: raise SystemExit("build/ files were changed, run a full rebuild: " + ", ".join(bad[:5]))
    copy([f + ".png" for f in OEMS], ROOT + "/figs", B + "/figs"); copy(["slope_compare.json"], ROOT + "/data", B); record("source")
    for m in [os.path.basename(f) for f in glob.glob(HERE + "/*.py")]: shutil.copy(os.path.join(HERE, m), os.path.join(B, m))
else:
    if os.path.exists(B): shutil.rmtree(B)
    copy([os.path.basename(f) for f in glob.glob(HERE + "/*.py")], HERE, B)
    copy(INPUTS, ROOT + "/data", B); copy([f + ".png" for f in FIGS], ROOT + "/figs", B + "/figs")
    record("source")
    for s in SOLVE + PLOT: step(s)
    os.makedirs(B + "/bundle/nec"); step("write_decks", ".", "bundle/nec")
copy_src()
copy(EMBED, B, B + "/bundle/data")
for s in ("mkreport", "mksite", "validate"): step(s)
print(open(B + "/validate.log").read())
if "--install" in sys.argv:
    res = [os.path.basename(f) for e in ("npz", "npy", "json", "csv") for f in glob.glob(B + "/*." + e)]
    copy([f for f in res if f not in INPUTS and not f.startswith("raw_")], B, ROOT + "/data")
    copy([os.path.basename(f) for f in glob.glob(B + "/figs/*.png")], B + "/figs", ROOT + "/figs")
    copy(os.listdir(B + "/bundle/nec"), B + "/bundle/nec", ROOT + "/nec")
    copy(["report.html", "reproduction-prompt.txt"], B, ROOT)
    for p in PAGES: shutil.copy(B + "/site_%s.html" % p, ROOT + "/%s.html" % p)
    print("installed into", ROOT)
