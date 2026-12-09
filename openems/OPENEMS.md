# Modelling the radials on the real slope with openEMS

**Status (8 December 2026): work in progress.** The single-wire and fold-back checks below are done. The full-antenna runs are still
going, so there are **no slope results yet**, and nothing on the site uses this model.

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
5. **Solve.** One pulse at the feed covers 80–10 m. Absorbing layers surround the box. A run stops when the energy left is
   10⁻⁶ of its peak. Stopping at 10⁻⁴ gave gain errors up to 0.24 dB on a 20 m test element; from 10⁻⁵ to 10⁻⁶ the change was
   0.05 dB or less (`stopcheck.py`). Each run also reports, per band, how much the accepted power would change if it stopped 10% earlier (`tail_db`).
6. **Far field.** Fields on a closed box give the gain by reciprocity. This step assumes flat ground outside the box, at
   the mean LiDAR height 60–150 m away in that direction. `openems_results.py` repeats it 2 m higher and lower.
7. **Horizon.** Loss over distant terrain is a knife-edge estimate from `terrain_w.py`. It is subtracted equally
   from the NEC and openEMS results.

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
    python openems_run.py ab_slope_hf           # one case per call
    python openems_results.py                   # openEMS: gains from the saved fields
    python openems_terrain.py                   # NEC: the same antenna with the site's bluff method
    python openems_converge.py                  # NEC: segment-length check
    python openems_report.py                    # tables and comparison charts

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
`thinwire.py`, `pair2d.py`, `model2.py` and `terr.npz`, all read from this folder. The running cases were started with these exact files
(fingerprint `bccdeab5445f0469`), so editing even a comment would make their results look out of date.

`scripts/model2.py` has since changed its ground: 64 explicit radials 20 mm above Sommerfeld ground, instead of NEC's radial-screen card. openEMS
never used that card. It takes only the antenna from `model2.py` and lays its own radials on the soil. The NEC scripts here
(`openems_nec.py`, `openems_terrain.py`, `openems_converge.py`, `singlewire.py nec`) use `scripts/model2.py` through `paths.nec()`.
`check_repo.py` confirms that both copies describe the same wires, loads, feed and frequencies, and that the soil and the number and length of
radials match what openEMS uses. Two things differ on purpose. openEMS radials are bare mesh edges with no wire radius, and the thickness
of the NEC feed wire has no counterpart, because openEMS feeds through a port.

openEMS is solved at the nominal leg bearing only (324° true). The ±5° range on the site comes from NEC.

Flat cases solved earlier with the leg on 345.6° (`4a9cdc296ff31a92`) are still accepted. They are solved in the leg's own frame, so
the bearing only matters when gains are read out. `paths.current()` holds this rule. Slope cases must match exactly.

For the same reason two wrong comments stay for now. `model2.py` calls the bearing measured; it is a phone compass reading. The header of `openems_model.py` says about 3 cm at wire ends, but the code uses 1 cm.

## Checks on flat ground

| One wire alone | NEC-2 | openEMS |
|---|---|---|
| Bare 10 m vertical at 7.025 MHz | 32.1 − j30.6 Ω | 31.1 − j33.1 Ω |
| Insulated 10 m element, resonance | 27.96–27.99 MHz | 27.96–27.98 MHz |

The NEC range covers three segment lengths, with 64 explicit radials. With NEC's radial-screen card, used until 8 December 2026, it was 28.15–28.18 MHz.
The bare vertical was an early check with that card, and its script was not kept. The insulated element is `singlewire.py`.

**NEC needs very short segments around a fold-back,** including on the wire just below its open end. With the fold 6 mm apart,
one 5 cm segment there put the 20 m wire at 13.96 MHz, 1.4% low. The decks used here are graded to avoid this, and
`openems_converge.py` checks them with shorter segments.

**The stepped 40 m wire matters on 15 m.** In NEC, with an earlier version of the folds, stepping that wire instead of slanting it moves the 15 m
resonance from 21.03 to 21.22 MHz, and 40 m from 7.30 to 7.34 MHz. The openEMS results therefore describe an
antenna slightly off the real shape on 15 m.

## Warnings from openEMS

| Warning | Cause | Effect |
|---|---|---|
| `Unused primitive (type: Box) ... pec` | Duplicate metal: radials under the radial plate, spokes inside the feed plate, shared plate edges | None: every edge involved is already metal. `unused.py` predicts the count: 78 for `ab_flat_hf`, as logged. Check the slope cases when they have run |
| `the timestep seems to be very small` | Cells of 6 to 9 mm in the fold-backs | Long runs only |

## Known limits

- The soil surface and the radials are fine staircases, not smooth slopes.
- The 40 m wire is stepped, which affects 15 m most (see above).
- Outside the 120 m wide box the ground is assumed flat, and the distant horizon is a separate knife-edge estimate.
- Soil is uniform and its values are assumed. Radials are assumed straight and evenly spaced.
- About 12% of the LiDAR cells within 12 m of the mast were gap-filled.
- The 80 m leg bearing is 324° true, read by the owner with a phone compass; no second sighting has been taken. The 80 m end loop was not tested separately.
- Agreement between two simulations is not a measurement of the real antenna.
