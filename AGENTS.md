# Guide for agents

This repo models one antenna (DX Commander Signature 9 with an 80 m inverted-L) at one
house in Kansas: NEC-2 patterns, corrected for the real terrain from LiDAR. Use it as a
**worked example of the method**. The numbers, verdicts and recommendations do not
transfer to any other site or antenna.

## Status: read before quoting any result

**Provisional.** The antenna model was corrected and re-solved on 2026-12-08, and everything on the site comes from one
`scripts/rebuild.py` run (`bluff.html` only redirects to the main page). Keep the warning on every
page until the bluff approximation has been compared with a simulation of the radials on the real slope.

- **Known error: the radials.** Every deck uses NEC's `GN 0 64` radial shortcut. It gives the perfect-ground feed impedance, so ground loss near
  the antenna is missing, and the sky reflection uses bare soil. With Sommerfeld ground and 64 radial wires, single verticals changed at 10° by
  about -0.6 dB on 40 m and +0.7 to +2 dB on 20 to 10 m; 80 m depends on the assumed radial height. Don't quote any gain, range or
  comparison below as settled. `RP 4` is not a fix: it overshoots.
- **Known error: the leg bearing.** These results use 345.6°. The owner reported 324° on 2026-12-08 (true or magnetic not confirmed). As-built
  30 to 10 m change most, 10 m by up to 9 dB. All results must be solved again.
- **The bluff method is an approximation.** It keeps flat-ground currents and lowers a flat reflecting plane by 8 m. It does
  not model the sloping radials, and it supplies several dB toward Japan on 15, 12 and 10 m.
- **The openEMS slope model has no results yet.** `openems/` holds the model, images and finished single-wire and fold-back checks. The
  full-antenna runs are still going. Don't quote or predict a slope result.
- **Only as-built 80, 40 and 20 m and stock 40 and 30 m are steady** (2 dB or less toward Europe and Japan) against the
  unmeasured details, soil apart. Compare configurations only where the difference is larger than the ranges in
  `data/sensitivity.json`. There are two: 30 m toward Japan, where stock
  is about 3 dB better at 10°, and 40 m, where as built is better by less than 1 dB.
- **The model is not on frequency.** At chart lengths its best matches are 0 to 2.8% from the CW frequencies, except as-built
  40 m (4.0%) and 80 m (6.0%). The offsets are unexplained; don't tune them away. At the CW frequencies only as-built 15 m
  and stock 40 m are below SWR 1.5. `data/onfreq.json` gives gains at the model's own best match. The owner says 10 m
  works on the real antenna; no readings have been taken.
- **Don't quote as-built 10 m toward Japan (+5.2 dBi) as an advantage.** The model's SWR there is about 16, and at its best
  match the gain is -1.1.
- **Convergence:** halving the segments moves gains toward Europe and Japan by 0.3 dB or less, except stock 10 m (0.6 dB).
- **Not measured:** the 80 m leg bearing relative to true north (reported as 324°, modelled at 345.6°, issue #1), spreader heights (#10), whether the wire order is seen from above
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
| Bearing of any horizontal wire, from a compass sighting along the wire (apply declination) | `B80` in `model2.py`, the only place it is set |
| Radials: count, length, wire, and whether they lie on the ground | `GN` card in `model2.py`, `sg230.py`, `doublet.py` |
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
patterns to within 0.01 dB in shape; the current decks have not been run on 4nec2.

## Run order

    python scripts/rebuild.py            # solve, plot, build and validate in build/ (25 minutes with 12 workers)
    python scripts/rebuild.py --install  # the same, then copy the results into the repo

It needs numpy, scipy, matplotlib, pyproj and PyNEC. `NEC_JOBS` sets the number of parallel solves (default 8, about 300 MB
each). It also sets `OPENBLAS_NUM_THREADS` and `OMP_NUM_THREADS` to 1 unless you set them: on Linux, numpy otherwise starts
one thread per CPU in every worker and the run all but stops. After a text change, `--pages` rebuilds only the pages.

A full run starts from an empty `build/`, stops at the first error and keeps a log per step. The order is in `SOLVE` and
`PLOT` at the top of the script:

1. `asbuilt`, `parse2`, `stock`: solve over flat ground at cut-chart lengths. Nothing is tuned.
2. `mesa`, `sg230`: the same currents over ground 8 m lower (the bluff), and alternative wires.
3. `agt`, `apply_agt`: average gain test, then normalise.
4. `analyze`, `stock_an`, `refine`, `southfix`, `sg230_refine`: terrain corrections. `southfix` also solves the doublet and T.
5. `ja_study`, `match`, `onfreq`, `sensitivity`, `export_csv`: variants, best-match check, gains at the best match, error ranges, CSVs.
6. Figures, `write_decks`, `mkreport`, `mksite`, `validate`.

Terrain is a separate, earlier stage because it needs the LiDAR downloads: `build_dem2.py`, then `profiles.py`,
then `siting.py`. Copy their outputs into `data/` and `figs/` before rebuilding.

`pipeline.py` holds the shared deck-to-corrected-pattern steps. Use it for any new study.

`provenance.py` stores a hash of the decks and inputs behind each grid, and `rebuild.py` keeps `manifest.json`: the hash of
every grid, table, figure, deck and page, with the code that made it. `validate.py` fails if anything differs. After
installing, or at any later time, check the repo itself with `python scripts/provenance.py`. Call `stamp()` in any
new script that writes a grid, and add the script to `SOLVE` or `PLOT`.

### openEMS (radials on the real slope)

Read [openems/OPENEMS.md](openems/OPENEMS.md) for the model, checks, run order and limits. It is separate from `rebuild.py`, which only
copies its five images (`figs/oems_*.png`) and runs `openems/check_repo.py`. That check fails if an image is out of date, or if
`openems/model2.py` and `scripts/model2.py` no longer write the same decks.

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
- **Keep radials on the earth if they lie on the earth.** The bluff was once modelled by raising the antenna 8 m on
  eight wires in the air. `mesa.py` now keeps the ground-mounted currents and lowers only the reflecting ground. With
  no drop it must match NEC within 0.2 dB, or it raises.
- **Model plates and hubs.** Here six elements once left a single point at narrow angles. Adding a plate changed some
  bands by up to 8 dB. A solid plate is a wheel of spokes and rim. Too thin a feed wire beside it pulled the average
  gain under 0.9.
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
