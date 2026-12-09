"""Import this first. It runs the script from this folder and finds the shared modules in ../scripts.
model2.py and pair2d.py in THIS folder come first: they are part of the fingerprint of every openEMS run (see OPENEMS.md)."""
import filecmp, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.append(os.path.join(HERE, "..", "scripts"))
def terrain():
    """terrain_w.py reads terrain_profiles.npz from the working folder"""
    a, b = os.path.join("..", "data", "terrain_profiles.npz"), "terrain_profiles.npz"
    if not os.path.exists(b) or not filecmp.cmp(a, b, shallow=False): shutil.copy(a, b)
def nec():
    """For scripts that solve NEC decks: take model2.py from ../scripts, which has Sommerfeld ground and explicit radials. This folder's copy still
    writes NEC's radial-screen card, which the engine refuses. check_repo.py confirms that both describe the same antenna."""
    d = os.path.realpath(os.path.join(HERE, "..", "scripts")); m = sys.modules.get("model2")
    if m and os.path.dirname(os.path.realpath(m.__file__)) != d: raise ImportError("call paths.nec() before importing model2")
    if sys.path[0] != d: sys.path.insert(0, d)
FLAT_OK = {"4a9cdc296ff31a92"}      # leg on 345.6 deg, otherwise the same model. Flat cases are solved in the leg's own frame, so they stay valid
def current(case, tag):
    """does a finished case belong to the current model? Remove FLAT_OK if anything except the bearing or the terrain changes."""
    from openems_run_cases import inputs
    return tag == inputs() or ("_flat_" in case and inputs() == "bccdeab5445f0469" and tag in FLAT_OK)
