"""Convert hand-written tables (dipole, doublet, T-mode, SG-230) to data-generated
rows; update verdicts/JA cards/method/prompt to the final methodology."""
import re, numpy as np
s = open("mkreport.py", encoding="utf-8").read()

# ---------- generator code inserted before plates ----------
gen = r'''
import numpy as _np
_RF = _np.load("refined.npz"); _DB = _np.load("doublet_refined.npz"); _SG = _np.load("sg230_refined.npz")
def _cells(g, el5too=True):
    c = [g[10,40], g[5,40], g[10,325], g[5,325], g[10,150], g[10,250]]
    return "".join("<td>%+.1f</td>" % v for v in c)
def _lobe(g, az=40):
    col = g[:, az]; return int(_np.argmax(col))
def wire_row(label, key, z):
    return "<tr><td>%s</td><td>%s</td>%s</tr>" % (label, z, _cells(_SG[key]))
def grid_row(label, g, extra=""):
    return "<tr><td>%s</td>%s%s</tr>" % (label, _cells(g), extra)
'''
anchor = 'p3plates=""'
i = s.index(anchor)
s = s[:i] + gen + "\n" + s[i:]

# ---------- dipole table -> generated ----------
m = re.search(r'<tr><td>Vertical, as built</td>.*?</tr>\n<tr><td>Vertical, stock</td>.*?</tr>\n<tr><td><strong>Dipole @ 15 m in the T1→T3 span</strong></td>.*?</tr>', s, re.S)
assert m, "dipole rows"
s = s[:m.start()] + "%DIPROWS%" + s[m.end():]

# ---------- doublet mode table -> generated ----------
m = re.search(r'<tr><td>20 m \(same as the dipole above\)</td>.*?</tr>\n<tr><td>40 m</td>.*?</tr>\n<tr><td>30 m</td>.*?</tr>\n<tr><td>17 m</td>.*?</tr>\n<tr><td>15 m</td>.*?</tr>\n<tr><td>10 m</td>.*?</tr>', s, re.S)
assert m, "doublet rows"
s = s[:m.start()] + "%DBROWS%" + s[m.end():]

# ---------- T-mode table -> generated ----------
m = re.search(r'<tr><td>80 m @ 3\.525</td>.*?</tr>\n<tr><td>160 m @ 1\.820</td>.*?</tr>', s, re.S)
assert m, "tmode rows"
s = s[:m.start()] + "%TMROWS%" + s[m.end():]

# ---------- SG-230 80m table -> generated ----------
m = re.search(r'<tr><td>DXC 80 m inverted-L \(as built\)</td>.*?</tr>\n<tr><td>SG-230 L — 16 m up T1 \+ 22 m @ az 30°</td>.*?</tr>\n<tr><td>T1 → T2 span \(55 m total\)</td>.*?</tr>\n<tr><td>T1 → T3 span \(58 m total\)</td>.*?</tr>', s, re.S)
assert m, "sg80 rows"
s = s[:m.start()] + "%SG80ROWS%" + s[m.end():]

# ---------- SG-230 160m table -> generated (keep feed-R col) ----------
m = re.search(r'<tr><td>L, 16 m \+ 22 m \(38 m total\)</td>.*?</tr>\n<tr><td>T1 → T2 span \(55 m\)</td>.*?</tr>\n<tr><td>T1 → T3 span \(58 m\)</td>.*?</tr>', s, re.S)
assert m, "sg160 rows"
s = s[:m.start()] + "%SG160ROWS%" + s[m.end():]
# 160 header has fewer columns originally; normalize header to the 6-col set
s = s.replace("<tr><th>160 m @ 1.820 (new band)</th><th>EU 10°</th><th>JA 10°</th><th>SA 10°</th><th>VK 10°</th><th>feed R</th></tr>",
              "<tr><th>160 m @ 1.820 (new band)</th><th>feed R</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>")
s = s.replace("<tr><th>80 m @ 3.525</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>",
              "<tr><th>80 m @ 3.525</th><th>feed Z</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>")

# ---------- replacement code ----------
repl = r'''
html = html.replace("%DIPROWS%",
  grid_row("Vertical, as built", _RF["ab_20"], "<td>~%d°</td>" % _lobe(_RF["ab_20"])) +
  grid_row("Vertical, stock", _RF["st_20"], "<td>~%d°</td>" % _lobe(_RF["st_20"])) +
  grid_row("<strong>Dipole @ 15 m in the T1→T3 span</strong>", _DB["db_20"], "<td><strong>%d°</strong></td>" % _lobe(_DB["db_20"])))
html = html.replace("%DBROWS%",
  "".join("<tr><td>%s</td><td>%s</td>%s</tr>" % (lab, z, _cells(_DB[k])) for lab, z, k in [
    ("20 m (the dipole itself)", "69 Ω", "db_20"),
    ("40 m", "17 − j1045", "db_40"),
    ("30 m", "29 − j487", "db_30"),
    ("17 m", "174 + j428", "db_17"),
    ("15 m", "307 + j850", "db_15"),
    ("10 m", "4.2 kΩ + j476", "db_10")]))
html = html.replace("%TMROWS%",
  "<tr><td>80 m @ 3.525</td><td>27 + j60</td>%s</tr><tr><td>160 m @ 1.820</td><td>4.8 − j294</td>%s</tr>" % (
    _cells(_DB["tm_80"]), _cells(_DB["tm_160"])))
html = html.replace("%SG80ROWS%",
  grid_row("DXC 80 m inverted-L (as built)<td>5 + j0</td>".replace("<td>", "</td><td>", 1) if False else "DXC 80 m inverted-L (as built)</td><td>5 + j0", _RF["ab_80"]) +
  wire_row("SG-230 L — 16 m up T1 + 22 m @ az 30°", "C80", "549 + j1379") +
  wire_row("T1 → T2 span (55 m total)", "A80", "57 − j291") +
  wire_row("T1 → T3 span (58 m total)", "B80", "53 − j177"))
html = html.replace("%SG160ROWS%",
  wire_row("L, 16 m + 22 m (38 m total)", "C160", "~10 Ω (lossy)") +
  wire_row("T1 → T2 span (55 m)", "A160", "~21 Ω") +
  wire_row("T1 → T3 span (58 m)", "B160", "~32 Ω"))
'''
s = s.replace('html = html.replace("%UPLATES%", uplates)', repl + '\nhtml = html.replace("%UPLATES%", uplates)')

open("mkreport.py", "w", encoding="utf-8").write(s)
import ast
ast.parse(s)
print("tables now data-generated")
