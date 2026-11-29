import ast
s = open("mkreport.py", encoding="utf-8").read()
H = "<h2>Support trees " + "\\u2014" + " located from the LiDAR</h2>"
i0 = s.index(H)
i1 = s.index("<h2>Appendix: standalone SG-230 wires at the NW corner (superseded)</h2>")
new = '''<h2>Support trees \\u2014 not yet established</h2>
<p class="note"><strong>This section is deliberately empty of numbers.</strong> Two attempts to locate the support trees both failed verification against what is actually in the yard, so nothing here is published as fact.</p>
<p><strong>Attempt 1 \\u2014 handheld GNSS.</strong> Nine fixes walked to the candidate trees. Rejected: standing under a crown multipaths the signal, and the derived bearings proved 5\\u201316\\u00b0 wrong even though the phone reported only 10\\u201312 ft of error.</p>
<p><strong>Attempt 2 \\u2014 LiDAR canopy height model.</strong> A 1 m CHM built from 89,000 returns over the bare-earth DEM, crowns taken as local maxima. Also rejected, for reasons worth recording so the mistake is not repeated:</p>
<ul>
<li>These tiles carry <strong>no vegetation or building classes</strong> \\u2014 only ground (2), unclassified (1), reserved (8) and two noise classes. Everything standing up falls into \\u201cunclassified\\u201d, so wires, the mast itself and noise returns are indistinguishable from foliage.</li>
<li>The peak-finding window was 7 m, but a mature 50\\u201360 ft crown spans 10\\u201315 m, so <strong>one real tree registers as two or three</strong>. The CHM cross-sections show broad 10\\u201315 m humps, not the discrete crowns the detector reported.</li>
<li>Thirteen 40\\u201360 ft trees within 25 m of the mast on a 0.23-acre lot is not physically plausible \\u2014 the clearest sign the detection over-segmented.</li>
<li>The 2006 and 2018 surveys were merged, so a tree felled in the intervening 19 years would still appear.</li>
</ul>
<p>What survives both attempts is the terrain itself. The bare-earth DEM, the bluff, the horizon mask and every antenna pattern in this study rest on <em>ground</em> returns, which are properly classified and cross-validated against the independent USGS DEM. Only the vegetation inference failed.</p>
<p><strong>What is needed to finish the flat-top analysis:</strong> how many usable support trees there are, roughly where each stands relative to the mast \\u2014 a pace count and a compass bearing is ample, and more accurate than GNSS under canopy \\u2014 and an estimate of usable height on each. With those three numbers the span modelling is a short exercise: the machinery is built and validated, it is only waiting on correct inputs.</p>
<p class="note">The 80 m L leg bearing used throughout this study is 346\\u00b0, the direction from the mast toward the north-west corner of the lot, consistent with the description that the leg runs to the north-west corner tree. Earlier revisions used 323\\u00b0 and 341\\u00b0; the difference between 341\\u00b0 and 346\\u00b0 changes no conclusion, but a compass sighting along the actual wire would settle it.</p>

'''
s = s[:i0] + new + s[i1:]
# the map figure is no longer trustworthy either - drop its placeholder usage
s = s.replace('html = html.replace("%SUPMAP%", b64("figs/supports_map.png"))\n', '')
open("mkreport.py", "w", encoding="utf-8").write(s)
ast.parse(s)
print("retracted; SUPMAP reference removed")
