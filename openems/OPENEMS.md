# Modelling the radials on the real slope with openEMS

**Status (9 December 2026): the as-built antenna is solved on the real slope and on flat ground (80 to 10 m).** Results and analysis:
[COMPARISON.md](COMPARISON.md). The published gains on the site still come from NEC; this model is shown beside them. Stock and 6 m cases are not solved.

**Read before quoting a number:**
- Usable: **20, 17, 15, 12 and 10 m at 5° to 20° elevation.** 40 m and 30 m are outside the test limit (0.51 and up to 0.54 dB against 0.3).
  80 m fails it (0.67 dB at 3.5 MHz). 6 m fails it (0.83 dB at 50.1 MHz), so no 6 m case was solved. Nothing above 30° is reliable (1 to 4 dB).
- Quote the **terrain effect as slope minus flat inside openEMS**. On flat ground openEMS and NEC differ by 0.2 to 0.9 dB on most bands
  and by several dB on 15 m and 10 m. On both the cause is a resonance offset between the engines (1.5% and 0.4%), not the ground.
- No measurement on the real antenna confirms either model.

**New to this? To use the method for another antenna, site or frequency, go to [Using this for another antenna, site or frequency](#using-this-for-another-antenna-site-or-frequency).**

## Why a second engine

NEC-2 has one flat, infinite ground. It cannot lay radials on a hillside. At this site the ground
10 m from the mast is 3.8 m lower to the north, 3.7 m lower to the north-west and 0.9 m higher
to the south. The lowest point at that distance is 4.1 m down, at 330° (LiDAR, 2 m grid; about 12% of the cells within 12 m of the mast were gap-filled).

openEMS solves Maxwell's equations on a 3-D mesh (FDTD), so the soil can have any shape. Here it has the
LiDAR shape, and 64 radials lie on its surface. The antenna, radials and nearby slope are solved together:
nothing is raised, and no separate solutions are blended.

![Section through the mast](../figs/oems_section.png)
![As built, on the slope](../figs/oems_ab.png)
![Stock, on the slope](../figs/oems_st.png)

## The model

| Part | How it is modelled | Where the value comes from |
|---|---|---|
| Element lengths | Signature 9 cut chart, not tuned; 80 m from the same guide | Guide; owner confirms the wires are cut to the chart |
| Wire order round the plate | 80/30, 10, 17, 40, 12, 20 m, clockwise from above | Guide, confirmed by owner; the view from above is assumed |
| Plates | 180 mm discs; wires attach 1/4 in inside the edge | Product listing; owner's estimate |
| Radial plate | On the ground | Owner confirmed |
| Feed plate | 51 mm above the radial plate | Owner's estimate (2 in) |
| 40 m pair at the pole top | 9 mm between centres | Owner's estimate (1/4 in between wires) |
| Fold-backs on 20 and 30 m; 6 cm end loops on 10, 12, 17 and 80 m | Lying against their own wire, jackets touching: 2.44 mm between centres | Owner; wire specification. Lengths from the guide |
| Spreader heights, 80 m turn at 4.9 m | As in `model2.py` | Assumed |
| 80 m leg bearing | 324° true | Read by the owner with a phone compass |
| Wire | 0.55 mm radius conductor, PVC to 1.22 mm, εr 3.5 | Derived; specification; assumed |
| Radials | 64 of 10 m, bare metal on the soil surface | Assumed straight and evenly spaced |
| Soil | εr 13, σ 0.008 S/m, uniform | Assumed |
| Ground shape | LiDAR inside the 120 m wide box; flat beyond it | Measured (USGS 3DEP) |

![Plate layout and fold-backs](../figs/oems_detail.png)

Every panel is measured from the pole axis at 0 mm. The wires stand around the pole at the radius of the plate holes. Dashed lines are
the NEC model, coloured lines the openEMS one. The 40 m wire runs up the pole, over the tip (about 6 mm thick) and back down the other side.

Wires must follow the mesh, so `openems_geo.py` rounds positions to 1 mm and makes the 40 m wire step in to the
pole instead of slanting. **NEC is run on this same stepped shape**, so that differences between the engines
are not differences in geometry.

## The touching fold-backs

Wires 2.44 mm apart are too close to mesh, and the PVC between them adds capacitance that a per-wire insulation model
misses. `pair2d.py` therefore solves the real cross-section first (0.55 mm conductors, 1.22 mm jackets, εr 3.5, no tape):

| Touching pair | Value |
|---|---|
| Capacitance between the wires | 42.7 pF/m |
| Loop inductance | 0.574 µH/m |
| Impedance and velocity factor, opposite currents | 116 Ω, 0.674 |
| Equivalent radius, equal currents | 1.66 mm for capacitance, 1.19 mm for inductance |

The solver matches exact formulas for a bare pair and a single coated wire within 0.1%. The full model then uses:

- **20 and 30 m:** two wires drawn 6 mm apart, with ε and μ set so that the pair has the real values for both equal
  and opposite currents. Drawing 20 m at 9, 6 or 4 mm gives 14.284, 14.290 and 14.293 MHz.
- **10, 12, 17 and 80 m:** the 6 cm loop is one wire with the pair's equivalent radii. Drawn as a 6 mm
  pair, it read 0.3% low on 10 m.
- **40 m:** two wires at their real spacing, on opposite sides of the pole tip.

NEC uses a different equivalent, described in `model2.py`.

Resonance with the fold divided by resonance without it, each element alone (openEMS: `foldcheck2.py`; NEC: `fold_nec.py`; reference: `momref.py`):

| Element | Independent wire solver | NEC | openEMS |
|---|---|---|---|
| 10 m | 0.9958 | 0.9952 | 0.9968 |
| 12 m | 0.9963 | 0.9958 | 0.9973 |
| 17 m | 0.9973 | 0.9969 | 0.9980 |
| 30 m | 0.9890 | 0.9881 | 0.9888 |
| 20 m benchmark, perfect ground | 0.9795 | 0.9780 | 0.9790 |

The openEMS column differs from the reference by about 0.1% or less. `foldcheck2.py` stops at 10⁻⁴, which is enough for resonance but not for gain (see step 5 below). The benchmark resonates at 14.46 MHz in openEMS, 14.48 in NEC, and 14.49 and 14.51 in two
independent wire solvers (`wire_solver2.py` and `mom.py`). The 80 m end loop uses the same method but was not tested separately.

## How it works

1. **Mesh.** 1 cm at wire ends, 3 cm beside wires, 0.35 m over the radials and up to 0.6 m further out. 6 m has
   its own finer, smaller mesh.
2. **Soil.** Every cell below the LiDAR surface is soil. The surface is therefore a fine staircase.
3. **Radials.** Each follows mesh edges along the surface, so it is also a staircase.
4. **Thin wires.** The wires are far thinner than a cell. `thinwire.py` scales ε and μ in the cells touching each
   wire so that its capacitance and inductance match the real insulated wire. Close pairs are matched as pairs.
5. **Field sampling.** The fields on the box are saved four times as often as openEMS's default (`SetOverSampling(4)`). At the
   default, energy above the pulse's band edge folded onto the top band: 22 to 27% of the 10 m port current, with no warning and no
   visible effect on impedance. `tests/alias2.py` measures it.
6. **Solve.** One pulse at the feed covers 80–10 m. Absorbing layers surround the box. A run stops when the energy left is
   10⁻⁶ of its peak. Stopping at 10⁻⁴ gave gain errors up to 0.24 dB on a 20 m test element; from 10⁻⁵ to 10⁻⁶ the change was
   0.05 dB or less (`stopcheck.py`). Each run also reports, per band, how much the accepted power would change if it stopped 10% earlier (`tail_db`).
7. **Far field.** Fields on a closed box give the gain by reciprocity. This step assumes flat ground outside the box, at
   the mean LiDAR height 60–150 m away in that direction. `openems_results.py` repeats it 2 m higher and lower.
8. **Horizon.** Loss over distant terrain is not in this model. NEC's terrain result includes a knife-edge estimate
   (`terrain_w.py`); `slope_compare.py` adds it back before comparing.
9. **Guards.** `openems_run.py` fails a case if a port record is not finite, is zero, has not died away or is still growing, or if `tail_db` exceeds 0.1 dB.
   `slope_checks.py` then checks energy: no more power may leave the box than went in, and the far field may not exceed the power leaving the box.

![Mesh](../figs/oems_mesh.png)

## Running it

The openEMS steps need its Python bindings, `h5py`, `numpy` and `scipy`, and use the GPU by default. The NEC and plotting steps need
`PyNEC`, `numpy`, `scipy`, `h5py` and `matplotlib`. Run from this folder, in this order:

    # checks
    python momref.py                            # reference for the fold-backs -> fold_reference.json
    python wire_solver2.py                      # second independent solver, 20 m benchmark
    python fold_nec.py                          # NEC fold-backs
    python singlewire.py nec                    # single insulated wire; "openems" for the other engine
    python foldcheck2.py > foldcheck2.log 2>&1  # openEMS fold-backs
    python gate.py foldcheck2.log               # must print GATE PASSED before the long runs
    python stopcheck.py                         # effect of the stopping limit

    # full antenna
    python machine_check.py                     # must pass on each computer before it runs any case
    python openems_run.py ab_slope_hf           # one case per call; then ab_flat_hf
    python openems_results.py                   # gains from the saved fields, with the limits -> openems_results.json
    python slope_checks.py runs ab_slope_hf > checks_slope.log   # guards and energy; the same for ab_flat_hf -> checks_flat.log
    python slope_compare.py                     # terrain effect, engine difference, NEC methods -> ../data/slope_compare.json, slope_compare.md
    python slope_figs.py                        # ../figs/oems_terrain.png, oems_ring.png, oems_cuts_EU.png, oems_cuts_JA.png

    # after any change to the model
    python openems_figs.py                      # model images -> ../figs/oems_*.png, and figs.json
    python check_repo.py                        # images and shared model are current; rebuild.py runs this too

There are eight cases, `{ab,st}_{slope,flat}_{hf,6m}`: as built or stock, real slope or flat, 80–10 m or 6 m.
`openems_run.py` refuses to start without a passed `machine_check.py` for the same model, and exits with code 75 if another case is
using the GPU. A finished case is kept. If the model changes, it is solved again; to repeat the same model, delete `runs/<case>/done`.

`terr.npz` holds the LiDAR heights, rotated so that +y is the 80 m leg. `make_terrain.py` writes it; `make_terrain.py check` compares it
with `data/lidar_dem.npz`. Make it again if the bearing or site changes.

### Why `model2.py` and `pair2d.py` are copied here

Each run stores a fingerprint of the files that define the model: `openems_model.py`, `openems_geo.py`, `openems_run_cases.py`,
`thinwire.py`, `pair2d.py`, `model2.py` and `terr.npz`, all read from this folder. The solved cases were made with these exact files
(fingerprint `cfa4e3ae8cac2b26`), so editing even a comment would make their results look out of date.

`scripts/model2.py` has since changed its ground: 64 explicit radials 20 mm above Sommerfeld ground, instead of NEC's radial-screen card. openEMS
never used that card. It takes only the antenna from `model2.py` and lays its own radials on the soil. The NEC scripts here
(`openems_nec.py`, `openems_converge.py`, `singlewire.py nec`) use `scripts/model2.py` through `paths.nec()`.
`check_repo.py` confirms that both copies describe the same wires, loads, feed and frequencies, and that the soil and the number and length of
radials match what openEMS uses. Two things differ on purpose. openEMS radials are bare mesh edges with no wire radius, and the thickness
of the NEC feed wire has no counterpart, because openEMS feeds through a port.

openEMS is solved at the nominal leg bearing only (324° true). The ±5° range on the site comes from NEC.

The run folders (`runs/`, about 10 GB a case) are not in the repository. `openems_results.json` holds what was read from them.

For the same reason two wrong comments stay for now. `model2.py` calls the bearing measured; it is a phone compass reading. The header of `openems_model.py` says about 3 cm at wire ends, but the code uses 1 cm.

## Results

See [COMPARISON.md](COMPARISON.md) for the tables, limits and analysis. In short, at 10° on 20, 17, 12 and 10 m the real slope adds 2 to 6 dB toward
300° to 30° (downhill) and takes away 2 to 4 dB toward 100° to 150° (uphill). On flat ground the same antenna, 80 m leg included, varies by 0.8 to 1.9 dB
on 20, 17 and 12 m, so the swing is the terrain. NEC's bluff method shows the gain toward Europe roughly right, too little toward Japan, and none of the uphill loss.

![Terrain effect at 10°](../figs/oems_terrain.png)
![Gain at 10° around the compass](../figs/oems_ring.png)

## What is proven, and what is not

| Claim | Evidence | Limit |
|---|---|---|
| Soil and far-field step are right at low angles on flat ground | Raised-radial vertical against NEC `GN 2`: +0.15 to +0.3 dB at 10° | One antenna, 21 to 29 MHz |
| 64 radials on flat soil | Against NEC with explicit radials: +0.2 to +0.4 dB at 6 to 16 MHz, +0.2 to +0.7 dB at 21 to 29 MHz | NEC holds its radials 10 to 50 mm up; its high angles move 0.3 to 1.7 dB with that height |
| Box, soil cells and radial cells are fine enough on flat ground | Each changed alone: 0.1 dB or less at 10° | 21 to 29 MHz |
| Gain does not depend on how the mesh lies on the real terrain, at 5° to 20° | Mesh turned 0°, 22.5°, 45°: 0.16 to 0.25 dB on 20, 17, 15, 12, 10 m | **Fails on 40 m (0.51 dB), near 30 m (0.35, 0.54 dB) and on 6 m (0.83 dB at 50.1 MHz; 0.33 at 42.6, 0.70 at 57.6) and on 80 m (0.67 dB at 3.5 MHz; 0.47 at 3.0, 0.52 at 4.1)** |
| Gain above 30° elevation | **Not proven: 1 to 4 dB with mesh orientation**, mostly toward the downhill side | Far-field step assumes flat ground outside the box |
| Stepped radials | No test measures an error common to all 64 | Four sloping radials in air: fixed by cell factors except 21 MHz (0.4 to 1.3 dB, open) |
| Full antenna on flat ground against NEC with explicit radials | Pattern shape within 0.4 dB RMS at 10° on 80, 40, 30, 20, 17 and 12 m; openEMS +0.2 to +1.2 dB | **15 m: +3.2 dB, 1.6 RMS. 10 m: +1.6 dB, 3.1 RMS, 12.6 dB at worst. Both are resonance offsets (1.5% and 0.4%); with NEC shifted 0.45% the 10 m shape agrees to 0.43 dB RMS. The offsets themselves, and a remaining +1.9 dB on 10 m, are unexplained** |

Radials are bare mesh edges and act about 70 mm thick (NEC: +0.2 to +0.4 dB at 10° against 0.5 mm wire, rough). The 40 m wire is stepped in at
7.6 and 8.4 m instead of tapering. In NEC that shape moves the 15 m resonance only 0.09% (`tests/taper40.py`), so it is not why openEMS puts
15 m about 1.5% above NEC; 15 m patterns change by several dB over 2% in frequency.

## Validation ladder: run before any production case

Set each limit before looking at results. Use the lowest, middle and highest band you will publish, plus any band you care about most.

| Rung | Test | Script (`tests/`) | Limit here | Why |
|---|---|---|---|---|
| 1 | Straight wire in free space at the cell size used, against an independent solver | `straight.py`, `dip.py` | resonance within 1% | A wire treatment that works on fine cells can fail on coarse ones (15% here) |
| 2 | Vertical with raised radials, no soil contact, against NEC `GN 2` | `ref_oems.py E4`, `ref_nec.py`, `compare.py` | 0.3 dB at 10° | Tests soil and far field without radial treatment |
| 3 | The real radial count on flat soil against NEC with explicit radials at 10, 20, 50 mm | `ref_oems.py R7 R14 R25` | report only | NEC is not firm here; never use `GN 0 n` |
| 4 | Box, soil-cell and radial-cell size, each alone | `ref_oems.py ..._box _soil _rad20` | 0.1 dB | Convergence |
| 5 | Field-sampling check from the port current spectrum | `alias2.py` | folded current under 1% per band | Default sampling folded 22 to 27% onto the top band; impedance did not show it |
| 6 | Sparse antenna turned on the mesh, on flat soil and sloping in air | `ref_turn.py`, `compare_turn.py`, `compare_fix.py` | 0.3 dB at 10° | Shows mechanisms; exaggerates sizes |
| 7 | **Real terrain, production box and mesh, simple antenna with the real radial count, mesh turned 0°, 22.5°, 45°** | `ref_site.py`, `compare_site.py` | 0.3 dB at 10°, reported at every elevation and band | The acceptance test: steps, soil staircase, box and far-field step together, no second solver |
| 8 | Outside-height rule on the saved fields of rung 7 | `rules.py` | report | The rule is a model assumption worth up to 0.9 dB on the low bands |
| 9 | Energy balance on every finished case | `../slope_checks.py` | far-field power below power leaving the box | Catches created power only |
| 10 | Machine and repeat check | `machine_check.py` | 0.005 MHz, 0.2 Ω, 0.03 dB | Same answer on every machine and run |

Tests that did not work, so you need not repeat them: a uniform tilted plane as sloping ground (`ref_tilt.py`: its gain never settles with box
size); turning a 64-radial fan on flat ground (`ref_rot.py`: every position holds the same mix of steps); a cylindrical mesh with the antenna
on its axis (the feed is not driven and the port reads zero current).

Every runner must refuse: non-finite or non-positive results, a port record that is zero, unsettled or growing, and a tail above 0.1 dB
(`openems_model.settled()`, used by `openems_run.py`).

## Single-wire and fold-back checks

| One wire alone | NEC-2 | openEMS |
|---|---|---|
| Bare 10 m vertical at 7.025 MHz | 32.1 − j30.6 Ω | 31.1 − j33.1 Ω |
| Insulated 10 m element, resonance | 27.96–27.99 MHz | 27.96–27.98 MHz |

The NEC range covers three segment lengths, with 64 explicit radials. The bare vertical was an early check with NEC's radial-screen card, and its script was not kept. The insulated element is `singlewire.py`.

**NEC needs very short segments around a fold-back,** including on the wire just below its open end. With the fold 6 mm apart,
one 5 cm segment there put the 20 m wire at 13.96 MHz, 1.4% low. The decks used here are graded to avoid this, and
`openems_converge.py` checks them with shorter segments.

**15 m is a frequency offset between the engines.** openEMS puts the 15 m resonance at 21.32 MHz, NEC near 21.0. The cause is not known. It is
not the stepped 40 m wire: solved in NEC, the two steps instead of the taper move the 15 m resonance 0.09% (21.018 to 21.037 MHz) and the 15 m
gain at 10° by +0.18 dB on average (`tests/taper40.py`). NEC's 15 m pattern at 0.98 times
the frequency matches openEMS's to 0.25 dB RMS, and its mean gain at 10° moves 3.4 dB over 2% (`tests/sweep15.py`). So 15 m differences between
the engines are a frequency offset, not a terrain result.

**10 m is a frequency offset too, from another cause.** openEMS puts the 10 m series resonance at 28.34 MHz and NEC at 28.45 (0.4%). The
stepped 40 m wire does not move it, and NEC's segment length moves it 0.05%. At 28.025 MHz the antenna is fed far off resonance and NEC's gain
toward Japan changes by 0.5 dB per 10 kHz, so 0.4% is enough to move nulls by more than 10 dB. With NEC solved 0.45% higher the shapes agree to
0.43 dB RMS (`tests/offset.py`; analysis in [COMPARISON.md](COMPARISON.md), finding 8). 12 m shows the same effect at 0.3%.

## Using this for another antenna, site or frequency

Work in a copy. Run the validation ladder above on your own mesh and terrain before any production case, and set each limit before you look.
The lessons behind each rule, with the numbers, are in the ladder and in COMPARISON.md.

### Choosing mesh, box and sampling

- **Field sampling:** set `SetOverSampling(4)` on every frequency-domain dump box. Keep the highest wanted frequency well below the pulse's
  band edge, and run rung 5.
- **Cells:** 3 cm at wires and wire ends (the thin-wire factors are proven only there), 0.35 m over radials, 0.6 m beyond. In soil the
  wavelength is shorter by the square root of the permittivity (3.6 here): at 50 MHz, 0.6 m cells are only 5 per wavelength, so the top band
  needs its own finer mesh (`FINE` in `openems_run_cases.py`).
- **Box:** 60 m here. On flat ground a 12.5 m box is enough even at 7 MHz. On real terrain the lowest band sets it: at 7 MHz the
  orientation error was 0.66 dB at 40 m and 0.51 dB at 60 m. Run rung 7 at the lowest band before choosing.
- **Outside height:** mean terrain 60 to 150 m out in each direction (`Ground.outside`). Report the difference against the reflection-zone
  rule in `rules.py` as the size of this assumption.
- **Publish only what rung 7 passed:** here 5° to 20° on 20, 17, 15, 12 and 10 m.

### What is specific to this site, and where it is set

| Item | Where |
|---|---|
| Terrain raster and its rotation to the wire bearing | `terr.npz` (`g`, `Z`, `b`), made by `make_terrain.py` from the LiDAR DEM |
| Bearing of the 80 m leg (324° true) | `B80` in `model2.py`; must equal `terr.npz["b"]` (`openems_results.py` checks) |
| Wire lengths, plate, fold-backs, insulation | `model2.py`, read through `openems_geo.py` |
| Radials: 64 × 10 m | `nrad` and `length` in `openems_model.radial_paths` |
| Soil 13, 0.008 S/m | `eps`, `sig` in `openems_model.build` |
| Bands and frequencies | `HF`, `CASES`, `FINE` in `openems_run_cases.py`; `F` in `openems_geo.py` |
| Target bearings | `DX` in `openems_results.py` |
| Limits carried with every result | `LIMITS` in `openems_results.py` |

### Rules that held here and should hold elsewhere

- Solve the same antenna on flat ground in the same engine. **Slope minus flat is the terrain result.** Absolute gains from two engines differ by more than most terrain effects.
- Look at the flat run's swing around the compass to separate the antenna's own asymmetry from the terrain's.
- Never read a terrain effect at a bearing where the flat pattern has a null: the null moves.
- A second engine can be wrong too. Here NEC's radial-screen card (`GN 0 64`) was wrong, and openEMS's default field sampling was wrong. Each was found by a test with a known answer, not by comparing the two full models.
- A test that turns the model on the mesh finds errors that vary with direction. It is blind to an error common to all directions. Say so.
- Run the results step with the exact code the case was solved with, and have it refuse anything else (the fingerprint).
- Guard every run against non-finite, zero and unsettled records. A dead probe returns zeros, not an error.
- Report each band's feed impedance beside its pattern. Off resonance, closely coupled elements change by decibels per percent of frequency.
- **Before comparing two engines on a band, compare their impedance curves across it.** Where a band is fed off resonance, compare patterns
  at the same point on the impedance curve as well as at the same frequency, and report both. Call frequency the cause only if the
  impedance offset and the offset that gives the closest pattern agree.
- **Check how fast the pattern changes with frequency before comparing or quoting it.** Sweep the band segment in the cheaper engine. Where
  the gain moves by decibels across the segment, give the range, not one value.
- Save a broadband impedance sweep with every time-domain run. Here it settled the 10 m question without another run.
- Check the outside-ground assumption on the uphill side as well: it is larger there (0.8 dB for 2 m here) than downhill (0.2 dB).

### Test scripts (`tests/`)

Each is a record of a test that was run; `tests/README.md` gives one line per script and what it needs.

## Warnings from openEMS

| Warning | Cause | Effect |
|---|---|---|
| `Unused primitive (type: Box) ... pec` | Duplicate metal: radials under the radial plate, spokes inside the feed plate, shared plate edges | None: every edge involved is already metal. `unused.py` predicts the count: 78 for `ab_flat_hf`, as logged |
| `the timestep seems to be very small` | Cells of 6 to 9 mm in the fold-backs | Long runs only |

## Known limits

- **Usable range:** 5° to 20° on 20, 17, 15, 12 and 10 m. 40 and 30 m are outside the mesh-turn limit, and so are 6 m (0.83 dB) and 80 m (0.67 dB); above 30° the gains change by 1 to 4 dB with mesh orientation.
- **10 m on flat ground differs from NEC by up to 12.6 dB at single bearings** (3.1 dB RMS at 10°) because the engines' resonances are 0.4% apart and the pattern changes by about 6 dB between 28.0 and 28.25 MHz. No single-frequency 10 m gain from either engine is the band's result.
- **Open:** why the 10 m resonances differ by 0.4% (NEC's segment length explains 0.05%), which engine is nearer the real antenna, and why openEMS stays 1.9 dB (10 m) and 1.1 dB (12 m) higher after the shift. An analyzer sweep of the real antenna from 27 to 29.5 MHz would answer the second.
- **Open: four sloping radials in air differ from NEC by 0.4 to 1.3 dB at 21 MHz.** No test measures an error common to all 64 stepped radials on soil.
- Radials are bare mesh edges and act about 70 mm thick: about +0.2 to +0.4 dB at 10° (NEC estimate, rough). This cancels in slope minus flat.
- The soil surface and the radials are fine staircases. A stepped radial's path is 1.27 times its length on flat ground and 1.42 times on the slope.
- The 40 m wire is stepped where the real one tapers. Solved in NEC this changes 15 m by +0.18 dB on average at 10° (0.66 dB at most), 10 m by up to
  1.05 dB in one null, and other bands by 0.01 dB or less. NEC cannot judge finer staircases: steps of 4 to 8 mm are only a few wire radii long.
- Outside the 120 m wide box the ground is assumed flat at the mean terrain height 60 to 150 m out. Moving it 2 m changes the 10° gain by 0.2 dB downhill and up to 0.8 dB uphill. Loss over the distant horizon is not included.
- Soil is uniform and its values are assumed. Radials are assumed straight and evenly spaced.
- About 12% of the LiDAR cells within 12 m of the mast were gap-filled.
- The 80 m leg bearing is 324° true, read by the owner with a phone compass; no second sighting has been taken. The 80 m end loop was not tested separately.
- Agreement between two simulations is not a measurement of the real antenna.
