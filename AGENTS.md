# Guide for agents

This repo models one antenna (DX Commander Signature 9 with an 80 m inverted-L) at one
house in Kansas: NEC-2 patterns, corrected for the real terrain from LiDAR. Use it as a
**worked example of the method**. The numbers, verdicts and recommendations do not
transfer to any other site or antenna.

## Status: read before quoting any result

**Provisional.** Everything on the site comes from one `scripts/rebuild.py` run of 2026-12-09 (`bluff.html` only redirects to the main
page). Keep the warning on every page until the bluff approximation has been compared with a simulation of the radials on the real slope.

**Changed on 2026-12-09.** Two errors in the earlier published results were corrected: the 80 m leg is at 324° true, not the assumed
345.6°, and the 64 radials are wires over Sommerfeld ground, not NEC's radial-screen card. As-built gains at 10° toward Europe and Japan
moved by 2 dB or less on 80, 40, 20, 17, 12 and 6 m, fell by 3 to 11 dB on 15 and 10 m, and fell by 3 dB on 30 m toward Japan.

- **Quote every gain as nominal with its lowest and highest value** (`data/sensitivity.json`, group by group; the report tables add the
  gain at the model's best match). Soil is separate. The ranges vary one input at a time and don't cover errors in the terrain method.
- **Only as-built 80, 40 and 20 m and stock 40 and 30 m are steady** (2 dB or less toward Europe and Japan). At 10°, EU / JA in dBi:
  as built 80 m -4.2 / -4.7, 40 m -2.0 / -2.5, 20 m -2.3 / -1.9; stock 40 m -2.9 / -2.9, 30 m -2.1 / -2.4.
- **Only two differences between as built and stock exceed the ranges:** 30 m toward Japan, where stock is about 7 dB better at 10°
  (as built -9.7, range -15.6 to -7.7), and 40 m, where as built is better by less than 1 dB.
- **As built, 30 and 15 m have a notch toward Japan,** the way the leg points. The 15 m figure (-11.3) ranges from -17.8 to -2.3, so
  it is not settled. Don't quote it as a firm loss.
- **Soil matters most on 80 m:** dry to wet runs -8.4 to -0.7 dBi toward Europe. About 26% of the power leaves as sky wave there.
- **The leg bearing is 324° true, read by the owner with a phone compass** (issue #1), with no back-sighting. The ±5° range is our
  allowance, not a measured accuracy. It matters most on 10 m (Europe: -0.9 at 319°, -11.4 at 329°) and on 15 m toward Europe.
- **The bluff method is an approximation.** It keeps flat-ground currents, radials included, and lowers a flat reflecting plane by 8 m
  under everything except the radials. It does not model the sloping radials. In this run the whole terrain correction changes as-built
  gains at 10° toward Japan by -1.4 to +1.5 dB; the earlier results gave it 3 to 6 dB on 15 to 10 m. Lowering the plane under the radials
  too moves as-built 10 m toward Japan by 2.4 dB and other bands by about 1 dB or less.
- **Radial height is a modelling choice** (20 mm). Between 10 and 50 mm the gains at 10° move by 0.3 dB or less, except 15 m (up to
  1.0 dB), stock 10 m (0.9) and 6 m (0.7). On flat ground at 60° elevation the effect reached 1.7 dB, so NEC is not a firm reference at high angles.
- **The openEMS slope model is solved for the as-built antenna, 80 to 10 m, on the real slope and on flat ground** (9 December 2026,
  nominal bearing only; `openems/COMPARISON.md`). The site's gains still come from NEC and were not changed to match.
  - Quote openEMS only at **5° to 20° on 20, 17, 15, 12 and 10 m**, and as **slope minus flat** (the terrain effect). 40 m and 30 m failed the
    mesh-turn test (0.51 and up to 0.54 dB against 0.3); 80 m fails it too (0.67 dB); 6 m fails the same test (0.83 dB) and has no openEMS case; nothing above 30° is usable.
  - **It contradicts the bluff method.** At 10° on 20, 17, 12 and 10 m the terrain effect toward Japan is +1.9 to +3.6 dB (bluff method:
    -0.1 to +0.9), toward Europe +0.6 to +1.5 dB (bluff: +0.2 to +1.8), and -2.4 to -4.0 dB toward 100° to 150°, uphill, where the bluff
    method can show no loss. The swing is terrain, not the 80 m leg: on flat ground 20, 17 and 12 m vary by 0.8 to 1.9 dB around the compass.
  - **Don't compare openEMS and NEC gains directly on 15 m or 10 m.** On flat ground they differ by 3.2 dB (15 m, a 1.5% resonance offset)
    and by 1.6 dB mean, 12.6 dB at worst (10 m, a 0.4% resonance offset: with NEC solved 0.45% higher the shapes agree to 0.43 dB RMS). NEC's 10 m
    gain toward Japan changes by 6 dB between 28.08 and 28.24 MHz, so **no single-frequency 10 m gain from either engine is the band's result.**
    Open: why the resonances differ, which engine is nearer the antenna, and a remaining +1.9 dB (10 m) and +1.1 dB (12 m) in openEMS. Elsewhere openEMS is 0.2 to 1.2 dB higher, 0.2 to 0.4 dB of it from thick radials.
  - Open: an error shared by all 64 stepped radials is unmeasured; four sloping radials in air differ from NEC by 0.4 to 1.3 dB at 21 MHz.
  - Stock and 6 m cases are not solved. No measurement confirms either model.
- **The model is not on frequency.** At chart lengths its best matches are 0.4 to 2.8% from the CW frequencies, except as-built
  40 m (4.4%) and 80 m (6.8%). The offsets are unexplained; don't tune them away. As-built 80 m never matches well: best SWR 3.3 at
  3.76 MHz (about 15 Ω). At the CW frequencies only as-built 15 m is below SWR 1.5. `data/onfreq.json` gives gains at the model's own
  best match. The owner says 10 m works on the real antenna; no readings have been taken.
- **Don't quote 10 m either way.** At 28.025 MHz the model's SWR is about 30 and the gains are low (as built -4.6 / -5.6); at its best
  match, 28.47 MHz, they are +0.7 / +1.6. Stock 10 m behaves the same way.
- **Convergence:** halving the segments moves gains toward Europe and Japan by 0.3 dB or less, except as-built 10 m (0.5 dB) and
  stock 10 m (1.7 dB toward Europe, in a deep notch). Average gains are 0.95 to 0.97.
- **Not measured:** a second sighting of the leg (#1), spreader heights (#10), whether the wire order is seen from above
  (#9), analyzer readings (#3). Plate gap, attachment points and pole tip are the owner's estimates. Sizes are from the MK2
  listing, and that the kit is an MK2 is assumed. Each value in `model2.py` is labelled with its source.
- Support positions are assumed (#4), so the flat-top, doublet, T and SG-230 results are provisional.

## Using this for another location

Work in a new repo or directory. Don't overwrite this site's data.

**Ask the user for these; don't guess:**

| Input | Where it is hard-coded here |
|---|---|
| Antenna coordinates, converted to the LiDAR's UTM zone | `SX, SY` in `build_dem2.py`, `profiles.py`, `siting.py`, `planning_map.py` and others; CRS `EPSG:26915` (zone 15N) |
| Antenna geometry: cut lengths, spreader sizes and heights, plate, fold-backs, wire and its insulation | `CHART`, `SLOT`, `SPREADERS` and `G` in `model2.py`, each labelled with its source |
| Bearing of any horizontal wire: the instrument, and whether it read true or magnetic (convert to true). A back-sighting from the far end and where the wire ends against a known boundary are cheap checks | `B80` in `scripts/model2.py` and `openems/model2.py`; `check_repo.py` fails if they differ |
| How sure that bearing is. ±5° is a reasonable allowance for a phone compass; a survey needs less | `BEARINGS` in `sensitivity.py`: the range shown with every result |
| Radials: count, length, wire size, and whether they lie on the ground, are buried or are raised | `nr`, `lr`, `rr` in `G` in `model2.py`; `hr` there is the modelled height (a choice, not an input); `radials()` lays them out. The 8 radials of the extra wires are in `sg230.py` and `doublet.py` |
| Support positions and usable heights, measured on the ground | `doublet.py`, `sg230.py` |
| Bands and frequencies | `BANDS` in `model2.py`; repeated as `F`/`freqs` elsewhere |

**Look these up or derive them for the new site:**

| Input | Where it is hard-coded here |
|---|---|
| Soil εr and σ (13 and 0.008 S/m here) | `eps`, `sig` in `model2.py`; `GN` cards in `sg230.py`, `doublet.py`, `southfix.py`. Run a drier and a wetter case too |
| Great-circle bearings to target regions (EU 40, JA 325, SA 150, VK 250 from Kansas) | `DXAZ` in `analyze.py`, `refine.py`, `stock_an.py` |
| Height of any drop-off or rise near the antenna | `DH = 8.0` in `mesa.py`; `full_drop`, `full_rise` in `terrain_w.py`; `HS` in `southfix.py` |

Run `grep -nE "340630|4319903|26915|345\.6|kc0id|4nec2" scripts/*.py` to find the site constants
and any remaining Windows paths. Better: put them all in one config module in your copy.

Before building anything, run `python scripts/ground_check.py` with the new site's radials, soil and bands. It solves one vertical
with NEC's radial-screen card and with explicit radials at several heights, and runs the average gain test. It shows how far the
ground model alone moves the answer on each band, and needs no other file from this repo.

On flat ground, skip the bluff and rise models (`mesa.py`, `southfix.py`, the blend in `refine.py`).

**Privacy:** exact coordinates, parcels and house footprints identify someone's home. Ask the user
before publishing them.

### Data sources

| Data | Source | Notes |
|---|---|---|
| LiDAR point clouds | USGS 3DEP (The National Map downloader) | US only. Use ground class 2. Elsewhere use the national LiDAR programme |
| Wider terrain | USGS 1-arc-second DEM | Get every tile within 10 km. This site needed two |
| Parcels, buildings | County GIS | Optional, for siting and maps. Follow the service's terms |
| Streets | OpenStreetMap | Optional. Attribution required |
| Element dimensions | Manufacturer's manual, then the user's tape measure | The measurement wins |

### NEC engine

`model2.run()` uses 4nec2's `nec2dxs5k0.exe` if it is installed, otherwise PyNEC (`pip install PyNEC`)
through `pynec_engine.py`. The published results use PyNEC. It matched the Windows engine's earlier stock
patterns to within 0.01 dB in shape. The current decks have not been run on 4nec2. They join 65 wires at one point, which it may not
accept, and with halved segments a 6 m deck may pass its 5000-segment limit.

## Run order

    python scripts/ground_check.py ...   # once per site: how much the ground model matters (see "Using this for another location")
    python scripts/rebuild.py            # solve, plot, build and validate in build/
    python scripts/rebuild.py --install  # the same, then copy the results into the repo

It needs numpy, scipy, matplotlib, pyproj and PyNEC. `NEC_JOBS` sets the number of parallel solves (default 8, about 300 MB
each, up to 1 GB for the halved-segment cases). The run of 2026-12-09 took 99 minutes with 8 workers. It also sets `OPENBLAS_NUM_THREADS` and `OMP_NUM_THREADS` to 1 unless you set them: on Linux, numpy otherwise starts
one thread per CPU in every worker and the run all but stops. After a text change, `--pages` rebuilds only the pages.

A full run starts from an empty `build/`, stops at the first error and keeps a log per step. The order is in `SOLVE` and
`PLOT` at the top of the script:

1. `asbuilt`, `parse2`, `stock`: solve over flat ground at cut-chart lengths. Nothing is tuned.
2. `mesa`, `sg230`: the same currents over ground 8 m lower (the bluff), and alternative wires.
3. `agt`, `apply_agt`: average gain test, then normalise.
4. `analyze`, `stock_an`, `refine`, `southfix`, `sg230_refine`: terrain corrections. `southfix` also solves the doublet and T.
5. `ja_study`, `match`, `onfreq`, `sensitivity`, `export_csv`: variants, best-match check, gains at the best match, error ranges, CSVs.
   `sensitivity` also keeps the as-built patterns at the other leg bearings (`bearing_grids.npz`) and is by far the longest step.
6. Figures (`bearing_figs` first: the as-built charts with the bearing spread), `write_decks`, `mkreport`, `mksite`, `validate`.

Before a long run on a big machine, rehearse it on one band: copy the repo, limit the loops in `match.py`, `onfreq.py` and
`sensitivity.py` to that band, fill the others with marked dummy values, and run `rebuild.py` there to the end. Never install from it.
Check that `match.py` finds a match on every band first: without one, `onfreq.py` stops the build.

Terrain is a separate, earlier stage because it needs the LiDAR downloads: `build_dem2.py`, then `profiles.py`,
then `siting.py`. Copy their outputs into `data/` and `figs/` before rebuilding.

`pipeline.py` holds the shared deck-to-corrected-pattern steps. Use it for any new study.

`provenance.py` stores a hash of the decks and inputs behind each grid, and `rebuild.py` keeps `manifest.json`: the hash of
every grid, table, figure, deck and page, with the code that made it. `validate.py` fails if anything differs. After
installing, or at any later time, check the repo itself with `python scripts/provenance.py`. Call `stamp()` in any
new script that writes a grid, and add the script to `SOLVE` or `PLOT`.

### openEMS (radials on the real slope)

Read [openems/OPENEMS.md](openems/OPENEMS.md) for the model, checks, run order and limits. It is separate from `rebuild.py`, which only
copies its seven images (`figs/oems_*.png`), reads `data/slope_compare.json` (written by `openems/slope_compare.py`) and runs `openems/check_repo.py`. That check fails if an image
or result is out of date, or if `openems/model2.py` and `scripts/model2.py` no longer describe the same antenna, soil and radials. The way they
model the ground differs on purpose. The report's openEMS tables are filled from `data/slope_compare.json`; the sentences around them are typed by hand.

To use the openEMS method for another antenna, site or frequency, start at "Using this for another antenna, site or frequency" in
`openems/OPENEMS.md`: it has the validation ladder, how to choose mesh, box and field sampling, what is site-specific, and the tests in `openems/tests/`.

**Don't edit these while cases are running or their results are in use:** `openems_model.py`, `openems_geo.py`, `openems_run_cases.py`,
`thinwire.py`, `pair2d.py`, `model2.py` and `terr.npz` in `openems/`. Every run is tied to their exact bytes, so any change means solving
every case again.

## NEC model rules

NEC joins wires only where segment **ends** coincide. A 1 mm gap is an open circuit and NEC gives no
warning. `model2.run()` therefore refuses any deck that fails `check_continuity.py`. Check decks
yourself with:

    python scripts/check_continuity.py nec/*.inp

- **Reuse exact coordinates** at a joint. Never recompute an endpoint a second way.
- **Break wires at every joint.** A wire landing mid-segment is not connected.
- **No floating wires** unless they are meant to be parasitic.
- **Never use NEC-2's radial-screen card (`GN 0 n`) for gain.** It gives the perfect-ground feed impedance, so near-field ground loss is
  missing, and in the far field (`RP 0`) the radials do not count. It can agree at one frequency and be wrong by a few dB at another:
  compare band by band (`ground_check.py`). The engine and the continuity check here refuse it. Model each radial as a wire over
  Sommerfeld ground (`GN 2`, `GE -1`).
- **NEC-2 can't put wire on or in soil.** Hold radials, and everything else, a little above it (`hr`, a few cm) and treat that height
  as a modelling choice: solve 10 and 50 mm (or the range that suits the site) as sensitivity cases and report the spread. It grows
  with frequency and is larger at high elevation angles than near the horizon, so state it as a limit of any NEC gain above about 30°,
  and of NEC as a reference for another solver there.
- **Join all radials at one point under the feed, and grade their segments:** short (about 0.1 m) where they meet the feed, longer
  (up to 0.6 m or 1/20 wavelength) farther out, and similar to the feed segment at the joint. Ungraded radials made low-band gain depend
  on the radial height. A joint moved off centre wrecked the average gain test.
- **If a radial plate is modelled, end its thick inner piece where neighbouring radials are well apart** (here at 11 cm). Ending it
  where they are millimetres apart reads as a bad joint.
- **Keep radials on the earth if they lie on the earth.** The bluff was once modelled by raising the antenna 8 m on
  eight wires in the air. `mesa.py` now keeps the ground-mounted currents and lowers only the reflecting ground. With
  no drop it must match NEC within 0.2 dB, or it raises.
- **Model plates and hubs.** Here six elements once left a single point at narrow angles. Adding a plate changed some
  bands by up to 8 dB. A solid plate is a wheel of spokes and rim. Too thin a feed wire beside it pulled the average
  gain under 0.9, twice: the second time when explicit radials were added at its foot. A feed much thicker than the wire it drives
  fails the other way (a bare vertical over perfect ground read 1.5 with a 6:1 step). Check the average gain on the band and feed
  position most likely to fail, not only the nominal case.
- **Model fold-backs as two wires,** small end loops included: leaving out the 6 cm loops put 10 m 0.3 MHz high. Use
  segments about as long as the gap at both ends of the pair and on the wire just below it. One 5 cm segment there put
  20 m 1.4% low. Wires touching jacket to jacket need `fold()` in `model2.py`, because NEC leaves out the PVC between them. Declare each in the deck with `CM GAP tag tag metres`, or the continuity check rejects it.
- **Model insulation.** See `insulation()` in `model2.py`. Here it lowers resonance by a few percent.
- **Never step the wire radius partway up an element.** NEC-2 put 20 m up to 2.5% off; an independent solver did not.
- **Match segments at joints:** lengths within 5:1, similar radii.
- **Grade segments at a driven hub.** Long segments meeting a short feed segment spoil the average gain.
- **Don't tune lengths to the answer.** Solve at the real cut lengths and compare resonances with the real antenna. An
  earlier version tuned to resonance, then called the good SWR confirmation. It also used another model's cut chart.
- **Average gain test:** solve over perfect ground (`GN 1`). The result must be 0.9–1.1. Outside that,
  fix the model. Scaling the gain does not repair a bad current distribution, which was the
  mistake here (factors reached 2.25).
- **Convergence:** halve the segment length. If gains you care about move more than about 0.5 dB, refine.
- **Same geometry everywhere.** Compute the average gain from the deck that made the pattern. Here it
  was once computed for a different leg bearing.

## Process rules

Learned on this project; they apply to any antenna, site or solver.

- **Run the cheap test that can tell two explanations apart before the expensive run.** One vertical, one band, a few minutes.
- **Get measured inputs before solving,** above all the bearing of any horizontal wire. Record the instrument and whether it reads true
  or magnetic. Show results as nominal with lowest and highest, not as one number.
- **Compare methods on every band, not one.** Two ground models agreed on one band here and differed by 2 dB on another.
- **When two solvers disagree, suspect both.** Neither is the reference until each has passed its own checks on a simple case.
- **Patterns of closely coupled wires can change by several dB within 1 to 3% of frequency.** Give the gain at the model's best match
  beside the gain at the operating frequency, and include wire length in the ranges.
- **A low feed resistance hides a resonance from an SWR test.** `match.py` accepts a dip near a reactance zero when nothing is below 3,
  and reports the SWR. Sweep every band cheaply before a long run: a band with no match stops the build.
- **When two copies of a model must agree but differ on purpose in one part,** compare the shared part exactly, compare the rest as
  values, and print the intended differences (`openems/check_repo.py`). Then change each value once in a copy and confirm the check fails.
- **Tie results to hashes of their inputs and code, not to file times.** Time checks fail on a loaded machine.
- **Rehearse a long pipeline on one band,** with marked dummy values for the rest, and never install from the rehearsal.
- **Parallel NEC workers need one BLAS thread each** (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`).
- **Hold dependent jobs behind a gate** so nothing restarts by itself on a model known to be wrong.

## Errors and warnings

**Nothing may fail silently.** This applies to the NEC engine, the checks, the Python steps and any
code you add.

1. **Capture everything.** Keep the engine's console output and read its output file: NEC can report an
   error there and still exit normally. Don't use `/dev/null`, bare `except:` or blanket warning filters.
2. **Try to fix the cause** of every error and warning, then re-run that step and all later ones.
3. **Never fix the symptom.** Don't loosen a limit, skip a check, drop a band, fill missing cells or
   reuse an older output to get a pass.
4. **Stop on errors.** Don't build on a failed step. If you can't fix it, stop and ask the user.
5. **Report all of it to the user,** including what you fixed: the message, the deck or step, the cause,
   what you changed, how results moved, and what remains. Put unresolved warnings next to the results
   they affect. If there were none, say so and name the checks you ran.

| Message | Usual fix |
|---|---|
| Ends not joined, separate groups | Reuse the exact joint coordinates; split the wire at the joint |
| Wires touch or cross | Join them at a segment end, or correct the spacing |
| Segment or radius ratio | Even out segments near the joint; model the real hub; match the radii |
| Segment too long or too short | Change the segment count; merge tiny leftover wires |
| Average gain outside 0.9–1.1 | Fix the feed and joints first, then refine segments |
| Missing pattern rows, no output | Read the engine output; check paths, card format and the engine's segment limit |
| Missing LiDAR tile or DEM gap | Download the tile. If you must fill, say where and from what |

`model2.run()` prints every warning and raises on broken geometry, engine errors and incomplete output.
`agt.py` exits with an error if any average gain is out of range. If you replace the engine, keep these checks.
`build_dem2.py` only prints `skip` for an unreadable LiDAR file and carries on: treat that as an error.

## Conventions

- NEC axes: x = east, y = north, z = up, metres. NEC phi runs anticlockwise from east, so compass azimuth = 90 − phi.
- Raw grids are `[theta, phi]`; processed grids are `[elevation, compass azimuth]`. Both are (90, 360) in 1° steps.
- Gains are dBi. Row 0 (elevation 0°) of a processed grid is a −99 placeholder, not data.

## Limits to state with any result

- The terrain correction is an approximation: two flat-ground solutions blended by a weight, plus one
  knife edge. It has not been checked against measurements or a ray-tracing tool such as HFTA.
- The downhill tilt credit has no uphill penalty, so it can only help.
- Trees, houses, feedline common-mode current and tuner loss are not modelled.
- Closely coupled elements are sensitive to centimetres. Vary everything assumed (`sensitivity.py`), and only report
  differences larger than that spread.
- Keep measured, assumed and modelled values visibly separate. Both attempts to find support trees
  remotely (phone GNSS, LiDAR canopy) failed, and conclusions built on them had to be withdrawn.

## Keeping the repo current

Leave the repo describing one current model. Git history is the archive.

**When you change something, update what depends on it in the same change:**

| Changed | Also do |
|---|---|
| Geometry, bearing or lengths | `rebuild.py --install`. Then update `openems/` (its `model2.py`, and `terr.npz` if the bearing changed), redraw its images and solve its cases again |
| Soil or radials | Same |
| Terrain data or site position | The terrain stage, then `rebuild.py --install`; recheck `DH`, `full_drop`, `full_rise`, `HS` |
| Frequencies or target bearings | Every duplicate listed above, then re-run |
| Any result | The verdicts and prose in `mkreport.py` and `mksite.py`. Most numbers are filled in from the data, but the wording around them is typed by hand |
| Files, run order or method | `README.md`, this file, and the reproduction prompt in `mkreport.py` |

If you can't re-run a step, mark its outputs stale in the status section above. Don't leave old numbers
looking current.

**Before finishing:**

1. Search for the old value (for example `grep -rnE "323|341" README.md scripts`) and fix each leftover.
   This repo has published several different leg bearings at once.
2. Edit the generators, not the built HTML.
3. Run `check_continuity.py`, `validate.py` (part of `rebuild.py`) and `provenance.py`. They cannot tell whether the prose matches the
   tables, so read the pages yourself.
4. Review `git status` for files you made but don't need.

**Remove what is stale or no longer needed:**

- Delete superseded scripts, data, figures and text. Don't keep `_old` copies or "superseded" appendices.
- Delete one-off patch scripts once applied.
- When a finding is retracted, remove everything that relied on it, including recommendations, and keep
  at most a short note on why.
- Before deleting, search scripts, HTML and docs for the filename and fix any references. Keep source
  data that can't be downloaded again. If you aren't sure something is unused, ask the user.
- Commit removals separately so they are easy to review and undo.

Current candidates, not yet removed (confirm each first):

- Old readers: `parse_out.py`, `build_dem.py`.
- Applied patches: `bigpatch.py`, `final_patch.py`, `newprompt.py`, `patch_report.py`, `refresh_text.py`,
  `retract.py`, `tables_patch.py`.
- Retracted tree work: `canopy.py`, `treefind.py`, `treesec.py`, `supports_map.py`, `data/chm.npz`,
  `data/trees_lidar.json`, `data/inlot_spans.json`.
- Old outputs: `data/tuned.json`, `data/patterns_flat.npz`.
- Unlinked pages: `bluff.html`, `bluff_artifact_stub.html`, `mk_bluff.py`.
