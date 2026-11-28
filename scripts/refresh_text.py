"""Bring every hand-written number and characterisation in the report into line
with the final 1-degree, AGT-normalised, datum-harmonised grids."""
import re, json, numpy as np

R = np.load("refined.npz"); D = np.load("doublet_refined.npz")
E = json.load(open("efficiency.json"))
S = {r["band"]: r for r in json.load(open("summary.json"))}
T = {r["band"]: r for r in json.load(open("stock_summary.json"))}
s = open("mkreport.py", encoding="utf-8").read()

def put(old_pat, new, label):
    global s
    n = re.subn(old_pat, lambda m: new, s, count=1, flags=re.S)
    if n[1] == 0:
        print("  SKIP (no match):", label); return
    s = n[0]; print("  updated:", label)

# ---------- as-built verdicts ----------
put(r'"80":\("ok",.*?\),\n',
 '"80":("ok","Even but unremarkable","\\u22122.8\\u2026\\u22124.3 dBi @10\\u00b0 on every DX bearing \\u2014 the most uniform band on the antenna, and the only one where no direction is favoured or punished. Peak 1.7 dBi at 32\\u00b0."),\n', "80 verdict")
put(r'"40":\("good",.*?\),\n',
 '"40":("good","Cleanest DX band","\\u22120.8 EU / \\u22121.3 JA @10\\u00b0, near-omni, peak at 27\\u00b0 \\u2014 the band whose pattern the L disturbs least, and the best all-round performer as built."),\n', "40 verdict")
put(r'"30":\("bad",.*?\),\n',
 '"30":("bad","High-angle, DX-starved","The L carries 52% of the current moment and spreads the pattern into a broad 20\\u201389\\u00b0 plateau peaking at 32\\u00b0. Only \\u22124.3 dBi at 10\\u00b0 and \\u22128.1 at 5\\u00b0 \\u2014 the power is there, just never at DX angles."),\n', "30 verdict")
put(r'"20":\("warn",.*?\),\n',
 '"20":("warn","Worst high-angle offender","The L lofts the peak to 63\\u00b0 elevation. \\u22122.5 EU / \\u22124.0 JA @10\\u00b0, and a brutal \\u221215.4 toward JA at 5\\u00b0 \\u2014 the band loses most at exactly the angles long paths arrive on."),\n', "20 verdict")
put(r'"17":\("warn",.*?\),\n',
 '"17":("warn","Mediocre everywhere","\\u22120.9 EU / \\u22125.5 JA @10\\u00b0; the L takes 64% of the current moment and leaves a pattern with no strong direction. Peak 1.6 dBi at 37\\u00b0."),\n', "17 verdict")
put(r'"15":\("good",.*?\),\n',
 '"15":("good","Best JA band of the mid group","+2.2 dBi @10\\u00b0 toward Japan on the \\u00be-wave 40 m element \\u2014 but \\u22121.6 toward Europe. A directional band as built, not an all-rounder."),\n', "15 verdict")
put(r'"12":\("ok",.*?\),\n',
 '"12":("warn","Flat and unhelpful","\\u22122.7 EU / \\u22120.4 JA @10\\u00b0. The L (66% of the current moment) scatters the pattern into lobes that mostly miss; nothing here is bad enough to abandon, nothing good enough to favour."),\n', "12 verdict")
put(r'"10":\("ok",.*?\),\n',
 '"10":("warn","Strongly JA-biased","+3.9 dBi @10\\u00b0 toward Japan riding the bluff, but \\u22125.6 toward Europe and \\u221214.8 toward South America. One of the most lopsided patterns in the study."),\n', "10 verdict")
put(r'"6":\("good",.*?\),\n',
 '"6":("good","Outstanding toward JA","+5.1 dBi @10\\u00b0 and +6.9 at 5\\u00b0 toward Japan \\u2014 at 50 MHz the 8 m bluff is 1.3 \\u03bb of free height. Europe pays for it at \\u22125.7."),\n', "6 verdict")

# ---------- stock verdicts ----------
put(r'"40":\("good","Clean omni",.*?\),\n',
 '"40":("good","Clean omni","\\u22120.7 EU / \\u22120.7 JA @10\\u00b0, even ring, peak 25\\u00b0."),\n', "stock 40")
put(r'"30":\("good","Restored to a DX band",.*?\),\n',
 '"30":("good","Restored to a DX band","A textbook \\u03bb/4 vertical: \\u22121.4 EU / \\u22121.0 JA @10\\u00b0, peak at 26\\u00b0 instead of the L\\u2019s 32\\u00b0 plateau \\u2014 and +3.6 dB better toward JA than as built."),\n', "stock 30")
put(r'"20":\("ok","Soft",.*?\),\n',
 '"20":("ok","Soft but honest","\\u22123.4 EU / \\u22124.4 JA @10\\u00b0 \\u2014 similar to as-built at 10\\u00b0, but the peak drops from 63\\u00b0 to 34\\u00b0 and 5\\u00b0 gain toward JA improves by 10 dB (\\u221215.4 \\u2192 \\u22125.5)."),\n', "stock 20")
put(r'"17":\("warn","Still the quirky band",.*?\),\n',
 '"17":("bad","Worse stock than as built","\\u22128.5 EU / \\u22125.7 JA @10\\u00b0 \\u2014 without the L the 17 m element couples hard into the 40 m wire. The one band the L actually helps."),\n', "stock 17")
put(r'"15":\("good","Standout",.*?\),\n',
 '"15":("good","Standout","+1.8 EU / +2.9 JA @10\\u00b0 and positive in every direction \\u2014 the best all-round band in the entire study, stock or otherwise."),\n', "stock 15")
put(r'"12":\("bad","Weakest stock band",.*?\),\n',
 '"12":("bad","Weakest stock band","\\u221210.7 EU / \\u22122.1 JA @10\\u00b0, peak at 65\\u00b0 \\u2014 the 12 m resonance couples into the near-\\u03bb/2 20 m and near-\\u03bb 40 m elements. Bad in both configurations."),\n', "stock 12")
put(r'"10":\("good","Fixed",.*?\),\n',
 '"10":("good","Fixed","+1.2 EU / +3.2 JA @10\\u00b0, positive all round \\u2014 removing the L converts a 9 dB EU-to-JA imbalance into an even pattern."),\n', "stock 10")
put(r'"6":\("good","Best of all",.*?\),\n',
 '"6":("good","Balanced","+2.2 EU / +3.1 JA @10\\u00b0 \\u2014 2 dB less JA peak than as built, but 8 dB better toward Europe."),\n', "stock 6")

# ---------- efficiency prose ----------
put(r'These are far-field ground-absorption efficiencies for lossless wire over \\u03b5r = 13, \\u03c3 = 8 mS/m soil \\u2014 [^<]*?, exactly the range verticals over average land are known for\.',
 'These are far-field ground-absorption efficiencies for lossless wire over \\u03b5r = 13, \\u03c3 = 8 mS/m soil \\u2014 23\\u201350% as built and 32\\u201376% stock (1.2\\u20136.4 dB), the range verticals over average land are known for.', "efficiency prose")

# ---------- JA cards ----------
put(r"<b>It's your longest path, so the window is lowest</b><p>.*?</p>",
 "<b>It's your longest path, so the window is lowest</b><p>KC\\u2192JA is ~10,000 km of multi-hop Pacific, so arrival angles concentrate at 1\\u20138\\u00b0 \\u2014 and that is exactly where the as-built antenna collapses on the low and mid bands: at 5\\u00b0 it manages \\u22125.8 on 40 m, \\u22127.3 on 30 m, \\u22129.8 on 17 m and \\u221215.4 on 20 m. The high bands are a different story (see the next card).</p>", "JA card 2")
put(r'<b>The 80 m leg sits 16° off the Japan line</b><p>.*?</p>',
 '<b>The high bands are fine; the low and mid bands are not</b><p>The final model splits Japan in two. On 15/10/6 m the bluff delivers +2.2/+3.9/+5.1 dBi at 10\\u00b0 \\u2014 genuinely competitive. On 80/40/30/20/17 m, where the 80 m L carries 52\\u201398% of the current and its long-wire null axis (341\\u00b0/161\\u00b0) sits only 16\\u00b0 off the JA bearing, you get \\u22121.3 to \\u22125.5 dBi at 10\\u00b0 and far worse at 5\\u00b0. If JA feels impossible, it is the low and mid bands doing it.</p>', "JA card 1")
put(r'<p><strong>Read:</strong> with the final terrain model in.*?</p>',
 '<p><strong>Read:</strong> removing the L is a clear win toward Japan on the bands that were broken: 30 m gains +3.6 dB at 10\\u00b0 and +2.1 at 5\\u00b0, 20 m gains ~10 dB at 5\\u00b0 (\\u221215.4 \\u2192 \\u22125.5), and 10 m holds its +3 dBi while gaining 7 dB toward Europe. The exceptions are 17 m (the L helps there) and 12 m (bad either way). Combined with the flat-top plan below \\u2014 stock DXC for 40\\u20136 m, the T-mode wire for 80/160 \\u2014 this is the configuration that fixes Japan.</p>', "JA read")

open("mkreport.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
print("done")
