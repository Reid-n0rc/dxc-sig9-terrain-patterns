import numpy as np, json, re

# --- recompute nol.json (stock flat @10deg ranges) and WITHL from AGT-corrected grids ---
S = np.load("stock_grids.npz"); P = np.load("patterns_final.npz")
nol = {}
withl = {}
for b in ["30","20","17","15","12","10","6"]:
    g = S[b]; g10 = g[80]
    pk = np.unravel_index(np.argmax(g), g.shape)
    nol[b] = dict(g10min=float(g10.min()), g10max=float(g10.max()),
                  peak=float(g[pk]), pkel=int(90-pk[0]))
    ga = P["t"+b][80]
    withl[b] = "%+.1f … %+.1f" % (ga.min(), ga.max())
withl["30"] += " (peak at zenith)"
json.dump(nol, open("nol.json","w"))

s = open("mkreport.py", encoding="utf-8").read()

# WITHL dict rewrite
m = re.search(r"WITHL=\{.*?\}", s, re.S)
new_withl = "WITHL=" + json.dumps(withl, ensure_ascii=False).replace('", "', '","')
s = s[:m.start()] + new_withl + s[m.end():]

# --- verdicts, AGT-corrected refined numbers ---
def sub(pat, rep):
    global s
    s2 = re.sub(pat, rep, s, count=1, flags=re.S)
    assert s2 != s, pat[:40]
    s = s2

sub(r'"80":\("ok",.*?\),\n', '"80":("ok","Workable DX","−1.2 dBi @10° toward SA, −2.2 VK, −3.4 EU; JA reads −5.4 where the leg null bites. The L itself peaks at 36° — fine for short skip."),\n')
sub(r'"40":\("good",.*?\),\n', '"40":("good","Cleanest DX band","Quarter-wave behavior: −0.7 EU / −1.1 JA @10°, near-omni — as even as a compromise vertical gets over this soil."),\n')
sub(r'"30":\("bad",.*?\),\n', '"30":("bad","NVIS, not DX","The L takes the 10.1 MHz current (52% of the current moment) and fires it at the zenith (peak el 85°). −5.7 JA, −12.5 SA @10°."),\n')
sub(r'"20":\("warn",.*?\),\n', '"20":("warn","Compromised","Peak pushed to el 46° by the L; −2.4 EU / −3.3 JA / −6.5 SA @10° — roughly 2–3 dB behind a clean vertical everywhere that matters."),\n')
sub(r'"17":\("warn",.*?\),\n', '"17":("warn","Asymmetric","EU rides a lobe at +1.5 dBi @10°; JA sits in a −2.2 notch, SA/VK run −5…−6. The L carries 64% of the current moment here."),\n')
sub(r'"15":\("good",.*?\),\n', '"15":("good","Best all-round DX band","¾-wave behavior plus the bluff: +1.4 EU, +2.7 JA @10°, nothing worse than −1.1 on the DX bearings."),\n')
sub(r'"12":\("bad","Worst band".*?\),\n', '"12":("ok","Bluff-blessed lobes","The L (66% of current moment) makes a four-leaf pattern whose lobes land on the money paths: +2.2 EU, +2.9 JA @10° — but SA (−7.7) and the S/SW arc fall in the nulls."),\n')
sub(r'"10":\("ok",.*?\),\n', '"10":("ok","Lumpy but strong","EU +0.3, JA +2.7 @10° riding the bluff; deep inter-lobe nulls remain toward the south half."),\n')
sub(r'"6":\("good",.*?\),\n', '"6":("good","Spectacular toward JA","+5.9 dBi @10° toward JA, +2.1 EU — at 50 MHz the bluff behaves like a 1.3 λ tower. VK pays the terrain tax (−4.7)."),\n')
sub(r'"40":\("good","Clean omni",.*?\),\n', '"40":("good","Clean omni","−1.0 EU / −0.5 JA @10°, even ring."),\n')
sub(r'"30":\("good","Restored to a DX band",.*?\),\n', '"30":("good","Restored to a DX band","The stock element is a textbook λ/4 vertical: −1.5 EU / −0.9 JA @10°, omni — night-and-day versus the NVIS pattern the 80 m L forces."),\n')
sub(r'"20":\("ok","Soft",.*?\),\n', '"20":("ok","Soft","−3.4 EU / −4.4 JA @10° — the 20 m element couples into the 17 m and 40 m wires even stock; usable, not sparkling."),\n')
sub(r'"17":\("warn","Still the quirky band",.*?\),\n', '"17":("warn","Still the quirky band","−7.7 EU / −5.7 JA @10° — harmonic coupling into the 40 m element, a DXC family trait, not an 80 m L artifact."),\n')
sub(r'"15":\("good","Standout",.*?\),\n', '"15":("good","Standout","+2.0 EU, +2.9 JA @10° with the bluff — the best DX numbers on the stock antenna."),\n')
sub(r'"12":\("bad","Weakest stock band",.*?\),\n', '"12":("bad","Weakest stock band","−13.5 EU / −2.1 JA @10°, peak at el 63° — the 12 m resonance couples into the near-λ/2 20 m and near-λ 40 m elements."),\n')
sub(r'"10":\("good","Fixed",.*?\),\n', '"10":("good","Fixed","+1.8 EU / +3.2 JA @10°, uniform lobes — the EU notch was entirely the 80 m L."),\n')
sub(r'"6":\("good","Best of all",.*?\),\n', '"6":("good","Best of all","+3.0 EU / +3.8 JA @10°."),\n')

# --- JA cards & read ---
sub(r'<b>The 80 m leg sits 16° off the Japan line</b><p>.*?</p>',
 '<b>The 80 m leg sits 16° off the Japan line</b><p>The horizontal leg runs on bearing 341° (to the NW lot corner); Kansas→JA is 322–330°. On bands where the L carries current it behaves as a 0.7–1.5 λ long-wire whose deepest nulls hug its own axis. JA sits near the edge of that trough: 30 m −5.7, 20 m −3.3, 17 m −2.2 dBi @10° — while on 12/10 m the bluff hoists the L’s lobes into positive territory (+2.9/+2.7).</p>')
sub(r"<b>It's your longest path, so the window is lowest</b><p>.*?</p>",
 "<b>It's your longest path, so the window is lowest</b><p>KC→JA is ~10,000 km of multi-hop Pacific — arrival angles concentrate at 1–8°. At 5°, the best bands (15/12/10 m) manage 0 to −1.5 dBi and the rest sit at −4.5 to −10.7: one to two S-units of handicap before anyone else calls in the pileup.</p>")
sub(r'<p><strong>Read:</strong> disconnecting the L is still the decisive JA fix.*?</p>',
 '<p><strong>Read:</strong> with the bluff refinement and AGT normalization in, removing the L is no longer a uniform win toward Japan — it is a trade. 30 m gains a decisive +6.2 dB @5° (−10.3 → −4.1) and 10 m gains +2.7; 15 m is a wash; but 12 m and 17 m actually <em>lose</em> their bluff-hoisted L-lobes (12 m: −1.0 → −7.1). The clean resolution is the SG-230 plan below: stock DXC for the upper bands, the NW-corner wire for 80/160 — and accept that 12 m is quirky in every configuration this antenna offers.</p>')

# --- SG230 section numbers (AGT-corrected, refined) ---
sub(r'<tr><td>DXC 80 m inverted-L \(as built\)</td><td>−1\.5</td><td>−7\.0</td><td>−3\.9</td><td>−9\.1</td><td>\+0\.9</td><td>−0\.1</td></tr>',
 '<tr><td>DXC 80 m inverted-L (as built)</td><td>−3.4</td><td>−8.8</td><td>−5.4</td><td>−10.7</td><td>−1.2</td><td>−2.2</td></tr>')
sub(r'<tr><td>SG-230 L — 16 m up T1 \+ 22 m @ az 30°</td><td>−2\.6</td><td>−7\.8</td><td><strong>−1\.1</strong></td><td><strong>−6\.9</strong></td><td>−1\.4</td><td>−0\.4</td></tr>',
 '<tr><td>SG-230 L — 16 m up T1 + 22 m @ az 30°</td><td>−4.0</td><td>−9.3</td><td><strong>−2.5</strong></td><td><strong>−8.3</strong></td><td>−2.8</td><td>−1.9</td></tr>')
sub(r'<tr><td>T1 → T2 span \(55 m total\)</td><td>−1\.9</td><td>−8\.3</td><td>−6\.0</td><td>−12\.6</td><td>−4\.7</td><td>−8\.0</td></tr>',
 '<tr><td>T1 → T2 span (55 m total)</td><td>−3.3</td><td>−9.8</td><td>−7.4</td><td>−14.0</td><td>−6.2</td><td>−9.4</td></tr>')
sub(r'<tr><td>T1 → T3 span \(58 m total\)</td><td>−0\.6</td><td>−7\.5</td><td>−9\.4</td><td>−14\.1</td><td>−7\.6</td><td>−4\.2</td></tr>',
 '<tr><td>T1 → T3 span (58 m total)</td><td>−2.1</td><td>−8.9</td><td>−10.7</td><td>−15.5</td><td>−9.1</td><td>−5.7</td></tr>')
sub(r'by <strong>\+2\.8 dB toward Japan</strong> at 10° while giving up ~1 dB toward EU\.',
 'by <strong>+2.9 dB toward Japan</strong> at 10° (+2.4 dB at 5°) while giving up ~0.6 dB toward EU.')
# 160 table
sub(r'<tr><td>L, 16 m \+ 22 m \(38 m total\)</td><td>\+0\.9</td><td>\+1\.6</td><td>−0\.4</td><td>\+1\.1</td><td>~8 Ω \(lossy\)</td></tr>',
 '<tr><td>L, 16 m + 22 m (38 m total)</td><td>−0.8</td><td>−0.2</td><td>−2.0</td><td>−0.5</td><td>~10 Ω (lossy)</td></tr>')
sub(r'<tr><td>T1 → T2 span \(55 m\)</td><td>−1\.6</td><td>\+0\.3</td><td>−3\.6</td><td>−0\.4</td><td>~21 Ω</td></tr>',
 '<tr><td>T1 → T2 span (55 m)</td><td>−3.3</td><td>−1.5</td><td>−5.2</td><td>−2.0</td><td>~21 Ω</td></tr>')
sub(r'<tr><td>T1 → T3 span \(58 m\)</td><td>−0\.7</td><td>\+0\.4</td><td>−3\.4</td><td>−0\.5</td><td>~32 Ω</td></tr>',
 '<tr><td>T1 → T3 span (58 m)</td><td>−2.4</td><td>−1.4</td><td>−5.0</td><td>−2.1</td><td>~32 Ω</td></tr>')
sub(r'<p><strong>160 m verdict: run the long span — with a relay or clip\.</strong>.*?</p>',
 '<p><strong>160 m verdict: the 38 m L wins on paper, the span wins in copper.</strong> The short wire shows the best model dBi (−0.2 JA @10°), but its ~10 Ω feed hands a large share of the power to the tuner and the small radial fan; the 55–58 m spans trade ~1.3 dB of pattern for three times the feed resistance, so more watts actually leave. The practical build stays: the 80 m L as the primary wire, a switched extension to T2’s top engaged on 160. <strong>Overall verdict: the stock-return plan works.</strong> Stock Signature 9 for 40–6 m, SG-230 at the NW corner with the L for 80 m (+2.9 dB JA over today) and the extension for 160 m — a band the Signature 9 can’t offer at all.</p>')

# --- new Efficiency & currents section before "The Japan problem" ---
EFF = json.load(open("efficiency.json"))
rows = ""
order = ["80","40","30","20","17","15","12","10","6"]
for b in order:
    e = EFF["bands"][b]
    ab = e["ab"]; st = e.get("st")
    rows += "<tr><td>%s m</td><td>%.0f%% (%.1f dB)</td><td>%s</td></tr>" % (
        b, ab*100, 10*np.log10(ab),
        ("%.0f%% (%.1f dB)" % (st*100, 10*np.log10(st))) if st else "—")
eff_sec = """
<h2>Efficiency — and where the current actually flows</h2>
<p>Every gain figure on this page is <strong>Average-Gain-Test normalized</strong>: each model was re-solved over lossless perfect ground, where a correct model must average exactly 0 dB over the hemisphere; the deviation (0.6–3.1 dB depending on band and model — a known NEC-2 artifact of junction-dense parallel feeds under-reporting input power) was subtracted from every pattern. With that done, the hemisphere-average over the real ground becomes a true <em>ground efficiency</em>: the fraction of transmitter power that reaches the sky instead of warming Johnson County.</p>
<div class="twrap"><table>
<tr><th>Band</th><th>As built</th><th>Stock</th></tr>
%ROWS%
</table></div>
<p class="note">These are far-field ground-absorption efficiencies for lossless wire over εr = 13, σ = 8 mS/m soil — 30–67%, i.e. 1.7–5 dB, exactly the range verticals over average land are known for. They exclude conductor loss (negligible), near-field radial loss (~0.5–1 dB with 64 radials, per the literature), and ATU/feed losses on the far-off-resonance bands (30/15/6 m as built: expect another 0.5–2 dB in the tuner). The SG-230 wires model at 59–77% on 80 m and ~49–54% on 160 m before tuner loss. Low efficiency on 15 m as-built (32%) vs stock (41%) is another fingerprint of the L stealing current.</p>
<figure><img src="%CURRENTS%" alt="current distribution along each element for all nine bands"></figure>
<p>The current plots say in one picture what the whole study keeps finding: on 80 m the L carries 98% of the current moment, as designed — but it never lets go. It holds 52% on 30 m (the NVIS pattern), 64% on 17 m, 66% on 12 m, and fat standing waves on 10 m and 6 m. Even 15 m turns out to ride the 17 m element (48%) nearly as much as the 40 m ¾-wave it nominally uses. A multi-element parallel vertical is always an ensemble radiator; the L is simply its loudest member on most bands.</p>

""".replace("%ROWS%", rows)
i = s.index("<h2>The Japan problem</h2>")
s = s[:i] + eff_sec + s[i:]
s = s.replace('html = html.replace("%SITING%", b64("figs/siting.png"))',
 'html = html.replace("%SITING%", b64("figs/siting.png"))\nhtml = html.replace("%CURRENTS%", b64("figs/currents.png"))')

# --- summary table note: AGT mention (file stores ° escapes) ---
s = s.replace('<p class="note">DX arrival angles on these paths concentrate',
 '<p class="note">All values include the bluff refinement described above and Average-Gain-Test normalization (see the efficiency section). DX arrival angles on these paths concentrate', 1)

# --- prompt: add AGT/efficiency/currents bullet ---
sub(r'- Plots: polar azimuth cuts at 10 deg elevation with 3 dB rings;',
 '''- Average Gain Test: re-solve every deck over lossless perfect ground and
  subtract 10*log10(hemisphere-average gain) from all patterns (NEC-2's
  parallel-feed junctions under-report input power by 0.6-3.1 dB here);
  report ground efficiency = avg gain over real ground / avg over PEC.
- Current distribution plots per band (NEC segment currents, scaled by
  wavelength, grouped per element, dominant element by current moment).
- Plots: polar azimuth cuts at 10 deg elevation with 3 dB rings;''')

open("mkreport.py", "w", encoding="utf-8").write(s)
import ast
ast.parse(s)
print("final patch ok")
