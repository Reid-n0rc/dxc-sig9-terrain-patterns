# Reference tests for the openEMS model

Records of the tests behind the validation ladder in [../OPENEMS.md](../OPENEMS.md). Each `ref_*` script solves small cases (GPU unless
`ENGINE=cpu`) into `runs/` here and writes one small JSON per case; each `compare_*` script only reads those JSONs. The JSONs from the
runs of 8 and 9 December 2026 are kept beside the scripts, so every `compare_*` script prints the published numbers without solving.
The solving scripts were run from a scratch folder; from this folder only the `compare_*` scripts have been run.

| Script | Purpose | Needs |
|---|---|---|
| `straight.py`, `dip.py` | Straight wire in free space at the production cell size: is its resonance right? | openEMS (CPU) |
| `fit.py` → `fit.json` | Cell factors that make a stepped wire resonate like a straight one, by path ratio | `dip.py` |
| `ref_oems.py` | One vertical on flat soil: raised radials (E4) or 64 radials (R7, R14, R25), with box, soil-cell and radial-cell variants | openEMS |
| `ref_nec.py` → `ref_nec.json` | The same antennas in NEC with `GN 2` and explicit radials at 10, 20, 50 mm | PyNEC |
| `compare.py` | openEMS minus NEC for those cases | the two above |
| `alias2.py` | Share of port current that folds onto each saved frequency at a given field-sampling rate | a finished run |
| `ref_turn.py` | Four radials turned on the mesh, on flat soil (S4) and sloping in air (D4); `c` cases apply `step_fit.json` and need a hook (the script says how) | openEMS |
| `turn_nec.py` → `turn_nec.json` | NEC answers for the D4 cases | PyNEC |
| `compare_turn.py`, `compare_fix.py` | Change with mesh angle, without and with the step correction | the two above |
| `ref_rot.py`, `compare_rot.py` | 64-radial fan turned on flat soil. Blind: every position has the same mix of steps | openEMS |
| `ref_tilt.py`, `compare_tilt.py` | 64 radials on a uniform tilted plane. Not a valid test: gain keeps moving with box size | openEMS |
| `ref_site.py`, `compare_site.py` | **Acceptance test:** real terrain, production box and mesh, one vertical with 64 radials, mesh turned 0°, 22.5°, 45° | openEMS, `../terr.npz` |
| `rules.py` → `rules.json` | Four rules for the ground height outside the box, applied to the saved fields of `ref_site.py` | its `runs/` |
| `highangle.py`, `highangle2.py` | Where the error above 30° comes from (the far-field step) | its `runs/` |
| `sweep15.py` | NEC at shifted frequencies against openEMS on flat ground: is a band's difference a frequency offset? | PyNEC, `../openems_results.json` |
| `sweep_band.py` → `sweep_10.json`, `sweep_10fine.json`, `sweep_12.json` | As-built NEC on flat ground in fine frequency steps: feed impedance and the 10° ring | PyNEC |
| `oems_flat_z.json` | openEMS feed impedance, 24 to 29.4 MHz in 20 kHz steps, copied from the flat run's saved sweep (`model.pkl`, not in the repo) | a finished `ab_flat_hf` run |
| `offset.py` | Three estimates of the 10 m and 12 m frequency offset between the engines: impedance curves, equal reactance, closest pattern | the two rows above |
| `res10.py` → `res10.json` | Where NEC puts the resonances near 10 m with shorter segments and with openEMS's stepped 40 m wire | PyNEC |

The sweep and `res10` JSONs were solved in a scratch folder on 9 December 2026 with these scripts' code (the sweeps also held 5°, 15° and
20° rings, dropped here); from this folder only `offset.py` has been run.

Limits were set before the results were read: 0.3 dB at 10° for the turning tests, 0.1 dB for convergence.
- `taper40.py`: the 40 m wire's taper drawn as the true slant, as openEMS's two steps and as five steps, solved in NEC on flat ground -> `taper40.json`. The two steps move the 15 m resonance 0.09%. Finer staircases fail the deck check and are left out.
