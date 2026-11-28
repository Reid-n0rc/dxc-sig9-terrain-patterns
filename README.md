# DX Commander Signature 9 — Terrain Pattern Study (KC0ID)

NEC-2 + LiDAR terrain modeling of the DX Commander Signature 9 (with 80 m inverted-L)
at 39.013654, -94.840761, 253 m ASL. 80 m leg bearing 323°, 64×10 m radials.

Open **report.html** in a browser for the full write-up (az/el patterns for all bands,
both as-built and stock 10–40 m configs, the Japan analysis, and recommendations).
Every NEC deck and script is also embedded inside report.html itself.

## Layout
- `report.html`     — the deliverable (self-contained; same content as the published artifact)
- `nec/`            — NEC-2 input decks: dxc* (as built, 80 m L on 323°), stock_* (factory 10–40 m), legsouth_* (L re-aimed 180°)
- `scripts/`        — Python pipeline (see Rebuild below)
- `data/`           — tuned lengths, band summaries, horizon mask, full gain grids (CSV + .npz), 2 m LiDAR DEM
- `figs/`           — all rendered PNG plots

## Rebuild
Engine: 4nec2's `C:\4nec2\exe\nec2dxs5k0.exe` (decks in `C:\4nec2\out`).
Pipeline (Python 3.13 + numpy, matplotlib, laspy[lazrs], rasterio, pyproj):

    build_dem.py  ->  profiles.py  ->  tune2.py  ->  parse2.py  ->  analyze.py  ->  mkreport.py

NOTE: scripts were authored to run from a scratch dir with decks written to C:\4nec2\out;
paths are absolute where it matters. Terrain inputs: USGS 3DEP LiDAR LAZ + USGS 1" DEM (n40w095).

Published artifact: https://claude.ai/code/artifact/e41eff0f-3d26-489f-9ec4-6d02b85f831e
