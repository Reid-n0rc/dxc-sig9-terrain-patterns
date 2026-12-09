# DX Commander Signature 9 — Terrain Pattern Study (N0RC)

NEC-2 + LiDAR terrain modeling of the DX Commander Signature 9 (with 80 m inverted-L)
at 39.013654, -94.840761, 253 m ASL. 64×10 m radials. The decks put the 80 m leg on 324° true
(read by the owner with a phone compass).

**Adapting this to another site, or maintaining it? Read [AGENTS.md](AGENTS.md) first.**

**Status: provisional, don't act on these results yet.** The bluff correction is an approximation, waiting to be compared
with a simulation of the radials on the real slope. That simulation ([openems/](openems/OPENEMS.md)) now has results for the as-built antenna, and it disagrees with the bluff correction on several bands ([comparison](openems/COMPARISON.md)); the site's gains have not been changed to match. Open measurements are tracked in
[Issues](https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns/issues).

**Changed on 2026-12-09.** Two errors in the earlier results were corrected: the 80 m leg is at 324° true, not the assumed 345.6°, and
the 64 radials are modelled as wires over lossy soil, not with NEC's radial-screen card. As-built gains at 10° toward Europe and Japan moved by
2 dB or less on 80, 40, 20, 17, 12 and 6 m, fell by 3 to 11 dB on 15 and 10 m, and fell by 3 dB on 30 m toward Japan. Every result is now
shown as nominal with its lowest and highest value.

Live site: https://reid-n0rc.github.io/dxc-sig9-terrain-patterns/

The study is organized as a multi-page site with left-hand navigation:
- **index.html** — the story and band-summary verdicts
- **terrain.html** — horizon, bluff edge, planning maps, siting sweep
- **asbuilt.html** — per-band patterns, currents, efficiency, the path to Japan
- **stock.html** — the antenna without the 80 m L
- **upgrades.html** — recommendations, SG-230 wires, the tree dipole, the ladder-line doublet
- **method.html** — model, AGT normalization, pictures of the NEC and openEMS models, embedded sources, reproduction prompt (copy or download)
- **report.html** — everything on one page

All gains are Average-Gain-Test normalized and terrain-corrected. The bluff correction follows the measured ground at
every bearing.

## Layout
- `report.html`     — the deliverable (self-contained)
- `nec/`            — NEC-2 input decks: dxc* (as built), stock_* (factory 10–40 m), legsouth_* (antenna turned so the L runs 180°); written by `scripts/write_decks.py`
- `scripts/`        — Python pipeline (see Rebuild below)
- `data/`           — wire lengths, band summaries, horizon mask, full gain grids (CSV + .npz), 2 m LiDAR DEM
- `openems/`        — the second model, with radials on the real slope: description, results and comparison with NEC, tests, and how to reuse the method
- `figs/`           — all rendered PNG plots

## Rebuild
    pip install numpy scipy matplotlib pyproj PyNEC
    python scripts/rebuild.py --install
    python scripts/rebuild.py --pages --install   # after a text change only
    python openems/check_repo.py          # check that the openEMS images and shared model are current
    python scripts/provenance.py          # check the installed files at any time

A full run took 99 minutes with the default 8 parallel solves.
Uses 4nec2's NEC-2 engine if it is installed on Windows, otherwise PyNEC. Rebuilding the terrain itself also needs
laspy[lazrs], rasterio and the USGS downloads. Details are in [AGENTS.md](AGENTS.md#run-order).

Older published version (not updated): https://claude.ai/code/artifact/e41eff0f-3d26-489f-9ec4-6d02b85f831e
