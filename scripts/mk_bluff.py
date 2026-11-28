import base64, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
def b64(p): return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
CSS = """
:root{--paper:#f8f7f4;--ink:#191b1f;--muted:#565a63;--accent:#2a6fc4;--card:#fcfcfb;--line:#e3e1da;--codebg:#efede7;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#15171b;--ink:#ecebe6;--muted:#a3a7b0;--accent:#5a9ae0;--line:#2b2e35;--codebg:#1e2126;}}
:root[data-theme="dark"]{--paper:#15171b;--ink:#ecebe6;--muted:#a3a7b0;--accent:#5a9ae0;--line:#2b2e35;--codebg:#1e2126;}
body{background:var(--paper);color:var(--ink);font:17px/1.6 "Source Serif 4",Georgia,serif;margin:0;padding:0 20px 80px;}
main{max-width:880px;margin:0 auto;}
h1,h2{font-family:"Saira SemiCondensed","Arial Narrow",sans-serif;line-height:1.15;text-wrap:balance;}
h1{font-size:2.4rem;font-weight:700;margin:48px 0 4px;}
h2{font-size:1.45rem;font-weight:600;margin:52px 0 12px;border-bottom:2px solid var(--line);padding-bottom:6px;}
.kicker{font-family:"JetBrains Mono",monospace;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-top:40px;}
.byline{font-family:"JetBrains Mono",monospace;font-size:.78rem;color:var(--muted);margin:6px 0 10px;}
.repo{display:flex;gap:18px;margin:0 0 30px;font-family:"JetBrains Mono",monospace;font-size:.8rem;flex-wrap:wrap;}
.repo a{text-decoration:none;color:var(--accent);}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:22px 0;}
.card{background:var(--codebg);border:1px solid var(--line);border-radius:6px;padding:14px 16px;}
.card b{font-family:"Saira SemiCondensed",sans-serif;font-size:1.02rem;}
.card p{margin:6px 0 0;font-size:.92rem;color:var(--muted);}
.card .no{font-family:"JetBrains Mono",monospace;color:var(--accent);font-size:.72rem;letter-spacing:.1em;}
figure{margin:18px 0;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px;}
figure img{max-width:100%;display:block;border-radius:3px;margin:0 auto;}
table{border-collapse:collapse;width:100%;font-size:.88rem;font-variant-numeric:tabular-nums;}
th,td{text-align:right;padding:7px 10px;border-bottom:1px solid var(--line);}
th:first-child,td:first-child{text-align:left;}
th{font-family:"Saira SemiCondensed",sans-serif;font-weight:600;font-size:.82rem;}
.twrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:4px 10px;margin:14px 0;}
code{font-family:"JetBrains Mono",monospace;font-size:.84em;background:var(--codebg);padding:1px 5px;border-radius:3px;}
p{max-width:72ch;}
.note{font-size:.85rem;color:var(--muted);border-left:3px solid var(--accent);padding:2px 0 2px 14px;max-width:70ch;}
a{color:var(--accent);}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
"""
html = """<title>The Bluff Edge</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Semi+Condensed:wght@600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500&display=swap">
<style>""" + CSS + """</style>
<main>
<div class="kicker">Terrain verification · Companion to Signature 9 Terrain Patterns</div>
<h1>The Bluff Edge</h1>
<div class="byline">KC0ID · does the LiDAR see the dropoff at the antenna? · 2 m bare-earth DEM, USGS 3DEP · 2026-11-28</div>
<div class="repo"><a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns" target="_blank">◆ Source &amp; data on GitHub</a><a href="https://reid-n0rc.github.io/dxc-sig9-terrain-patterns/" target="_blank">◆ Main report</a></div>

<div class="cards">
<div class="card"><span class="no">ANSWER 1</span><br><b>Yes — the LiDAR sees the bluff</b><p>The 2 m bare-earth grid shows the ground breaking away within the first 4–10 m of the antenna base: −4 m by 10 m out on bearing 323°, −6.5 m by 20 m, onto a bench ~8 m below, then down past −11 m by 120 m into the creek valley.</p></div>
<div class="card"><span class="no">ANSWER 2</span><br><b>The coordinates need no adjustment</b><p>39.013654, −94.840761 lands the base cell right on the rim — exactly where a brink-top antenna should sit in the model. Site elevation 253.3 m ASL.</p></div>
<div class="card"><span class="no">CONSEQUENCE</span><br><b>The main report under-credits this arc</b><p>The published terrain correction fit slope over 30–500 m (≈1.3°, capped 3°). The real near-field grade toward 300–030° is −9…−11°, and the low-angle reflection zone sits 7–10 m below the base. JA/EU low-angle numbers in the main report are conservative — the bluff helps more than stated.</p></div>
</div>

<h2>Cross-sections through the antenna</h2>
<figure><img src="%SECT%" alt="LiDAR elevation cross sections on bearings 323, 30 and 150 degrees"></figure>
<p>Toward JA (az 323°, cross-section shown) the ground falls off the rim immediately and stays ~8 m down through the entire 20–150 m zone where 1–10° takeoff rays reflect. Toward EU (30°) the story is similar beyond a small shoulder at ~50 m. Toward SA (150°) the ground <em>rises</em> ~5 m — the same contrast that made the south-through-east arc the weak sector in the main report.</p>

<h2>The yard from above</h2>
<figure><img src="%MAP%" alt="LiDAR relief map 400 by 400 m around the antenna"></figure>
<p>A creek valley (purple, ~241–246 m) wraps the site from west through north; the antenna (★) stands on the rim of its south bank. The high ground (yellow, ~260 m) is the ridge to the southeast — the terrain mask toward South America, Africa and the Caribbean.</p>

<h2>Where the bluff is, by bearing</h2>
<figure><img src="%ARC%" alt="ground drop 60 m out by compass bearing"></figure>
<div class="twrap"><table>
<tr><th>Bearing</th><th>Drop @ 30 m</th><th>Drop @ 60 m</th><th>Steepest grade</th><th>Model credited</th><th>Real near-field grade</th></tr>
<tr><td>300°</td><td>−6.3 m</td><td>−6.7 m</td><td>14.5°</td><td>−1.2°</td><td>−9.1°</td></tr>
<tr><td>315°</td><td>−7.3 m</td><td>−7.4 m</td><td>16.5°</td><td>−0.9°</td><td>−10.5°</td></tr>
<tr><td>323° (JA)</td><td>−7.2 m</td><td>−8.2 m</td><td>16.9°</td><td>−1.3°</td><td>−10.9°</td></tr>
<tr><td>330°</td><td>−7.2 m</td><td>−8.3 m</td><td>16.4°</td><td>−1.3°</td><td>−10.4°</td></tr>
<tr><td>345°</td><td>−7.0 m</td><td>−7.0 m</td><td>16.8°</td><td>−1.3°</td><td>−10.2°</td></tr>
<tr><td>0°</td><td>−6.5 m</td><td>−7.0 m</td><td>16.1°</td><td>−1.5°</td><td>−10.2°</td></tr>
<tr><td>30° (EU)</td><td>−4.1 m</td><td>−3.9 m</td><td>13.8°</td><td>−1.5°</td><td>−4.7°</td></tr>
<tr><td>150° (SA)</td><td>+2.0 m</td><td>+2.9 m</td><td>rising</td><td>0°</td><td>rising</td></tr>
</table></div>


<h2>Property planning map</h2>
<figure><img src="%PLANAREA%" alt="neighborhood planning map with parcels, streets, buildings on LiDAR relief"></figure>
<p>Parcel lines (white) and building footprints from Johnson County AIMS; streets and the Clear Creek Trail from OpenStreetMap; relief from your LiDAR. The red boundary is 6362 Payne St (0.23 ac, platted, parcel QP91700006 0009). The creek valley behind the back fence is Clear Creek — the bluff the antenna fires over toward JA and EU.</p>
<figure><img src="%PLANPARCEL%" alt="close-up of the lot with 1 m contours"></figure>
<h2>What the lot offers for alternate plans</h2>
<div class="cards">
<div class="card"><span class="no">PLAN — 1</span><br><b>The rim runs through the yard</b><p>The lot itself drops ~8 m corner to corner: ~255 m ASL at the SE (street) corner to ~247 m at the NW (creek) corner, with the 249–253 m contours bunched right behind the house. The antenna already stands on the most valuable radio real estate — the brink.</p></div>
<div class="card"><span class="no">PLAN — 2</span><br><b>The L leg runs to the NW corner — inside the lot</b><p>The base sits near the western boundary and the 14.8 m horizontal leg runs on ~341° toward the NW lot corner (24 m away), ending ~5 m inside the line. That bearing puts the leg’s long-wire null axis 16° off the Japan line instead of dead-on — better than first modeled.</p></div>
<div class="card"><span class="no">PLAN — 3</span><br><b>Moving uphill buys little, moving downhill costs</b><p>Re-siting ~30 m SE gains only ~4 m of local elevation while pulling the antenna back from the rim, turning the brink into foreground clutter at the lowest angles toward JA/EU. Re-siting NW (down the slope) gives up the mesa advantage. The productive variables are the L leg&rsquo;s routing and switchability — not the base location.</p></div>
</div>
<p class="note">Parcel and building geometry: Johnson County AIMS public viewer services (maps.jocogov.org), queried with the viewer&rsquo;s own public visitor token; parcel attributes carry no owner information here. Streets &copy; OpenStreetMap contributors. Fetch script: <code>scripts/planning_map.py</code>.</p>
<h2>What it means physically</h2>
<p>The 64 radials lie <strong>on the ground at the top of the bluff</strong> — they collect the near-field return currents on the local ground plane, and nothing about the bluff changes that; the main report models the screen correctly. What the bluff changes is the <em>far-zone reflection</em>: for takeoff angles of 1–10°, a vertical’s downward ray meets the ground roughly 20–150 m out, and across the whole 280°–030° arc that ground is 7–10 m <em>below</em> the antenna base. Toward JA, EU and the polar paths, the Signature 9 behaves like a vertical mounted on a small mesa — effectively gaining ~¼ λ of height on 10 m (proportionally less on the lower bands) over the ground that forms its low-angle lobes. The published pattern tilt (≤1.5° credit) captures only a fraction of this.</p>
<p class="note">Proposed refinement, not yet applied: re-solve each band with the far ground plane set ~8 m below the antenna (radial screen kept at the antenna’s local ground, on the mesa top) and splice those elevation patterns into the 280°–030° arc, keeping the existing horizon mask. Expected effect: several dB more gain at 3–6° toward JA and EU, zero change toward the south-through-east arc. The main report’s conclusions are unchanged in direction — the bluff makes its “point your effort north of east” recommendation stronger.</p>

<p class="note">Data: USGS 3DEP LiDAR (KS JohnsonCo 2006 + KS AREA3 NE-A 2012), ground-classified points gridded at 2 m; gaps nearest-filled for profiling. Scripts: <code>scripts/bluff_figs.py</code> in the repo. Main study: <a href="https://reid-n0rc.github.io/dxc-sig9-terrain-patterns/" target="_blank">Signature 9 Terrain Patterns</a>.</p>
</main>
"""
html = html.replace("%PLANAREA%", b64("figs/plan_area.png")).replace("%PLANPARCEL%", b64("figs/plan_parcel.png"))
html = html.replace("%SECT%", b64("figs/bluff_sections.png")).replace("%MAP%", b64("figs/bluff_map.png")).replace("%ARC%", b64("figs/bluff_arc.png"))
open("bluff.html", "w", encoding="utf-8").write(html)
print("bluff.html", os.path.getsize("bluff.html") // 1024, "KB")
