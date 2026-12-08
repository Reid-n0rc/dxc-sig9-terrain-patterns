# Guide for agents

This repo models one antenna (DX Commander Signature 9 with an 80 m inverted-L) at one
house in Kansas: NEC-2 patterns, corrected for the real terrain from LiDAR. Use it as a
**worked example of the method**. The numbers, verdicts and recommendations do not
transfer to any other site or antenna.

## Status: read before quoting any result

The NEC geometry was fixed after the published pages, figures and `data/` grids were made.
Until everything is re-tuned and re-solved:

- `scripts/` and `nec/` are current. `*.html`, `figs/` and the solved files in `data/` are **stale**.
- The published as-built grids (`data/patterns_final.npz` and everything derived from it) match the
  superseded model in `tune_run.py` (323° leg, untuned lengths), not the model the report describes.
- `data/final_el.json` and `data/stock_el.json` were tuned on the old geometry. Re-tune first.
- The support-tree positions were retracted, so the flat-top, doublet and T results describe an
  assumed span, not a surveyed one.
- The terrain inputs (`lidar_dem.npz`, `terrain_profiles.npz`) are not affected by the NEC fix.

Delete this section once the re-solve is done and `validate.py` passes.

## Using this for another location

Work in a new repo or directory. Don't overwrite this site's data.

**Ask the user for these; don't guess:**

| Input | Where it is hard-coded here |
|---|---|
| Antenna coordinates, converted to the LiDAR's UTM zone | `SX, SY` in `build_dem2.py`, `profiles.py`, `siting.py`, `planning_map.py` and others; CRS `EPSG:26915` (zone 15N) |
| Measured antenna geometry: heights, lengths, spacing, wire radius | `model2.py`, `nol.py` |
| Bearing of any horizontal wire, from a compass sighting along the wire (apply declination) | `B80` in `model2.py` |
| Radials: count, length, wire | `GN` card in `model2.py`, `sg230.py`, `doublet.py` |
| Support positions and usable heights, measured on the ground | `doublet.py`, `sg230.py` |
| Bands and frequencies | `BANDS` in `model2.py`; repeated as `F`/`freqs` elsewhere |

**Look these up or derive them for the new site:**

| Input | Where it is hard-coded here |
|---|---|
| Soil εr and σ (13 and 0.008 S/m here) | `GN` cards. Run a drier and a wetter case too |
| Great-circle bearings to target regions (EU 40, JA 325, SA 150, VK 250 from Kansas) | `DXAZ` in `analyze.py`, `refine.py`, `stock_an.py` |
| Height of any drop-off or rise near the antenna | `DH = 8.0` in `mesa.py`; `full_drop`, `full_rise` in `terrain_w.py`; `HS` in `southfix.py` |

Run `grep -nE "340630|4319903|26915|345\.6|kc0id|4nec2" scripts/*.py` to find the site constants
and Windows paths. Better: put them all in one config module in your copy.

On flat ground, skip the mesa and rise models (`mesa.py`, `southfix.py`, the splice in `refine.py`).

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

The scripts call 4nec2's `nec2dxs5k0.exe` on Windows through `model2.run()`. On macOS or Linux,
replace that one function. `PyNEC` (pip) works: it reproduced the stock patterns made by the Windows
engine to within 0.01 dB in shape. Some scripts also read `C:\4nec2\out\*.out` directly (`parse2.py`,
`currents*.py`, `ja_study.py`), so they need the same change.

## Run order

Scripts expect a flat working directory holding the scripts and data files together, plus a `figs/`
folder. Check each step's output before the next, and never hide errors.

1. `build_dem2.py`: merge LiDAR surveys onto one vertical datum. Then `profiles.py`: terrain profiles and horizon.
2. `write_decks.py`: write and check the decks. Needs no engine. Uses `../data` and `../nec`, so run it in the repo.
3. `tune2.py`, then `parse2.py`: prune the as-built elements to resonance, then read the patterns.
4. `nol_tune.py`, then `stock.py`: the same for the stock antenna.
5. `mesa.py`, `sg230.py`: raised-ground versions and alternative wires.
6. Delete any `raw_*.npz`, then `agt.py`, `apply_agt.py`. The old backups would otherwise be reused silently.
7. `analyze.py`, `stock_an.py`, then `refine.py`: terrain corrections and the splice.
8. `doublet.py`, then `southfix.py`. Run `southfix.py` once per `doublet.py` run; it edits its input.
9. Figure scripts, `mkreport.py`, `mksite.py`, then `validate.py`.

Known gaps: no committed script creates `sg230_refined.npz`, `sg230_shortL.npz` or the per-band CSVs.
`mkreport.py` needs the first. `ja_study.py` still indexes azimuth in 5° bins, so its results are wrong
on 1° grids until fixed.

## NEC model rules

NEC joins wires only where segment **ends** coincide. A 1 mm gap is an open circuit and NEC gives no
warning. `model2.run()` therefore refuses any deck that fails `check_continuity.py`. Check decks
yourself with:

    python scripts/check_continuity.py nec/*.inp

- **Reuse exact coordinates** at a joint. Never recompute an endpoint a second way.
- **Break wires at every joint.** A wire landing mid-segment is not connected.
- **No floating wires** unless they are meant to be parasitic. The raised doublet once carried eight
  unconnected radials, which moved its gain by about 1 dB.
- **Model plates and hubs.** Here six elements left a single point at narrow angles. Adding the real
  0.08 m plate changed some bands by up to 8 dB.
- **Match segments at joints:** lengths within 5:1, similar radii, several segments in the feed wire.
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
- Closely coupled elements are sensitive to centimetres. Vary lengths and bearings, and only report
  differences larger than that spread.
- Keep measured, assumed and modelled values visibly separate. Both attempts to find support trees
  remotely (phone GNSS, LiDAR canopy) failed, and conclusions built on them had to be withdrawn.

## Keeping the repo current

Leave the repo describing one current model. Git history is the archive.

**When you change something, update what depends on it in the same change:**

| Changed | Also do |
|---|---|
| Geometry, bearing or lengths | `write_decks.py`, then steps 3–9 |
| Soil or radials | Same |
| Terrain data or site position | Steps 1 and 7–9; recheck `DH`, `full_drop`, `full_rise`, `HS` |
| Frequencies or target bearings | Every duplicate listed above, then re-run |
| Any result | The prose and verdicts in `mkreport.py` and `mksite.py`. Much of it is typed by hand and will not update itself |
| Files, run order or method | `README.md`, this file, and the reproduction prompt in `mkreport.py` |

If you can't re-run a step, mark its outputs stale in the status section above. Don't leave old numbers
looking current.

**Before finishing:**

1. Search for the old value (for example `grep -rnE "323|341" README.md scripts`) and fix each leftover.
   This repo has published several different leg bearings at once.
2. Edit the generators, not the built HTML.
3. Run `check_continuity.py` and `validate.py`. `validate.py` does not prove that a grid came from the
   current deck or that prose matches the tables, so check both yourself.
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

- Old models: `gennec.py`, `tune_run.py`, `tune_seq.py`, `final_run.py`, `parse_out.py`, `build_dem.py`.
  **Don't run the model scripts:** they overwrite the current `dxc*` decks with the old geometry.
- Applied patches: `bigpatch.py`, `final_patch.py`, `newprompt.py`, `patch_report.py`, `refresh_text.py`,
  `retract.py`, `tables_patch.py`.
- Retracted tree work: `canopy.py`, `treefind.py`, `treesec.py`, `supports_map.py`, `data/chm.npz`,
  `data/trees_lidar.json`, `data/inlot_spans.json`.
- Old outputs: `data/tuned.json`, `data/patterns_flat.npz`.
