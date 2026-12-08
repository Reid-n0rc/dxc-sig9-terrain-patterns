# DX Commander Signature 9 — Terrain Pattern Study (N0RC)

NEC-2 + LiDAR terrain modeling of the DX Commander Signature 9 (with 80 m inverted-L)
at 39.013654, -94.840761, 253 m ASL. 64×10 m radials. The decks put the 80 m leg on 345.6°
(the owner has since reported 324°; see the status below).

**Adapting this to another site, or maintaining it? Read [AGENTS.md](AGENTS.md) first.**

**Status: provisional, don't act on these results yet.** The antenna model was corrected and re-solved on 2026-12-08 (radials on
the earth, insulated wire, Signature 9 cut lengths and fold-backs). The bluff correction is still an approximation, waiting to be compared
with a simulation of the radials on the real slope. That simulation ([openems/](openems/OPENEMS.md)) is still running and has no slope results yet.

**Two known errors are being fixed:** NEC's radial shortcut (`GN 0 64`) gives wrong gains, by up to about 2 dB at 10° in tests on single verticals, and
the 80 m wire was modelled on 345.6° instead of the reported 324°, which changes as-built 30 to 10 m most. Open measurements are tracked in
[Issues](https://github.com/Reid-n0rc/dxc-sig9-terrain-patterns/issues).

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
every bearing; it is strongest from about 280° to 020°.

## Layout
- `report.html`     — the deliverable (self-contained)
- `nec/`            — NEC-2 input decks: dxc* (as built), stock_* (factory 10–40 m), legsouth_* (antenna turned so the L runs 180°); written by `scripts/write_decks.py`
- `scripts/`        — Python pipeline (see Rebuild below)
- `data/`           — wire lengths, band summaries, horizon mask, full gain grids (CSV + .npz), 2 m LiDAR DEM
- `openems/`        — the second model, with radials on the real slope (work in progress): description, scripts and inputs
- `figs/`           — all rendered PNG plots

## Rebuild
    pip install numpy scipy matplotlib pyproj PyNEC
    python scripts/rebuild.py --install
    python scripts/rebuild.py --pages --install   # after a text change only
    python openems/check_repo.py          # check that the openEMS images and shared model are current
    python scripts/provenance.py          # check the installed files at any time

A full run took 25 minutes with `NEC_JOBS=12` (the default is 8 parallel solves).
Uses 4nec2's NEC-2 engine if it is installed on Windows, otherwise PyNEC. Rebuilding the terrain itself also needs
laspy[lazrs], rasterio and the USGS downloads. Details are in [AGENTS.md](AGENTS.md#run-order).

Older published version (not updated): https://claude.ai/code/artifact/e41eff0f-3d26-489f-9ec4-6d02b85f831e
