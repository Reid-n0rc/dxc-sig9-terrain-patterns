import re, ast
s = open("mkreport.py", encoding="utf-8").read()
i0 = s.index("<h2>Surveyed support trees — the real geometry</h2>")
i1 = s.index('<h2>Appendix: standalone SG-230 wires at the NW corner (superseded)</h2>')
new = '''<h2>Support trees \\u2014 located from the LiDAR</h2>
<figure><img src="%SUPMAP%" alt="property map with LiDAR-detected tree crowns, the 80 m L leg and candidate spans"></figure>
<p>Handheld GNSS fixes walked to each tree turned out to be unusable: standing under a crown multipaths the signal badly, and the positions came back 5\\u201316\\u00b0 off in bearing even though the phone reported 10\\u201312 ft of error. The trees are instead located directly from the LiDAR \\u2014 a 1 m canopy height model built from 89,000 returns (4.6 per m\\u00b2) over the bare-earth DEM, with crowns picked as local maxima. That is objective, needs no GPS, and measures the heights at the same time.</p>
<div class="twrap"><table>
<tr><th>Crown</th><th>East</th><th>North</th><th>Range</th><th>Bearing</th><th>Height</th><th>Hang height</th><th>Location</th></tr>
<tr><td><strong>L13</strong> \\u2014 the NW corner tree</td><td>\\u22124.5</td><td>+17.5</td><td>18.1 m</td><td>346\\u00b0</td><td><strong>18.4 m (60 ft)</strong></td><td>~16.4 m</td><td>inside the lot</td></tr>
<tr><td><strong>L11</strong></td><td>\\u22126.5</td><td>+9.5</td><td>11.5 m</td><td>326\\u00b0</td><td>15.7 m (52 ft)</td><td>~13.7 m</td><td>inside the lot</td></tr>
<tr><td><strong>L3</strong></td><td>+8.5</td><td>+15.5</td><td>17.7 m</td><td>29\\u00b0</td><td>14.8 m (49 ft)</td><td>~12.8 m</td><td>inside the lot</td></tr>
<tr><td><strong>L9</strong></td><td>\\u22122.5</td><td>+0.5</td><td>2.5 m</td><td>281\\u00b0</td><td>14.0 m (46 ft)</td><td>~12.0 m</td><td>inside, beside the mast</td></tr>
<tr><td>L1, L2, L4\\u2013L8, L10, L12</td><td colspan="6">nine further crowns of 41\\u201360 ft, all on neighbouring property</td></tr>
</table></div>
<p><strong>This settles the 80 m leg.</strong> L13 is the most north-westerly crown on the lot, it measures 60 ft, and it is the only 60-footer near the NW corner \\u2014 it is unmistakably the tree carrying the L today. The leg therefore runs on <strong>bearing 346\\u00b0</strong>, with the 14.85 m of wire ending a few metres short of the trunk and rope closing the gap. Every pattern in this study uses that bearing.</p>
<p><strong>Only four usable trees stand inside the property</strong>, which constrains the flat-top far more than the neighbourhood tree count suggests. A 20 m half-wave on each in-lot span, hung 2 m below the shorter crown, terrain-corrected like everything else:</p>
<div class="twrap"><table>
<tr><th>Span</th><th>Length</th><th>Axis</th><th>Broadside</th><th>Hang</th><th>EU 10\\u00b0</th><th>JA 10\\u00b0</th><th>SA 10\\u00b0</th><th>VK 10\\u00b0</th></tr>
<tr><td><strong>L3\\u2013L13</strong> \\u2014 the all-rounder</td><td>13.2 m</td><td>99\\u00b0</td><td>9\\u00b0/189\\u00b0</td><td>12.8 m</td><td><strong>+4.2</strong></td><td><strong>+3.5</strong></td><td>+0.3</td><td>\\u22122.5</td></tr>
<tr><td><strong>L11\\u2013L3</strong> \\u2014 the Japan span</td><td>16.2 m</td><td>68\\u00b0</td><td>158\\u00b0/338\\u00b0</td><td>12.8 m</td><td>\\u22121.6</td><td><strong>+6.8</strong></td><td>+3.0</td><td>\\u221213.0</td></tr>
<tr><td>L9\\u2013L13</td><td>17.1 m</td><td>173\\u00b0</td><td>83\\u00b0/263\\u00b0</td><td>12.0 m</td><td>+2.2</td><td>\\u22120.8</td><td>\\u22126.3</td><td>+4.3</td></tr>
<tr><td>L9\\u2013L3</td><td>18.6 m</td><td>36\\u00b0</td><td>126\\u00b0/306\\u00b0</td><td>12.0 m</td><td>\\u221212.1</td><td>+6.3</td><td>+1.6</td><td>\\u22121.5</td></tr>
<tr><td><em>DX Commander vertical, for reference</em></td><td>\\u2014</td><td>\\u2014</td><td>omni</td><td>\\u2014</td><td>\\u22121.2</td><td>\\u22123.2</td><td>\\u22125.1</td><td>\\u22123.8</td></tr>
</table></div>
<p><strong>L3\\u2013L13 is the one to build.</strong> It runs between the 60 ft NW tree already carrying the 80 m L and the 49 ft tree on the north-east side, entirely within the property, clear of the house, and it is the only span that is <em>positive toward Europe, Japan and South America at once</em>: +4.2, +3.5 and +0.3 dBi at 10\\u00b0, against the vertical\\u2019s \\u22121.2, \\u22123.2 and \\u22125.1. That is 5\\u20137 dB on all three paths from one 13 m wire. Its broadside runs almost due north\\u2013south, which is why it covers both the European and Japanese bearings instead of trading one for the other \\u2014 a 20 m half-wave is broad enough that EU at 40\\u00b0 and JA at 325\\u00b0 both sit inside the main lobes.</p>
<p>If Japan alone is the goal, <strong>L11\\u2013L3</strong> delivers +6.8 dBi \\u2014 the best single figure available on the lot \\u2014 but it nulls Europe and buries VK at \\u221213. The span is only 16 m, so it suits 20 m and up; 30 and 40 m would need the ends drooping as an inverted-V or the wire continuing as a doublet into the ladder-line scheme described above.</p>
<p class="note">Caveats worth keeping in view: crown heights are LiDAR canopy tops, so subtract a couple of metres for a practical attachment below the leader, which is what the hang column already does. Crown positions are good to about a metre; the heights to roughly half a metre. Nothing here depends on the handheld GNSS fixes any more. The nine neighbouring crowns include the best Europe-broadside geometry on the block (a 15.6 m span at 45\\u00b0/225\\u00b0 broadside, 5\\u00b0 off the EU bearing) \\u2014 worth knowing if a neighbour is ever amenable, but every recommendation above stays inside your own line.</p>

'''
s = s[:i0] + new + s[i1:]
open("mkreport.py", "w", encoding="utf-8").write(s)
ast.parse(s)
print("tree section replaced with LiDAR version")
