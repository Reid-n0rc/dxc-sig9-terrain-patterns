# Guide for agents

This repo models one antenna (DX Commander Signature 9 with an 80 m inverted-L) at one
house in Kansas: NEC-2 patterns, corrected for the real terrain from LiDAR. Use it as a
**worked example of the method**. The numbers, verdicts and recommendations do not
transfer to any other site or antenna.

## Status: read before quoting any result

**The published results are known to be wrong and are being re-solved.** `mesa_deck()` floats 8 radials in the air
instead of 64 on the earth, the wire has no insulation, and the spreader and plate sizes are wrong (measured:
9 in diameter spreaders and plates, with the radial plate 2 in below the feed plate).

Everything on the site comes from one `scripts/rebuild.py` run on the current decks, apart from
`bluff.html`, which is an older standalone page that nothing links to. Open limits:

- The 80 m leg bearing (345.6°) is **not measured**. It moves 30, 17 and 12 m by several dB.
- `data/match.json` checks the modelled lengths against SWR 1.5:1. It does not validate patterns. Bands that fail are marked † and are provisional.
  As built: 80, 15 and 10 m. Stock: 20, 17, 15, 12 and 10 m.
- The modelled 10 m element has no stable resonance and keeps its cut-chart length (`data/untuned.json`).
- Model lengths are tuned, not measured. 40 m needs 13.1 m against 11.15 m on the cut chart; unexplained.
- Support positions are assumed, so the flat-top, doublet, T and SG-230 results are provisional.
- The bluff model is unvalidated and supplies several dB toward Japan on 15–6 m.

## Using this for another location

Work in a new repo or directory. Don't overwrite this site's data.

**Ask the user for these; don't guess:**

| Input | Where it is hard-coded here |
|---|---|
| Antenna coordinates, converted to the LiDAR's UTM zone | `SX, SY` in `build_dem2.py`, `profiles.py`, `siting.py`, `planning_map.py` and others; CRS `EPSG:26915` (zone 15N) |
| Measured antenna geometry: heights, lengths, spacing, wire radius | `model2.py`, `nol.py` |
| Bearing of any horizontal wire, from a compass sighting along the wire (apply declination) | `B80` in `model2.py`, the only place it is set |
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
and any remaining Windows paths. Better: put them all in one config module in your copy.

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

`model2.run()` uses 4nec2's `nec2dxs5k0.exe` if it is installed, otherwise PyNEC (`pip install PyNEC`)
through `pynec_engine.py`. The published results use PyNEC. It matched the Windows engine's earlier stock
patterns to within 0.01 dB in shape; the current decks have not been run on 4nec2.

## Run order

    python scripts/rebuild.py            # solve, plot, build and validate in build/ (about 4 minutes)
    python scripts/rebuild.py --install  # the same, then copy the results into the repo

It needs numpy, scipy, matplotlib, pyproj and PyNEC. It starts from an empty `build/`, stops at the first
error and keeps a log per step. The order is in `SOLVE` and `PLOT` at the top of the script:

1. `tune2`, `parse2`, `stock`: tune lengths until the whole set settles (`tune.py`), then solve over flat ground.
2. `mesa`, `sg230`: raised-ground versions and alternative wires.
3. `agt`, `apply_agt`: average gain test, then normalise.
4. `analyze`, `stock_an`, `refine`, `southfix`, `sg230_refine`: terrain corrections. `southfix` also solves the doublet and T.
5. `ja_study`, `sensitivity`, `match`, `export_csv`: variants, error ranges, SWR test, CSVs.
6. Figures, `write_decks`, `mkreport`, `mksite`, `validate`.

Terrain is a separate, earlier stage because it needs the LiDAR downloads: `build_dem2.py`, then `profiles.py`,
then `siting.py` and `bluff_figs.py`. Copy their outputs into `data/` and `figs/` before rebuilding.

`provenance.py` stores a hash of the decks and inputs behind each result. `validate.py` fails if a result
was not made from the current ones. Call `stamp()` in any new script that writes a result.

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
- **Grade segments at a driven hub.** Long radial segments meeting a short feed segment pulled the average gain
  to 0.90. Matching the first few segments fixed it.
- **Tune to a resonance someone could cut.** Reject a zero crossing that vanishes with a 1% length change, and
  repeat over all elements until none moves.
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
| Geometry, bearing or lengths | `rebuild.py --install` |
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
3. Run `check_continuity.py` and `validate.py`. `validate.py` cannot tell whether the prose matches the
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
