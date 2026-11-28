import re
PROMPT = r"""Model the DX Commander Signature 9 vertical with the 80 m inverted-L option at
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
"""

s = open("mkreport.py", encoding="utf-8").read()
m = re.search(r"(<details open><summary>reproduction-prompt\.txt</summary><pre>\n)(.*?)(\n</pre></details>)", s, re.S)
assert m, "prompt block not found"
s = s[:m.start(2)] + PROMPT.strip() + s[m.end(2):]
open("mkreport.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
print("reproduction prompt replaced (%d lines)" % len(PROMPT.strip().splitlines()))
