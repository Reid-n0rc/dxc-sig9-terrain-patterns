import base64, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
S=json.load(open("summary.json")); NOL=json.load(open("nol.json"))
SM={r["band"]:r for r in S}
F={"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}
VERDICT={
 "80":("ok","Even but unremarkable","−3.0…−4.5 dBi @10° on every DX bearing — the most uniform band on the antenna. Peak 1.5 dBi at 32°."),
 "40":("good","Cleanest DX band","−2.2 EU / −2.3 JA @10°, near-omni, peak at 27° — the band the L disturbs least."),
 "30":("bad","High-angle, DX-starved","The L carries 52% of the current moment and spreads the pattern into a broad plateau peaking at 32°. −3.9 EU / −4.0 JA @10° — the power is there, never at DX angles."),
 "20":("warn","Worst high-angle offender","The L lofts the peak to 63°. −2.3 EU / −1.1 JA @10° — better toward JA than the old leg bearing suggested, but still throwing most of its power overhead."),
 "17":("ok","Quietly decent toward JA","−0.2 dBi @10° toward Japan and −1.8 toward Europe — the surveyed leg bearing moves JA up 5.3 dB versus the earlier assumed geometry."),
 "15":("ok","Mildly JA-favouring","+0.5 dBi @10° toward Japan, −2.6 toward Europe. The ¾-wave 40 m element does the work."),
 "12":("ok","Good toward JA","+3.4 dBi @10° toward Japan — the L’s lobe structure now lands favourably on that path — against −3.6 toward Europe."),
 "10":("warn","Extremely JA-biased","+5.7 dBi @10° toward Japan, the best as-built figure in the study, but −6.0 toward Europe and −15.4 toward South America. The most lopsided pattern here."),
 "6":("good","Strong toward JA","+3.8 dBi @10° toward Japan on the bluff; Europe pays at −5.7."),
}
CHIP={"good":("#0f7a3d","#e4f3ea","\u25b2 good"),"ok":("#2a6fc4","#e8eff9","\u25cf ok"),
      "warn":("#9a6a00","#f7efdc","\u25c6 compromised"),"bad":("#b23030","#f9e7e7","\u25bc poor")}
def row(b):
    r=SM[b]; c=CHIP[VERDICT[b][0]]
    return ("<tr><td>%s m</td><td>%.3f</td><td>%.1f @ %d\u00b0</td><td>%+.1f</td><td>%+.1f</td><td>%+.1f</td><td>%+.1f</td>"
            "<td><span class='chip' style='--cfg:%s;--cbg:%s'>%s</span></td></tr>") % (
            b,F[b],r['pk'],r['pkel'],r['EU10'],r['JA10'],r['SA10'],r['VK10'],c[0],c[1],c[2])
WITHL={"30": "-13.3 … -4.5 (peak at zenith)","20": "-6.5 … -2.0","17": "-7.3 … +0.0","15": "-1.6 … -0.8","12": "-12.3 … +1.6","10": "-13.7 … +2.1","6": "-5.5 … +1.8"}
def nolrow(b):
    n=NOL.get(b)
    if not n: return ""
    return "<tr><td>%s m</td><td>%s</td><td>%+.1f \u2026 %+.1f</td><td>peak %.1f dBi @ el %d\u00b0</td></tr>" % (
        b, WITHL[b], n['g10min'], n['g10max'], n['peak'], n['pkel'])
SS=json.load(open("stock_summary.json")); SSM={r["band"]:r for r in SS}
SVERDICT={
 "40":("good","Clean omni","\u22120.7 EU / \u22120.7 JA @10\u00b0, even ring, peak 25\u00b0."),
 "30":("good","Restored to a DX band","A textbook \u03bb/4 vertical: \u22121.4 EU / \u22121.0 JA @10\u00b0, peak at 26\u00b0 instead of the L\u2019s 32\u00b0 plateau \u2014 and +3.6 dB better toward JA than as built."),
 "20":("ok","Soft but honest","\u22123.4 EU / \u22124.4 JA @10\u00b0 \u2014 similar to as-built at 10\u00b0, but the peak drops from 63\u00b0 to 34\u00b0 and 5\u00b0 gain toward JA improves by 10 dB (\u221215.4 \u2192 \u22125.5)."),
 "17":("bad","Worse stock than as built","\u22128.5 EU / \u22125.7 JA @10\u00b0 \u2014 without the L the 17 m element couples hard into the 40 m wire. The one band the L actually helps."),
 "15":("good","Standout","+1.8 EU / +2.9 JA @10\u00b0 and positive in every direction \u2014 the best all-round band in the entire study, stock or otherwise."),
 "12":("bad","Weakest stock band","\u221210.7 EU / \u22122.1 JA @10\u00b0, peak at 65\u00b0 \u2014 the 12 m resonance couples into the near-\u03bb/2 20 m and near-\u03bb 40 m elements. Bad in both configurations."),
 "10":("good","Fixed","+1.2 EU / +3.2 JA @10\u00b0, positive all round \u2014 removing the L converts a 9 dB EU-to-JA imbalance into an even pattern."),
 "6":("good","Balanced","+2.2 EU / +3.1 JA @10\u00b0 \u2014 2 dB less JA peak than as built, but 8 dB better toward Europe."),
}
def srow(b):
    r=SSM[b]; c=CHIP[SVERDICT[b][0]]
    return ("<tr><td>%s m</td><td>%.3f</td><td>%.1f @ %d°</td><td>%+.1f</td><td>%+.1f</td><td>%+.1f</td><td>%+.1f</td>"
            "<td><span class='chip' style='--cfg:%s;--cbg:%s'>%s</span></td></tr>") % (
            b,F[b],r['pk'],r['pkel'],r['EU10'],r['JA10'],r['SA10'],r['VK10'],c[0],c[1],c[2])
splates=""
for b in ["40","30","20","17","15","12","10","6"]:
    v=SVERDICT[b]; c=CHIP[v[0]]
    splates+="""
<section class="plate">
  <div class="phead"><h3>%s m <span class="freq">%.3f MHz CW · stock</span></h3>
  <span class="chip" style="--cfg:%s;--cbg:%s">%s</span></div>
  <p class="pnote"><strong>%s.</strong> %s</p>
  <div class="figs">
    <figure><img src="%s" alt="stock %sm elevation pattern"></figure>
    <figure><img src="%s" alt="stock %sm azimuth pattern at 10 degrees"></figure>
  </div>
</section>""" % (b,F[b],c[0],c[1],c[2],v[1],v[2],b64("figs/sel_%s.png"%b),b,b64("figs/saz_%s.png"%b),b)




splates3=""
for b in ["40","30","20","17","15","12","10","6"]:
    splates3+="""<div class="figs">
    <figure><img src="%s" alt="stock %sm elevation cuts"></figure>
    <figure><img src="%s" alt="stock %sm 3-D pattern"></figure>
    </div>""" % (b64("figs/spel_%s.png"%b),b,b64("figs/sp3d_%s.png"%b),b)

uplates=""
for b in ["160","80","40","30","20","17","15","10"]:
    uplates+="""<div class="figs" style="grid-template-columns:1fr 1fr 1fr">
    <figure><img src="%s" alt="upgrade %sm elevation cuts"></figure>
    <figure><img src="%s" alt="upgrade %sm azimuth pattern at 10 deg"></figure>
    <figure><img src="%s" alt="upgrade %sm 3-D pattern"></figure>
    </div>""" % (b64("figs/upel_%s.png"%b),b,b64("figs/uaz_%s.png"%b),b,b64("figs/up3d_%s.png"%b),b)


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


def _expjson():
    import json as _j
    E = {}
    names = {}
    for k in _RF.files:
        cfg, b = k.split("_")
        tag = ("As built " if cfg=="ab" else "Stock ") + b + " m"
        E[k] = _RF[k]; names[k] = tag
    for k in _DB.files:
        cfg, b = k.split("_")
        tag = ("Doublet " if cfg=="db" else "Strapped T ") + b + " m"
        E[k] = _DB[k]; names[k] = tag
    out = {}
    for k, g in E.items():
        gg = _np.clip(_np.asarray(g)[::2, :], -21, 12)
        out[k] = [[float("%.1f" % v) for v in row] for row in gg]
    return _j.dumps({"grids": out, "names": names}, separators=(",", ":"))

p3plates=""
for b in ["80","40","30","20","17","15","12","10","6"]:
    p3plates+="""<div class="figs">
    <figure><img src="%s" alt="%sm polar elevation cuts"></figure>
    <figure><img src="%s" alt="%sm 3-D pattern"></figure>
    </div>""" % (b64("figs/pel_%s.png"%b),b,b64("figs/p3d_%s.png"%b),b)

plates=""
for b in ["80","40","30","20","17","15","12","10","6"]:
    v=VERDICT[b]; c=CHIP[v[0]]
    plates+="""
<section class="plate">
  <div class="phead"><h3>%s m <span class="freq">%.3f MHz CW</span></h3>
  <span class="chip" style="--cfg:%s;--cbg:%s">%s</span></div>
  <p class="pnote"><strong>%s.</strong> %s</p>
  <div class="figs">
    <figure><img src="%s" alt="%sm elevation pattern"></figure>
    <figure><img src="%s" alt="%sm azimuth pattern at 10 degrees"></figure>
  </div>
</section>""" % (b,F[b],c[0],c[1],c[2],v[1],v[2],b64("figs/el_%s.png"%b),b,b64("figs/az_%s.png"%b),b)

def _esc(p):
    return H.escape(open(p, encoding="utf-8", errors="replace").read())
def _srcgroup(title, folder, exts):
    out = ["<h3 class=\'srch\'>%s</h3>" % title]
    for f in sorted(os.listdir(folder)):
        if f.endswith(exts):
            out.append("<details><summary>%s</summary><pre>%s</pre></details>" % (f, _esc(folder + "/" + f)))
    return "\n".join(out)
import html as H
SRC  = _srcgroup("NEC-2 input decks (23)", "bundle/nec", (".inp",))
SRC += _srcgroup("Python pipeline (18 scripts)", "bundle/scripts", (".py",))
SRC += _srcgroup("Tuned lengths, band summaries, horizon mask", "bundle/data", (".json", "horizon_profiles.csv"))

CSS = """
:root{--paper:#f8f7f4;--ink:#191b1f;--muted:#565a63;--accent:#2a6fc4;--card:#fcfcfb;--line:#e3e1da;--codebg:#efede7;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--paper:#15171b;--ink:#ecebe6;--muted:#a3a7b0;--accent:#5a9ae0;--line:#2b2e35;--codebg:#1e2126;}}
:root[data-theme="dark"]{--paper:#15171b;--ink:#ecebe6;--muted:#a3a7b0;--accent:#5a9ae0;--line:#2b2e35;--codebg:#1e2126;}
body{background:var(--paper);color:var(--ink);font:17px/1.6 "Source Serif 4",Georgia,serif;margin:0;padding:0 20px 80px;}
main{max-width:880px;margin:0 auto;}
h1,h2,h3{font-family:"Saira SemiCondensed","Arial Narrow",sans-serif;line-height:1.15;text-wrap:balance;}
h1{font-size:2.6rem;font-weight:700;margin:48px 0 4px;}
h2{font-size:1.5rem;font-weight:600;margin:56px 0 12px;border-bottom:2px solid var(--line);padding-bottom:6px;}
h3{font-size:1.25rem;font-weight:600;margin:0;}
.repo{display:flex;gap:18px;margin:0 0 30px;font-family:"JetBrains Mono",monospace;font-size:.8rem;}
.repo a{text-decoration:none;}
.kicker{font-family:"JetBrains Mono",monospace;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-top:40px;}
.byline{font-family:"JetBrains Mono",monospace;font-size:.78rem;color:var(--muted);margin:6px 0 28px;}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:22px 0;}
.card{background:var(--codebg);border:1px solid var(--line);border-radius:6px;padding:14px 16px;}
.card b{font-family:"Saira SemiCondensed",sans-serif;font-size:1.02rem;}
.card p{margin:6px 0 0;font-size:.92rem;color:var(--muted);}
.card .no{font-family:"JetBrains Mono",monospace;color:var(--accent);font-size:.72rem;letter-spacing:.1em;}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:8px;}
figure img{max-width:100%;display:block;border-radius:3px;}
.figs{display:grid;grid-template-columns:1.25fr 1fr;gap:12px;align-items:start;}
@media(max-width:720px){.figs{grid-template-columns:1fr;}}
.plate{margin:30px 0;}
.phead{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;}
.freq{font-family:"JetBrains Mono",monospace;font-size:.8rem;color:var(--muted);font-weight:400;}
.pnote{margin:6px 0 12px;font-size:.95rem;max-width:72ch;}
.chip{font-family:"JetBrains Mono",monospace;font-size:.68rem;letter-spacing:.06em;padding:3px 9px;border-radius:999px;color:var(--cfg);background:var(--cbg);white-space:nowrap;}
table{border-collapse:collapse;width:100%;font-size:.88rem;font-variant-numeric:tabular-nums;}
th,td{text-align:right;padding:7px 10px;border-bottom:1px solid var(--line);}
th:first-child,td:first-child{text-align:left;}
th{font-family:"Saira SemiCondensed",sans-serif;font-weight:600;font-size:.82rem;}
.twrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:4px 10px;}
:root:not([data-theme="light"]) .twrap{background:transparent;}
code{font-family:"JetBrains Mono",monospace;font-size:.84em;background:var(--codebg);padding:1px 5px;border-radius:3px;}
p{max-width:72ch;}
ol.rec{padding-left:1.2em;max-width:72ch;}
ol.rec li{margin:14px 0;}
ol.rec b{font-family:"Saira SemiCondensed",sans-serif;}
.note{font-size:.85rem;color:var(--muted);border-left:3px solid var(--accent);padding:2px 0 2px 14px;max-width:70ch;}
a{color:var(--accent);}
details{border:1px solid var(--line);border-radius:5px;margin:6px 0;background:var(--codebg);}
summary{cursor:pointer;font-family:"JetBrains Mono",monospace;font-size:.8rem;padding:7px 12px;color:var(--accent);}
details pre{margin:0;padding:10px 14px;border-top:1px solid var(--line);overflow-x:auto;font-family:"JetBrains Mono",monospace;font-size:.72rem;line-height:1.45;max-height:420px;overflow-y:auto;}
.srch{margin-top:26px;font-size:1.05rem;}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
"""

html = ("""<title>Signature 9 Terrain Patterns</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Semi+Condensed:wght@600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500&display=swap">
<style>""" + CSS + """</style>
<main>
<div class="kicker">Antenna \u00b7 Terrain \u00b7 Propagation study</div>
<h1>Signature 9 Terrain Patterns</h1>
<div class="byline">N0RC \u00b7 39.013654 \u221294.840761 \u00b7 253 m ASL \u00b7 DX Commander Signature 9 + 80 m inverted-L (leg \u2192 323\u00b0) \u00b7 64 \u00d7 10 m radials \u00b7 NEC-2 + LiDAR + USGS 1\u2033 DEM \u00b7 2026-11-27</div>

<div class="repo"><a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns" target="_blank">◆ Source &amp; data on GitHub</a><a href="https://reid-n0rc.github.io/dxc-sig9-terrain-patterns/" target="_blank">◆ Live page</a></div>
<h2>Why DX is hard from this QTH</h2>
<div class="cards">
<div class="card"><span class="no">FINDING 1 \u2014 TERRAIN</span><br><b>You live on a north-facing slope</b><p>Horizon is a clean 0.4\u20130.65\u00b0 toward Europe and Japan with a ~1.4\u00b0 downslope bonus \u2014 but a ridge 1.1 km south and a close-in rise ~100 m east lift the horizon to 1.9\u20133.15\u00b0 across the entire east-through-southwest arc. Africa, South America, the Caribbean and VK/ZL arrive at exactly the 1\u201310\u00b0 angles that arc blocks.</p></div>
<div class="card"><span class="no">FINDING 2 — THE 80 m L</span><br><b>The inverted-L contaminates most bands</b><p>The 19.5 m wire stays electrically connected on every band, carrying 52–98% of the current moment on 80/30/17/12 m. It turns 30 m into an NVIS cloud-warmer (pattern peaks at the zenith), lofts the 20 m peak to 46°, and makes 17/12/10 m lobey — some of those lobes land luckily on EU/JA thanks to the bluff, but none of it is by design.</p></div>
<div class="card"><span class="no">FINDING 3 \u2014 GROUND PHYSICS</span><br><b>Average soil caps low-angle gain</b><p>Below ~6\u00b0 elevation, a ground-mounted vertical's gain is set by Fresnel reflection in the far field \u2014 terrain your 64 radials can't reach. Over NE Kansas soil (\u03b5r\u224813, \u03c3\u22488 mS/m) that costs ~4\u20136 dB at 5\u00b0 versus salt water. The radial field is excellent; the dirt beyond it is just dirt.</p></div>
</div>
<p><strong>Net effect:</strong> as built, this is a <em>Japan antenna</em> — the 80 m L’s lobes and the bluff together give +3.4 to +5.7 dBi toward JA on 10/12/6 m, while Europe sits at −1.8 to −6.0 on every band and the south-east quadrant pays a terrain tax on top. Going stock evens the pattern out and hands Europe back on 10/15/6 m at the cost of those JA lobes. Either way the vertical alone cannot do both, which is what makes the flat-top worth building: one wire in the surveyed trees adds +6 dBi toward Europe (or +7 toward Japan, depending which span you pick) while the DX Commander keeps the other half of the sky. <a href="upgrades.html">The plan →</a></p>

<h2>Terrain horizon</h2>
<figure><img src="%HORIZON%" alt="horizon angle vs azimuth"></figure>
<p class="note"><strong>Elevation data, reach, and validation.</strong> Profiles run to <strong>10 km</strong> on 72 azimuths with 4/3-earth refraction. The bare-earth DEM is a 2 m grid built from <strong>three USGS 3DEP LiDAR surveys</strong> — KS Statewide 2018 (92 M ground points, the primary source), AREA3 NE-A 2012 (4.3 M) and Johnson County 2006 (0.9 M) — merged after <strong>vertical-datum harmonisation</strong>: the two older surveys read 0.30–0.34 m low against 2018 (a GEOID03-vs-GEOID12B-class offset measured over 0.4–2.0 M shared cells) and were shifted onto the 2018 datum before merging. Coverage is 90% of a 5 × 10 km area; remaining gaps are nearest-filled where a real post lies within 20 m, and only beyond that does the profile fall back to the USGS 1-arc-second DEM — sampled from <em>both</em> the n40w095 and n39w095 tiles, since the QTH sits 1.5 km north of their boundary. Site elevation 253.19 m, from the LiDAR 7×7 median and confirmed to the centimetre by the independent USGS DEM; a phone GNSS fix at the base read 250.4 m (2.8 m low — normal handheld vertical error) and placed the mast within 1.4 m horizontally of the modelled position. Absolute elevation barely matters in any case: every terrain effect here depends on the <em>difference</em> between the site and its surroundings, which comes from one internally consistent surface. What sets the horizon, by sector: the close rise 70–110 m east (2.2–3.1° at az 80–140°); the ridge 0.95–1.3 km south-southwest (289–299 m, 1.9–2.6°); and low rises at 1.5–1.8 km across the north half, leaving only 0.4–0.5° toward EU and JA. Two larger hills are in the data but do not set the horizon: the 303–312 m hill 1.5–1.9 km south is masked by the closer ridge in front of it, and the 300–312 m hills 3.9–4.2 km ENE govern only az 50–60°. More LiDAR would change nothing — 30 m posts resolve distant ridgelines to under 0.05° of horizon angle; LiDAR earns its keep only in the first few hundred metres, where the bluff geometry lives.</p>


<h2>The bluff edge</h2>
<p>The antenna stands on the rim of the Clear Creek valley: the 2 m LiDAR grid shows ground breaking away within the first 4–10 m of the base — down ~6.5 m by 20 m out, onto a bench ~8 m below through the whole 20–150 m zone where 1–10° takeoff rays reflect, across the entire 280°–030° arc (JA, polar, EU). Toward SA (150°) the ground <em>rises</em> instead. The given coordinates land exactly on the rim; site 253.3 m ASL.</p>
<div class="figs">
<figure><img src="%BLSECT%" alt="LiDAR cross sections"></figure>
<figure><img src="%BLARC%" alt="ground drop at 60 m by bearing"></figure>
</div>
<figure><img src="%BLMAP%" alt="LiDAR relief map around the antenna"></figure>
<p class="note"><strong>Terrain model (applied to every number and plot on this page):</strong> each band is solved twice — over local ground (64-radial screen) and as a mesa model (structure raised 8 m over the valley floor with 8 explicit base-level radials) — and the two are blended per (azimuth, elevation) cell by a reflection-zone-tracking weight: the zone each ray actually uses sits at d = max(h/tanθ, λ/4sin²θ) (specular point or Fresnel-zone scale, whichever dominates), the LiDAR profile is read there, and the weight is the measured drop toward the valley over the full 8 m bluff height — faded for zones under 60 m (the mesa top) and smoothed ±7° in azimuth for the reflection zone’s lateral width. Horizontal wires get the mirror treatment for the southern rise (re-solved at 9.5 m effective height, rise/5.5 m weight). The horizon knife-edge (ITU-R P.526) uses a 3-bin smoothed horizon and the same lateral smoothing. All patterns Average-Gain-Test normalized. All gains are dBi — referenced to an isotropic radiator (subtract 2.15 dB for dBd vs a free-space half-wave dipole); configurations are compared against each other rather than an abstract reference because any real reference antenna over this ground would carry its own terrain gains and losses. A quantitative seam audit (azimuthal first-differences vs raw-component gradients) verifies no splice artifacts beyond ~2 dB residuals at genuine terrain transitions.</p>

<h2>Band summary \u2014 terrain-corrected gain at 10\u00b0 elevation (dBi)</h2>
<div class="twrap"><table>
<tr><th>Band</th><th>Freq MHz</th><th>Peak dBi @ el</th><th>EU (40\u00b0)</th><th>JA (325\u00b0)</th><th>SA (150\u00b0)</th><th>VK (250\u00b0)</th><th>Verdict</th></tr>
%ROWS%
</table></div>
<p class="note">All values include the bluff refinement described above and Average-Gain-Test normalization (see the efficiency section). DX arrival angles on these paths concentrate between 1\u00b0 and 12\u00b0 (lower at solar maximum, on longer paths, and on higher bands). Gain at 5\u00b0 runs a further 3\u20137 dB below the 10\u00b0 column on every band \u2014 that differential is the ground-physics tax of Finding 3.</p>

<h2>Patterns by band</h2>
<p>Each plate: terrain-corrected elevation cuts along the four principal DX bearings (dashed = best-case flat-ground envelope), and the azimuth pattern at 10\u00b0 elevation. North-up compass polar; radial scale \u221220\u2026+12 dBi.</p>
%PLATES%


<h2>Stock patterns — cuts &amp; 3-D</h2>
<p>The stock configuration in the same views and conventions as the as-built and upgrade sets: EU plane (40°/220°) and JA plane (325°/145°) cuts with 3 dB rings, and the full hemisphere. The clean λ/4 rings on 40/30 m and the uniform bluff-fed lobes on 15/10/6 m stand in plain contrast to the as-built L-shaped patterns; 17 m and 12 m wear their harmonic-coupling quirks in every view.</p>
%SPLATES3%

<h2>The 80 m L experiment \u2014 what disconnecting it buys you</h2>
<p>Same antenna re-modeled with the stock 30 m element restored and the L removed, every element re-pruned to CW resonance (flat-ground, 10\u00b0 elevation):</p>
<div class="twrap"><table>
<tr><th>Band</th><th>With L \u2014 g@10\u00b0 range (dBi)</th><th>Without L \u2014 g@10\u00b0 range</th><th>Without L \u2014 pattern peak</th></tr>
%NOLROWS%
</table></div>
<p><strong>Read:</strong> 30 m transforms from an NVIS cloud-warmer into a clean omni DX vertical; 10 m gains a uniform +2 dBi ring instead of \u00b15 dB lumps; 15 m and 6 m each pick up ~2 dB. 12 m and 17 m keep some inherent multi-element quirkiness, but lose their worst notches.</p>



<h2>Interactive 3-D pattern explorer</h2>
<p>Every final pattern in the study — as built, stock, doublet and strapped-T — as a live 3-D surface: drag to rotate, scroll to zoom, double-click to reset. Radius and color both carry gain (floor −21 dBi); north is marked.</p>
<div style="display:flex;gap:12px;margin:10px 0;flex-wrap:wrap;align-items:center">
<label style="font-family:'JetBrains Mono',monospace;font-size:.8rem">pattern&nbsp;
<select id="expsel" style="font:inherit;padding:4px 8px;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:4px"></select></label>
</div>
<div id="expdiv" style="width:100%;height:560px;background:var(--card);border:1px solid var(--line);border-radius:6px"></div>
<script type="application/json" id="expdata">%EXPJSON%</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/plotly.js/2.34.0/plotly.min.js"></script>
<script>
(function(){
  var dv=document.getElementById('expdiv');
  function fail(msg){dv.innerHTML='<p style="padding:30px;font-family:monospace;font-size:13px">'+msg+' — the static 3-D figures below show the same patterns.</p>';}
  if(!window.Plotly){fail('3-D library failed to load (CDN blocked?)');return;}
  var D=JSON.parse(document.getElementById('expdata').textContent);
  var sel=document.getElementById('expsel');
  var order=Object.keys(D.names).sort(function(a,b){
    var r={ab:0,st:1,db:2,tm:3};
    var pa=r[a.split('_')[0]], pb=r[b.split('_')[0]];
    if(pa!==pb) return pa-pb;
    return parseFloat(b.split('_')[1])-parseFloat(a.split('_')[1]);
  });
  order.forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=D.names[k];sel.appendChild(o);});
  function draw(k){
    var g=D.grids[k], FLOOR=-21, X=[],Y=[],Z=[],C=[];
    for(var ie=0;ie<g.length;ie++){
      var el=ie*2*Math.PI/180, xr=[],yr=[],zr=[],cr=[];
      for(var ia=0;ia<=72;ia++){
        var j=ia%72, az=(90-ia*5)*Math.PI/180, r=g[ie][j]-FLOOR;
        xr.push(r*Math.cos(el)*Math.cos(az)); yr.push(r*Math.cos(el)*Math.sin(az)); zr.push(r*Math.sin(el)); cr.push(g[ie][j]);
      }
      X.push(xr);Y.push(yr);Z.push(zr);C.push(cr);
    }
    // ground-plane polar grid: rings every 6 dBi, spokes every 30 deg
    var gx=[],gy=[],gz=[];
    [9,15,21,27,33].forEach(function(r){
      for(var t=0;t<=72;t++){var a=t*5*Math.PI/180;gx.push(r*Math.cos(a));gy.push(r*Math.sin(a));gz.push(0);}
      gx.push(null);gy.push(null);gz.push(null);
    });
    for(var sa=0;sa<360;sa+=30){
      var ar=(90-sa)*Math.PI/180;
      gx.push(9*Math.cos(ar));gy.push(9*Math.sin(ar));gz.push(0);
      gx.push(36*Math.cos(ar));gy.push(36*Math.sin(ar));gz.push(0);
      gx.push(null);gy.push(null);gz.push(null);
    }
    var lx=[],ly=[],lz=[],lt=[];
    [[9,'-12'],[15,'-6'],[21,'0'],[27,'+6'],[33,'+12']].forEach(function(p){
      var a=(90-150)*Math.PI/180;
      lx.push(p[0]*Math.cos(a));ly.push(p[0]*Math.sin(a));lz.push(0);lt.push(p[1]);
    });
    for(var la=30;la<360;la+=30){
      if(la===90) continue;
      var aa=(90-la)*Math.PI/180;
      lx.push(39*Math.cos(aa));ly.push(39*Math.sin(aa));lz.push(0);lt.push(la+'°');
    }
    var data=[
      {type:'scatter3d',mode:'lines',x:gx,y:gy,z:gz,line:{color:'#d0cec7',width:2},showlegend:false,hoverinfo:'skip'},
      {type:'scatter3d',mode:'text',x:lx,y:ly,z:lz,text:lt,textfont:{size:9,color:'#9a978e'},showlegend:false,hoverinfo:'skip'},
      {type:'surface',x:X,y:Y,z:Z,surfacecolor:C,colorscale:'Jet',cmin:FLOOR,cmax:12,
               colorbar:{title:{text:'dBi'},len:0.6,thickness:14},lighting:{ambient:0.9,diffuse:0.4,specular:0.1}},
      {type:'scatter3d',mode:'lines',x:[0,36,null,0,0],y:[0,0,null,0,36],z:[0.2,0.2,null,0.2,0.2],line:{color:'#52514e',width:5},showlegend:false,hoverinfo:'skip'},
      {type:'cone',x:[36,0],y:[0,36],z:[0.2,0.2],u:[5,0],v:[0,5],w:[0,0],anchor:'tip',showscale:false,colorscale:[[0,'#52514e'],[1,'#52514e']],sizemode:'absolute',sizeref:2.5,hoverinfo:'skip'},
      {type:'scatter3d',mode:'text',x:[41,0],y:[0,41],z:[0.2,0.2],text:['E','N'],textfont:{size:17,color:'#1b1d22'},showlegend:false,hoverinfo:'skip'}];
    Plotly.react('expdiv',data,{margin:{l:0,r:0,t:10,b:0},paper_bgcolor:'rgba(0,0,0,0)',
      scene:{xaxis:{visible:false},yaxis:{visible:false},zaxis:{visible:false},
             aspectmode:'manual',aspectratio:{x:1,y:1,z:0.5},
             camera:{eye:{x:-1.3,y:-1.3,z:0.7}}}},{displayModeBar:false,responsive:true});
  }
  sel.addEventListener('change',function(){draw(sel.value);});
  sel.value='ab_20';
  try{draw('ab_20');}catch(e){fail('3-D rendering failed ('+e.message+'). If WebGL is disabled in this browser (Firefox: check webgl.disabled / privacy.resistFingerprinting in about:config), enable it and reload');}
})();
</script>

<h2>Elevation cuts &amp; 3-D patterns</h2>
<p>The same as-built, terrain-and-bluff-refined patterns in two more views: classic polar elevation cuts through the two planes that matter — the EU plane (az 40° on the right half, its reciprocal 220° on the left) and the JA plane (325° right / 145° left), directions labeled on the rim — with 3 dB rings and the 0 dBi circle emphasized; and the full 3-D hemisphere, radius and color both carrying gain (floor −21 dBi), viewed from the south-west with north and east marked. The bluff-side lobes toward the north-west arc are plainly visible on the high bands.</p>
%P3PLATES%

<h2>Stock 10–40 m configuration</h2>
<p>The same antenna with the 80 m inverted-L removed and the factory 30 m element restored — the Signature 9 as it ships. Elements re-pruned to CW resonance in the model (40 m → 11.18 m, 30 m → 7.32 m, 20 m → 5.38 m, 17 m → 4.22 m, 12 m → 3.11 m, 10 m → 2.58 m). All patterns terrain-corrected over the same LiDAR + DEM profiles.</p>
<div class="twrap"><table>
<tr><th>Band</th><th>Freq MHz</th><th>Peak dBi @ el</th><th>EU (40°)</th><th>JA (325°)</th><th>SA (150°)</th><th>VK (250°)</th><th>Verdict</th></tr>
%STOCKROWS%
</table></div>
<p><strong>Read:</strong> stock, this is a genuinely good DX vertical on 40/30/20/15/10/6 m — uniform rings near or above 0 dBi at 10°, with 15 m and 6 m outstanding. The two soft spots that remain, 17 m and 12 m, are inherent to the parallel-vertical design (harmonic coupling into the 40 m and 20 m elements), not the L. Comparing this table against the as-built one above is the clearest statement of what the 80 m L costs: it converts five of these bands into compromised ones and leaves only 40 m and 15 m intact.</p>
%STOCKPLATES%


<h2>Efficiency</h2>
<p>Every gain figure on this page is <strong>Average-Gain-Test normalized</strong>: each model was re-solved over lossless perfect ground, where a correct model must average exactly 0 dB over the hemisphere; the deviation (0.6–3.1 dB depending on band and model — a known NEC-2 artifact of junction-dense parallel feeds under-reporting input power) was subtracted from every pattern. With that done, the hemisphere-average over the real ground becomes a true <em>ground efficiency</em>: the fraction of transmitter power that reaches the sky instead of warming Johnson County.</p>
<div class="twrap"><table>
<tr><th>Band</th><th>As built</th><th>Stock</th></tr>
<tr><td>80 m</td><td>49% (-3.1 dB)</td><td>—</td></tr><tr><td>40 m</td><td>35% (-4.6 dB)</td><td>35% (-4.6 dB)</td></tr><tr><td>30 m</td><td>59% (-2.3 dB)</td><td>31% (-5.1 dB)</td></tr><tr><td>20 m</td><td>42% (-3.8 dB)</td><td>35% (-4.6 dB)</td></tr><tr><td>17 m</td><td>61% (-2.1 dB)</td><td>52% (-2.8 dB)</td></tr><tr><td>15 m</td><td>32% (-5.0 dB)</td><td>41% (-3.8 dB)</td></tr><tr><td>12 m</td><td>62% (-2.1 dB)</td><td>44% (-3.5 dB)</td></tr><tr><td>10 m</td><td>67% (-1.8 dB)</td><td>36% (-4.5 dB)</td></tr><tr><td>6 m</td><td>46% (-3.4 dB)</td><td>45% (-3.5 dB)</td></tr>
</table></div>
<p class="note">These are far-field ground-absorption efficiencies for lossless wire over εr = 13, σ = 8 mS/m soil — 23–50% as built and 32–76% stock (1.2–6.4 dB), the range verticals over average land are known for. They exclude conductor loss (negligible), near-field radial loss (~0.5–1 dB with 64 radials, per the literature), and ATU/feed losses on the far-off-resonance bands (30/15/6 m as built: expect another 0.5–2 dB in the tuner). The SG-230 wires model at 59–77% on 80 m and ~49–54% on 160 m before tuner loss. The 15 m contrast is the clearest fingerprint of the L stealing current: 23% as built versus 41% stock.</p>
<h2>Current distribution on the wires</h2>
<figure><img src="%CURRENTS%" alt="current distribution along each element for all nine bands"></figure>
<figure><img src="%CURRGEOM%" alt="current envelopes drawn on the antenna geometry, per band"></figure>
<h3 class="srch">The loss ledger — where the decibels actually go</h3>
<p>Ranked budget for one watt leaving the radio (as built, typical band):</p>
<div class="twrap"><table>
<tr><th>Loss mechanism</th><th>Size</th><th>Comment</th></tr>
<tr><td>Far-field ground absorption</td><td><strong>1.7 – 5 dB</strong></td><td>The dominant term — the efficiency table above. Low-angle vertical-pol energy grazing εr=13 soil near the pseudo-Brewster angle. Fixed by geography, softened by the bluff; only salt water removes it.</td></tr>
<tr><td>Pattern misplacement (L bands)</td><td>effectively 3 – 10 dB toward DX</td><td>Not ohmic loss, but power sent to 40–90° elevation on 30/20 m is spent, not delivered. This is why the as-built antenna “measures efficient” on 30 m yet can’t work DX there.</td></tr>
<tr><td>Tuner loss (ATU bands: 30/15/6 m as built; SG-230 on 160 m)</td><td>0.5 – 2 dB (160 m: 1 – 3 dB)</td><td>L-networks matching reactive loads; worst on 160 m into ~10 Ω.</td></tr>
<tr><td>Near-field / radial ground loss</td><td>~0.5 – 1 dB</td><td>Already minimized: 64 × 10 m radials is past diminishing returns (literature values for dense screens).</td></tr>
<tr><td>20 ft LMR-400 feed line</td><td><strong>0.05 – 0.18 dB matched</strong>; 0.2 – 0.8 dB even at 10:1 SWR</td><td>Innocent. Matched loss at 3.5/28/50 MHz is 0.05/0.13/0.18 dB; SWR multiplication barely registers on a run this short. On the tuned bands (SWR ≤ 2) the whole line costs less than 0.2 dB.</td></tr>
<tr><td>Conductor loss (elements, radials)</td><td>&lt; 0.1 dB</td><td>Negligible at HF wire gauges.</td></tr>
</table></div>
<p class="note">Takeaway: nothing in the shack or the feed system is worth chasing — the budget is dominated by dirt physics and, on the L-polluted bands, by pattern shape. The levers that move real decibels are the ones already in the recommendations: put the power at low angles (stock + the NW-corner wire) and let the bluff do the rest.</p>
<p><strong>Why does the stock antenna read <em>less</em> efficient on several bands?</strong> Because this metric measures far-field ground absorption, and DX-shaped patterns get punished by it. Low-angle, vertically polarized energy — exactly what works DX — grazes the lossy soil near the pseudo-Brewster angle and is partly absorbed; high-angle NVIS energy reflects almost loss-free. As built, 30 m scores 59% <em>because</em> the L fires its power nearly straight up — an efficient cloud-warmer; stock 30 m scores 31% <em>because</em> it is a proper λ/4 vertical putting its power at low angles where the dirt taxes it 3–6 dB. Same story on 10 m (67% vs 36%) and 12 m. For a ground-mounted vertical, efficiency and DX capability pull in opposite directions — judge the antenna by its gain at 5–10°, which the stock configuration wins. The 30–50% low-band numbers are the physics of average Kansas soil, not a defect: the stations that see 80% have salt water under the pattern, not a better vertical.</p>
<p>The first figure plots |I| against distance along each element; the second draws the same currents on the antenna itself — EZNEC-style envelopes, viewed side-on in the plane of the L. Together they say in one picture what the whole study keeps finding: on 80 m the L carries 98% of the current moment, as designed — but it never lets go. It holds 52% on 30 m (the NVIS pattern), 64% on 17 m, 66% on 12 m, and fat standing waves on 10 m and 6 m. Even 15 m turns out to ride the 17 m element (48%) nearly as much as the 40 m ¾-wave it nominally uses. A multi-element parallel vertical is always an ensemble radiator; the L is simply its loudest member on most bands.</p>

<h2>The Japan problem</h2>
<p>JA is the station's hardest mainstream DX target as built, and the model shows it is not bad luck. Three things stack up, and two of them are self-inflicted:</p>
<div class="cards">
<div class="card"><span class="no">JA — 1</span><br><b>The surveyed leg bearing changes the Japan picture</b><p>The 80 m L’s horizontal leg runs 2° — due north to the support tree — not the 341° assumed earlier. That 21° rotation swings its long-wire lobes onto the Japan path: 17 m gains 5.3 dB, 12 m 3.8 dB, 20 m 2.9 dB and 10 m 1.8 dB toward JA. As built, Japan is now the <em>favoured</em> direction on 10 m (+5.7 dBi @10°), 6 m (+3.8) and 12 m (+3.4), while Europe runs −1.8 to −6.0 across the board.</p></div>
<div class="card"><span class="no">JA — 2</span><br><b>The handicap is at low angles, not every band</b><p>KC→JA is ~10,000 km of multi-hop Pacific, so arrival angles concentrate at 1–8° — and the as-built antenna still collapses there on the low and mid bands even with the favourable leg bearing. The high bands (10/12/6 m) deliver real gain toward Japan whenever they are open; 80 through 20 m are where the difficulty lives.</p></div>
<div class="card"><span class="no">JA — 3</span><br><b>The hill is actually on your side</b><p>Az 325° is your single best terrain sector: 0.37° horizon and a ~1.4° downslope assist. The JA deficit is entirely the antenna — which is good news, because antennas can be fixed and ridges can't.</p></div>
</div>
<div class="figs">
<figure><img src="%JAELEV%" alt="gain toward JA vs arrival angle, all bands"></figure>
<figure><img src="%JAHPOL%" alt="H-pol azimuth patterns showing leg nulls aligned with JA"></figure>
</div>
<p>Tested fixes — the same model re-run with the L disconnected (elements re-pruned) and with the leg re-aimed south into the terrain-dead sector (as-built lengths):</p>
<figure><img src="%JAFIX%" alt="JA gain at 5 degrees for three configurations"></figure>
<p><strong>Read:</strong> with the surveyed leg bearing, removing the L is no longer a uniform Japan win — it is a trade. Stock gains on 30 m (−4.0 → −1.0 @10°) and 40 m, and transforms Europe on 10/15/6 m; but it gives up the L’s JA lobes on 10 m (+5.7 → +3.2), 12 m (+3.4 → −2.1) and 17 m (−0.2 → −5.7). The honest summary: <strong>as built this is a Japan antenna, stock it is a balanced one.</strong> If Japan on the high bands is the priority, the L earns its place; if you want Europe and an even pattern, go stock and put Europe on the flat-top.</p>


<h2>The property — planning view</h2>
<figure><img src="%PLANAREA%" alt="neighborhood planning map"></figure>
<p>Parcel lines (white) and building footprints from Johnson County AIMS; streets from OpenStreetMap; relief from the LiDAR. Red boundary: 6362 Payne St (0.23 ac). The lot itself drops ~8 m from the SE street corner (~255 m) to the NW creek corner (~247 m); the 80 m L leg (orange) runs ~341° to the NW corner, inside the line.</p>
<figure><img src="%PLANPARCEL%" alt="close-up of the lot with 1 m contours"></figure>

<h2>Is there a better spot in the back yard?</h2>
<figure><img src="%SITING%" alt="siting score heatmap over the parcel"></figure>
<p><strong>No — the mast is already on the money.</strong> Scoring every point of the lot by its mean height above the JA/EU reflection zone (280–030° arc, 30–100 m out), restricted to the <strong>back yard</strong> — the creek side, west and north of the house, since the front faces east onto Payne St — with ≥4 m house clearance and ≥1.5 m inside the lot line: the current spot scores 6.82 m, and the best permitted alternative (5.2 m away toward 167°, on ground 1.0 m higher) scores 7.48 m. That 0.66 m edge is worth perhaps 0.2–0.4 dB at low angles — nowhere near enough to justify re-laying 64 radials. Note the heat map’s brightest cells lie east of the house: that is the front yard, higher ground but off the bluff rim and excluded from candidates. The whole west strip along the rim is within ~1 dB of optimal; the NW corner is already over the edge and falling.</p>

<h2>Lowering the 20 m takeoff: the tree dipole</h2>
<p>The 20 m radiation angle cannot be tuned down at the vertical’s base — a ground-mounted vertical’s lobe is set by Fresnel reflection off the far-field soil (and as built, by the L stealing the 14 MHz current and lofting the peak toward 50°). More radials, pruning, or re-siting don’t move it. Height does — and the two 60-ft trees are 42 m apart. A λ/2 dipole (10.3 m, ~69 Ω direct coax feed) hung in the T1→T3 span at 15 m is 0.70 λ high: main lobe at <strong>13°</strong>, broadside az 36°/216° — aimed almost exactly at Europe and the VK/ZL long path.</p>
<div class="twrap"><table>
<tr><th>20 m @ 14.025 (terrain + bluff, AGT-normalized)</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th><th>main lobe</th></tr>
%DIPROWS%
</table></div>
<p><strong>Nine to ten decibels toward Europe at DX angles</strong> — the single largest improvement available on this property for any band, because a high horizontal antenna escapes the vertical-polarization Brewster loss entirely and the 15 m height (0.70 λ) puts the first lobe right in the DX window. The trade: the dipole’s endfire nulls lie near az 126°/306°, so JA stays the vertical’s job (19° off the null axis, −4 dBi). Run both: dipole for EU/VK on 20 m, vertical for JA and the omni duties. The same span can later carry 17 m and 15 m fan elements off the same feed point — each would land similar low-angle gains broadside.</p>

<h2>Ladder line to the dipole + SG-230: the doublet</h2>
<p>Feeding the same 10.3 m flat-top with ladder line to the SG-230 turns one wire into the station’s most capable antenna. Two modes, both modeled through the full pipeline (AGT-normalized, terrain + bluff):</p>
<div class="twrap"><table>
<tr><th>Doublet mode (differential)</th><th>Z at the wire</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>SA 10°</th><th>VK 10°</th><th>main lobe</th></tr>
%DBROWS%
</table></div>
<p>Broadside (az 36°/216°) stays locked on Europe and the VK side as the lobes sharpen with frequency: <strong>+5 to +8 dBi toward EU at DX angles on every band from 30 m up</strong> — six to eleven dB past the vertical. The fixed trade is the endfire null axis (126°/306°): Japan belongs to the vertical on every doublet band.</p>
<p class="note"><strong>Southern-rise correction (applied to all horizontal-wire SA columns):</strong> the hill climbs +3 to +6 m through the 30–150 m reflection zone across az 80–180°, so a 15 m flat-top is effectively only ~9–12 m high toward the south-east. Each horizontal wire was re-solved at the reduced effective height and spliced into that arc (the mirror of the bluff mesa treatment). It costs 1.5–4 dB toward SA; EU, JA and VK are untouched — the VK broadside at 216° sits on flat-to-falling ground.</p>
<div class="twrap"><table>
<tr><th>Strapped T-mode (ladder line as a 15 m vertical, flat-top as hat)</th><th>Z</th><th>EU 10°</th><th>JA 10°</th><th>SA 10°</th><th>VK 10°</th><th>peak</th></tr>
%TMROWS%
</table></div>
<figure><img src="%TMODE%" alt="diagram comparing doublet mode and strapped T-mode on the same ladder-line flat-top"></figure>
<p><strong>The strapped T is the best low-band antenna in this study.</strong> Fifteen metres of vertical ladder line under a 10.3 m capacity hat delivers ~0 dBi @10° on 80 m across the entire north half — 2.5 dB past the NW-corner wire and 3.3 dB past the DXC L toward Japan — and ~+1 dBi on 160 m with a civilised 27 Ω feed on 80 (the 4.8 Ω on 160 still costs a few real-world dB in the tuner and ground). This supersedes the NW-corner tree-L as the low-band plan.</p>
<p class="note">Practicalities: the SG-230 does <em>not</em> feed balanced line — it is a single-ended coupler (coax in, one hot terminal + ground stud, made to drive a wire against ground). Strapped T-mode is its native habitat and needs no balun. Doublet mode needs a high-voltage 1:1 Guanella current choke between the tuner output and the ladder line — wind ~12–14 turns through three stacked Fair-Rite 2.4″ toroids. <strong>Wire: ~1.2 m of two 16 AWG silver-plated PTFE-insulated wires (mil-spec M16878/4 “Type E”), twisted 2–3 turns per inch.</strong> PTFE is the point — it holds kilovolt-class insulation and 200 °C, so continuous RTTY duty and high common-mode voltage can’t soften it; the twisted pair runs ~100 Ω, harmless over this short length. Budget substitute: twisted 14 AWG THHN (600 V PVC) works at 100 W but bulks up the winding and softens if the cores run warm. Winding the 450 Ω window line itself through the cores is possible but only ~6–8 turns fit — too little choking resistance; transition to the twisted pair at the choke instead. Because the mode switch routes 80/160 m around the balun entirely, it only works 7–28 MHz: use <strong>Mix 43 (Fair-Rite 2643803802)</strong>, which develops more choking resistance than Mix 31 in exactly that range; choose Mix 31 (2631803802) only if the balun might ever carry 80 m. Target ≥4 kΩ of mostly-resistive choking impedance across 7–28 MHz; avoid Mix 77 (low Curie temperature — wrong part for 100 W continuous duty). Note what the mix buys: a current choke’s through-power barely touches the core on any mix — the gain from #43 is higher choking impedance in-band, which cuts the common-mode current, and with it both core heating (P ≈ V²cm/R: 5 kΩ burns ~8 W at 100 W worst-case drive where 2.5 kΩ burns ~16 W) and the pattern-stealing RF that would otherwise ride the feedline. To push core loss down further: add a fourth core (more Z, more thermal mass), or use two spaced chokes in series (impedances add without the self-capacitance penalty of over-winding); and shrink the drive itself — center-feed symmetrically, drop the line perpendicular from the feedpoint before it bends, keep it off the gutters, and if one band runs the cores warm, ±1 m of line length moves the choke off that band’s common-mode anti-node. Cores are ~$8–12 each at Mouser/Digi-Key, selected by a small DPDT relay (strapped = 80/160, through-balun = everything else). Build the choke generously — on 10 m the wire-end impedance transforms from ~4 kΩ and the tuner terminal can swing high voltage — and expect some residual common mode from the asymmetric span (16 m vs 18 m ends); the choke keeps it manageable. Drop the ladder line from mid-span (lands just north of the house — keep it a metre off the gutters), give the SG-230 its 8 × 10 m radials there, and pick a non-resonant line length (~12–14 m of 450 Ω window) so no band presents the tuner a voltage-node extreme; window line loses under 0.5 dB even at 20:1 SWR. The 40 m doublet (17 − j1045 at the wire) is the touchiest match; everything else is easy.</p>
<p class="note"><strong>Supporting the center:</strong> no mast needed — tension the catenary. The center load (ladder-line weight + feed plate ≈ 2 kg) sags by s ≈ W·L/4T: ~30 kgf of rope tension holds a 42 m span to ~0.7 m of sag, easy work for 3/16″ UV Dacron (≈260 kgf break, &gt;5:1 margin with ice). Rig it as: fixed tie-off at one tree, <em>pulley + 10–15 lb counterweight</em> at the other (trees sway a metre in storms — constant tension instead of snapped wire); a window-line center plate (DX Engineering T-style or HDPE homebrew) taking the mechanical strain so no solder joint carries tension; and a slack messenger cord from the plate down the first few metres of ladder line so the line’s weight hangs on cord, not conductor, before the vertical drop and drip loop at the tuner. Hang the wire ~0.7 m high (15.7 m static) so it rides at 15 m loaded.</p>
<figure><img src="%RIGGING%" alt="rigging diagram: tensioned catenary with counterweight, center plate, messenger cord and drip loop"></figure>
<figure><img src="%MODESW%" alt="schematic of DPDT relay switching between strapped T-mode and doublet-via-balun at the SG-230 enclosure"></figure>
<p class="note">The whole mode change is one DPDT antenna relay in the tuner box: released, the ladder line feeds through the 1:1 choke as a doublet; energized, both conductors land on a strap bus tied to the SG-230 hot terminal for 80/160 m T-mode. One extra pair in the control cable and a toggle in the shack.</p>
<h3 class="srch">Relay selection</h3>
<p>Design point: <strong>100 W RTTY/FT8 — full carrier, 100% duty during transmissions</strong> (FT-710). Worst-case voltage at the relay is a doublet-mode anti-node on 10 m: ~670 V RMS / ~950 V peak, held continuously through a transmission, not just on peaks. Worst current is strapped-T 160 m: ~4.5 A RMS continuous. Spec: ≥2 kV standoff (2× margin over the sustained 1 kV-class RMS stress), ≥10 A <em>continuous</em> contact rating, 12 V coil, and <strong>never hot-switch</strong> — change modes with the carrier off (the SG-230 retunes on the next key-down anyway). Digital duty also moves two other items: wind the Guanella choke for continuous dissipation (three stacked FT240-size cores, not two — a warm core at 50% FT8 duty is a hot core on RTTY), and respect the SG-230's own continuous rating: it is a 200 W PEP / ~100 W continuous box, so 100 W RTTY runs it at its limit — on 160 m into the ~5 Ω strap load the tuner itself dissipates tens of watts, so keep long 160 m RTTY overs moderate or shade/ventilate the enclosure.</p>
<div class="twrap"><table>
<tr><th>Option</th><th>Part</th><th>Ratings</th><th>Notes</th></tr>
<tr><td>Best — vacuum, surplus</td><td>2 × Soviet V1V / В1В-1В — <a href="https://www.ebay.com/sch/i.html?_nkw=V1V+vacuum+relay+B1B" target="_blank">eBay search: “V1V vacuum relay”</a> (NOS listings rotate; $17–30 typical)</td><td>3 kV, 10 A, rated to 30 MHz</td><td>$17–30 each — the 100 W sweet spot. Coils are 27 V nominal: run both from a small 12→24 V boost module, or they pull in fine around 20 V. Two SPSTs + changeover wiring, or buy the SPDT variants (V1V-1T1).</td></tr>
<tr><td>Best — vacuum, new/western surplus</td><td><a href="https://mgs4u.com/product-category/rf-components/vacuum-relays/spdt/" target="_blank">Max-Gain Systems</a>: Jennings <a href="https://mgs4u.com/product/jennings-rj1a-26n969/" target="_blank">RJ1A-26N969</a> ($210), Gigavac <a href="https://mgs4u.com/product/gigavac-gh-1/" target="_blank">GH-1</a> ($315); also <a href="https://www.rfparts.com/relays/relays-vacuum/relays-vacuum-jennings.html" target="_blank">RF Parts</a> surplus Jennings</td><td>3.5–8 kV, 18–25 A</td><td>Amplifier-grade money for a 100 W station — buy these only if you ever plan an amp behind this antenna.</td></tr>
<tr><td>Solid — HV ceramic</td><td>Kilovac/TE HC-1 or K40-series SPDT — surplus via eBay and Surplus Sales of Nebraska</td><td>3–5 kV, 10 A+</td><td>Same wiring as vacuum; check coil voltage on surplus stock.</td></tr>
<tr><td>Budget — open frame</td><td>TE P&amp;B <a href="https://www.mouser.com/ProductDetail/TE-Connectivity-Potter-Brumfield/KUP-14D15-12" target="_blank">KUP-14D15-12</a> (Mouser ~$21, <a href="https://www.digikey.com/en/products/detail/te-connectivity-potter-brumfield-relays/KUP-14D15-12/45010" target="_blank">Digi-Key</a> ~$33, in stock)</td><td>10 A continuous, ~1 kV-class gaps, 12 V coil</td><td>Actually <strong>3PDT</strong> — two poles switch the ladder line, and the spare third pole can lift the balun’s hot lead in strap mode, removing the idle-stub question entirely. Adequate at 100 W digital with cold switching; the sustained ~1 kV RMS on a 10 m anti-node is the one spec it meets without margin.</td></tr>
</table></div>
<p class="note">Whichever you pick: flyback diode across the coil, 10 nF + ferrite bead on the control pair at the enclosure wall, contacts wired with short, well-spaced bus bar or 14 AWG solid, and the relay frame bonded to the single-point ground with the SG-230 stud and radial plate.</p>


<h2>Upgrade antenna patterns — cuts &amp; 3-D</h2>
<p>The proposed flat-top system in the same two views as the main antenna: strapped T-mode on 160/80 m, doublet mode on 40–10 m (20 m is the dipole itself; 12 m and 6 m stay on the DX Commander). Each band shows the elevation cuts, the azimuth ring at 10° (with the as-built DXC vertical dashed for comparison), and the 3-D hemisphere. Same planes — EU (40°/220°) and JA (325°/145°) — same 3 dB rings, same −21 dBi floor, all terrain-refined (bluff arc and southern rise) and AGT-normalized. The T-mode hemispheres show the near-omni low-band rings; the doublet 3-Ds show the broadside EU/VK lobes sharpening with frequency and the endfire valley along the 126°/306° wire axis.</p>
%UPLATES%

<h2>Surveyed support trees — the real geometry</h2>
<figure><img src="%SUPMAP%" alt="property map with surveyed support trees, the existing 80 m L leg and candidate spans"></figure>

<p>Nine handheld GNSS fixes walked around the yard resolve into <strong>seven candidate support points</strong>. They do <em>not</em> match the tree positions assumed earlier in this study, which changes which directions a flat-top can favour. Positions are relative to the antenna base (east/north, metres), ground elevation from the LiDAR; GNSS horizontal error was 10–12 ft, so each point is ±3 m.</p>
<div class="twrap"><table>
<tr><th>Point</th><th>E (m)</th><th>N (m)</th><th>Range</th><th>Bearing</th><th>Ground</th><th>Position</th></tr>
<tr><td>T1</td><td>−6.0</td><td>−5.9</td><td>8.5 m</td><td>226°</td><td>253.5 m</td><td>inside lot, SW of mast</td></tr>
<tr><td>T2</td><td>+0.8</td><td>−1.4</td><td>1.6 m</td><td>150°</td><td>253.9 m</td><td>at the mast (base fix)</td></tr>
<tr><td>T3</td><td>+29.7</td><td>+8.1</td><td>30.8 m</td><td>75°</td><td>254.1 m</td><td>on the east (street) line</td></tr>
<tr><td>T4</td><td>+15.6</td><td>+17.5</td><td>23.4 m</td><td>42°</td><td>251.1 m</td><td>on the north line</td></tr>
<tr><td>T5</td><td>+8.8</td><td>+17.0</td><td>19.1 m</td><td>27°</td><td>249.7 m</td><td>inside lot, over the rim</td></tr>
<tr><td>T6</td><td>+4.0</td><td>+18.3</td><td>18.7 m</td><td>12°</td><td>248.2 m</td><td>inside lot, over the rim</td></tr>
<tr><td>T7</td><td>+0.4</td><td>+14.6</td><td>14.6 m</td><td>2°</td><td>248.5 m</td><td>inside lot, over the rim</td></tr>
</table></div>
<p>T5, T6 and T7 stand 3–5 m <em>below</em> the mast — they are already down the bluff face, which adds their drop to any wire they carry. T3 and T4 sit within a metre of the east and north property lines (inside GNSS error of being exactly on them). The 42 m north-west-to-south-east span this study modelled earlier does not exist; the longest real span is 38 m, on a different axis.</p>
<p>A horizontal wire fires broadside, so the span you choose picks your continent. A 20 m half-wave hung at 14 m on each real span, same terrain treatment as everything else:</p>
<div class="twrap"><table>
<tr><th>Span</th><th>Length</th><th>Wire axis</th><th>Broadside</th><th>EU 10°</th><th>JA 10°</th><th>SA 10°</th><th>VK 10°</th></tr>
<tr><td><strong>T3–T4</strong> — the Europe span</td><td>16.9 m</td><td>124°</td><td>34°/214°</td><td><strong>+6.3</strong></td><td>−2.9</td><td>−4.6</td><td>+2.9</td></tr>
<tr><td><strong>T3–T5</strong> — the all-rounder</td><td>22.7 m</td><td>113°</td><td>23°/203°</td><td><strong>+5.8</strong></td><td>+0.5</td><td>−1.9</td><td>+1.2</td></tr>
<tr><td><strong>T1–T3</strong> — the Japan span</td><td>38.3 m</td><td>69°</td><td>159°/339°</td><td>−1.2</td><td><strong>+7.0</strong></td><td>+3.4</td><td>−13.4</td></tr>
<tr><td>T1–T5 (inside lot)</td><td>27.3 m</td><td>33°</td><td>123°/303°</td><td>−10.4</td><td>+6.3</td><td>+1.8</td><td>−0.3</td></tr>
<tr><td>T1–T6 (inside lot)</td><td>26.2 m</td><td>23°</td><td>113°/293°</td><td>−5.2</td><td>+5.2</td><td>+0.6</td><td>+1.7</td></tr>
<tr><td>T2–T7 (inside lot)</td><td>16.0 m</td><td>179°</td><td>89°/269°</td><td>+1.6</td><td>+0.8</td><td>−4.3</td><td>+4.4</td></tr>
<tr><td><em>DX Commander vertical, for reference</em></td><td>—</td><td>—</td><td>omni</td><td>−2.5</td><td>−4.0</td><td>−7.4</td><td>−5.6</td></tr>
</table></div>
<p><strong>Read:</strong> every span beats the vertical by 8–11 dB in its own broadside direction, so the flat-top plan survives intact — but the real geometry forces a choice the earlier assumed layout hid. <strong>T3–T4</strong> lands its broadside within 6° of the Europe bearing (+6.3 dBi) and is the direct equivalent of the span modelled throughout the Upgrades section. <strong>T3–T5</strong> gives up half a dB toward Europe and buys back 3 dB toward Japan and SA — positive or near-zero on all four paths, and the best single compromise. <strong>T1–T3</strong> is the longest span and a genuine Japan antenna (+7.0 dBi, 14° off the JA bearing) but puts Europe in the endfire null. The purely in-lot spans (T1–T5, T1–T6, T2–T7) all run roughly north–south, so their broadside falls near 290–300°: they favour Japan and the polar paths and cannot be made to favour Europe.</p>
<p class="note"><strong>One span has a practical problem the gain figures do not show.</strong> T1–T3, the Japan span, runs <strong>directly over the house</strong> — 11.9 m of its 38.3 m length, 31%, passes above the roof. That puts a high-voltage wire over the structure, complicates the rigging, and invites common-mode trouble in the shack below. Every other candidate span clears the building entirely: T3–T4, T3–T5, T1–T5, T1–T6 and T7–T3 all have 0% roof overlap. If the Japan span is wanted, T7–T3 (30.0 m, broadside 13°/193°) is the roof-free alternative, though its broadside sits further from the JA bearing.</p>
<p class="note"><strong>Open question before anything gets built: usable height at each tree.</strong> The table above assumes 14 m everywhere, which is the single biggest lever on these numbers — at 20 m the EU lobe drops to ~10° and gains another 1–2 dB; at 10 m it rises above 20° and loses 3–4 dB. Also worth confirming: T3 and T4 appear to sit within a metre of the east and north property lines, so a span between them may need a neighbour’s agreement even though the wire itself would hang inside the lot. The earlier sections of this page model the T3–T4 axis (123–126°) and remain valid for that span; the SG-230 wire study assumed a 60 ft tree at the NW corner, which the survey does not show.</p>

<h2>Appendix: standalone SG-230 wires at the NW corner (superseded)</h2>
<p class="note">Kept for the record — these were evaluated before the ladder-line flat-top emerged as the low-band answer. Verdict unchanged: nothing here beats the strapped T.</p>
<p>The alternative plan: return the DXC to stock 10–40 m (restoring the clean 30/15/12/10/6 m patterns in the stock table above) and hand the low bands to an SG-230 autotuner at the <strong>NW lot corner</strong>, where a 60-ft tree stands right on the bluff rim. Available supports: <strong>T1</strong> — the 60-ft NW-corner tree (16 m usable); <strong>T2</strong> — a 40-ft tree due east up the hill (its top sits almost level with T1’s top, since the ground rises ~7 m); <strong>T3</strong> — a 60-ft front-yard tree (top ~273 m ASL, the highest point on the property). All wires fed against the SG-230’s own 8 × 10 m ground radials; terrain treatment identical to the main patterns.</p>
<div class="twrap"><table>
<tr><th>80 m @ 3.525</th><th>feed Z</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
%SG80ROWS%
</table></div>
<p><strong>The NW-corner wire is a wash on 80 m — the strapped T below is the real upgrade.</strong> In the final terrain model, 16 m of vertical wire on the rim edges the DXC’s L toward Japan by only ~0.8 dB @10° while giving up ~0.5 dB toward EU. The long spans to T2/T3 remain clearly worse for DX: their high horizontal sections take the current and their endfire nulls land in the JA arc. If a standalone SG-230 wire is built at all, keep the 80 m leg short and pointed up the back tree line — but the flat-top T-mode (next section) beats every option here.</p>
<div class="twrap"><table>
<tr><th>160 m @ 1.820 (new band)</th><th>feed R</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
%SG160ROWS%
</table></div>
<p><strong>160 m verdict: the 38 m L wins on paper, the span wins in copper.</strong> The short wire shows the best model dBi (−0.3 JA @10°), but its ~10 Ω feed hands a large share of the power to the tuner and the small radial fan; the 55–58 m spans trade ~1 dB of pattern for three times the feed resistance, so more watts actually leave. The practical build stays: the 80 m L as the primary wire, a switched extension to T2’s top engaged on 160 — or simply the flat-top in T-mode, which does both bands from one feed. <strong>Overall verdict: the stock-return plan works</strong>, with the flat-top carrying the low bands.</p>

<h2>Recommendations, in order of payoff</h2>
<ol class="rec">
<li><b>Make the 80 m L switchable.</b> A small relay (or a manual knife switch / Anderson disconnect) at the driven plate that disconnects the L except when you're on 80 m is the single highest-value change \u2014 it buys back 30 m entirely and cleans up 10/15/6 m. Restore the 6.74 m element for 30 m duty (there's a spare plate hole).</li>
<li><b>Point your effort north of east.</b> The site wants to work EU (35\u201345\u00b0), JA (320\u2013330\u00b0), and polar paths. Your terrain actively helps there (\u22121.4\u00b0 effective slope). Africa and South America face 2\u20133\u00b0 of rock at 1\u201310\u00b0 arrival; on those paths favor 40/80 m (diffraction loss is smallest at long wavelengths) and the higher-angle openings, or accept the handicap.</li>
<li><b>Best CW DX bands as built: 40 m and 15 m.</b> 40 m is the antenna's cleanest band; 15 m rides the 40 m element as a \u00be-wave and is your best high-band tool. Schedule serious DX hunting there first.</li>
<li><b>Skip 12 m until the L is switchable</b> \u2014 as built it is the one band where the antenna genuinely fights you (\u22126\u2026\u22129 dBi at DX angles, horizontally polarized skew).</li>
<li><b>Hang the flat-top in the T1→T3 span and feed it with ladder line to the SG-230.</b> One wire: +6 to +8 dBi toward EU at DX angles on 20/17/15/10 m (and +4.6 on 30 m) in doublet mode, and the study’s best 80/160 m antenna with the conductors strapped as a 15 m T-vertical. The biggest improvement available on the lot (see the doublet section).</li>
<li><b>Leave the base where it is.</b> The siting sweep says the current spot is within half a dB of the best legal point on the lot — the bluff rim through the back yard is already under the mast.</li>
<li><b>Return the DXC to stock and keep it for Japan and omni duty on 40–6 m.</b> The doublet’s null axis sits near JA on every differential band, so the vertical remains the JA antenna — and stock, it is clean on 40/30/20/15/10/6 m. For 80/160 m the flat-top’s strapped T-mode replaces both the DXC’s L (+3.3 dB JA @10°) and any standalone NW-corner wire.</li>
<li><b>Nothing to fix in the radial field.</b> 64 \u00d7 10 m is already past the point of diminishing returns; more copper won't change the far-field reflection zone that sets low-angle gain.</li>
<li><b>Re-prune for the CW segments.</b> Model-converged element lengths (with L attached, bend at the 5 m spreader): 80 m L \u2248 21.0 m, 40 m \u2248 10.96 m, 20 m \u2248 5.25 m, 17 m \u2248 3.89 m, 12 m \u2248 2.78 m, 10 m \u2248 2.19 m. Treat these as directions of adjustment (longer than the SSB cut chart on 80/20), not gospel \u2014 verify with your analyzer.</li>
</ol>

<h2>Method &amp; limitations</h2>
<p class="note">Model: all elements fed in parallel at a common plate (as the real antenna is), spreader fan-out geometry (r = 0.08 m plate \u2192 0.30 m @ 2.5 m \u2192 0.35 m @ 5 m), 80 m inverted-L bent at the 5 m spreader with its 14.8 m horizontal leg on bearing 323\u00b0. NEC-2 (<code>nec2dxs5k0</code>, 4nec2 distribution), finite ground \u03b5r = 13, \u03c3 = 8 mS/m with a 64-radial 10 m screen approximation. Elements pruned to series resonance sequentially (80 m first), mimicking a real build. Terrain: LiDAR bare-earth DEM + USGS 1\u2033 merged profiles, 72 azimuths \u00d7 10 km; corrections = downslope tilt credit (\u22643\u00b0, downhill only) + ITU-R P.526 single knife-edge diffraction at each azimuth's horizon, frequency-dependent (capped 25 dB). Caveats: model feed-R reads low because the screen approximation keeps ground loss out of the feed (patterns unaffected \u2014 with a single feed point, matching never changes pattern shape); exact current split between the L and short elements on 17/12/10 m is sensitive to centimeter-level pruning, so treat those azimuth lumps as representative, not exact; bare-earth terrain ignores houses and trees; model files and scripts in <code>Documents\\DXC-Sig9-model</code>, NEC decks openable in 4nec2 (<code>C:\\4nec2\\out\\dxc*.inp</code>).</p>
<h2>Files &amp; reproducibility</h2>
<p>Every input used to generate these results is embedded below — click a filename to expand, copy out what you need. NEC decks: <code>dxc*</code> = as built (80 m L on 323°), <code>stock_*</code> = factory 10–40 m config, <code>legsouth_*</code> = the tested L-rotation variant; all open directly in 4nec2. The bulk outputs — full 1°×5° gain grids (flat and terrain-corrected, CSV + NumPy), 72-azimuth terrain profiles, and the 2 m LiDAR DEM — are too large to embed and live in <code>Documents\\DXC-Sig9-model</code> alongside copies of everything shown here.</p>
%SRCBLOCKS%
<p class="note">To reproduce: run the decks through <code>nec2dxs5k0.exe</code> (4nec2's <code>exe</code> folder — feed it a two-line file naming input and output paths on stdin), or rerun the pipeline: <code>build_dem.py → profiles.py → tune2.py → parse2.py → analyze.py</code>. Python 3.13 with numpy, matplotlib, laspy[lazrs], rasterio, pyproj. The engine runs from <code>C:\\4nec2\\exe</code> with decks in <code>C:\\4nec2\\out</code>.</p>


<h2>Reproduce this study</h2>
<p>Paste the prompt below to an AI agent with shell access (or follow it yourself) to recreate everything on this page from scratch. Data sources are public; local prerequisites are 4nec2 (for its <code>nec2dxs</code> NEC-2 engine) and Python 3.13 with numpy, scipy, matplotlib, laspy[lazrs], rasterio, pyproj.</p>
<details open><summary>reproduction-prompt.txt</summary><pre>
Model the DX Commander Signature 9 vertical with the 80 m inverted-L option at
39.013654, -94.840761 (Shawnee KS) and produce terrain-corrected azimuth and
elevation patterns for the CW segments of 80/40/30/20/17/15/12/10/6 m
(3.525, 7.025, 10.110, 14.025, 18.080, 21.025, 24.895, 28.025, 50.095 MHz).

ANTENNA (as built)
- 9 m pole, all elements parallel-fed at a common plate 0.35 m up; spreader
  fan-out r=0.08 m at the plate, 0.30 m at 2.5 m, 0.35 m at 5 m. Modelling the
  elements as parallel verticals without this fan-out exaggerates coupling.
- Cut chart: 10m 2.45, 12m 2.78, 17m 3.83, 20m 4.82+0.2, 40m 11.15 (folded back
  down from the 9 m top; doubles as 3/4-wave on 15 m); the 30 m element is
  replaced by the 80 m L: 19.5 m total, bent at the 5 m spreader, horizontal
  leg on bearing 341 deg (to the NW lot corner, ~24 m away). Prune elements to
  series resonance SEQUENTIALLY (80 m first), mimicking a real build.
- 64 x 10 m radials ON the ground: NEC-2 GN 0 radial-screen approximation
  (er=13, sigma=8 mS/m). Engine: 4nec2's nec2dxs5k0.exe (stdin: in/out paths).
- With one feed point, matching never changes pattern shape: tune geometry and
  ignore the model feed-R (the screen approximation omits ground-loss R).

PATTERN SAMPLING  <-- do not skip
- RP card: RP 0 90 360 1000 0 0 1.0 1.0  (90 theta x 360 phi, 1 deg steps).
  5 deg azimuth sampling is NOT enough: nulls between the L's lobes are
  narrower than 5 deg and get interpolated into false V-cusps in polar plots.
  1 deg costs ~1.8 s per run. EVERY downstream array is (90, 360).
- The zenith is single-valued. NEC theta=0 and theta=1 both map to el 89/90, so
  carry the true zenith separately: close polar elevation cuts and 3-D apexes
  on the azimuthal mean of the el-89 ring (verified within 0.11 dB of the NEC
  theta=0 value). Otherwise the two halves of a cut end 1 deg apart where the
  pattern is steep and visibly fail to meet - up to 4.6 dB.

AVERAGE GAIN TEST (absolute calibration)
- Re-solve every deck over lossless perfect ground (GN 1) and subtract
  10*log10(hemisphere-average gain) from all its patterns. NEC-2's dense
  parallel-feed junctions under-report input power here by 0.6-3.2 dB.
- The hemisphere integral is sum(G sin(theta)) * dtheta * dphi / (4 pi).
  dphi MUST match the RP azimuth step. Leaving dphi at 5 deg after moving to
  1 deg sampling makes every gain and efficiency wrong by 5x.
- Ground efficiency = avg gain over real ground / avg gain over PEC. Expect
  roughly 25-70% (1.5-6 dB) over er=13, sigma=8 mS/m soil. Anything outside
  10-95% means the integral or a stale input is broken.

TERRAIN SURFACE
- 2 m bare-earth DEM from USGS 3DEP LiDAR LAZ (ground class 2):
  KS_Statewide_2018 tiles A18_15S_UD_3915/3920 (primary, 92M pts) +
  KS_AREA3_NORTHEASTA_2012 tiles 337/338 + KS_JohnsonCo_2006 tiles 626/627,
  all UTM 15N.
- HARMONISE VERTICAL DATUMS BEFORE MERGING: the 2006 and 2012 surveys read
  0.30-0.34 m low against 2018 (geoid-model vintage), measured as the median
  difference over 0.4-2.0M shared cells. Shift the older surveys onto 2018,
  else the 8 m bluff drop carries a ~4% bias (the site sits in 2006 coverage
  while the valley is 2018).
- Beyond LiDAR, sample USGS 1-arcsec DEM from BOTH n40w095 AND n39w095: the
  QTH is only ~1.5 km north of the tile boundary, and using the north tile
  alone silently clamps every southern profile past 1.5 km.
- Prefer LiDAR: fill gaps from the nearest real post within 20 m and only then
  fall back to the 30 m DEM. A 30 m post is meaningless at the 70 m range
  where the east horizon is set; sampling the DEM there put 14 of 72 azimuth
  horizons on coarse data and understated the east wall by 0.2-0.54 deg.
- Site elevation from the LiDAR 7x7 median (253.19 m; the independent USGS DEM
  agrees exactly). A phone GNSS fix read 2.8 m low and 1.4 m off horizontally -
  normal handheld error, and irrelevant anyway since every terrain effect
  depends on differences within one consistent surface.

TERRAIN CORRECTIONS
- 72 azimuth profiles to 10 km with 4/3-earth refraction; smooth the horizon
  mask over 3 azimuth bins.
- Downslope tilt credit (max 3 deg, downhill only) + ITU-R P.526 single
  knife-edge diffraction at each azimuth's horizon (cap 25 dB).
- Both the tilt credit and the knife-edge loss must be INTERPOLATED onto the
  pattern's 1 deg azimuth grid and laterally smoothed (Gaussian, sigma ~3.5
  deg). Looking them up per 5 deg bin stamps 2.5 dB azimuthal steps into grids
  whose raw patterns are smooth to 0.1 dB.
- BLUFF/MESA SPLICE: solve each band twice - over local ground (radial screen)
  and as a mesa model (whole structure raised 8 m over real ground with 8
  explicit base-level radials). Blend per (az, el) cell with a reflection-zone
  tracking weight: the zone a ray uses sits at d = max(h_eff/tan(el),
  lam/(4 sin^2 el)) (specular point or Fresnel scale, whichever dominates);
  read the LiDAR profile over [0.5d, 1.5d]; weight = measured drop / 8 m,
  clipped 0..1, faded toward 0 for d < 60 m (rays landing on the mesa top) and
  smoothed +-7 deg in azimuth for the zone's lateral width. Use h_eff ~4 m for
  the verticals, 15 m for the flat-top, 8 m for T-mode.
- As elevation -> 90 deg the specular point moves directly beneath the antenna
  and the Fresnel zone becomes a centred disc: converge the weight onto its
  azimuthal mean over el 40-85 deg, or the composite is multi-valued at the
  zenith. DX angles (<40 deg) are untouched.
- SOUTHERN RISE (horizontal wires only): the hill climbs +3..6 m through the
  reflection zone across az 80-180, so a 15 m flat-top is effectively ~9-12 m
  there. Re-solve at 9.5 m and blend with weight = measured rise / 5.5 m using
  the same reflection-zone tracking.

ALSO PRODUCE
- Stock 10-40 m configuration (no L, 30 m element 6.74 m restored, re-pruned),
  same terrain treatment.
- JA-path study (az 325, gain vs elevation 0-20 deg). The L's long-wire null
  axis is 341/161, i.e. 16 deg off the JA great-circle bearing.
- Efficiency table and per-band current distributions (NEC segment currents -
  note the currents table prints segment lengths in WAVELENGTHS, not metres -
  grouped per element, dominant element by current moment), plus EZNEC-style
  current-on-geometry envelopes drawn in the plane of the L.
- Loss ledger: far-field ground absorption, tuner loss on ATU bands, radial
  near-field loss, and a 20 ft LMR-400 feed line (matched + SWR-multiplied;
  it is negligible, 0.05-0.18 dB).
- Property siting sweep: parcel polygon and building footprints from Johnson
  County AIMS (maps.jocogov.org Secure/Parcels, layer 152 Property2_PL and 11
  Building_PL - the public viewer's own visitor token plus a Referer header is
  sufficient; set a browser User-Agent or Cloudflare returns 403), streets from
  OpenStreetMap. Score each lot point by mean height above the 280-030
  reflection zone (30-100 m out). Constraints: BACK YARD ONLY - the house front
  faces EAST onto Payne St, so exclude everything east of the house's east wall
  - plus >=4 m house clearance and >=1.5 m inside the lot line.
- SG-230 wire alternatives on 80 and 160 m (3.525 / 1.820) fed at the NW lot
  corner against the tuner's own 8 x 10 m radials. Supports: T1 NW 60 ft tree
  (16 m usable, on the rim), T2 40 ft due east up the hill, T3 60 ft front-yard
  tree. Candidates: L 16 m up + 22 m at az 30; full span T1->T2 (55 m); front
  span T1->T3 (58 m).
- A 20 m half-wave dipole at 15 m in the T1->T3 span (axis az 126, broadside
  36/216), then the same flat-top fed with ladder line to the SG-230:
  differential doublet mode on 40/30/20/17/15/10 m and strapped T-mode (the
  line as a 15 m vertical under the flat-top as a capacity hat) on 80/160 m.

PLOTS
- Azimuth polars at 10 deg elevation with 3 dB rings and an emphasised 0 dBi
  ring; elevation cuts through the EU plane (az 40/220) and JA plane (325/145)
  with both halves solid and the directions labelled on the rim; 3-D surfaces
  (Jet colourscale, radius and colour both gain, floor -21 dBi); an interactive
  rotatable 3-D explorer (Plotly from cdnjs - pin a version that actually
  exists there; 2.35.2 is not published and 404s silently); horizon mask;
  LiDAR cross-sections, relief and planning maps; schematics for the strapped-T
  concept, the mode-switch relay and the catenary rigging.

VALIDATION GATE - build this and run it before every publish
  Silent failures are the main risk in a pipeline this long. Assert and exit
  non-zero on: (1) every grid is (90, 360); (2) no stale raw_*/backup files at
  an old resolution; (3) no NaN and no missing cells above the el=0 row (NEC
  legitimately prints -999.99 at grazing incidence); (4) AGT factors present
  for every deck and within 0.5-5.0; (5) ground efficiency within 10-95%;
  (6) zenith azimuth spread sane; (7) no composite grid exceeding its own raw
  pattern's azimuthal gradients by more than ~2 dB (the splice-seam test);
  (8) published HTML table values matching the grids they claim to show;
  (9) no unreplaced %PLACEHOLDER% tokens outside <pre> blocks; (10) every
  figure newer than the data it depicts; (11) all site pages built.
  Never run pipeline steps with output redirected to /dev/null - masked errors
  left stale 72-bin grids and stale backups in the published set more than once.

Reference implementation, data and the gate itself:
https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns
</pre></details>

<p class="note">Sources: DX Commander Unified User Guide (element cut chart, 80 m L at the 5 m spreader) via <a href="https://static.dxengineering.com/global/images/instructions/dxc-signature-9.pdf">DX Engineering</a> \u00b7 <a href="https://dxcommander.com/wp-content/uploads/2023-Unified-DX-COMMANDER-User-Guide123.pdf">dxcommander.com</a> \u00b7 USGS 3DEP LiDAR &amp; 1\u2033 DEM (n40w095).</p>
</main>
""")
html = html.replace("%HORIZON%", b64("figs/horizon.png"))
html = html.replace("%BLSECT%", b64("figs/bluff_sections.png"))
html = html.replace("%BLARC%", b64("figs/bluff_arc.png"))
html = html.replace("%BLMAP%", b64("figs/bluff_map.png"))
html = html.replace("%PLANAREA%", b64("figs/plan_area.png"))
html = html.replace("%PLANPARCEL%", b64("figs/plan_parcel.png"))
html = html.replace("%SITING%", b64("figs/siting.png"))
html = html.replace("%SUPMAP%", b64("figs/supports_map.png"))
html = html.replace("%CURRENTS%", b64("figs/currents.png"))
html = html.replace("%CURRGEOM%", b64("figs/currents_geom.png"))
html = html.replace("%TMODE%", b64("figs/tmode_diagram.png"))
html = html.replace("%MODESW%", b64("figs/modeswitch.png"))
html = html.replace("%RIGGING%", b64("figs/rigging.png"))
html = html.replace("%STOCKROWS%", "".join(srow(b) for b in ["40","30","20","17","15","12","10","6"]))
html = html.replace("%STOCKPLATES%", splates)
html = html.replace("%JAELEV%", b64("figs/ja_elev.png"))
html = html.replace("%JAHPOL%", b64("figs/ja_hpol.png"))
html = html.replace("%JAFIX%", b64("figs/ja_fix.png"))
html = html.replace("%ROWS%", "".join(row(b) for b in ["80","40","30","20","17","15","12","10","6"]))
html = html.replace("%PLATES%", plates)
html = html.replace("%EXPJSON%", _expjson())
html = html.replace("%P3PLATES%", p3plates)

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

html = html.replace("%UPLATES%", uplates)
html = html.replace("%SPLATES3%", splates3)
html = html.replace("%NOLROWS%", "".join(nolrow(b) for b in ["30","20","17","15","12","10","6"]))
html = html.replace("%SRCBLOCKS%", SRC)
open("report.html","w",encoding="utf-8").write(html)
print("report.html", os.path.getsize("report.html")//1024, "KB")
