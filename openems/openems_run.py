"""Solve one production case: openems_run.py CASE [END]   (cases: openems_run_cases.py)
END is the energy level at which openEMS stops (default 1e-6, -60 dB). It sets only how long the run goes on, not the model,
so it is not part of the fingerprint; it is saved in runs/CASE/done, and the tail guard below decides whether the run was long enough.
80-10 m share one broadband run; 6 m needs a finer mesh and has its own.
Exit 0 only if runs/CASE/done exists for the current model. Safe to rerun: a finished case is kept, a partial one is started again.
Needs a passed machine_check.py for the same model on this machine. Only one GPU job runs at a time (exit 75 if busy)."""
import paths, fcntl, json, math, os, shutil, sys
from openems_model import build, settled
from openems_run_cases import inputs, kwargs
os.chdir(os.path.dirname(os.path.abspath(__file__))); name, *opt = sys.argv[1:]; end = float(opt[0]) if opt else 1e-6; run, tag = "runs/" + name, inputs(); os.makedirs("runs", exist_ok=True)
lock = open("runs/gpu.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError: print("BUSY: another GPU job is running", flush=True); sys.exit(75)
if os.path.exists(run + "/done") and json.load(open(run + "/done"))["inputs"] == tag: print("DONE %s (already solved)" % name, flush=True); sys.exit(0)
if not os.path.exists("check_passed") or open("check_passed").read().strip() != tag: sys.exit("run machine_check.py first: no passed check for this model")
bands, a, kw = kwargs(name); kw["end"] = end
if os.path.isdir(run): shutil.rmtree(run)                  # left by a crash, or an older model
M = build(run, *a, **kw); f, z = M["sweep"]
try: settled(run)                                          # port records finite, non-zero, died away and not growing
except RuntimeError as e: sys.exit("FAILED %s: %s" % (name, e))
if not all(math.isfinite(v) for v in M["tail"]) or max(abs(v) for v in M["tail"]) > 0.1: sys.exit("FAILED %s: not settled, accepted power still changing by %s dB" % (name, [round(float(v), 3) for v in M["tail"]]))
if not all(math.isfinite(v) for q in M["Z"] for v in (q.real, q.imag)) or min(M["P"]) <= 0: sys.exit("FAILED %s: impedance or power is not physical" % name)
d = dict(inputs=tag, end=end, bands=bands, tail_db=dict(zip(bands, map(float, M["tail"]))), cells=M["cells"], seconds=M["seconds"], Z={b: [v.real, v.imag] for b, v in zip(bands, M["Z"])},
         resonances=[round(float(f[i] / 1e6), 2) for i in range(len(f) - 1) if z[i].imag < 0 <= z[i+1].imag])
json.dump(d, open(run + "/done.tmp", "w")); os.replace(run + "/done.tmp", run + "/done")
print("DONE", name, {b: "%.0f%+.0fj" % (v.real, v.imag) for b, v in zip(bands, M["Z"])}, flush=True)
