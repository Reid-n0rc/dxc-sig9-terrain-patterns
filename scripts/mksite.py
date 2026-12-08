"""Split the single-page report into a multi-page site with left-hand nav.
Reads the built report.html; redistributes <h2> sections; writes site pages."""
import re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open("report.html", encoding="utf-8").read()

style = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
main = re.search(r"<main>(.*)</main>", src, re.S).group(1)

# split into prelude + h2 sections
warning = re.search(r'<div class="warn" role="note" id="sitewarn".*?</div>', main, re.S)   # shown at the top of every page
warning = warning.group(0) if warning else ""
main = main.replace(warning, "", 1) if warning else main
main = main.replace('href="#openems"', 'href="method.html#openems"')
parts = re.split(r"(?=<h2>)", main)
prelude, sections = parts[0], parts[1:]

def title_of(sec):
    return re.search(r"<h2>(.*?)</h2>", sec).group(1)

PAGEMAP = [
    ("Why DX is hard", "index"),
    ("Terrain horizon", "terrain"),
    ("The bluff edge", "terrain"),
    ("Band summary", "index"),
    ("Patterns by band", "asbuilt"),
    ("Interactive 3-D", "explorer"),
    ("Elevation cuts", "asbuilt"),
    ("Stock 10", "stock"),
    ("Stock patterns", "stock"),
    ("The 80", "stock"),
    ("Efficiency", "asbuilt"),
    ("Current distribution", "asbuilt"),
    ("The path to Japan", "asbuilt"),
    ("planning view", "terrain"),
    ("better spot", "terrain"),
    ("Support trees", "upgrades"),
    ("Appendix: standalone SG-230", "upgrades"),
    ("Lowering the 20", "upgrades"),
    ("Ladder line", "upgrades"),
    ("Upgrade antenna patterns", "upgrades"),
    ("Recommendations", "upgrades_top"),
    ("The NEC models", "method"),
    ("Radials on the real slope", "method"),
    ("Files", "method"),
    ("Method", "method"),
    ("Reproduce", "method"),
]
pages = {p: [] for p in ["index", "terrain", "asbuilt", "stock", "upgrades", "method", "explorer"]}
up_top = []
for sec in sections:
    t = title_of(sec)
    dest = None
    for key, pg in PAGEMAP:
        if key in t: dest = pg; break
    if dest is None: dest = "method"
    if dest == "upgrades_top": up_top.append(sec)
    else: pages[dest].append(sec)
pages["upgrades"] = up_top + pages["upgrades"]

NAV = [
    ("index.html",   "Overview",        "the verdicts & band summary"),
    ("terrain.html", "Site & Terrain",  "bluff, maps, siting"),
    ("asbuilt.html", "As Built",        "patterns, currents, Japan"),
    ("stock.html",   "Stock Config",    "the antenna without the L"),
    ("upgrades.html","Upgrades",        "recommendations & new antennas"),
    ("method.html",  "Method & Repro",  "model, files, prompt"),
    ("explorer.html", "3-D Explorer",   "rotate every pattern live"),
    ("report.html",  "Full Report",     "everything on one page"),
]
TITLES = {
    "index":   ("Signature 9 Terrain Patterns", "Where the station stands"),
    "terrain": ("Site & Terrain", "The bluff, the maps, and the best spot on the lot"),
    "asbuilt": ("As Built", "Nine bands with the 80 m L attached — patterns, currents, and the path to Japan"),
    "stock":   ("Stock Configuration", "What the Signature 9 does with the L removed"),
    "upgrades":("Upgrades", "Recommendations and the antennas worth building"),
    "method":  ("Method & Reproducibility", "The model, the corrections, the files, and the prompt to recreate it all"),
    "explorer":("3-D Pattern Explorer", "Drag to rotate any pattern in the study — as built, stock, doublet and strapped T"),
}

NAVCSS = """
.layout{display:block;}
nav.side{position:fixed;left:0;top:0;bottom:0;width:230px;background:var(--codebg);border-right:1px solid var(--line);padding:26px 18px;overflow-y:auto;box-sizing:border-box;}
nav.side .brand{font-family:"Saira SemiCondensed",sans-serif;font-weight:700;font-size:1.05rem;line-height:1.25;margin-bottom:4px;}
nav.side .call{font-family:"JetBrains Mono",monospace;font-size:.68rem;color:var(--muted);margin-bottom:20px;}
nav.side a.item{display:block;text-decoration:none;color:var(--ink);padding:8px 10px;border-radius:5px;margin:2px 0;}
nav.side a.item:hover{background:var(--card);}
nav.side a.item.cur{background:var(--accent);color:#fff;}
nav.side a.item.cur small{color:#e8eff9;}
nav.side a.item b{font-family:"Saira SemiCondensed",sans-serif;font-weight:600;font-size:.95rem;display:block;}
nav.side a.item small{font-size:.7rem;color:var(--muted);font-family:"JetBrains Mono",monospace;}
nav.side .gh{margin-top:22px;font-family:"JetBrains Mono",monospace;font-size:.72rem;}
main{margin-left:230px;max-width:880px;padding:0 34px 80px;}
@media(max-width:960px){nav.side{position:static;width:auto;border-right:none;border-bottom:1px solid var(--line);padding:16px;}main{margin-left:0;padding:0 18px 60px;}nav.side a.item{display:inline-block;margin:2px 4px;}nav.side a.item small{display:none;}}
.pagehead h1{font-size:2.1rem;margin-top:34px;}
.pagehead .sub{color:var(--muted);margin:2px 0 26px;font-size:1.02rem;max-width:66ch;}
.nextlink{margin-top:50px;padding-top:14px;border-top:2px solid var(--line);font-family:"Saira SemiCondensed",sans-serif;}
"""

def navhtml(cur):
    items = ""
    for href, name, hint in NAV:
        cls = "item cur" if href == cur + ".html" else "item"
        items += '<a class="%s" href="%s"><b>%s</b><small>%s</small></a>' % (cls, href, name, hint)
    return ('<nav class="side"><div class="brand">Signature 9<br>Terrain Patterns</div>'
            '<div class="call">N0RC · Shawnee KS · 2026-12</div>' + items +
            '<div class="gh"><a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns">◆ GitHub repo</a></div></nav>')

STORY = """
<p class="pagehead-story" style="max-width:72ch">This site documents a complete RF engineering study of a DX Commander Signature 9
(with the 80 m inverted-L option) on a bluff-edge lot above Clear Creek: NEC-2 models of every band at the CW
frequencies, 2 m LiDAR terrain folded into every pattern, Average-Gain-Test-normalized gains, current
distributions, efficiency, and options for improving the station.
<strong>The short version:</strong> 80, 40 and 20 m are the dependable results as built, with modest low-angle gain. 30 m is weak, because the 80 m L makes it fire upward. The ground falls away toward Japan and over the pole, which should help the high bands on those paths, but their gains are not settled. A 2–3° horizon limits the south-east. A high flat-top could add several dB toward Europe, but its supports still have to be confirmed.
<a href="upgrades.html">See the recommendations →</a></p>
"""

ORDER = ["index", "terrain", "asbuilt", "stock", "upgrades", "method", "explorer"]
for i, pg in enumerate(ORDER):
    t, sub = TITLES[pg]
    if pg == "index":
        head = prelude.replace('<div class="kicker">', STORY + '<div class="kicker" style="display:none">', 1) \
            if False else prelude + STORY
        body = head + "".join(pages[pg])
    else:
        body = ('<div class="pagehead"><h1>%s</h1><p class="sub">%s</p></div>' % (t, sub)) + "".join(pages[pg])
    nxt = ORDER[(i + 1) % len(ORDER)]
    body += '<p class="nextlink">Next: <a href="%s.html">%s →</a></p>' % (nxt, TITLES[nxt][0])
    page = ("<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n<title>%s</title>\n<link rel=\"icon\" href=\"data:,\">\n"
            "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Saira+Semi+Condensed:wght@600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500&display=swap\">\n"
            "<style>%s%s</style>\n%s\n<main>%s</main>\n") % (
            t if pg == "index" else t + " · Signature 9 Terrain Patterns",
            style, NAVCSS, navhtml(pg), warning + body)
    out = "site_%s.html" % pg
    open(out, "w", encoding="utf-8").write(page)
    print(out, len(page) // 1024, "KB,", len(pages[pg] if pg != "upgrades" else pages[pg]), "sections")
