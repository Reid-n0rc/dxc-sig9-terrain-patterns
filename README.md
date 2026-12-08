# DX Commander Signature 9 — Terrain Pattern Study (N0RC)

NEC-2 + LiDAR terrain modeling of the DX Commander Signature 9 (with 80 m inverted-L)
at 39.013654, -94.840761, 253 m ASL. 64×10 m radials. The decks put the 80 m leg on 345.6°
(not yet confirmed by a compass sighting).

**Adapting this to another site, or maintaining it? Read [AGENTS.md](AGENTS.md) first.**

**Status:** the NEC geometry was corrected after the published pages were built. Patterns, gains,
efficiencies, element lengths and verdicts on the site predate that fix and need a re-solve.

Live site: https://reid-n0rc.github.io/dxc-sig9-terrain-patterns/

The study is organized as a multi-page site with left-hand navigation:
- **index.html** — the story and band-summary verdicts
- **terrain.html** — horizon, bluff edge, planning maps, siting sweep
- **asbuilt.html** — per-band patterns, currents, efficiency, the Japan problem
- **stock.html** — the antenna without the 80 m L
- **upgrades.html** — recommendations, SG-230 wires, the tree dipole, the ladder-line doublet
- **method.html** — model, AGT normalization, embedded sources, reproduction prompt
- **report.html** — everything on one page

All gains are Average-Gain-Test normalized; terrain-corrected with the bluff
(mesa) refinement in the 280–030° arc.

## Layout
- `report.html`     — the deliverable (self-contained; same content as the published artifact)
- `nec/`            — NEC-2 input decks: dxc* (as built), stock_* (factory 10–40 m), legsouth_* (antenna turned so the L runs 180°); written by `scripts/write_decks.py`
- `scripts/`        — Python pipeline (see Rebuild below)
- `data/`           — tuned lengths, band summaries, horizon mask, full gain grids (CSV + .npz), 2 m LiDAR DEM
- `figs/`           — all rendered PNG plots

## Rebuild
Engine: 4nec2's `C:\4nec2\exe\nec2dxs5k0.exe` (decks in `C:\4nec2\out`).
Python 3.13 + numpy, scipy, matplotlib, laspy[lazrs], rasterio, pyproj. The full run order is in
[AGENTS.md](AGENTS.md#run-order).

NOTE: scripts were authored to run from a scratch dir with decks written to C:\4nec2\out;
paths are absolute where it matters. Terrain inputs: USGS 3DEP LiDAR LAZ + USGS 1" DEM (n40w095).

Published artifact: https://claude.ai/code/artifact/e41eff0f-3d26-489f-9ec4-6d02b85f831e
