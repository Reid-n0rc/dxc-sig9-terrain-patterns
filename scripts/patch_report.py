import os, html as H
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open("mkreport.py", encoding="utf-8").read()

OLD_SEC_START = '<p>Everything used to generate these results is attached to this artifact (links open in a new tab). The same set lives locally in <code>Documents\\\\DXC-Sig9-model</code>.</p>'
i0 = s.index('<h2>Files &amp; reproducibility</h2>')
i1 = s.index('</table></div>', i0) + len('</table></div>')
new_sec = """<h2>Files &amp; reproducibility</h2>
<p>Every input used to generate these results is embedded below — click a filename to expand, copy out what you need. NEC decks: <code>dxc*</code> = as built (80 m L on 323°), <code>stock_*</code> = factory 10–40 m config, <code>legsouth_*</code> = the tested L-rotation variant; all open directly in 4nec2. The bulk outputs — full 1°×5° gain grids (flat and terrain-corrected, CSV + NumPy), 72-azimuth terrain profiles, and the 2 m LiDAR DEM — are too large to embed and live in <code>Documents\\\\DXC-Sig9-model</code> alongside copies of everything shown here.</p>
%SRCBLOCKS%"""
s = s[:i0] + new_sec + s[i1:]

# replace the six link-replacement lines with one SRC replacement
j0 = s.index('html = html.replace("%NECAB%"')
j1 = s.index("html = html.replace(\"%DNPZ%\", '''<em>local only</em>''')")
j1 = s.index("\n", j1) + 1
s = s[:j0] + 'html = html.replace("%SRCBLOCKS%", SRC)\n' + s[j1:]

# build SRC before the template string (insert before 'CSS = """')
gen = '''
def _esc(p):
    return H.escape(open(p, encoding="utf-8", errors="replace").read())
def _srcgroup(title, folder, exts):
    out = ["<h3 class=\\'srch\\'>%s</h3>" % title]
    for f in sorted(os.listdir(folder)):
        if f.endswith(exts):
            out.append("<details><summary>%s</summary><pre>%s</pre></details>" % (f, _esc(folder + "/" + f)))
    return "\\n".join(out)
import html as H
SRC  = _srcgroup("NEC-2 input decks (23)", "bundle/nec", (".inp",))
SRC += _srcgroup("Python pipeline (18 scripts)", "bundle/scripts", (".py",))
SRC += _srcgroup("Tuned lengths, band summaries, horizon mask", "bundle/data", (".json", "horizon_profiles.csv"))
'''
s = s.replace('\nCSS = """', gen + '\nCSS = """', 1)

# CSS for the source viewer
s = s.replace("a{color:var(--accent);}",
 "a{color:var(--accent);}\n"
 "details{border:1px solid var(--line);border-radius:5px;margin:6px 0;background:var(--codebg);}\n"
 'summary{cursor:pointer;font-family:"JetBrains Mono",monospace;font-size:.8rem;padding:7px 12px;color:var(--accent);}\n'
 'details pre{margin:0;padding:10px 14px;border-top:1px solid var(--line);overflow-x:auto;font-family:"JetBrains Mono",monospace;font-size:.72rem;line-height:1.45;max-height:420px;overflow-y:auto;}\n'
 ".srch{margin-top:26px;font-size:1.05rem;}", 1)

open("mkreport.py", "w", encoding="utf-8").write(s)
import ast
ast.parse(open("mkreport.py", encoding="utf-8").read())
print("patched + syntax ok")
