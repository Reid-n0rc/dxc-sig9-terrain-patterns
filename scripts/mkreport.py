import base64, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def b64(p): return "data:image/png;base64,"+base64.b64encode(open(p,"rb").read()).decode()
from model2 import B80, G, SPREADERS
S=json.load(open("summary.json")); J=lambda f: json.load(open(f))
MT=J("match.json"); EF=J("efficiency.json"); SH=J("current_share.json"); SN=J("sensitivity.json"); OF=J("onfreq.json")
EL=J("final_el.json"); ELS=J("stock_el.json"); DZ=J("doublet_z.json"); SZ=J("sg230_z.json")
mn=lambda t: t.replace("-","\u2212")
def sg(v): return mn("%+.1f"%v)
def zt(z): return mn("%.0f %s j%.0f"%(z[0],"+" if z[1]>=0 else "-",abs(z[1]))).replace(" \u2212 "," \u2212 ")
SM={r["band"]:r for r in S}
F={"80":3.525,"40":7.025,"30":10.110,"20":14.025,"17":18.080,"15":21.025,"12":24.895,"10":28.025,"6":50.095}
AZD={"EU":40,"JA":325}; NOSOIL=lambda k: [g for g in SN[k] if g not in ("soil","mesh","all")]
def span_(k,n):
    """lowest and highest gain over every antenna assumption, and at the model's own best-match frequency"""
    v=[x for g in NOSOIL(k) for x in SN[k][g][n]]+([OF[k][n]] if k in OF else []); return min(v),max(v)
def mesh_(k): return max(SN[k]["mesh"][n][1]-SN[k]["mesh"][n][0] for n in AZD)
def firm(k): return all(span_(k,n)[1]-span_(k,n)[0]<=2 for n in AZD) and mesh_(k)<=0.5
GNAME={"length":"wire length","bearing":"the leg bearing","order":"the wire order","insulation":"the insulation","owner_sizes":"spreader size","plate":"plate details",
       "spreader_z":"spreader heights","foldbacks":"fold-back details","pole":"pole height","radials":"radial height and wire size","bluff":"how the bluff method treats the radials"}
def cause(k): return GNAME[max(NOSOIL(k),key=lambda g:max(SN[k][g][n][1]-SN[k][g][n][0] for n in AZD))]
# (headline, comment) per band. Empty on purpose: the verdicts for the 324-degree, explicit-radial model are written after its results are read.
# The numbers are filled in from the grids by note(), the chip by firm().
_o=lambda k,n: OF[k][n]
_sp=lambda k,g,n: SN[k][g][n][1]-SN[k][g][n][0]
_ef=lambda b,c: 100*EF["bands"][b][c]
VERDICT={
 "80":("Even in every direction, and lossy","The 80 m wire carries %.0f%% of the current, as intended. With loss in the soil round the radials now in the model, only about %.0f%% of the power leaves as sky wave. The unmeasured details hardly matter here; the soil does. From dry to wet soil the gain toward Europe runs %s to %s dBi. The model never matches well on this band: its best SWR is %.1f, at %.2f MHz."%(SH["80"]["80m L"],_ef("80","ab"),sg(SN["ab_80"]["soil"]["EU"][0]),sg(SN["ab_80"]["soil"]["EU"][1]),MT["ab_80"]["best"],MT["ab_80"]["res"])),
 "40":("Steady, low-angle DX band","The result least affected by anything still unmeasured: under 0.5 dB. Soil moves it by more."),
 "30":("Weak toward Japan","There is no 30 m element. The 80 m and 40 m wires share the current and send most of the power overhead. At 10\u00b0 the pattern has a notch toward Japan, which is also the way the 80 m wire points. Toward Europe the gain is steady; toward Japan it is low on every variation tried."),
 "20":("Modest but dependable","A vertical\u2019s pattern, within 2 dB whatever the unmeasured details turn out to be."),
 "17":("Not settled toward Europe","Wire length moves the gain toward Europe by up to %.1f dB."%_sp("ab_17","length","EU")),
 "15":("A notch toward Japan, depth unknown","The 40 m wire carries %.0f%% of the current and the 80 m wire %.0f%%. Together they leave a notch at 10\u00b0 toward Japan. How deep it is depends on wire lengths, fold-backs and spreader sizes, so the Japan figure is not settled. Toward Europe the gain depends on the leg bearing."%(SH["15"]["40m"],SH["15"]["80m L"])),
 "12":("Not settled","Small changes in wire length move the gain by several dB."),
 "10":("Not settled","The owner reports that 10 m works on the real antenna. In the model the SWR at 28.025 MHz is about %.0f, and Europe sits on the edge of a deep notch: turning the leg by 5\u00b0 moves that gain between %s and %s dBi. At the model\u2019s best match, %.2f MHz, both gains are several dB higher. Don\u2019t read either set as a prediction."%(MT["ab_10"]["swr"],sg(SN["ab_10"]["bearing"]["EU"][0]),sg(SN["ab_10"]["bearing"]["EU"][1]),MT["ab_10"]["res"])),
 "6":("Many lobes","No element is cut for 6 m. Several long wires share the current, and fold-back details alone move the gain by up to %.0f dB."%max(_sp("ab_6","foldbacks",n) for n in AZD)),
}
def verdict(d,b): return "<strong>%s.</strong> %s"%d[b] if b in d else ""
def note(cfg,b,r):
    k=cfg+"_"+b; t=" %s EU / %s JA dBi @10\u00b0; flat-ground peak %.1f dBi at %d\u00b0."%(sg(r["EU10"]),sg(r["JA10"]),r["pk"],r["pkel"])
    if k in OF: t+=" At the model\u2019s best match, %.2f MHz: %s EU / %s JA."%(OF[k]["f"],sg(OF[k]["EU"]),sg(OF[k]["JA"]))
    if "alt" in OF.get(k,{}):
        a=OF[k]["alt"]; t+=" At %.3f MHz: %s EU / %s JA. The model\u2019s SWR is %.1f at %.3f MHz and %.1f at %.3f MHz. Why it sits %.1f MHz high is not known."%(a["f"],sg(a["EU"]),sg(a["JA"]),MT[k]["swr"],F[b],a["swr"],a["f"],MT[k]["res"]-F[b])
    if not firm(k):
        e,j=span_(k,"EU"),span_(k,"JA"); t+=" Across what is still unknown, EU runs %s to %s and JA %s to %s, mostly because of %s."%(sg(e[0]),sg(e[1]),sg(j[0]),sg(j[1]),cause(k))
        if mesh_(k)>0.5: t+=" The numerical solution itself is only good to about %.0f dB here."%max(1,mesh_(k))
    return t
def ofcell(k): return "<td>%.2f</td><td>%s / %s</td>"%(OF[k]["f"],sg(OF[k]["EU"]),sg(OF[k]["JA"])) if k in OF else "<td>no element</td><td>\u2014</td>"
CHIP={True:("#0f7a3d","#e4f3ea","\u25b2 steady"),False:("#9a6a00","#f7efdc","\u25c6 not settled")}
def rng_(k,n): return "%s to %s"%tuple(sg(v) for v in span_(k,n))
def rangerow(k):
    so=lambda n: "<td>%s to %s</td>"%tuple(sg(v) for v in SN[k]["soil"][n]); return "<tr><td>%s m</td><td>%s</td>%s%s</tr>"%(k[3:],cause(k),so("EU"),so("JA"))
def bearings():
    """as-built gain at 10 degrees for each leg bearing solved, and the bands whose lowest or highest gain is not at an end or the nominal"""
    import numpy as np
    g=np.load("bearing_grids.npz"); r=np.load("refined.npz"); q=sorted({float(k.split("_")[2]) for k in g.files}|{float(B80)}); out={}
    for b in F:
        for n,a in AZD.items(): out[b,n]=[float((r["ab_"+b] if x==B80 else g["ab_%s_%g"%(b,x)])[10,a]) for x in q]
    return q,out
BQ,BV=bearings(); BMAIN=[BQ[0],float(B80),BQ[-1]]
def bearrow(b): return "<tr><td>%s m</td>%s</tr>"%(b,"".join("<td>%s</td>"%sg(BV[b,n][BQ.index(x)]) for n in AZD for x in BMAIN))
def bearnote():
    """say so if an in-between bearing is lower or higher than all three in the table, by more than rounding"""
    t=[]; full={"EU":"Europe","JA":"Japan"}
    for b in F:
        for n in AZD:
            v=dict(zip(BQ,BV[b,n])); m=[v[x] for x in BMAIN]
            for x in BQ:
                if x not in BMAIN and (v[x]<min(m)-0.05 or v[x]>max(m)+0.05): t.append("%s m toward %s is %s at %g\u00b0 (%s)"%(b,full[n],"lower" if v[x]<min(m) else "higher",x,sg(v[x])))
    mid=" and ".join("%g\u00b0"%x for x in BQ if x not in BMAIN)
    return "The model was also solved at %s. "%mid+("Outside the range of the three columns: "+"; ".join(t)+"." if t else "No gain there falls outside the range of the three columns.")
def row(b):
    r=SM[b]; c=CHIP[firm("ab_"+b)]
    return ("<tr><td>%s m</td><td>%.3f</td><td>%.1f @ %d\u00b0</td><td>%+.1f</td><td>%s</td><td>%+.1f</td><td>%s</td><td>%+.1f</td><td>%+.1f</td>%s"
            "<td><span class='chip' style='--cfg:%s;--cbg:%s'>%s</span></td></tr>") % (
            b,F[b],r['pk'],r['pkel'],r['EU10'],rng_("ab_"+b,"EU"),r['JA10'],rng_("ab_"+b,"JA"),r['SA10'],r['VK10'],ofcell("ab_"+b),c[0],c[1],c[2])
def nolrow(b):
    a,n=_CF[b+"_flat"],_CS[b+"_flat"]; pk=_np.unravel_index(_np.argmax(n),n.shape)
    return mn("<tr><td>%s m</td><td>%+.1f \u2026 %+.1f</td><td>%+.1f \u2026 %+.1f</td><td>%.1f dBi @ el %d\u00b0</td></tr>" % (
        b, a[10].min(), a[10].max(), n[10].min(), n[10].max(), n[pk], pk[0]))
SS=json.load(open("stock_summary.json")); SSM={r["band"]:r for r in SS}
SVERDICT={
 "40":("Clean ring","%.1f dB below the as-built antenna toward Europe and %.1f dB toward Japan."%(SM["40"]["EU10"]-SSM["40"]["EU10"],SM["40"]["JA10"]-SSM["40"]["JA10"])),
 "30":("The clear gain from removing the L","With its own element back, 30 m becomes a normal low-angle vertical, about %.0f dB better toward Japan than as built."%(SSM["30"]["JA10"]-SM["30"]["JA10"])),
 "20":("Not settled at the CW frequency","The model is off match at 14.025 MHz (SWR about %.0f), where small changes in wire length matter. At its best match it is within %.1f dB of as built."%(MT["st_20"]["swr"],max(abs(_o("st_20",n)-_o("ab_20",n)) for n in AZD))),
 "17":("Not settled","Wire length moves the gain by up to %.0f dB. At the model\u2019s best match it is within %.1f dB of as built."%(max(_sp("st_17","length",n) for n in AZD),max(abs(_o("st_17",n)-_o("ab_17",n)) for n in AZD))),
 "15":("Low at 10\u00b0 in the model, not settled","There is no 15 m element: the 40 m wire works on its third harmonic and sends most of the power high. With the owner\u2019s first spreader sizes instead of the MK2 sizes the gain is up to %.0f dB higher, so don\u2019t rely on this figure."%max(_sp("st_15","owner_sizes",n) for n in AZD)),
 "12":("Not settled","Wire length moves the gain by up to %.0f dB. At the model\u2019s best match it is within %.1f dB of as built."%(max(_sp("st_12","length",n) for n in AZD),max(abs(_o("st_12",n)-_o("ab_12",n)) for n in AZD))),
 "10":("Not settled","At 28.025 MHz the model\u2019s SWR is about %.0f and Europe falls in a deep notch. At the model\u2019s best match the gains are %.0f dB and %.0f dB higher. Neither set is a prediction."%(MT["st_10"]["swr"],_o("st_10","EU")-SSM["10"]["EU10"],_o("st_10","JA")-SSM["10"]["JA10"])),
 "6":("Not usable as a prediction","No element is cut for 6 m, and the gain moves by more than 10 dB with small changes."),
}
def srow(b):
    r=SSM[b]; c=CHIP[firm("st_"+b)]
    return ("<tr><td>%s m</td><td>%.3f</td><td>%.1f @ %d°</td><td>%+.1f</td><td>%s</td><td>%+.1f</td><td>%s</td><td>%+.1f</td><td>%+.1f</td>%s"
            "<td><span class='chip' style='--cfg:%s;--cbg:%s'>%s</span></td></tr>") % (
            b,F[b],r['pk'],r['pkel'],r['EU10'],rng_("st_"+b,"EU"),r['JA10'],rng_("st_"+b,"JA"),r['SA10'],r['VK10'],ofcell("st_"+b),c[0],c[1],c[2])
splates=""
for b in ["40","30","20","17","15","12","10","6"]:
    c=CHIP[firm("st_"+b)]
    splates+="""
<section class="plate">
  <div class="phead"><h3>%s m <span class="freq">%.3f MHz CW · stock</span></h3>
  <span class="chip" style="--cfg:%s;--cbg:%s">%s</span></div>
  <p class="pnote">%s</p>
  <div class="figs">
    <figure><img src="%s" alt="stock %sm elevation pattern"></figure>
    <figure><img src="%s" alt="stock %sm azimuth pattern at 10 degrees"></figure>
  </div>
</section>""" % (b,F[b],c[0],c[1],c[2],verdict(SVERDICT,b)+note("st",b,SSM[b]),b64("figs/sel_%s.png"%b),b,b64("figs/saz_%s.png"%b),b)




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
_CF = _np.load("corrected.npz"); _CS = _np.load("stock_corrected.npz")
def _cells(g, el5too=True):
    c = [g[10,40], g[5,40], g[10,325], g[5,325], g[10,150], g[10,250]]
    return "".join("<td>%+.1f</td>" % v for v in c)
def _lobe(g, az=40):
    col = g[:, az]; return int(_np.argmax(col))
def wire_row(label, key):
    z = zt(SZ[key])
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
    c=CHIP[firm("ab_"+b)]
    plates+="""
<section class="plate">
  <div class="phead"><h3>%s m <span class="freq">%.3f MHz CW</span></h3>
  <span class="chip" style="--cfg:%s;--cbg:%s">%s</span></div>
  <p class="pnote">%s</p>
  <div class="figs">
    <figure><img src="%s" alt="%sm elevation pattern"></figure>
    <figure><img src="%s" alt="%sm azimuth pattern at 10 degrees"></figure>
  </div>
</section>""" % (b,F[b],c[0],c[1],c[2],verdict(VERDICT,b)+note("ab",b,SM[b]),b64("figs/el_%s.png"%b),b,b64("figs/az_%s.png"%b),b)

def _esc(p):
    return H.escape(open(p, encoding="utf-8", errors="replace").read())
def _srcgroup(title, folder, exts):
    out = ["<h3 class=\'srch\'>%s</h3>" % title]
    for f in sorted(os.listdir(folder)):
        if f.endswith(exts):
            out.append("<details><summary>%s</summary><pre>%s</pre></details>" % (f, _esc(folder + "/" + f)))
    return "\n".join(out)
import html as H
SRC  = _srcgroup("NEC-2 input decks", "bundle/nec", (".inp",))
SRC += _srcgroup("Python pipeline", "bundle/scripts", (".py",))
SRC += _srcgroup("Lengths, band summaries, horizon mask", "bundle/data", (".json", "horizon_profiles.csv"))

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
figcaption{font-size:.88rem;color:#52514e;padding:6px 2px 0;}
.figs.even{grid-template-columns:1fr 1fr;}
@media(max-width:720px){.figs.even{grid-template-columns:1fr;}}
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
.warn{border:1px solid #9a6a00;border-left-width:4px;border-radius:5px;padding:10px 14px;max-width:70ch;font-size:.93rem;}
.pbar{display:flex;gap:10px;margin:10px 0;align-items:center;flex-wrap:wrap;}
.pbar button,.pbar a{font-family:"JetBrains Mono",monospace;font-size:.8rem;padding:7px 14px;border:1px solid var(--accent);border-radius:5px;background:var(--card);color:var(--accent);text-decoration:none;cursor:pointer;}
:root:not([data-theme="light"]) .pbar button,:root:not([data-theme="light"]) .pbar a{background:transparent;}
.srch{margin-top:26px;font-size:1.05rem;}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
"""

html = ("""<title>Signature 9 Terrain Patterns</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Semi+Condensed:wght@600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500&display=swap">
<style>""" + CSS + """</style>
<main>
<div class="warn" role="note" id="sitewarn" style="max-width:none;margin:22px 0;"><strong>Provisional: don't act on these results yet (9 December 2026).</strong> The effect of the bluff is still an approximation that has not been checked. A separate simulation with the radials on the real slope (openEMS) now has results, and it disagrees with that approximation. On 20, 17, 12 and 10 m it gives %OEMS_JA% dB of terrain gain toward Japan at 10\u00b0, where the method used on this site gives %OEMS_JABLUFF% dB. It also shows a loss of %OEMS_UP% dB toward the south-east, uphill, which the method used here cannot show. The gains on this site have not been changed to match, and neither model has been checked against a measurement. <a href="#openems">The comparison and its limits</a>. <strong>Changed on 9 December 2026:</strong> two errors in the results published before were corrected. The 80 m leg runs at 324\u00b0 true (read with a phone compass), not the 345.6\u00b0 assumed before. The 64 radials are now modelled as wires over lossy soil; NEC\u2019s radial-screen shortcut left out ground loss near the antenna. As built, gains at 10\u00b0 toward Europe and Japan moved by 2 dB or less on 80, 40, 20, 17, 12 and 6 m. They fell by 3 to 11 dB on 15 and 10 m, and by 3 dB on 30 m toward Japan.</div>
<div class="kicker">Antenna \u00b7 Terrain \u00b7 Propagation study</div>
<h1>Signature 9 Terrain Patterns</h1>
<div class="byline">N0RC \u00b7 39.013654 \u221294.840761 \u00b7 253 m ASL \u00b7 DX Commander Signature 9 + 80 m inverted-L (leg \u2192 %LEG%\u00b0 true, read by the owner with a phone compass) \u00b7 64 \u00d7 10 m radials \u00b7 NEC-2 + LiDAR + USGS 1\u2033 DEM \u00b7 2026-12-09</div>

<div class="repo"><a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns" target="_blank">◆ Source &amp; data on GitHub</a><a href="https://reid-n0rc.github.io/dxc-sig9-terrain-patterns/" target="_blank">◆ Live page</a></div>
<h2>Why DX is hard from this QTH</h2>
<div class="cards">
<div class="card"><span class="no">FINDING 1 \u2014 TERRAIN</span><br><b>You live on a north-facing slope</b><p>The horizon is a clean 0.4\u20130.65\u00b0 toward Europe and Japan, and the ground falls away that way. A close rise to the east and a ridge 1.1 km south lift it to about 2\u20132.9\u00b0 from 080\u00b0 to 200\u00b0, which costs gain toward Africa, the Caribbean and South America at the lowest angles. It drops to 1.0\u00b0 toward VK/ZL, which costs nothing at 10\u00b0.</p></div>
<div class="card"><span class="no">FINDING 2 — THE 80 m L</span><br><b>The L radiates on every band, and spoils 30 m</b><p>The wire stays connected on every band. It carries %SH80%% of the current moment on 80 m, %SH30%% on 30 m and %SH12%% on 12 m. It makes 30 m fire almost straight up. On 30 and 15 m it also leaves a notch at low angles toward Japan, the way the wire points. Whether it helps or hurts 17, 12 and 10 m is not settled.</p></div>
<div class="card"><span class="no">FINDING 3 \u2014 GROUND PHYSICS</span><br><b>Average soil caps low-angle gain</b><p>Below ~6\u00b0 elevation, a ground-mounted vertical's gain is set by Fresnel reflection in the far field \u2014 terrain your 64 radials can't reach. Over NE Kansas soil (\u03b5r\u224813, \u03c3\u22488 mS/m) that costs ~4\u20136 dB at 5\u00b0 versus salt water. More radials can't change that part. Nearer in, the soil round the radials absorbs power too, most on 80 m, where only about %EF80%% of the power leaves as sky wave in this model.</p></div>
</div>
<p><strong>Net effect:</strong> as built, the dependable bands are 80, 40 and 20 m, at about %LOWR% dBi toward Europe and Japan at 10°. 30 m is weak toward Japan (%JA30% dBi at 10°). So is 15 m in the model, though that figure is not settled. 17, 12, 10 and 6 m move by several dB with details that have not been measured. Removing the 80 m L clearly helps only 30 m toward Japan. A high flat-top would add far more toward Europe, but only if suitable supports exist, and they have not been confirmed. <a href="upgrades.html">The plan →</a></p>
<p class="warn"><strong>How firm is this?</strong> Every unmeasured detail was varied over a plausible range. Bands marked ▲ move by 2 dB or less toward Europe and Japan. Bands marked ◆ move by more, so don't compare them or act on them yet. Soil adds its own uncertainty and is shown separately. It is largest on 80 m, where dry to wet soil spans %SOIL80% dBi toward Europe. It moves both versions of the antenna in the same direction.</p>

<h2>Terrain horizon</h2>
<figure><img src="%HORIZON%" alt="horizon angle vs azimuth"></figure>
<p class="note"><strong>Elevation data, reach, and validation.</strong> Profiles run to <strong>10 km</strong> on 72 azimuths with 4/3-earth refraction. The bare-earth DEM is a 2 m grid built from <strong>three USGS 3DEP LiDAR surveys</strong> — KS Statewide 2018 (92 M ground points, the primary source), AREA3 NE-A 2012 (4.3 M) and Johnson County 2006 (0.9 M) — merged after <strong>vertical-datum harmonisation</strong>: the two older surveys read 0.30–0.34 m low against 2018 (a GEOID03-vs-GEOID12B-class offset measured over 0.4–2.0 M shared cells) and were shifted onto the 2018 datum before merging. Coverage is 90% of a 5 × 10 km area; remaining gaps are nearest-filled where a real post lies within 20 m, and only beyond that does the profile fall back to the USGS 1-arc-second DEM — sampled from <em>both</em> the n40w095 and n39w095 tiles, since the QTH sits 1.5 km north of their boundary. Site elevation 253.19 m, from the LiDAR 7×7 median, and matching the USGS DEM (a useful consistency check, though that DEM may share LiDAR source data); a phone GNSS fix at the base read 250.4 m (2.8 m low — normal handheld vertical error) and placed the mast within 1.4 m horizontally of the modelled position. Absolute elevation barely matters in any case: every terrain effect here depends on the <em>difference</em> between the site and its surroundings, which comes from one internally consistent surface. What sets the horizon, by sector: the close rise 70–110 m east (2.2–3.1° at az 80–140°); the ridge 0.95–1.3 km south-southwest (289–299 m, 1.9–2.6°); and low rises at 1.5–1.8 km across the north half, leaving only 0.4–0.5° toward EU and JA. Two larger hills are in the data but do not set the horizon: the 303–312 m hill 1.5–1.9 km south is masked by the closer ridge in front of it, and the 300–312 m hills 3.9–4.2 km ENE are hidden by nearer ground on almost every bearing. More LiDAR would change nothing — 30 m posts resolve distant ridgelines to under 0.05° of horizon angle; LiDAR earns its keep only in the first few hundred metres, where the bluff geometry lives.</p>


<h2>The bluff edge</h2>
<p>The antenna stands on the rim of the Clear Creek valley: the 2 m LiDAR grid shows ground breaking away within the first 4–10 m of the base — down ~6.5 m by 20 m out, onto a bench averaging 6–9 m below from 30 to 150 m out, between about 280° and 020°. At 10° that is where 10 m signals reflect. Longer waves and lower angles reflect farther out: about 180 m away on 20 m at 10°, and 700 m at 5°, where the ground has risen again. The drop shrinks quickly beyond that: 5.5 m at 030° and only 2.3 m on the 040° path to Europe, so the ground toward Japan drops far more than the ground toward Europe. Toward SA (150°) the ground <em>rises</em> instead. The given coordinates land exactly on the rim; site 253.3 m ASL.</p>
<div class="figs">
<figure><img src="%BLSECT%" alt="LiDAR cross sections"></figure>
<figure><img src="%BLARC%" alt="ground drop at 60 m by bearing"></figure>
</div>
<figure><img src="%BLMAP%" alt="LiDAR relief map around the antenna"></figure>
<p class="note"><strong>Terrain model (applied to every number and plot on this page):</strong> the antenna and its 64 radials lie on the ground at the top of the bluff, so the wire currents come from one solution on local ground. The far field is then worked out twice: with the reflecting ground level with the base, and with it 8 m lower. The radials lie on the local soil, so they keep reflecting from it in both. The second calculation adds the direct and ground-reflected rays from every wire segment, radials included; with no drop it matches NEC’s own pattern within %HYB% dB. The two are blended for each azimuth and elevation, at every bearing, by how far the ground has dropped where that ray reflects: the zone each ray actually uses sits at d = max(h/tanθ, λ/4sin²θ) (specular point or Fresnel-zone scale, whichever dominates), the LiDAR profile is read there, and the weight is the measured drop toward the valley over the full 8 m bluff height — faded for zones under 60 m (the mesa top) and smoothed ±7° in azimuth for the reflection zone’s lateral width. Horizontal wires get the mirror treatment where the ground rises (re-solved at 9.5 m effective height, rise/5.5 m weight). The horizon knife-edge (ITU-R P.526) uses a 3-bin smoothed horizon and the same lateral smoothing. All patterns Average-Gain-Test normalized. All gains are dBi — referenced to an isotropic radiator (subtract 2.15 dB for dBd vs a free-space half-wave dipole); configurations are compared against each other rather than an abstract reference because any real reference antenna over this ground would carry its own terrain gains and losses. A quantitative seam audit (azimuthal first-differences vs raw-component gradients) finds no splice artifacts beyond ~2 dB residuals at genuine terrain transitions. <strong>This terrain method is an approximation and has not been checked against on-air measurements or a ray-tracing tool.</strong> In this model the whole terrain correction changes the as-built gain at 10° by %HILLJA% dB toward Japan and %HILLEU% dB toward Europe, depending on the band. A second model, with the radials lying on the real slope, has been <a href="#openems">solved in openEMS</a>. On 20, 17, 12 and 10 m at 10° it gives %OEMS_JA% dB toward Japan and %OEMS_EU% dB toward Europe as the terrain effect, and a loss toward the south-east. The numbers on this page do not include it.</p>

<h2>Band summary \u2014 terrain-corrected gain at 10\u00b0 elevation (dBi)</h2>
<div class="twrap"><table>
<tr><th>Band</th><th>Freq MHz</th><th>Flat-ground peak dBi @ el</th><th>EU (40\u00b0), nominal</th><th>EU, lowest to highest</th><th>JA (325\u00b0), nominal</th><th>JA, lowest to highest</th><th>SA (150\u00b0)</th><th>VK (250\u00b0)</th><th>Model matches best at (MHz)</th><th>EU / JA there</th><th>Confidence</th></tr>
%ROWS%
</table></div>
<p class="note">Gains toward the four regions include terrain and the bluff; the peak column is over flat ground. The model uses the chart wire lengths without tuning, so its bands sit up to a few percent away from the CW frequencies. On a narrow band that matters: compare the gains at the CW frequency with those at the model’s own best match. %SWRNOTE% DX arrival angles on these paths concentrate between 1° and 12°.</p>
<h3 class="srch">How much could these numbers move?</h3>
<p>The nominal gain uses our best value for every input. <strong>Lowest to highest</strong> is the range when each unmeasured or assumed detail is changed one at a time: wire length (−1% to +3.5%), leg bearing (%BLO%° to %BHI%°), wire order, insulation, plate and spreader sizes and heights, fold-back details, pole height, radial height in the model (10 to 50 mm) and wire size, and how the bluff method treats the radials. It also includes the gain at the model’s best-match frequency. It does not include soil, which is shown here separately, or errors in the terrain method itself.</p>
<div class="twrap"><table><tr><th>Band, as built</th><th>Largest cause of the range</th><th>EU, dry to wet soil</th><th>JA, dry to wet soil</th></tr>
%SENSROWS%
</table></div>
<p class="note">Changes were made one at a time, so a combination could move further. Using the owner’s first size estimate (9 in and 6 in spreaders) instead of the MK2 sizes moves as-built gains by up to %OWNMAX% dB. The largest change is on %OWNBAND%, in a deep notch, where any small change moves the gain a lot.</p>
<h3 class="srch">If the 80 m leg points a few degrees differently</h3>
<p>The leg bearing, %LEG%° true, was read with a phone compass. The ±5° used here is our allowance for that reading’s error, not a measured accuracy. Gain at 10°, as built, with the leg at each bearing:</p>
<div class="twrap"><table><tr><th>Band</th>%BEARHEAD%</tr>
%BEARROWS%
</table></div>
<p class="note">%BEARNOTE% In the model the wires round the pole turn with the leg, so the stock antenna shifts slightly too. That is included in its range.</p>

<h2>Patterns by band</h2>
<p>Each plate: terrain-corrected elevation cuts along the four principal DX bearings (dashed = best-case flat-ground envelope), and the azimuth pattern at 10\u00b0 elevation. The main line is the nominal leg bearing, %LEG%\u00b0. Shading (elevation) and thin lines (azimuth) show the leg at %BLO%\u00b0 and %BHI%\u00b0. North-up compass polar; radial scale \u221220\u2026+12 dBi.</p>
%PLATES%


<h2>Stock patterns — cuts &amp; 3-D</h2>
<p>The stock configuration in the same views and conventions as the as-built and upgrade sets: EU plane (40°/220°) and JA plane (325°/145°) cuts with 3 dB rings, and the full hemisphere. 40 and 30 m are steady, even rings. The other bands depend on details that are not settled.</p>
%SPLATES3%

<h2>The 80 m L experiment \u2014 what disconnecting it buys you</h2>
<p>Same antenna with the stock 30 m element restored and the L removed (flat ground, 10\u00b0 elevation, lowest to highest gain around the compass):</p>
<div class="twrap"><table>
<tr><th>Band</th><th>With L \u2014 g@10\u00b0 range (dBi)</th><th>Without L \u2014 g@10\u00b0 range</th><th>Without L \u2014 pattern peak</th></tr>
%NOLROWS%
</table></div>
<p><strong>Read:</strong> 30 m changes from an upward-firing pattern to an even low-angle ring. Toward Japan, that improvement is larger than the uncertainty. No other difference in this table is: on 20, 17 and 12 m the two versions come within %BMGAP% dB of each other toward Europe and Japan at the model’s own best match.</p>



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
      for(var ia=0,N=g[ie].length;ia<=N;ia++){
        var j=ia%N, az=(90-ia*360/N)*Math.PI/180, r=g[ie][j]-FLOOR;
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
<p>The same as-built, terrain-and-bluff-refined patterns in two more views: classic polar elevation cuts through the two planes that matter — the EU plane (az 40° on the right half, its reciprocal 220° on the left) and the JA plane (325° right / 145° left), directions labeled on the rim — with 3 dB rings and the 0 dBi circle emphasized; and the full 3-D hemisphere, radius and color both carrying gain (floor −21 dBi), viewed from the south-west with north and east marked.</p>
%P3PLATES%

<h2>Stock 10–40 m configuration</h2>
<p>The same antenna with the 80 m inverted-L removed and the factory 30 m element restored — the Signature 9 as it ships. Cut lengths, fold-backs included: %STLEN%. All patterns terrain-corrected over the same LiDAR + DEM profiles.</p>
<div class="twrap"><table>
<tr><th>Band</th><th>Freq MHz</th><th>Flat-ground peak dBi @ el</th><th>EU (40°), nominal</th><th>EU, lowest to highest</th><th>JA (325°), nominal</th><th>JA, lowest to highest</th><th>SA (150°)</th><th>VK (250°)</th><th>Model matches best at (MHz)</th><th>EU / JA there</th><th>Confidence</th></tr>
%STOCKROWS%
</table></div>
<p><strong>Read:</strong> only two differences are larger than the ranges. On 30 m toward Japan stock is about %GAIN30% dB better at 10°. On 40 m as built is better, by less than 1 dB. Toward Europe on 30 m the two are within %EU30GAP% dB at 10°; at 5° stock is %EU30L% dB ahead, but no range was worked out at 5°. On 20 m and from 17 through 6 m the ranges overlap, so the model can’t rank the two versions.</p>
%STOCKPLATES%


<h2>Efficiency</h2>
<p>Every gain figure on this page is <strong>Average-Gain-Test normalized</strong>: each model is re-solved over lossless perfect ground, where the hemisphere average should be exactly 1. These models score %AGTLO%–%AGTHI%, so the correction is at most %AGTDB% dB. The hemisphere average over real ground is then the fraction of power that leaves as sky wave.</p>
<div class="twrap"><table>
<tr><th>Band</th><th>As built</th><th>Stock</th></tr>
%EFFROWS%
</table></div>
<p class="note">These figures are for lossless wire over εr = 13, σ = 8 mS/m soil. They include loss in the soil under and around the radials, but not conductor loss or tuner loss. A high figure is not the same as a good DX antenna: as built, 30 m scores %EF30%% <em>because</em> it fires upward, where the ground absorbs little, while stock 30 m scores %EFS30%% because it sends its power low, across lossy soil. Judge the antenna by its gain at 5–10°.</p>
<h2>Current distribution on the wires</h2>
<figure><img src="%CURRENTS%" alt="current distribution along each element for all nine bands"></figure>
<figure><img src="%CURRGEOM%" alt="current envelopes drawn on the antenna geometry, per band"></figure>
<h3 class="srch">The loss ledger — where the decibels actually go</h3>
<p>Ranked budget for one watt leaving the radio (as built, typical band):</p>
<div class="twrap"><table>
<tr><th>Loss mechanism</th><th>Size</th><th>Comment</th></tr>
<tr><td>Ground absorption, near and far</td><td><strong>%LOSS% dB</strong></td><td>The dominant term — the efficiency table above. Low-angle vertical-pol energy grazing εr=13 soil near the pseudo-Brewster angle. Fixed by geography; only salt water removes the far part.</td></tr>
<tr><td>Pattern misplacement (L bands)</td><td>several dB toward DX</td><td>Not ohmic loss, but power sent to 40–90° elevation, worst on 30 m, is spent, not delivered. This is why the as-built antenna “measures efficient” on 30 m yet can’t work DX there.</td></tr>
<tr><td>Tuner loss (bands without an element, such as 30 and 6 m as built; SG-230 on 160 m)</td><td>0.5 – 2 dB (160 m: 1 – 3 dB)</td><td>L-networks matching reactive loads; worst on 160 m into ~10 Ω.</td></tr>
<tr><td>20 ft LMR-400 feed line</td><td><strong>0.05 – 0.18 dB matched</strong>; 0.2 – 0.8 dB even at 10:1 SWR</td><td>Innocent. Matched loss at 3.5/28/50 MHz is 0.05/0.13/0.18 dB; SWR multiplication barely registers on a run this short. On bands with SWR below 2 the whole line costs less than 0.2 dB.</td></tr>
<tr><td>Conductor loss (elements, radials)</td><td>&lt; 0.1 dB</td><td>Negligible at HF wire gauges.</td></tr>
</table></div>
<p class="note">Takeaway: nothing in the shack or the feed system is worth chasing — the budget is dominated by dirt physics and, on the L-polluted bands, by pattern shape. The levers that move real decibels are antenna height and where the main lobe points.</p>
<p>The first figure plots |I| against distance along each element; the second draws the same currents on the antenna, viewed side-on in the plane of the L. The L carries %SH80%% of the current moment on 80 m, as designed, %SH30%% on 30 m, and %SHREST%% on the other bands. (Opposing currents in a fold-back cancel, and are counted that way.) A parallel-fed vertical always radiates as a group.</p>

<h2>The path to Japan</h2>
<div class="cards">
<div class="card"><span class="no">JA — 1</span><br><b>The low bands are dependable</b><p>At 10° the model gives %JA40% dBi toward Japan on 40 m and %JA20% on 20 m. The unmeasured details move these by less than 1 dB; the soil can move them more.</p></div>
<div class="card"><span class="no">JA — 2</span><br><b>30 m is the problem band</b><p>It shows %JA30% dBi at 10° and %JA30L% dBi at 5°, where many Japan signals arrive. Restoring the 30 m element brings these to %JAS30% and %JAS30L% dBi.</p></div>
<div class="card"><span class="no">JA — 3</span><br><b>The hill adds little in this model</b><p>Toward 325° the horizon is only 0.4° and the ground falls away by about 8 m. In the model the terrain changes the as-built gain toward Japan at 10° by %HILLJA% dB, depending on the band. The results published before 9 December gave it 3 to 6 dB on 15, 12 and 10 m. This part is an approximation. <strong>The direct model disagrees:</strong> with the radials on the real slope, openEMS gives %OEMS_JA% dB toward Japan at 10° on 20, 17, 12 and 10 m, more than this card says. On 15 m both models have a null toward Japan and neither figure is settled. <a href="#openems">Details and limits</a>.</p></div>
</div>
<div class="figs">
<figure><img src="%JAELEV%" alt="gain toward JA vs arrival angle, all bands"></figure>
<figure><img src="%JAHPOL%" alt="horizontally polarised gain of the whole antenna by compass bearing"></figure>
</div>
<p>The same comparison with the L removed, at the lower 5° angle:</p>
<figure><img src="%JAFIX%" alt="JA gain at 5 degrees, as built and stock"></figure>
<p><strong>Read:</strong> toward Japan, removing the L helps 30 m a great deal. On the other bands the differences are smaller than the uncertainty, so the bars there don’t show which version is better. The as-built 10 m figures in particular are for a frequency where the model is far off match. Turning the L to run south was also tried: it recovers about %LEGS30% dB on 30 m at 10°, less than restoring the 30 m element does. It also removes the 15 m notch toward Japan in the model, but no ranges were worked out for that variant.</p>


<h2>The property — planning view</h2>
<figure><img src="%PLANAREA%" alt="neighborhood planning map"></figure>
<p>Parcel lines (white) and building footprints from Johnson County AIMS; streets from OpenStreetMap; relief from the LiDAR. Red boundary: 6362 Payne St (0.23 ac). The lot itself drops ~8 m from the SE street corner (~255 m) to the NW creek corner (~247 m); the 80 m L leg (orange) is drawn at %LEG%° true, read by the owner with a phone compass.</p>
<figure><img src="%PLANPARCEL%" alt="close-up of the lot with 1 m contours"></figure>

<h2>Is there a better spot in the back yard?</h2>
<figure><img src="%SITING%" alt="siting score heatmap over the parcel"></figure>
<p><strong>No — the mast is already on the money.</strong> Scoring every point of the lot by its mean height above the JA/EU reflection zone (280–030° arc, 30–100 m out), restricted to the <strong>back yard</strong> — the creek side, west and north of the house, since the front faces east onto Payne St — with ≥4 m house clearance and ≥1.5 m inside the lot line: the current spot scores 6.82 m, and the best permitted alternative (5.2 m away toward 167°, on ground 1.0 m higher) scores 7.48 m. That 0.66 m edge is worth perhaps 0.2–0.4 dB at low angles — nowhere near enough to justify re-laying 64 radials. Note the heat map’s brightest cells lie east of the house: that is the front yard, higher ground but off the bluff rim and excluded from candidates. The whole west strip along the rim is within ~1 dB of optimal; the NW corner is already over the edge and falling.</p>

<h2>Lowering the 20 m takeoff: the tree dipole</h2>
<p class="warn"><strong>Provisional.</strong> This design assumes a 15 m high wire on an axis of 126° between two supports 42 m apart. Two attempts to survey the trees failed, so those supports are <em>not confirmed</em>. A different span or height changes both the gain and the direction. Don't buy parts for it until the supports are measured.</p>
<p>The 20 m radiation angle cannot be tuned down at the vertical’s base — a ground-mounted vertical’s lobe is set by Fresnel reflection off the far-field soil. More radials, pruning, or re-siting don’t move it. Height does. A λ/2 dipole (10.3 m, ~69 Ω direct coax feed) hung at 15 m in the assumed T1→T3 span is 0.70 λ high: main lobe toward Europe at <strong>%DIPLOBE%°</strong>, broadside az 36°/216° — aimed almost exactly at Europe. (The other lobe, 216°, is 25–40° off the short path to Australia and New Zealand.)</p>
<div class="twrap"><table>
<tr><th>20 m @ 14.025 (terrain + bluff, AGT-normalized)</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th><th>main lobe</th></tr>
%DIPROWS%
</table></div>
<p><strong>About %DIPGAIN% dB more toward Europe at 10° than the as-built vertical</strong>, if the span exists, because a high horizontal antenna escapes the vertical-polarization Brewster loss entirely and the 15 m height (0.70 λ) puts the first lobe right in the DX window. The trade: the dipole’s endfire nulls lie near az 126°/306°, so JA stays the vertical’s job (19° off the null axis, %DIPJA% dBi). Run both: dipole for EU/VK on 20 m, vertical for JA and the omni duties. The same span can later carry 17 m and 15 m fan elements off the same feed point — each would land similar low-angle gains broadside.</p>

<h2>Ladder line to the dipole + SG-230: the doublet</h2>
<p class="warn"><strong>Provisional.</strong> This design assumes a 15 m high wire on an axis of 126° between two supports 42 m apart. Two attempts to survey the trees failed, so those supports are <em>not confirmed</em>. A different span or height changes both the gain and the direction. Don't buy parts for it until the supports are measured.</p>
<p>Feeding the same 10.3 m flat-top with ladder line to the SG-230 would make one wire cover many bands. Two modes, both modeled through the full pipeline (AGT-normalized, terrain + bluff):</p>
<div class="twrap"><table>
<tr><th>Doublet mode (differential)</th><th>Z at the wire</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
%DBROWS%
</table></div>
<p>Broadside (az 36°/216°) stays on Europe as the lobes sharpen with frequency: <strong>%DBEU% dBi toward EU at 10° from 30 m up</strong>, %DBADV% dB past the as-built vertical. The fixed trade is the endfire null axis (126°/306°): Japan belongs to the vertical on every doublet band.</p>
<p class="note"><strong>Southern-rise correction (applied to all horizontal-wire SA columns):</strong> the hill climbs +3 to +6 m through the 30–150 m reflection zone across az 80–180°, so a 15 m flat-top is effectively only ~9–12 m high toward the south-east. Each horizontal wire was re-solved at the reduced effective height and spliced into that arc (the mirror of the bluff mesa treatment). The correction follows the ground at every bearing, so it also lowers some gains elsewhere, by up to about 3 dB on 40 and 30 m. Toward SA it costs %SRISE% dB.</p>
<div class="twrap"><table>
<tr><th>Strapped T-mode (ladder line as a 15 m vertical, flat-top as hat)</th><th>Z</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
%TMROWS%
</table></div>
<figure><img src="%TMODE%" alt="diagram comparing doublet mode and strapped T-mode on the same ladder-line flat-top"></figure>
<p><strong>If the supports exist, the strapped T is the best 80 m antenna modelled here.</strong> It shows %TMEU% dBi toward Europe and %TMJA% toward Japan at 10°, about %TMADV% dB better than the DXC's L. On 160 m its low feed resistance will lose several dB in the tuner and ground.</p>
<p class="note">Practicalities: the SG-230 does <em>not</em> feed balanced line — it is a single-ended coupler (coax in, one hot terminal + ground stud, made to drive a wire against ground). Strapped T-mode is its native habitat and needs no balun. Doublet mode needs a high-voltage 1:1 Guanella current choke between the tuner output and the ladder line — wind ~12–14 turns through three stacked Fair-Rite 2.4″ toroids. <strong>Wire: ~1.2 m of two 16 AWG silver-plated PTFE-insulated wires (mil-spec M16878/4 “Type E”), twisted 2–3 turns per inch.</strong> PTFE is the point — it holds kilovolt-class insulation and 200 °C, so continuous RTTY duty and high common-mode voltage can’t soften it; the twisted pair runs ~100 Ω, harmless over this short length. Budget substitute: twisted 14 AWG THHN (600 V PVC) works at 100 W but bulks up the winding and softens if the cores run warm. Winding the 450 Ω window line itself through the cores is possible but only ~6–8 turns fit — too little choking resistance; transition to the twisted pair at the choke instead. Because the mode switch routes 80/160 m around the balun entirely, it only works 7–28 MHz: use <strong>Mix 43 (Fair-Rite 2643803802)</strong>, which develops more choking resistance than Mix 31 in exactly that range; choose Mix 31 (2631803802) only if the balun might ever carry 80 m. Target ≥4 kΩ of mostly-resistive choking impedance across 7–28 MHz; avoid Mix 77 (low Curie temperature — wrong part for 100 W continuous duty). Note what the mix buys: a current choke’s through-power barely touches the core on any mix — the gain from #43 is higher choking impedance in-band, which cuts the common-mode current, and with it both core heating (P ≈ V²cm/R: 5 kΩ burns ~8 W at 100 W worst-case drive where 2.5 kΩ burns ~16 W) and the pattern-stealing RF that would otherwise ride the feedline. To push core loss down further: add a fourth core (more Z, more thermal mass), or use two spaced chokes in series (impedances add without the self-capacitance penalty of over-winding); and shrink the drive itself — center-feed symmetrically, drop the line perpendicular from the feedpoint before it bends, keep it off the gutters, and if one band runs the cores warm, ±1 m of line length moves the choke off that band’s common-mode anti-node. Cores are ~$8–12 each at Mouser/Digi-Key, selected by a small DPDT relay (strapped = 80/160, through-balun = everything else). Build the choke generously — on 10 m the wire-end impedance transforms from ~4 kΩ and the tuner terminal can swing high voltage — and expect some residual common mode from the asymmetric span (16 m vs 18 m ends); the choke keeps it manageable. Drop the ladder line from mid-span (lands just north of the house — keep it a metre off the gutters), give the SG-230 its 8 × 10 m radials there, and pick a non-resonant line length (~12–14 m of 450 Ω window) so no band presents the tuner a voltage-node extreme; window line loses under 0.5 dB even at 20:1 SWR. The 40 m doublet (%DB40Z% at the wire) is the touchiest match; everything else is easy.</p>
<p class="note"><strong>Supporting the center:</strong> no mast needed — tension the catenary. The center load (ladder-line weight + feed plate ≈ 2 kg) sags by s ≈ W·L/4T: ~30 kgf of rope tension holds a 42 m span to ~0.7 m of sag, easy work for 3/16″ UV Dacron (≈260 kgf break, &gt;5:1 margin with ice). Rig it as: fixed tie-off at one tree, <em>pulley + 10–15 lb counterweight</em> at the other (trees sway a metre in storms — constant tension instead of snapped wire); a window-line center plate (DX Engineering T-style or HDPE homebrew) taking the mechanical strain so no solder joint carries tension; and a slack messenger cord from the plate down the first few metres of ladder line so the line’s weight hangs on cord, not conductor, before the vertical drop and drip loop at the tuner. Hang the wire ~0.7 m high (15.7 m static) so it rides at 15 m loaded.</p>
<figure><img src="%RIGGING%" alt="rigging diagram: tensioned catenary with counterweight, center plate, messenger cord and drip loop"></figure>
<figure><img src="%MODESW%" alt="schematic of DPDT relay switching between strapped T-mode and doublet-via-balun at the SG-230 enclosure"></figure>
<p class="note">The whole mode change is one DPDT antenna relay in the tuner box: released, the ladder line feeds through the 1:1 choke as a doublet; energized, both conductors land on a strap bus tied to the SG-230 hot terminal for 80/160 m T-mode. One extra pair in the control cable and a toggle in the shack.</p>
<h3 class="srch">Relay selection</h3>
<p>Design point: <strong>100 W RTTY/FT8 — full carrier, 100% duty during transmissions</strong> (FT-710). Worst-case voltage at the relay is a doublet-mode anti-node on 10 m: ~670 V RMS / ~950 V peak, held continuously through a transmission, not just on peaks. Worst current is strapped-T 160 m: ~4 A RMS continuous. Spec: ≥2 kV standoff (2× margin over the sustained 1 kV-class RMS stress), ≥10 A <em>continuous</em> contact rating, 12 V coil, and <strong>never hot-switch</strong> — change modes with the carrier off (the SG-230 retunes on the next key-down anyway). Digital duty also moves two other items: wind the Guanella choke for continuous dissipation (three stacked FT240-size cores, not two — a warm core at 50% FT8 duty is a hot core on RTTY), and respect the SG-230's own continuous rating: it is a 200 W PEP / ~100 W continuous box, so 100 W RTTY runs it at its limit — on 160 m into the ~7 Ω strap load the tuner itself dissipates tens of watts, so keep long 160 m RTTY overs moderate or shade/ventilate the enclosure.</p>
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

<h2>Support trees \u2014 not yet established</h2>
<p class="note"><strong>This section is deliberately empty of numbers.</strong> Two attempts to locate the support trees both failed verification against what is actually in the yard, so nothing here is published as fact.</p>
<p><strong>Attempt 1 \u2014 handheld GNSS.</strong> Nine fixes walked to the candidate trees. Rejected: standing under a crown multipaths the signal, and the derived bearings proved 5\u201316\u00b0 wrong even though the phone reported only 10\u201312 ft of error.</p>
<p><strong>Attempt 2 \u2014 LiDAR canopy height model.</strong> A 1 m CHM built from 89,000 returns over the bare-earth DEM, crowns taken as local maxima. Also rejected, for reasons worth recording so the mistake is not repeated:</p>
<ul>
<li>These tiles carry <strong>no vegetation or building classes</strong> \u2014 only ground (2), unclassified (1), reserved (8) and two noise classes. Everything standing up falls into \u201cunclassified\u201d, so wires, the mast itself and noise returns are indistinguishable from foliage.</li>
<li>The peak-finding window was 7 m, but a mature 50\u201360 ft crown spans 10\u201315 m, so <strong>one real tree registers as two or three</strong>. The CHM cross-sections show broad 10\u201315 m humps, not the discrete crowns the detector reported.</li>
<li>Thirteen 40\u201360 ft trees within 25 m of the mast on a 0.23-acre lot is not physically plausible \u2014 the clearest sign the detection over-segmented.</li>
<li>The 2006 and 2018 surveys were merged, so a tree felled in the intervening 12 years would still appear.</li>
</ul>
<p>What survives both attempts is the terrain itself. The bare-earth DEM, the bluff, the horizon mask and every antenna pattern in this study rest on <em>ground</em> returns, which are properly classified and consistent with the USGS DEM. Only the vegetation inference failed.</p>
<p><strong>What is needed to finish the flat-top analysis:</strong> how many usable support trees there are, roughly where each stands relative to the mast \u2014 a pace count and a compass bearing is ample, and more accurate than GNSS under canopy \u2014 and an estimate of usable height on each. With those three numbers the span modelling is a short exercise: the machinery is built and validated, it is only waiting on correct inputs.</p>
<p class="note">The 80 m L leg bearing used throughout this study is %LEG%\u00b0 true, read by the owner with a phone compass. Earlier revisions assumed 323\u00b0, 341\u00b0, 2\u00b0 and 345.6\u00b0.</p>

<h2>Appendix: standalone SG-230 wires at the NW corner (superseded)</h2>
<p class="note">Kept for the record. These wires also depend on trees whose positions are not confirmed.</p>
<p>The alternative plan: return the DXC to stock 10–40 m (see the stock results) and hand the low bands to an SG-230 autotuner at the <strong>NW lot corner</strong>, where a 60-ft tree stands right on the bluff rim. Available supports: <strong>T1</strong> — the 60-ft NW-corner tree (16 m usable); <strong>T2</strong> — a 40-ft tree due east up the hill (its top sits almost level with T1’s top, since the ground rises ~7 m); <strong>T3</strong> — a 60-ft front-yard tree (top ~273 m ASL, the highest point on the property). All wires fed against the SG-230’s own 8 × 10 m ground radials; terrain treatment identical to the main patterns.</p>
<div class="twrap"><table>
<tr><th>80 m @ 3.525</th><th>feed Z</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
%SG80ROWS%
</table></div>
<p><strong>No clear gain on 80 m.</strong> At 10° the short L is %SGLEU% dB from the DXC's own L toward Europe and %SGLJA% dB from it toward Japan. The long spans are better toward Europe and 3 to 5 dB worse toward Japan. No error ranges were worked out for these wires, and their supports are not confirmed.</p>
<div class="twrap"><table>
<tr><th>160 m @ 1.820 (new band)</th><th>feed Z</th><th>EU 10°</th><th>EU 5°</th><th>JA 10°</th><th>JA 5°</th><th>SA 10°</th><th>VK 10°</th></tr>
%SG160ROWS%
</table></div>
<p><strong>On 160 m</strong> the short L has the best modelled gain but the lowest feed resistance, so more of its power is lost in the tuner and ground. The longer spans give up some gain for an easier match.</p>

<h2>Recommendations, in order of payoff</h2>
<ol class="rec">
<li><b>Confirm the leg bearing.</b> It is %LEG%° true, read by the owner with a phone compass. A second sighting from the far end should differ by 180°.</li>
<li><b>Record analyzer readings on each band.</b> The frequency of best match, and the SWR there, would show how close the model is and could settle much of the doubt on 17, 12 and 10 m. On 80 m the model’s best SWR is %SWR80% at %RES80% MHz; a reading there would test the ground model.</li>
<li><b>Keep the antenna as it is unless 30 m matters to you.</b> Restoring the 30 m element improves 30 m toward Japan by about %GAIN30% dB at 10° and %GAIN30L% dB at 5°, but you lose 80 m unless the L can be switched. On 40 m you would lose less than 1 dB. No other band shows a clear gain or loss.</li>
<li><b>Expect more to the north.</b> The horizon is low toward Europe, Japan and the pole. From 080° to 200° it is 2–2.9° high, which costs gain at low angles.</li>
<li><b>Best-supported DX bands: 40 and 20 m.</b> Apart from soil, nothing still unmeasured moves them by more than 2 dB. Judge 17 through 6 m on the air, not from this model.</li>
<li><b>Survey the support trees before planning a flat-top.</b> If a 15 m high span on the assumed axis exists, it is the largest improvement modelled here: %DBADV% dB toward Europe on 30 through 10 m, more than the uncertainty on 30 and 20 m. Until then it is an idea, not a plan.</li>
<li><b>Leave the base where it is.</b> The siting sweep finds no better back-yard spot worth moving 64 radials for.</li>
<li><b>No change to the radials is suggested.</b> The model was not run with more or longer radials, so it can’t say whether they would help on 80 m, where ground loss is largest.</li>
<li><b>Don't re-cut elements to suit the model.</b> The wires follow the manufacturer's chart. Trust your analyzer.</li>
</ol>

<h2>The NEC models</h2>
<p>Drawn from the same input files that are solved. Elements are coloured by band.</p>
<figure><img src="%NEC_plate%" alt="feed plate from above with element order, and wire radius against height"></figure>
<figure style="margin:12px 0"><img src="%NEC_bluff%" alt="side view of the ground toward Japan with the antenna and radials on it and the lower reflecting plane"></figure>
<div class="figs even">
<figure><img src="%NEC_asbuilt%" alt="3-D view of the as-built NEC model with the 80 m leg and 64 radials"></figure>
<figure><img src="%NEC_stock%" alt="3-D view of the stock NEC model without the 80 m leg"></figure>
<figure><img src="%NEC_doublet%" alt="3-D view of the flat-top doublet model at 15 m"></figure>
<figure><img src="%NEC_tmode%" alt="3-D view of the strapped T model"></figure>
</div>


<h2>Radials on the real slope: the openEMS model</h2>
<p id="openems" style="scroll-margin-top:90px"><strong>The as-built antenna has been solved on the real slope and on flat ground, 80 to 10 m. The gains elsewhere on this site still come from NEC; this model is shown beside them.</strong> Its results can be used at 5° to 20° elevation on 20, 17, 15, 12 and 10 m. No measurement on the real antenna confirms either model.</p>
<p><strong>Why another program?</strong> NEC-2 has one flat, endless ground, so it can’t lay radials on a hillside. Here the ground 10 m from the mast is 3.8 m lower to the north and 0.9 m higher to the south. The NEC results on this site use flat-ground currents and a lower reflecting plane instead.</p>
<p><strong>What openEMS does instead.</strong> It divides the soil, air and antenna into small cells and solves the fields in all of them. The soil takes its shape from LiDAR, and all 64 radials lie on its surface. The antenna, radials and nearby slope are solved together. It is solved only with the leg at its nominal bearing, %LEG%°. The same antenna is also solved on flat ground, and the difference between the two runs is the effect of the terrain.</p>
<figure style="margin:12px 0"><img src="%OEMS_section%" alt="Section through the mast in the openEMS model: the soil surface falls away on one side and the radials follow it"><figcaption>Section through the mast. The radials follow the soil surface, downhill on one side.</figcaption></figure>
<div class="figs even" style="margin:12px 0">
<figure><img src="%OEMS_ab%" alt="3-D view of the as-built antenna in openEMS, with the 80 m leg above sloping ground and 64 radials lying on it"><figcaption>As built, with the 80 m wire. It runs at %LEG%° true, read by the owner with a phone compass.</figcaption></figure>
<figure><img src="%OEMS_st%" alt="3-D view of the stock antenna in openEMS on the same sloping ground with 64 radials"><figcaption>Stock, without the 80 m wire.</figcaption></figure>
</div>
<figure style="margin:12px 0"><img src="%OEMS_detail%" alt="Left: feed plate from above with each wire on a circle around the pole axis. Right: the folded tops of the 40, 30 and 20 m wires, plotted by distance from the pole axis"><figcaption>Feed plate and folded tops, all measured from the pole axis at 0 mm. The wires stand around the pole at the radius of the plate holes (grey line). The 40 m wire leaves that radius above the 7 m spreader, runs up the pole, goes over the tip (about 6 mm, 1/4 in, thick) and comes straight back down the other side. Dashed lines are the NEC model; coloured lines are openEMS, where wires must follow the mesh, so the 40 m wire steps in to the pole and its return runs on the axis. The 20 and 30 m folds really touch their own wire; openEMS draws them 6 mm apart and gives them the electrical values of a touching pair. Heights are compressed.</figcaption></figure>
<figure style="margin:12px 0"><img src="%OEMS_mesh%" alt="Left: the 64 radials from above, each following mesh lines in small steps. Right: section along the 80 m leg with the soil surface as a fine staircase"><figcaption>The mesh. Radials (left) and soil surface (right) follow the cells, so both are fine staircases. Cells are 1 cm at wire ends, 3 cm beside wires and up to 0.6 m farther out.</figcaption></figure>
<h3 class="srch">What the slope does</h3>
<p><strong>The ground adds gain toward the downhill side and takes it away uphill.</strong> At 10° on 20, 17, 12 and 10 m the terrain adds %OEMS_MAX% dB at its best bearing, toward the north or north-west, and takes away %OEMS_UP% dB at its worst, toward the south-east. It is largest at 5° and fades by 20°.</p>
<p><strong>The swing is the terrain, not the 80 m wire.</strong> On flat ground the same antenna, wire included, varies around the compass by %OEMS_FLATSW% dB on 20, 17 and 12 m. On the slope it varies by %OEMS_SLOPESW% dB.</p>
<figure style="margin:12px 0"><img src="%OEMS_terrain%" alt="Eight panels, one per band: terrain effect at 10 degrees elevation around the compass, from openEMS and from the NEC bluff method. openEMS swings from positive toward north to negative toward south-east; the NEC method is never negative"><figcaption>Terrain effect at 10° around the compass. Black: openEMS, slope minus flat. Orange: the method used on this site, minus NEC on flat ground. Panel titles say which bands are outside the test limit or untested.</figcaption></figure>
<p>Terrain effect in dB at 5° / 10° / 15° / 20° elevation. “This site” is the bluff method behind every other number on these pages, with its distant-horizon loss left out so that the two can be compared.</p>
<div class="twrap"><table><tr><th>Band</th><th>Test of the openEMS model</th><th>Europe: openEMS</th><th>Europe: this site</th><th>Japan: openEMS</th><th>Japan: this site</th></tr>
%OEMS_TTABLE%
</table></div>
<p><strong>Where the two agree and differ.</strong> Toward Europe they agree within about half a decibel at 10° to 20° on 20, 17 and 12 m; this site’s method gives more at 5° on 15, 12 and 10 m. Toward Japan the direct model gives more on 20, 17, 12 and 10 m. This site’s method can only add gain, so it shows none of the loss uphill.</p>
<p><strong>15 m toward Japan is a null in both models.</strong> The slope moves it, and the two programs differ by several decibels there even on flat ground. Neither 15 m figure toward Japan is settled.</p>
<h3 class="srch">Do the two programs agree on flat ground?</h3>
<p>openEMS minus NEC, same antenna, flat ground, 10° elevation, around the compass:</p>
<div class="twrap"><table><tr><th>Band</th><th>Mean difference</th><th>Difference in shape (RMS)</th><th>Largest at one bearing</th></tr>
%OEMS_ETABLE%
</table></div>
<p>On 80, 40, 20 and 17 m the shapes agree and openEMS is a little higher. Part of that is known: its radials behave like wire about 70 mm thick, worth roughly 0.2 to 0.4 dB. On 15 m the two programs put the resonance about 1.5 percent apart, and the pattern changes quickly with frequency. <strong>On 10 m the cause is the same, with a smaller offset.</strong> The model is fed far off resonance at 28.025 MHz, and its pattern there changes by about 6 dB between 28.0 and 28.25 MHz. The two programs put the resonance 0.4 percent apart, which is enough to move nulls by more than 10 dB at one frequency. Compared at the same point on the impedance curve, their shapes agree to 0.4 dB, with openEMS 1.9 dB higher. Why the resonances differ, and which program is nearer the real antenna, is not known. So no 10 m gain at a single frequency, from either program, should be read as the band's result, and gains from the two programs should not be compared directly on 15 m and 10 m; the terrain effect above avoids this by comparing openEMS with itself.</p>
<figure style="margin:12px 0"><img src="%OEMS_ring%" alt="Eight panels, one per band: gain at 10 degrees around the compass from openEMS on the slope, openEMS on flat ground, NEC on flat ground and the NEC bluff method"><figcaption>Gain at 10° around the compass in all four versions.</figcaption></figure>
<h3 class="srch">How far to trust it</h3>
<p>The test: a simple vertical with 64 radials was solved on the real terrain three times, with the mesh turned 0°, 22.5° and 45°. A correct model gives the same answer each time. The limit, set beforehand, was 0.3 dB at 10°.</p>
<ul>
<li><strong>Passed (0.17 to 0.20 dB):</strong> 20, 17, 15, 12 and 10 m, from 5° to 20°.</li>
<li><strong>Failed:</strong> 40 m (0.51 dB) and 30 m (0.35 and 0.54 dB at the nearest test frequencies).</li>
<li><strong>80 m failed</strong> (0.67 dB at 3.5 MHz). Its openEMS figures are shown for information only.</li>
<li><strong>6 m failed</strong> (0.83 dB at 50.1 MHz), so no 6 m case was solved with this model.</li>
<li><strong>Not usable above 30°</strong> on any band: the answers there change by 1 to 4 dB.</li>
<li>This test finds errors that change with direction. It cannot find an error shared by all 64 radials, which follow the mesh in steps. Four sloping radials in air left a gap of 0.4 to 1.3 dB against NEC at 21 MHz that is not explained.</li>
<li>The uphill loss depends on the ground height assumed beyond the 120 m box. Moving it by 2 m changes the gain at 10° by up to 0.8 dB uphill and 0.2 dB toward Japan.</li>
</ul>
<h3 class="srch">Single-wire checks</h3>
<p>One wire alone on flat ground, where NEC-2 can be used for comparison:</p>
<div class="twrap"><table><tr><th>Wire</th><th>NEC-2</th><th>openEMS</th></tr>
<tr><td>Bare 10 m tall vertical at 7.025 MHz</td><td>32.1 − j30.6 Ω</td><td>31.1 − j33.1 Ω</td></tr>
<tr><td>Insulated 10 m band wire, resonance</td><td>28.15–28.18 MHz</td><td>27.96–27.98 MHz</td></tr>
</table></div>
<p>Folding back the end of a wire lowers its resonance. This table gives the resonance with the fold divided by the resonance without it. The reference is a separate wire solver written for this check.</p>
<div class="twrap"><table><tr><th>Wire</th><th>Reference</th><th>NEC-2</th><th>openEMS</th></tr>
<tr><td>10 m</td><td>0.9958</td><td>0.9952</td><td>0.9968</td></tr>
<tr><td>12 m</td><td>0.9963</td><td>0.9958</td><td>0.9973</td></tr>
<tr><td>17 m</td><td>0.9973</td><td>0.9969</td><td>0.9980</td></tr>
<tr><td>30 m</td><td>0.9890</td><td>0.9881</td><td>0.9888</td></tr>
<tr><td>20 m test wire, perfect ground</td><td>0.9795</td><td>0.9780</td><td>0.9790</td></tr>
</table></div>
<p class="note">These checks cover single wires on flat ground. The tests of the full method are listed in the repository.</p>
<h3 class="srch">Known limits</h3>
<ul>
<li>The soil surface and radials are fine staircases, not smooth slopes.</li>
<li>openEMS puts the 15 m resonance at 21.32 MHz and NEC near 21.0. The cause is not known. openEMS draws the 40 m wire's taper as two steps, but solved in NEC that shape moves 15 m only 0.09%.</li>
<li>On 10 m openEMS puts the resonance at 28.34 MHz and NEC at 28.45. The stepped 40 m wire is not the cause, and the cause is not known.</li>
<li>The ground is assumed flat outside a 120 m wide box. Loss over the distant horizon is not included.</li>
<li>Only the as-built antenna on 80 to 10 m is solved. Stock and 6 m are not.</li>
<li>Soil values are assumed and uniform. Radials are assumed straight and evenly spaced.</li>
<li>About 12% of the LiDAR cells within 12 m of the mast were empty and filled from their neighbours.</li>
<li>The 80 m leg bearing is %LEG%° true, read by the owner with a phone compass, with no second sighting as a check. Also, the 80 m end loop was not tested separately.</li>
</ul>
<p class="note">Model details, every test, the full comparison and how to use the method for another antenna or site: <a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns/tree/main/openems">openems folder in the repository</a>.</p>


<h2>Method &amp; limitations</h2>
<p class="note"><strong>Solver:</strong> NEC-2 (PyNEC) over εr = 13, σ = 8 mS/m Sommerfeld ground, with each of the 64 radials modelled as a 10 m wire. NEC-2 can’t put a wire on the soil, so the radials and the whole antenna sit %HR% mm above it. That height is a modelling choice: between 10 and 50 mm, with thicker radial wire tried as well, gains at 10° move by up to %RADMAX% dB (%RADBAND%) and by %RADTYP% dB or less on most bands. At high angles the choice matters more: a single vertical on flat ground moved by up to 1.7 dB at 60°. Treat gains above about 30° as less certain than the ranges show. Nothing is tuned: every wire is at its cut-chart length.</p>
<div class="twrap"><table><tr><th>Input</th><th style="text-align:left">Value</th><th style="text-align:left">Where it comes from</th></tr>
%INPUTROWS%
</table></div>
<p class="note"><strong>Terrain:</strong> LiDAR + USGS 1″ profiles on 72 azimuths to 10 km, with a downslope tilt credit (≤3°, downhill only) and a single knife edge at each horizon (ITU-R P.526). <strong>Not modelled:</strong> the fiberglass pole (it may slightly lower the 40 m wire’s resonance, and so 15 m), houses, trees, feedline common-mode current and tuner loss.</p>
<h3 class="srch">Does the model behave like the real antenna?</h3>
<p>With no tuning, its resonances can be compared with the bands the chart is cut for. The manufacturer also says 30 m should tune near 11 MHz with the 80 m wire fitted (model: %RES30%) and that the 15 m resonance is about 2.95 times the 40 m one (model: %RATIO%, stock).</p>
<div class="twrap"><table><tr><th>Band</th><th>CW MHz</th><th>As built resonates at</th><th>Stock resonates at</th></tr>
%RESROWS%
</table></div>
<p class="note">%RESNOTE% This tests the wire lengths and spacing, not the patterns. Analyzer readings from the real antenna would be a better test.</p>
<h2>Files &amp; reproducibility</h2>
<p>Every input used to generate these results is embedded below — click a filename to expand, copy out what you need. NEC decks: <code>dxc*</code> = as built (80 m L on %LEG%°), <code>stock_*</code> = factory 10–40 m config, <code>legsouth_*</code> = the whole antenna turned so the L runs south. They are plain NEC-2 decks and have not been tried in 4nec2. The bulk outputs — full 1°×1° gain grids (NumPy; the CSV copies use 5° azimuth steps), 72-azimuth terrain profiles, and the 2 m LiDAR DEM — are too large to embed and are in the <a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns/tree/main/data">repository</a>.</p>
%SRCBLOCKS%
<p class="note">To re-solve everything from the stored terrain profiles, run <code>python scripts/rebuild.py</code> with numpy, scipy, matplotlib, pyproj and PyNEC installed. See <a href="https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns/blob/main/AGENTS.md">AGENTS.md</a> for the run order and for adapting the method to another site.</p>


<h2>Reproduce this study</h2>
<p>Paste the prompt below to an AI agent with shell access (or follow it yourself) to recreate everything on this page from scratch. Data sources are public; local prerequisites are a NEC-2 engine (PyNEC, or 4nec2 on Windows) and Python 3 with numpy, scipy, matplotlib, laspy[lazrs], rasterio, pyproj.</p>
<div class="pbar"><button type="button" id="pcopy">Copy prompt</button><a href="reproduction-prompt.txt" download="reproduction-prompt.txt">Download reproduction-prompt.txt</a><span id="pmsg" role="status" style="font-size:.85rem;color:var(--muted)"></span></div>
<details open><summary>reproduction-prompt.txt</summary><pre id="ptext">
Model the DX Commander Signature 9 vertical with the 80 m inverted-L option at
39.013654, -94.840761 (Shawnee KS) and produce terrain-corrected azimuth and
elevation patterns for the CW segments of 80/40/30/20/17/15/12/10/6 m
(3.525, 7.025, 10.110, 14.025, 18.080, 21.025, 24.895, 28.025, 50.095 MHz).

ANTENNA (as built)
- Fiberglass pole, top at 9.05 m. All elements are fed in parallel from an
  aluminium plate 2 in above a matching radial plate that lies on the ground.
- Plates and lower four spreaders 180 mm diameter, fifth spreader 75 mm (DX
  Engineering MK2 listing; that this kit is the MK2 is assumed). Wires and
  radials attach about 1/4 in inside the edge. Spreader HEIGHTS are not published:
  assumed 1.5, 3.2, 4.9, 7.0 and 8.2 m.
- Order clockwise from the 80 m (or 30 m) wire, 60 deg apart: 10, 17, 40, 12, 20
  (the Signature 9 ring in the DX Commander guide, assumed seen from above).
- MODEL THE PLATE as a wheel of spokes and rim. Letting every element leave one
  point gave average gains of 1.4-2.25 and errors of several dB.
- Signature 9 cut chart, total length with the fold-back included: 10m 2.50,
  12m 2.83, 17m 3.86 (6 cm folds), 20m 5.78 (104 cm fold), 30m 7.47 (78 cm
  fold), 40m 11.55 (over the pole top and taped down the other side, 8.8 mm
  apart; also works on 15 m). Don't use the Classic chart.
- As built, an 80 m wire replaces the 30 m element: 19.5 m total, bent at the
  third spreader, horizontal leg on bearing %LEG% deg true (read by the
  owner with a phone compass).
- MODEL THE FOLD-BACKS as two real wires, the 6 cm end loops included. Except
  on 40 m they lie against the wire, jackets touching. Solve the cross-section
  for the pair's capacitance and inductance, and stand in a slightly wider NEC
  pair of the SAME radius, with loads that reproduce both. Never step the wire
  radius partway up an element: NEC-2 gets the resonance wrong. Use
  segments about as long as the gap at both ends of the pair AND on the wire
  just below it, and no longer than 12 cm where wires run side by side. Halve
  every segment to check: resonance must not move.
- The wire is insulated: 24 x 0.2 mm copper, 2.44 mm over PVC (er about 3.5,
  assumed). In NEC-2 use radius a*(b/a)^(1-1/er) and a series inductance of
  2e-7*(1-1/er)*ln(b/a) H/m on an LD 2 card.
- DO NOT TUNE the lengths. Solve at chart lengths and compare the resonances
  with the bands: that is an independent test. Tuning first makes it circular.
- FIRST, before the full antenna: one quarter-wave vertical with the same
  radials, solved with the radial-screen card and with explicit radials at
  10, 20 and 50 mm, at every band (scripts/ground_check.py). It shows how far
  the ground model alone moves the gains.
- 64 x 10 m radials ON the ground: model each one as a wire over Sommerfeld
  ground (GN 2, er=13, sigma=8 mS/m; GE -1). NEC-2 can't put wire on soil, so
  hold the radials and the whole antenna 20 mm above it, and try 10 and 50 mm
  as a check. Grade the radial segments: about 0.1 m near the feed, then up to
  0.6 m or 1/20 wavelength. Join all the radials at one point under the feed.
  DO NOT use the radial-screen card (GN 0 64): it leaves out near-field ground
  loss and the radials' own effect on the pattern. Engine: PyNEC. 4nec2's
  nec2dxs5k0.exe has not been tested with 65 wires at one joint.
- A band whose feed resistance is low (80 m here, about 15 ohm) never reaches a
  low SWR once ground loss is in the model. Find its best match from the
  resonance (reactance rising through zero) and report the SWR there.
- Patterns of several close wires can change by dB within 1-3% of frequency.
  Always give the gain at the model's best match beside the nominal one.
- Check the average gain on the band and feed position most likely to fail,
  not only the nominal case.
- Rehearse the whole pipeline on one band before a long run.
- Segments at a junction must be similar in length (within 5:1), including where
  radials meet the feed. Check that all wires really join.

PATTERN SAMPLING  <-- do not skip
- RP card: RP 0 90 360 1000 0 0 1.0 1.0  (90 theta x 360 phi, 1 deg steps).
  5 deg azimuth sampling is NOT enough: nulls between the L's lobes are
  narrower than 5 deg and get interpolated into false V-cusps in polar plots.
  1 deg costs ~1.8 s per run. EVERY downstream array is (90, 360).
- The zenith is single-valued. NEC theta=0 and theta=1 both map to el 89/90, so
  carry the true zenith separately: close polar elevation cuts and 3-D apexes
  on the azimuthal mean of the el-89 ring. Otherwise the two halves of a cut end 1 deg apart where the
  pattern is steep and visibly fail to meet - up to 4.6 dB.

AVERAGE GAIN TEST (absolute calibration)
- Re-solve every deck over lossless perfect ground (GN 1) and subtract
  10*log10(hemisphere-average gain) from all its patterns. The average
  must be 0.9-1.1 BEFORE scaling. If not, fix the model; do not just scale it.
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
- Site elevation from the LiDAR 7x7 median (253.19 m; the USGS DEM agrees). A phone GNSS fix read 2.8 m low and 1.4 m off horizontally -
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
- BLUFF: the antenna and its radials lie ON the earth at the top of the bluff.
  Never raise the model on wires hanging in the air. Take the segment currents
  from the ground-mounted solution and recompute the far field as direct ray
  plus Fresnel reflection from a plane 8 m lower. Include the radial currents,
  but reflect those from the local soil they lie on. With zero drop this must match
  NEC (0.2 dB limit). Blend the two per (az, el) cell with a reflection-zone
  tracking weight: the zone a ray uses sits at d = max(h_eff/tan(el),
  lam/(4 sin^2 el)) (specular point or Fresnel scale, whichever dominates);
  read the LiDAR profile over [0.5d, 1.5d]; weight = measured drop / 8 m,
  clipped 0..1, faded toward 0 for d < 60 m (rays landing on the mesa top) and
  smoothed +-7 deg in azimuth for the zone's lateral width. Use h_eff ~4 m for
  the verticals, 15 m for the flat-top, 8 m for T-mode.
  This is an approximation: NEC-2 cannot lay radials on a slope. The repo's
  openems/ folder has a second model that does (3-D FDTD, soil shaped by LiDAR;
  read OPENEMS.md and COMPARISON.md there). Quote its results only at 5-20 deg on
  20, 17, 15, 12 and 10 m, as slope minus flat, with its stated limits.
- As elevation -> 90 deg the specular point moves directly beneath the antenna
  and the Fresnel zone becomes a centred disc: converge the weight onto its
  azimuthal mean over el 40-85 deg, or the composite is multi-valued at the
  zenith. DX angles (<40 deg) are untouched.
- SOUTHERN RISE (horizontal wires only): the hill climbs +3..6 m through the
  reflection zone across az 80-180, so a 15 m flat-top is effectively ~9-12 m
  there. Re-solve at 9.5 m and blend with weight = measured rise / 5.5 m using
  the same reflection-zone tracking.

ALSO PRODUCE
- Stock 10-40 m configuration (no L, 30 m element restored),
  same terrain treatment.
- JA-path study (az 325, gain vs elevation 0-20 deg).
- Sensitivity: every assumed or unmeasured quantity, one at a time: lengths,
  leg bearing, element order, insulation, plate and spreader sizes and heights,
  fold-back gaps, pole height, radial height (10 and 50 mm), radial wire size,
  soil, segment size. Show every result as nominal with its lowest and highest
  value; keep soil separate and say what the range covers. The leg bearing was
  read with a phone compass: solve it at +-5 deg (and +-2 deg) and draw those
  patterns as lighter lines beside the nominal one. Report the whole range and
  only rank configurations whose difference exceeds it.
- Efficiency table and per-band current distributions (NEC segment currents -
  note the currents table prints segment lengths in WAVELENGTHS, not metres -
  grouped per element, dominant element by current moment), plus EZNEC-style
  current-on-geometry envelopes drawn in the plane of the L.
- Loss ledger: ground absorption, tuner loss on ATU bands, and a 20 ft LMR-400 feed line (matched + SWR-multiplied;
  it is negligible, 0.05-0.18 dB).
- Property siting sweep: parcel polygon and building footprints from Johnson
  County AIMS (maps.jocogov.org Secure/Parcels, layer 152 Property2_PL and 11
  Building_PL - the public viewer's own visitor token plus a Referer header is
  sufficient; set a browser User-Agent or Cloudflare returns 403), streets from
  OpenStreetMap. Score each lot point by mean height above the 280-030
  reflection zone (30-100 m out). Constraints: BACK YARD ONLY - the house front
  faces EAST onto Payne St, so exclude everything east of the house's east wall
  - plus >=4 m house clearance and >=1.5 m inside the lot line.
- The tree supports below are ASSUMED. Two remote surveys failed; measure them
  first and treat every result that needs them as provisional.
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
  for every deck and within 0.9-1.1; (5) ground efficiency within 10-95%;
  (6) zenith azimuth spread sane; (7) no composite grid exceeding its own raw
  pattern's azimuthal gradients by more than ~2 dB (the splice-seam test);
  (8) EVERY published table row, summary and explorer grid matching the grids;
  (9) no unreplaced template tokens outside &lt;pre&gt; blocks; (10) every
  figure newer than the data it depicts; (11) all site pages built;
  (12) every grid was solved from the current decks, and every result, figure
  and page is the file its step wrote with the current code (store hashes).
  Never run pipeline steps with output redirected to /dev/null - masked errors
  left stale 72-bin grids and stale backups in the published set more than once.

Reference implementation, data and the gate itself:
https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns
</pre></details>
<script>
(function(){
  var b=document.getElementById('pcopy'),p=document.getElementById('ptext'),m=document.getElementById('pmsg');
  function say(t){m.textContent=t;setTimeout(function(){m.textContent='';},4000);}
  function fallback(){
    var r=document.createRange();r.selectNodeContents(p);var s=getSelection();s.removeAllRanges();s.addRange(r);
    var ok=false;try{ok=document.execCommand('copy');}catch(e){}
    if(ok){s.removeAllRanges();say('Copied');}else say('Selected. Press Ctrl/Cmd+C to copy.');
  }
  b.addEventListener('click',function(){
    if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(p.textContent.trim()+'\\n').then(function(){say('Copied');},fallback);
    else fallback();
  });
})();
</script>

<p class="note">Sources: DX Commander Unified User Guide (cut chart p8, element order p13, 80 m wire) via <a href="https://static.dxengineering.com/global/images/instructions/dxc-rapide2-plus.pdf">DX Engineering</a> (V1.31, May 2024) \u00b7 USGS 3DEP LiDAR &amp; 1\u2033 DEM (n40w095).</p>
</main>
""")
_g = lambda k, e, a: float(_RF[k][e, a])
_rng = lambda v, f="%+.1f": mn((f + " to " + f) % (min(v), max(v)))
_hb = ["30","20","17","15","10"]
_agt = list(J("agt.json").values()); _eff = EF["bands"]
_ln = lambda E, ks: ", ".join("%s m \u2192 %.2f m" % (k, E[k]) for k in ks)
_adv = [float(_DB["db_"+b][10,40]) - _g("ab_"+b,10,40) for b in _hb]
_lst = lambda v: ", ".join(v[:-1]) + (" and " if len(v) > 1 else "") + v[-1]
INPUTS = [
 ("Wire lengths", _ln(EL, ["80","40","20","17","12","10"]) + "; stock adds " + _ln(ELS, ["30"]), "Manufacturer\u2019s Signature 9 chart, fold-backs included; the owner cut to it"),
 ("Wire", "24 \u00d7 0.20 mm copper, 2.44 mm over the insulation", "Wire specification; permittivity 3.5 is assumed"),
 ("Radials", "64 \u00d7 10 m, lying on the ground; modelled %.0f mm above it" % (1000*G["hr"]), "Number, length and position: owner. Straight, evenly spaced and 1 mm thick are assumed"),
 ("Plates", "180 mm; wires attach 1/4 in inside the edge; feed plate 2 in above the radial plate", "Same size as the largest spreader (owner); distances are the owner\u2019s estimates"),
 ("Spreaders", "Four of 180 mm, one of 75 mm", "DX Engineering MK2 listing; that this is the MK2 is assumed"),
 ("Spreader heights", ", ".join("%.1f" % z for z, r in SPREADERS["mk2"]) + " m", "Assumed"),
 ("80 m wire", "Turns horizontal at %.1f m, bearing %.0f\u00b0 true" % (G["zl"], B80), "Height assumed. Bearing read by the owner with a phone compass"),
 ("Wire order", "Clockwise from the 80 m wire: 10, 17, 40, 12, 20 m", "Manufacturer\u2019s guide, confirmed by the owner; assumes the drawing is seen from above"),
 ("40 m fold-back", "Over the top at %.2f m, 1/4 in pole tip between the wires" % G["top"], "Guide; the gap is the owner\u2019s estimate"),
 ("Other fold-backs", "Folded against the wire, jackets touching, including the 6 cm end loops on 10, 12, 17 and 80 m", "Owner; electrical values calculated from the wire\u2019s cross-section (pair2d.py)"),
 ("Soil", "\u03b5r 13, \u03c3 8 mS/m", "Assumed")]
_radall = [max(SN[k]["radials"][n][1]-SN[k]["radials"][n][0] for n in AZD) for k in SN]; _radmax = max((max(SN[k]["radials"][n][1]-SN[k]["radials"][n][0] for n in AZD), k) for k in SN)
FILL = {
 "SHREST": "%.0f\u2013%.0f" % (min(v["80m L"] for b,v in SH.items() if b not in ("80","30")), max(v["80m L"] for b,v in SH.items() if b not in ("80","30"))),
 "SWRNOTE": "At the listed frequencies the model\u2019s SWR is below 1.5 only on " + " and ".join("%s (%s)" % (", ".join(b+" m" for b in F if MT.get(c+"_"+b,{}).get("ok")) or "no band", n) for c,n in (("ab","as built"),("st","stock"))) + ". That is a limit of the model, not a sign that the real antenna is mismatched: no readings have been taken.",
 "LEG": "%.0f" % B80, "SH80": "%.0f" % SH["80"]["80m L"], "SH30": "%.0f" % SH["30"]["80m L"], "SH12": "%.0f" % SH["12"]["80m L"],
 "JA20": sg(_g("ab_20",10,325)), "JAS30L": sg(_g("st_30",5,325)), "GAIN30L": "%.0f" % (_g("st_30",5,325) - _g("ab_30",5,325)),
 "LOWR": _rng([_g("ab_"+b,10,a) for b in ("80","40","20") for a in (40,325)]), "HILLJA": _rng([_g("ab_"+b,10,325) - float(_CF[b+"_flat"][10,325]) for b in F]), "HILLEU": _rng([_g("ab_"+b,10,40) - float(_CF[b+"_flat"][10,40]) for b in F]),
 "RADMAX": "%.1f" % _radmax[0], "RADBAND": "%s %s m" % ({"ab":"as-built","st":"stock"}[_radmax[1][:2]], _radmax[1][3:]), "RADTYP": "%.1f" % sorted(_radall)[len(_radall)//2+2],
 "EF80": "%.0f" % (100*_eff["80"]["ab"]), "SOIL80": _rng(SN["ab_80"]["soil"]["EU"]), "SWR80": "%.1f" % MT["ab_80"]["best"], "RES80": "%.2f" % MT["ab_80"]["res"],
 "OWNBAND": "%s m toward %s" % max(((abs(v - _g(k,10,AZD[n])), k[3:], {"EU":"Europe","JA":"Japan"}[n]) for k in SN if k[:2]=="ab" for n in AZD for v in SN[k]["owner_sizes"][n]))[1:],
 "BMGAP": "%.1f" % max(abs(OF["ab_"+b][n]-OF["st_"+b][n]) for b in ("20","17","12") for n in AZD),
 "EU30GAP": "%.1f" % abs(_g("ab_30",10,40)-_g("st_30",10,40)), "EU30L": "%.0f" % (_g("st_30",5,40)-_g("ab_30",5,40)),
 "SGLEU": sg(float(_SG["C80"][10,40])-_g("ab_80",10,40)), "SGLJA": sg(float(_SG["C80"][10,325])-_g("ab_80",10,325)),
 "LEGS30": "%.0f" % (J("ja_variants.json")["30"]["legS"]["ja10"] - _g("ab_30",10,325)), "DIPJA": sg(float(_DB["db_20"][10,325])), "TMADV": "%.0f" % min(float(_DB["tm_80"][10,a]) - _g("ab_80",10,a) for a in (40,325)),
 "OWNMAX": "%.1f" % max(abs(v - _g(k,10,AZD[n])) for k in SN if k[:2]=="ab" for n in AZD for v in SN[k]["owner_sizes"][n]), "HYB": "%.2f" % J("mesa_check.json")["worst_db"],
 "SRISE": "%.0f\u2013%.0f" % (min(J("south_rise.json").values()), max(J("south_rise.json").values())),
 "RES30": "%.1f MHz" % MT["ab_30"]["res"] if MT["ab_30"]["res"] else "no match between 9.5 and 11.4 MHz", "RATIO": "%.2f" % (MT["st_15"]["res"]/MT["st_40"]["res"]),
 "RESROWS": "".join("<tr><td>%s m</td><td>%.3f</td>%s</tr>" % (b, F[b], "".join("<td>%s</td>" % (mn("%.2f (%+.1f%%)" % (MT[c+"_"+b]["res"], MT[c+"_"+b]["off"])) if c+"_"+b in OF else "\u2014") for c in ("ab","st"))) for b in F if b != "6"),
 "RESNOTE": "Best match to 50 \u03a9. The largest offset is %.1f%%." % max(abs(MT[k]["off"]) for k in OF) + "".join(" %s %s m never matches well: its best SWR is %.1f, at %.2f MHz." % ("As-built" if k[:2]=="ab" else "Stock", k[3:], MT[k]["best"], MT[k]["res"]) for k in OF if MT[k]["best"] >= 3),
 "INPUTROWS": "".join("<tr><td>%s</td><td style='text-align:left'>%s</td><td style='text-align:left'>%s</td></tr>" % r for r in INPUTS),
 "JA40": sg(_g("ab_40",10,325)), "JA30": sg(_g("ab_30",10,325)),
 "JA30L": sg(_g("ab_30",5,325)), "JAS30": sg(_g("st_30",10,325)), "GAIN30": "%.0f" % (_g("st_30",10,325) - _g("ab_30",10,325)),
 "SENSROWS": "".join(rangerow("ab_"+b) for b in F),
 "BLO": "%g" % BQ[0], "BHI": "%g" % BQ[-1], "HR": "%.0f" % (1000*G["hr"]), "BEARROWS": "".join(bearrow(b) for b in F), "BEARNOTE": bearnote(),
 "BEARHEAD": "".join("<th>%s, %g\u00b0%s</th>" % (n, x, " (nominal)" if x == B80 else "") for n in AZD for x in BMAIN),
 "STLEN": _ln(ELS, ["40","30","20","17","12","10"]),
 "AGTLO": "%.2f" % min(_agt), "AGTHI": "%.2f" % max(_agt), "AGTDB": "%.2f" % max(abs(10*_np.log10(v)) for v in _agt),
 "EFFROWS": "".join("<tr><td>%s m</td>%s</tr>" % (b, "".join("<td>%s</td>" % (mn("%.0f%% (%.1f dB)" % (100*_eff[b][c], 10*_np.log10(_eff[b][c]))) if c in _eff[b] else "\u2014") for c in ("ab","st"))) for b in F),
 "EF30": "%.0f" % (100*_eff["30"]["ab"]), "EFS30": "%.0f" % (100*_eff["30"]["st"]),
 "LOSS": "%.1f \u2013 %.1f" % tuple(sorted(-10*_np.log10(v["ab"]) for v in _eff.values())[i] for i in (0,-1)),
 "DIPLOBE": "%d" % _lobe(_DB["db_20"]), "DIPGAIN": "%.0f" % _adv[1], "DBEU": _rng([float(_DB["db_"+b][10,40]) for b in _hb]),
 "DBADV": "%.0f\u2013%.0f" % (min(_adv), max(_adv)), "TMEU": sg(float(_DB["tm_80"][10,40])), "TMJA": sg(float(_DB["tm_80"][10,325])), "DB40Z": zt(DZ["db_40"]),
}
# openEMS slope results (data/slope_compare.json, written by openems/slope_compare.py)
_SC = json.load(open("slope_compare.json")); _SR = _SC["r"]; _OK = [b for b in ("20","17","12","10")]
assert _SC["bearing"] == B80, "openEMS results are for another leg bearing"
_f4 = lambda v: " / ".join(("%+.1f" % x).replace("-", "\u2212") for x in v)
_tst = lambda t: "not tested" if t is None else ("passed (%.2f dB)" % t if t <= .3 else "failed (%.2f dB)" % t)
_mm = lambda v: "%s to %s" % tuple(("%+.1f" % x).replace("-", "\u2212") for x in (min(v), max(v)))
FILL.update({
 "OEMS_TTABLE": "\n".join("<tr><td>%s m</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (b, _tst(d["turn"]), _f4(d["terrain_dx"]["EU"]["oems"]), _f4(d["terrain_dx"]["EU"]["bluff"]), _f4(d["terrain_dx"]["JA"]["oems"]), _f4(d["terrain_dx"]["JA"]["bluff"])) for b, d in _SR.items()),
 "OEMS_ETABLE": "\n".join("<tr><td>%s m</td><td>%s dB</td><td>%.1f dB</td><td>%.1f dB</td></tr>" % (b, ("%+.1f" % d["ring"]["flat-flat"]["mean"]).replace("-", "\u2212"), d["ring"]["flat-flat"]["rms"], d["ring"]["flat-flat"]["max"]) for b, d in _SR.items()),
 "OEMS_JA": _mm([_SR[b]["terrain_dx"]["JA"]["oems"][1] for b in _OK]), "OEMS_EU": _mm([_SR[b]["terrain_dx"]["EU"]["oems"][1] for b in _OK]),
 "OEMS_JABLUFF": _mm([_SR[b]["terrain_dx"]["JA"]["bluff"][1] for b in _OK]),
 "OEMS_MAX": _mm([_SR[b]["ring"]["terrain_oems"]["max"] for b in _OK]), "OEMS_UP": "%.1f to %.1f" % (min(-_SR[b]["ring"]["terrain_oems"]["min"] for b in _OK), max(-_SR[b]["ring"]["terrain_oems"]["min"] for b in _OK)),
 "OEMS_FLATSW": "%.1f to %.1f" % (min(_SR[b]["ring"]["swing"]["flat"] for b in ("20","17","12")), max(_SR[b]["ring"]["swing"]["flat"] for b in ("20","17","12"))),
 "OEMS_SLOPESW": "%.1f to %.1f" % (min(_SR[b]["ring"]["swing"]["slope"] for b in ("20","17","12")), max(_SR[b]["ring"]["swing"]["slope"] for b in ("20","17","12"))),
})
for _k, _v in FILL.items():
    assert "%" + _k + "%" in html, _k
    html = html.replace("%" + _k + "%", _v)
for _k in ("asbuilt","stock","plate","bluff","doublet","tmode"): html = html.replace("%NEC_" + _k + "%", b64("figs/nec_%s.png" % _k))
for _k in ("section","ab","st","detail","mesh","terrain","ring"): html = html.replace("%OEMS_" + _k + "%", b64("figs/oems_%s.png" % _k))
html = html.replace("%HORIZON%", b64("figs/horizon.png"))
html = html.replace("%BLSECT%", b64("figs/bluff_sections.png"))
html = html.replace("%BLARC%", b64("figs/bluff_arc.png"))
html = html.replace("%BLMAP%", b64("figs/bluff_map.png"))
html = html.replace("%PLANAREA%", b64("figs/plan_area.png"))
html = html.replace("%PLANPARCEL%", b64("figs/plan_parcel.png"))
html = html.replace("%SITING%", b64("figs/siting.png"))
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
    ("20 m (the dipole itself)", zt(DZ["db_20"]), "db_20"),
    ("40 m", zt(DZ["db_40"]), "db_40"),
    ("30 m", zt(DZ["db_30"]), "db_30"),
    ("17 m", zt(DZ["db_17"]), "db_17"),
    ("15 m", zt(DZ["db_15"]), "db_15"),
    ("10 m", zt(DZ["db_10"]), "db_10")]))
html = html.replace("%TMROWS%",
  "<tr><td>80 m @ 3.525</td><td>%s</td>%s</tr><tr><td>160 m @ 1.820</td><td>%s</td>%s</tr>" % (
    zt(DZ["tm_80"]), _cells(_DB["tm_80"]), zt(DZ["tm_160"]), _cells(_DB["tm_160"])))
html = html.replace("%SG80ROWS%",
  grid_row("DXC 80 m inverted-L (as built)</td><td>" + zt((MT["ab_80"]["r"], MT["ab_80"]["x"])), _RF["ab_80"]) +
  wire_row("SG-230 L — 16 m up T1 + 22 m @ az 30°", "C80") +
  wire_row("T1 → T2 span (55 m total)", "A80") +
  wire_row("T1 → T3 span (58 m total)", "B80"))
html = html.replace("%SG160ROWS%",
  wire_row("L, 16 m + 22 m (38 m total)", "C160") +
  wire_row("T1 → T2 span (55 m)", "A160") +
  wire_row("T1 → T3 span (58 m)", "B160"))

html = html.replace("%UPLATES%", uplates)
html = html.replace("%SPLATES3%", splates3)
html = html.replace("%NOLROWS%", "".join(nolrow(b) for b in ["30","20","17","15","12","10","6"]))
html = html.replace("%SRCBLOCKS%", SRC)
_p = html[html.index('<pre id="ptext">') + 16:]; _p = H.unescape(_p[:_p.index("</pre>")]).strip() + "\n"
open("reproduction-prompt.txt","w",encoding="utf-8",newline="\n").write(_p)
open("report.html","w",encoding="utf-8").write('<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + html)
print("report.html", os.path.getsize("report.html")//1024, "KB")
