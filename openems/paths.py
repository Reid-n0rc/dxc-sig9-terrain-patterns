"""Import this first. It runs the script from this folder and finds the shared modules in ../scripts.
model2.py and pair2d.py in THIS folder come first: they are part of the fingerprint of every openEMS run (see OPENEMS.md)."""
import filecmp, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.append(os.path.join(HERE, "..", "scripts"))
def terrain():
    """terrain_w.py reads terrain_profiles.npz from the working folder"""
    a, b = os.path.join("..", "data", "terrain_profiles.npz"), "terrain_profiles.npz"
    if not os.path.exists(b) or not filecmp.cmp(a, b, shallow=False): shutil.copy(a, b)
