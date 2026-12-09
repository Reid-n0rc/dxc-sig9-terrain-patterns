"""Import this first in every test. It works in this folder (results and runs/ are written here) and finds the model in the folder above.
nec() is for tests that solve NEC decks: it puts ../../scripts first, as openems/paths.py does."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); os.chdir(HERE)
for p in (HERE, UP, os.path.join(UP, "..", "scripts")):
    if p not in sys.path: sys.path.append(p)
def nec():
    d = os.path.realpath(os.path.join(UP, "..", "scripts"))
    if "model2" in sys.modules: raise ImportError("call _paths.nec() before importing model2")
    sys.path.insert(0, d)
