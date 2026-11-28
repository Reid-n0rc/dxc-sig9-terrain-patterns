import re
s = open("mkreport.py", encoding="utf-8").read()

s = s.replace("<h2>Band summary — terrain-corrected gain at 10° elevation (dBi)</h2>",
              "<h2>Band summary — terrain + bluff-refined gain at 10° elevation (dBi)</h2>")
s = s.replace("DX arrival angles on these paths concentrate between 1° and 12°",
              "Values include the bluff refinement described above. DX arrival angles on these paths concentrate between 1° and 12°")

s = re.sub(r'"80":\("ok",.*?\),\n', '"80":("ok","Workable DX","~0 dBi @10° toward SA/VK, −1.5 EU; JA reads −3.9 where the leg null bites. The L itself peaks at 36° — fine for short skip."),\n', s, count=1)
s = re.sub(r'"30":\("bad",.*?\),\n', '"30":("bad","NVIS, not DX","The L takes the 10.1 MHz current and fires it at the zenith (peak el 85°). −4.2 JA, −10 SA @10°; only the bluff props EU up to −0.6."),\n', s, count=1)
s = re.sub(r'"20":\("warn",.*?\),\n', '"20":("warn","Compromised","Peak pushed to el 46° by the L; −1…−4 dBi @10° on the DX bearings — ~3 dB behind a clean vertical everywhere that matters."),\n', s, count=1)
s = re.sub(r'"17":\("warn",.*?\),\n', '"17":("warn","Asymmetric","EU rides a lobe at +3.3 dBi @10°; JA sits in a −1.1 notch and SA/VK run −2…−4. Which side of the lobe you need decides the band."),\n', s, count=1)
s = re.sub(r'"15":\("good",.*?\),\n', '"15":("good","Best all-round DX band","¾-wave on the 40 m element plus the bluff: +3.7 EU, +4.9 JA @10°, positive everywhere. The antenna’s honest workhorse."),\n', s, count=1)
s = re.sub(r'"12":\("warn",.*?\),\n', '"12":("ok","Bluff-blessed lobes","The L’s four-leaf pattern lands lobes on the money paths: +4.6 EU, +5.0 JA @10° — but SA (−5) and the S/SW arc fall in the nulls."),\n', s, count=1)
s = re.sub(r'"10":\("warn",.*?\),\n', '"10":("ok","Lumpy but strong","EU +2.5, JA +4.6 @10° riding the bluff; nulls to −11 dBi still lurk between lobes toward the south half."),\n', s, count=1)
s = re.sub(r'"6":\("ok",.*?\),\n', '"6":("good","Spectacular toward JA","+8.4 dBi @10° toward JA, +4.6 EU — at 50 MHz the bluff behaves like a 1.3 λ tower."),\n', s, count=1)
s = re.sub(r'"20":\("ok","Solid",.*?\),\n', '"20":("ok","Soft","−2.0 EU / −3.8 JA @10° — the 20 m element couples into the 17 m and 40 m wires even stock; usable, not sparkling."),\n', s, count=1)
s = re.sub(r'"15":\("good","Standout",.*?\),\n', '"15":("good","Standout","+4.5 EU, +5.2 JA @10° with the bluff — the best DX numbers on the stock antenna."),\n', s, count=1)
s = re.sub(r'"10":\("good","Fixed",.*?\),\n', '"10":("good","Fixed","+4.3 EU, +5.4 JA @10°, uniform lobes — the EU notch was entirely the 80 m L."),\n', s, count=1)
s = re.sub(r'"6":\("good","Best of all",.*?\),\n', '"6":("good","Best of all","+6.1 EU, +6.9 JA @10°."),\n', s, count=1)

bluff_sec = """
<h2>The bluff edge</h2>
<p>The antenna stands on the rim of the Clear Creek valley: the 2 m LiDAR grid shows ground breaking away within the first 4–10 m of the base — down ~6.5 m by 20 m out, onto a bench ~8 m below through the whole 20–150 m zone where 1–10° takeoff rays reflect, across the entire 280°–030° arc (JA, polar, EU). Toward SA (150°) the ground <em>rises</em> instead. The given coordinates land exactly on the rim; site 253.3 m ASL.</p>
<div class="figs">
<figure><img src="%BLSECT%" alt="LiDAR cross sections"></figure>
<figure><img src="%BLARC%" alt="ground drop at 60 m by bearing"></figure>
</div>
<figure><img src="%BLMAP%" alt="LiDAR relief map around the antenna"></figure>
<p class="note"><strong>Bluff refinement (applied to every number and plot on this page):</strong> inside the 280°–030° arc each band is re-solved with the far ground plane 8 m below the antenna — the structure raised 8 m over real ground with eight explicit radials at base level standing in for the 64-wire on-ground screen — then the same horizon knife-edge mask is applied and the result is blended (±20°) with the standard model outside the arc. The radials stay at the antenna’s own ground level (the mesa top), as built; the far-zone reflection happens on the valley floor. Low-band (80/40 m) numbers are slightly conservative because eight explicit radials model more near-field loss than the real 64-wire screen; the high-band gains toward JA/EU are the genuine elevated-vertical effect — at 28–50 MHz the antenna effectively stands 0.75–1.3 λ above its reflecting ground.</p>

"""
i = s.index("<h2>Band summary")
s = s[:i] + bluff_sec + s[i:]

plan_sec = """
<h2>The property — planning view</h2>
<figure><img src="%PLANAREA%" alt="neighborhood planning map"></figure>
<p>Parcel lines (white) and building footprints from Johnson County AIMS; streets from OpenStreetMap; relief from the LiDAR. Red boundary: 6362 Payne St (0.23 ac). The lot itself drops ~8 m from the SE street corner (~255 m) to the NW creek corner (~247 m); the 80 m L leg (orange) runs ~341° to the NW corner, inside the line.</p>
<figure><img src="%PLANPARCEL%" alt="close-up of the lot with 1 m contours"></figure>

<h2>Is there a better spot in the back yard?</h2>
<figure><img src="%SITING%" alt="siting score heatmap over the parcel"></figure>
<p><strong>No — the mast is already on the money.</strong> Scoring every point of the lot by its mean height above the JA/EU reflection zone (280°–030° arc, 30–100 m out), with ≥4 m house clearance and ≥1.5 m inside the lot line: the current spot scores 6.7 m; the best allowed back-yard spot — 5½ m to the SSE on ground 1.2 m higher — scores 7.5 m. That 0.8 m difference is worth perhaps 0.3–0.5 dB at low angles: not worth re-laying 64 radials. The whole west strip along the rim is within ~1 dB of optimal; anywhere east of the house loses the rim, and the NW corner is already over the edge and falling.</p>

<h2>Alternative: stock Signature 9 + SG-230 at the NW-corner tree</h2>
<p>The alternative plan: return the DXC to stock 10–40 m (restoring the clean 30/15/12/10/6 m patterns in the stock table above) and hand the low bands to an SG-230 autotuner at the <strong>NW lot corner</strong>, where a 60-ft tree stands right on the bluff rim. Two candidate wires, each fed against the SG-230’s own 8 × 10 m ground radials, terrain treatment identical to the main patterns: <strong>A — “tree L”:</strong> 16 m straight up the tree, then 22 m at az 30° along the back tree line. <strong>B — “over the house”:</strong> 16 m up, then a 36 m sloper at az 118° descending to 9 m at a front-yard tree.</p>
<div class="twrap"><table>
<tr><th>80 m @ 3.525</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
<tr><td>DXC 80 m inverted-L (as built)</td><td>−1.5</td><td>−7.0</td><td>−3.9</td><td>−9.1</td><td>+0.9</td><td>−0.1</td></tr>
<tr><td>SG-230 A — tree L, 16 m vertical</td><td>−2.6</td><td>−7.8</td><td><strong>−1.1</strong></td><td><strong>−6.9</strong></td><td>−1.4</td><td>−0.4</td></tr>
<tr><td>SG-230 B — over-house sloper</td><td>−1.4</td><td>−7.9</td><td>−8.8</td><td>−15.0</td><td>−5.7</td><td>−5.3</td></tr>
</table></div>
<p><strong>The 60-ft tree changes the answer.</strong> Sixteen metres of vertical wire standing on the rim beats the DXC’s 4.7 m vertical section where it hurts most: <strong>+2.8 dB toward Japan</strong> at 10° (and +2.2 dB at 5°), while giving up only ~1 dB toward EU. The over-house sloper (B) is the trap: its vertical is shadowed and the slope fires SE — 5–7 dB down on every DX path except EU. And the same tree L opens a band the Signature 9 cannot touch:</p>
<div class="twrap"><table>
<tr><th>160 m @ 1.820 (new band)</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
<tr><td>SG-230 A — tree L</td><td>+0.9</td><td>−4.3</td><td>+1.6</td><td>−4.1</td><td>−0.4</td><td>+1.1</td></tr>
<tr><td>SG-230 B — over-house sloper</td><td>−1.6</td><td>−7.0</td><td>+0.5</td><td>−5.3</td><td>−3.5</td><td>−0.8</td></tr>
</table></div>
<p><strong>Verdict: the stock-return plan works.</strong> Stock Signature 9 for 40–6 m (every band clean except the design’s own 17/12 m quirks) + SG-230 tree L at the NW corner for 80 and 160 m. Versus today’s as-built antenna that trades ~1 dB of 80 m EU for +3 dB of 80 m JA, all-new 160 m, and five repaired upper bands — no relay surgery on the DXC needed. Model caveats: the SG-230 matching a ~550+j1400 Ω load on 80 m is fine (high-Z is its happy place); on 160 m the ~10 Ω capacitive load plus the small radial fan will eat an extra ~3–6 dB the NEC numbers don’t show.</p>

"""
i = s.index("<h2>Recommendations, in order of payoff</h2>")
s = s[:i] + plan_sec + s[i:]

s = s.replace("<li><b>Nothing to fix in the radial field.</b>",
"""<li><b>Leave the base where it is.</b> The siting sweep says the current spot is within half a dB of the best legal point on the lot — the bluff rim through the back yard is already under the mast.</li>
<li><b>Go stock + SG-230 tree L at the NW corner.</b> With the 60-ft tree on the rim, 16 m of vertical wire beats the DXC’s L by ~3 dB toward JA on 80 m and adds 160 m outright — while returning the DXC to stock repairs 30/15/12/10/6 m without relay surgery. This supersedes the standalone relay mod as the cleanest overall plan.</li>
<li><b>Nothing to fix in the radial field.</b>""")

prompt_sec = """
<h2>Reproduce this study</h2>
<p>Paste the prompt below to an AI agent with shell access (or follow it yourself) to recreate everything on this page from scratch. Data sources are public; local prerequisites are 4nec2 (for its <code>nec2dxs</code> NEC-2 engine) and Python 3.13 with numpy, scipy, matplotlib, laspy[lazrs], rasterio, pyproj.</p>
<details open><summary>reproduction-prompt.txt</summary><pre>
Model the DX Commander Signature 9 vertical with the 80 m inverted-L option at
39.013654, -94.840761 (253 m ASL, Shawnee KS) and produce terrain-corrected
azimuth + elevation patterns for the CW segments of 80/40/30/20/17/15/12/10/6 m
(3.525, 7.025, 10.110, 14.025, 18.080, 21.025, 24.895, 28.025, 50.095 MHz).

ANTENNA (as built):
- 9 m pole, all elements parallel-fed at a common plate 0.35 m up; spreader
  fan-out r=0.08 m at plate, 0.30 m at 2.5 m, 0.35 m at 5 m.
- Cut chart: 10m 2.45, 12m 2.78, 17m 3.83, 20m 4.82+0.2, 40m 11.15 (folded
  back down from the 9 m top; doubles as 3/4-wave for 15 m), 30 m element
  replaced by the 80 m L: 19.5 m bent at the 5 m spreader; the horizontal leg
  runs on bearing 341 deg (to the NW lot corner, ~24 m away). Prune each
  element to series resonance sequentially (80 first) at the CW frequencies.
- 64 x 10 m radials ON the ground: NEC-2 GN0 radial-screen approximation
  (er=13, sigma=8 mS/m). Engine: 4nec2's nec2dxs5k0.exe (stdin: infile/outfile).
- With a single feed, matching never changes pattern shape - tune geometry,
  ignore model feed-R (the screen approximation omits ground-loss R).

TERRAIN:
- Build a 2 m bare-earth DEM from USGS 3DEP LiDAR LAZ (ground class 2):
  KS_JohnsonCo_2006 tiles 626/627 + KS_AREA3_NORTHEASTA_2012 tiles 337/338
  (UTM 15N). Merge with USGS 1-arcsec DEM n40w095 beyond LiDAR coverage.
- 72 azimuth profiles to 10 km, 4/3-earth refraction; per-azimuth corrections:
  downslope tilt credit (max 3 deg, downhill only) + ITU-R P.526 single
  knife-edge at each azimuth's horizon (cap 25 dB).
- BLUFF REFINEMENT: the site is on the rim of the Clear Creek valley - ground
  drops ~8 m within 20-60 m across the 280-030 arc. Inside that arc re-solve
  each band with the whole structure raised 8 m over real ground and 8 explicit
  10 m radials at base level (mesa model), apply the same knife-edge, and blend
  +-20 deg at the arc edges with the standard model.

ALSO PRODUCE:
- Stock 10-40 m configuration (no L, 30 m element 6.74 m restored, re-pruned)
  for comparison - same terrain treatment.
- A JA-path study (az 325: gain vs elevation 0-20 deg; the L's long-wire null
  axis is 341/161 - 16 deg off the JA line).
- Property siting sweep: parcel polygon + building footprints from Johnson
  County AIMS public-viewer parcel service (maps.jocogov.org, layer 152
  Property2_PL / 11 Building_PL), streets from OpenStreetMap; score each lot
  point by mean height above the 280-030 reflection zone (30-100 m out);
  constraints: back yard only, >=4 m from the house, >=1.5 m inside lot line.
- SG-230 long-wire alternative on 80 and 160 m (3.525 / 1.820), fed at the NW
  lot corner where a 60 ft tree stands on the bluff rim, against the tuner's
  own 8 x 10 m radials: wire A 16 m up the tree + 22 m at az 30; wire B 16 m up
  + 36 m sloper at az 118 over the house to 9 m; same terrain treatment;
  compare to the DXC 80 m L.
- Plots: polar azimuth cuts at 10 deg elevation with 3 dB rings; elevation cuts
  at az 40/325/150/250 (EU/JA/SA/VK); horizon mask; LiDAR cross-sections,
  relief map, planning maps; one self-contained HTML report.

Reference implementation and all data:
https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns
</pre></details>

"""
i = s.index('<p class="note">Sources: DX Commander Unified User Guide')
s = s[:i] + prompt_sec + s[i:]

s = s.replace('html = html.replace("%HORIZON%", b64("figs/horizon.png"))',
'html = html.replace("%HORIZON%", b64("figs/horizon.png"))\n'
'html = html.replace("%BLSECT%", b64("figs/bluff_sections.png"))\n'
'html = html.replace("%BLARC%", b64("figs/bluff_arc.png"))\n'
'html = html.replace("%BLMAP%", b64("figs/bluff_map.png"))\n'
'html = html.replace("%PLANAREA%", b64("figs/plan_area.png"))\n'
'html = html.replace("%PLANPARCEL%", b64("figs/plan_parcel.png"))\n'
'html = html.replace("%SITING%", b64("figs/siting.png"))')

open("mkreport.py", "w", encoding="utf-8").write(s)
import ast
ast.parse(s)
print("big patch ok")
