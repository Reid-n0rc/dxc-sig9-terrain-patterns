"""Re-solve and rebuild everything from the stored terrain profiles.

    python scripts/rebuild.py            solve, plot, build and validate in build/
    python scripts/rebuild.py --install  the same, then copy results into the repo

Starts from an empty build/ holding only source inputs, so no old result can leak into a
new one. Stops at the first error. Every step's full output is kept in build/<step>.log."""
import glob, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); B = os.path.join(ROOT, "build")
INPUTS = ["lidar_dem.npz", "terrain_profiles.npz", "terrain_profiles.csv", "horizon_profiles.csv", "site_z.json", "siting.json",
          "dem_datum.json", "parcel_mine.geojson", "parcels_nearby.geojson", "buildings_nearby.geojson", "streets_osm.json"]
FIGS = ["bluff_arc", "bluff_map", "bluff_sections", "siting", "rigging", "tmode_diagram", "modeswitch"]   # terrain only, or drawings
SOLVE = ["tune2", "parse2", "stock", "mesa", "sg230", "agt", "apply_agt", "analyze", "stock_an", "refine", "southfix",
         "sg230_refine", "ja_study", "sensitivity", "match", "export_csv"]
PLOT = ["polar3d", "stock3d", "upgrades3d", "uaz_figs", "currents", "currents_geom", "ja_figs", "planning_map", "nec_models"]
HELPERS = ["model2", "nol", "tune", "pynec_engine", "provenance", "check_continuity", "terrain_w", "doublet", "write_decks"]
TERRAIN = ["build_dem2", "profiles"]
EMBED = ["final_el.json", "stock_el.json", "untuned.json", "match.json", "agt.json", "efficiency.json", "sensitivity.json",
         "summary.json", "stock_summary.json", "ja_variants.json", "horizon_profiles.csv"]
PAGES = ["index", "terrain", "asbuilt", "stock", "upgrades", "method", "explorer"]

def step(name, *args):
    print("==", name, flush=True)
    with open(os.path.join(B, name + ".log"), "w") as fh:
        r = subprocess.run([sys.executable, "-u", name + ".py", *args], cwd=B, stdout=fh, stderr=subprocess.STDOUT)
    log = open(os.path.join(B, name + ".log"), errors="replace").read()
    if r.returncode: raise SystemExit("%s\nFAILED: %s (exit %d)" % (log[-3000:], name, r.returncode))
    for ln in log.splitlines():
        if "warn" in ln.lower() and "0 warn" not in ln.lower(): print("   ", ln)

def copy(names, src, dst):
    os.makedirs(dst, exist_ok=True)
    for n in names: shutil.copy(os.path.join(src, n), os.path.join(dst, n))

if os.path.exists(B): shutil.rmtree(B)
copy([os.path.basename(f) for f in glob.glob(HERE + "/*.py")], HERE, B)
copy(INPUTS, ROOT + "/data", B); copy([f + ".png" for f in FIGS], ROOT + "/figs", B + "/figs")
for s in SOLVE + PLOT: step(s)
os.makedirs(B + "/bundle/nec"); step("write_decks", ".", "bundle/nec")
copy([s + ".py" for s in TERRAIN + HELPERS + SOLVE + PLOT + ["mkreport", "mksite", "validate", "rebuild"]], HERE, B + "/bundle/scripts")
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
