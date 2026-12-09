# openEMS on the real slope against NEC (2026-12-09)

## Summary
- **The terrain changes the pattern more than the NEC bluff method says, and in a different way.** Modelled directly (openEMS on the real
  slope minus openEMS on flat ground), the ground adds 2 to 6 dB at 10° toward the downhill side (300° to 30°) and takes away 2 to 4 dB
  toward the uphill side (100° to 150°) on 20, 17, 12 and 10 m.
- **The swing is terrain, not the 80 m leg.** On flat ground the same antenna, leg included, varies around the compass by 0.8 dB on 20 m
  and 1.3 dB on 17 m. On the slope it varies by 5.7 and 6.6 dB.
- **The NEC bluff method is right about where gain is added and wrong about the rest.** It never subtracts, so it shows none of the uphill
  loss, and it gives less toward Japan than the direct model on 20, 17, 12 and 10 m (-0.1 to +0.9 dB against +1.9 to +3.6 dB at 10°).
- **On flat ground the two engines agree on 80, 40, 20 and 17 m** (pattern shape within 0.3 dB RMS at 10°; openEMS 0.2 to 0.8 dB higher).
  **They do not agree on 15 m and 10 m at the same frequency** (several dB). The cause on both is a resonance offset between the engines
  (1.5% on 15 m, 0.4% on 10 m) on bands where the pattern changes by several dB within 0.5 to 2% of frequency. Compared at the same point
  on the impedance curve, the 10 m shapes agree to 0.4 dB RMS. NEC and openEMS gains on those two bands should not be compared directly,
  and no single-frequency 10 m gain from either engine is the band's result.
- **Trust limits.** These openEMS results hold at 5° to 20° on 20, 17, 15, 12 and 10 m. 40 m, 30 m and 80 m are outside the test limit
  (80 m by 0.4 dB), 6 m failed it and was not solved, and nothing above 30° is reliable. No measurement on the real antenna confirms either model.

## What was compared
| | |
|---|---|
| **Measured** | Terrain (LiDAR); cut lengths (chart, confirmed by the owner); 80 m leg bearing 324° true (owner's compass reading) |
| **Assumed** | Soil 13 and 0.008 S/m; ground height beyond the 60 m box (mean terrain 60 to 150 m out); insulation; plate and attachment details; spreader heights |
| **Modelled, openEMS** | As-built antenna with 64 radials lying on the terrain (`ab_slope_hf`, 28.1 M cells, 121 min) and on flat ground (`ab_flat_hf`, 25.3 M cells, 128 min). Same code, fingerprint `cfa4e3ae8cac2b26`, 4× field sampling |
| **Modelled, NEC** | The repository's current build (`data/`, 2026-12-08), explicit radials: flat ground; the bluff method (published terrain result with its distant-horizon loss added back, because openEMS has none); a plane 8 m lower in every direction |

Nothing was tuned, scaled or shifted to make results agree. Neither model is on the real antenna's frequencies (feed impedances are in the tables).

## Checks on both runs: all passed
`slope_checks.py` (logs `checks_slope.log`, `checks_flat.log`): port records finite, non-zero, died away and not growing; tail within
0.034 dB (limit 0.1); fields and gains finite; resistance positive; power leaving the box 49 to 83% of the input, never more;
far-field power below the power leaving the box on every band. No guard failed and no limit was changed.

## Limits on every openEMS number below
| Band | Mesh-turn test at 10° (limit 0.3 dB) | Use |
|---|---|---|
| 20, 17, 15, 12, 10 m | 0.17 to 0.20 dB | 5° to 20° |
| 40 m | 0.51 dB: **outside by 0.2 dB** | shown, not reliable to better than 0.5 dB |
| 30 m | 0.35 and 0.54 dB at its nearest tests: **outside by up to 0.24 dB** | shown, not reliable to better than 0.5 dB |
| 80 m | **outside** (0.67 dB at 3.5 MHz) | shown for information only |
| 6 m | **outside** (0.83 dB at 50.1 MHz) | no 6 m case was solved; the mesh would need to be finer first |
| All | above 30°: 1 to 4 dB with mesh orientation | **not usable** |

- openEMS reads high by an estimated 0.2 to 0.4 dB at 10° because its radials act about 70 mm thick. This cancels in slope minus flat.
- An error shared by all 64 stepped radials is not measured by any test. Four sloping radials in air left a 0.4 to 1.3 dB gap at 21 MHz that is unexplained. Most of it should cancel in slope minus flat, but that is not proven: radials on the slope follow longer stepped paths than on the flat.
- The uphill loss depends on the assumed ground height outside the box. Moving it ±2 m changes the 10° gain by 0.2 dB toward Japan, up to 0.5 dB toward 250°, and up to 0.8 dB toward 150° (uphill). The effects below are several times larger.
- 15 m: the engines put resonance 1.5% apart, and NEC's mean gain at 10° moves 3.4 dB over 2% in frequency.
- 10 m: the engines put resonance 0.4% apart (28.34 and 28.45 MHz), and NEC's gain at 10° toward Japan moves 6 dB between 28.08 and 28.24 MHz.
  12 m: 0.3% apart, a smaller effect.

## Results
Tables below are written by `slope_compare.py` (`slope_compare.md`, `data/slope_compare.json`); figures by `slope_figs.py`. Model, tests and run order: [OPENEMS.md](OPENEMS.md).

![Terrain effect at 10°](../figs/oems_terrain.png)
![Gain at 10° around the compass](../figs/oems_ring.png)
![Toward Europe, 2° to 30°](../figs/oems_cuts_EU.png)
![Toward Japan, 2° to 30°](../figs/oems_cuts_JA.png)

**Terrain effect toward EU (40°) at 5° / 10° / 15° / 20° (dB): slope minus flat**

| Band | Mesh-turn test at 10° | openEMS (modelled directly) | NEC bluff method | NEC lowered plane |
|---|---|---|---|---|
| 80 m | OUTSIDE 0.3 dB (0.67) | +0.6 / +0.7 / +0.8 / +0.8 | +0.7 / +0.3 / +0.4 / +0.5 | -0.1 / +0.2 / +0.5 / +0.8 |
| 40 m | OUTSIDE 0.3 dB (0.51) | -0.1 / -0.2 / -0.3 / -0.4 | +1.2 / -0.2 / -0.2 / -0.1 | -0.3 / -0.4 / -0.6 / -0.9 |
| 30 m | OUTSIDE 0.3 dB (0.54) | +3.3 / +3.2 / +3.1 / +2.9 | +2.2 / +3.8 / +2.5 / +0.9 | +5.6 / +6.0 / +6.0 / +5.7 |
| 20 m | within 0.3 dB (0.20) | +0.8 / +0.6 / +0.3 / +0.0 | +0.9 / +0.2 / +0.1 / -0.1 | +0.6 / -0.1 / -1.0 / -2.2 |
| 17 m | within 0.3 dB (0.20) | +1.1 / +0.9 / +0.6 / +0.2 | +1.1 / +0.6 / +0.3 / +0.1 | +1.0 / +0.6 / -0.1 / -1.2 |
| 15 m | within 0.3 dB (0.17) | +0.4 / +0.1 / +0.0 / +0.4 | +4.4 / +2.1 / +0.7 / +0.5 | +4.7 / +4.1 / +3.0 / +1.3 |
| 12 m | within 0.3 dB (0.18) | +0.9 / +0.6 / +0.3 / +0.1 | +2.4 / +0.7 / +0.2 / +0.1 | +2.6 / +1.4 / -0.3 / -1.9 |
| 10 m | within 0.3 dB (0.18) | +1.8 / +1.5 / +1.0 / +0.5 | +6.2 / +1.8 / +0.6 / +0.1 | +7.3 / +5.8 / +2.6 / -4.0 |

**Terrain effect toward JA (325°) at 5° / 10° / 15° / 20° (dB): slope minus flat**

| Band | Mesh-turn test at 10° | openEMS (modelled directly) | NEC bluff method | NEC lowered plane |
|---|---|---|---|---|
| 80 m | OUTSIDE 0.3 dB (0.67) | +0.9 / +0.8 / +0.7 / +0.5 | +1.1 / +0.3 / -0.5 / -0.6 | -0.6 / -0.6 / -0.6 / -0.6 |
| 40 m | OUTSIDE 0.3 dB (0.51) | +1.1 / +0.7 / +0.1 / -0.6 | +1.2 / -0.5 / -1.4 / -2.1 | -0.4 / -0.8 / -1.4 / -2.1 |
| 30 m | OUTSIDE 0.3 dB (0.54) | +3.6 / +3.4 / +3.2 / +2.9 | +1.3 / -1.4 / -1.7 / -1.7 | -1.4 / -1.5 / -1.7 / -1.8 |
| 20 m | within 0.3 dB (0.20) | +2.4 / +1.9 / +1.1 / +0.4 | +1.2 / -0.1 / -1.0 / -1.3 | +0.5 / -0.1 / -1.0 / -2.0 |
| 17 m | within 0.3 dB (0.20) | +3.6 / +3.0 / +2.2 / +1.7 | +0.9 / +0.0 / -0.4 / -0.3 | +0.5 / +0.0 / -0.4 / -0.8 |
| 15 m | within 0.3 dB (0.17) | -1.3 / -4.4 / -3.5 / +1.9 | +2.0 / +0.6 / +0.7 / +0.9 | +2.5 / +0.6 / +0.7 / +1.5 |
| 12 m | within 0.3 dB (0.18) | +4.7 / +3.6 / +2.3 / +1.1 | +1.7 / +0.9 / -0.1 / -0.4 | +1.8 / +0.9 / -0.3 / -1.5 |
| 10 m | within 0.3 dB (0.18) | +4.5 / +3.1 / +1.1 / -1.3 | +2.3 / +0.8 / +0.8 / +0.4 | +2.5 / +0.8 / +0.9 / -0.1 |

**Terrain effect at 10° (slope minus flat), around the compass (dB)**

| Band | openEMS: mean | openEMS: range | NEC bluff method minus openEMS: mean, RMS | NEC lowered plane minus openEMS: mean, RMS |
|---|---|---|---|---|
| 80 m | +0.5 | -0.7 to +1.2 | -0.4, 0.6 | -0.6, 0.8 |
| 40 m | -0.1 | -1.0 to +1.0 | -0.1, 0.7 | -0.5, 0.8 |
| 30 m | +0.9 | -4.8 to +4.7 | +0.2, 2.5 | +2.3, 3.8 |
| 20 m | +0.2 | -2.5 to +2.6 | -0.1, 1.7 | -0.3, 1.7 |
| 17 m | +0.5 | -2.4 to +3.5 | -0.0, 1.7 | +0.7, 2.4 |
| 15 m | +0.5 | -4.4 to +2.8 | +1.4, 2.6 | +3.3, 3.8 |
| 12 m | +0.2 | -4.0 to +4.0 | +0.6, 2.1 | +1.8, 3.3 |
| 10 m | +1.3 | -3.1 to +6.3 | +0.7, 1.6 | +4.0, 5.5 |

**Swing around the compass at 10° (highest minus lowest, dB)**

| Band | openEMS slope | openEMS flat (antenna and leg alone) | NEC flat | Terrain effect (slope minus flat) | Terrain effect: highest at / lowest at |
|---|---|---|---|---|---|
| 80 m | 1.0 | 1.8 | 1.8 | 1.8 | 270° / 110° |
| 40 m | 2.5 | 0.8 | 0.8 | 1.9 | 310° / 135° |
| 30 m | 11.9 | 4.2 | 5.0 | 9.5 | 25° / 135° |
| 20 m | 5.7 | 0.8 | 1.2 | 5.1 | 350° / 135° |
| 17 m | 6.6 | 1.3 | 1.9 | 5.9 | 0° / 105° |
| 15 m | 9.0 | 3.6 | 8.8 | 7.2 | 355° / 325° |
| 12 m | 9.7 | 1.9 | 3.4 | 8.0 | 335° / 140° |
| 10 m | 10.8 | 6.2 | 19.5 | 9.4 | 0° / 110° |

**Engine disagreement on flat ground: openEMS flat minus NEC flat**

| Band | Around the compass at 10°: mean | RMS about the mean | Largest | Toward EU at 5/10/15/20° | Toward JA at 5/10/15/20° | Z openEMS flat |
|---|---|---|---|---|---|---|
| 80 m | +0.8 | 0.0 | 0.0 | +0.8 / +0.8 / +0.8 / +0.8 | +0.8 / +0.8 / +0.8 / +0.8 | 10-39j |
| 40 m | +0.2 | 0.0 | 0.0 | +0.2 / +0.2 / +0.2 / +0.2 | +0.2 / +0.2 / +0.1 / +0.1 | 27-67j |
| 30 m | +0.9 | 0.4 | 0.6 | +0.7 / +0.6 / +0.5 / +0.5 | +1.6 / +1.6 / +1.5 / +1.5 | 87-381j |
| 20 m | +0.5 | 0.1 | 0.2 | +0.6 / +0.6 / +0.6 / +0.6 | +0.4 / +0.4 / +0.4 / +0.3 | 14-66j |
| 17 m | +0.6 | 0.3 | 0.6 | +0.8 / +0.7 / +0.6 / +0.4 | +0.4 / +0.4 / +0.4 / +0.3 | 16-50j |
| 15 m | +3.2 | 1.6 | 3.9 | +3.1 / +2.0 / +0.6 / -0.5 | +7.8 / +7.0 / +5.2 / +2.5 | 23-32j |
| 12 m | +1.2 | 0.4 | 0.9 | +1.9 / +1.8 / +1.6 / +1.5 | +1.1 / +1.0 / +0.8 / +0.6 | 19-32j |
| 10 m | +1.6 | 3.1 | 12.6 | +6.4 / +5.1 / +4.0 / +3.0 | +1.9 / +2.3 / +2.1 / +1.1 | 7-79j |

**As built, toward EU (40°): gain in dBi at 5° / 10° / 15° / 20°**

| Band | Mesh-turn test at 10° | openEMS slope | openEMS flat | NEC flat | NEC bluff method | NEC lowered plane |
|---|---|---|---|---|---|---|
| 80 m | OUTSIDE 0.3 dB (0.67) | -6.3 / -3.0 / -1.6 / -0.8 | -7.0 / -3.7 / -2.3 / -1.7 | -7.7 / -4.4 / -3.1 / -2.4 | -7.0 / -4.2 / -2.7 / -2.0 | -7.8 / -4.2 / -2.6 / -1.6 |
| 40 m | OUTSIDE 0.3 dB (0.51) | -5.3 / -1.7 / -0.4 / +0.2 | -5.2 / -1.6 / -0.1 / +0.6 | -5.4 / -1.8 / -0.3 / +0.4 | -4.3 / -2.0 / -0.5 / +0.3 | -5.7 / -2.2 / -0.9 / -0.5 |
| 30 m | OUTSIDE 0.3 dB (0.54) | -6.2 / -1.5 / +1.0 / +2.5 | -9.5 / -4.7 / -2.1 / -0.4 | -10.2 / -5.3 / -2.6 / -0.8 | -8.0 / -1.5 / -0.1 / +0.1 | -4.6 / +0.6 / +3.3 / +4.9 |
| 20 m | within 0.3 dB (0.20) | -5.0 / -1.2 / +0.2 / +0.9 | -5.8 / -1.8 / -0.1 / +0.8 | -6.4 / -2.5 / -0.7 / +0.3 | -5.5 / -2.3 / -0.6 / +0.2 | -5.8 / -2.5 / -1.7 / -1.9 |
| 17 m | within 0.3 dB (0.20) | -5.0 / -1.1 / +0.4 / +1.2 | -6.1 / -2.0 / -0.1 / +1.0 | -6.9 / -2.7 / -0.7 / +0.6 | -5.8 / -2.1 / -0.4 / +0.7 | -5.8 / -2.1 / -0.8 / -0.6 |
| 15 m | within 0.3 dB (0.17) | -6.0 / -2.7 / -1.3 / +0.1 | -6.4 / -2.8 / -1.4 / -0.3 | -9.4 / -4.7 / -2.0 / +0.2 | -5.0 / -2.6 / -1.3 / +0.6 | -4.7 / -0.6 / +1.0 / +1.4 |
| 12 m | within 0.3 dB (0.18) | -5.0 / -1.3 / +0.1 / +0.7 | -5.9 / -2.0 / -0.3 / +0.6 | -7.7 / -3.7 / -1.9 / -0.9 | -5.3 / -3.0 / -1.7 / -0.8 | -5.1 / -2.4 / -2.3 / -2.7 |
| 10 m | within 0.3 dB (0.18) | -3.5 / +0.2 / +1.3 / +1.6 | -5.3 / -1.3 / +0.3 / +1.1 | -11.6 / -6.4 / -3.6 / -1.9 | -5.4 / -4.6 / -3.0 / -1.8 | -4.3 / -0.6 / -1.1 / -5.9 |

**As built, toward JA (325°): gain in dBi at 5° / 10° / 15° / 20°**

| Band | Mesh-turn test at 10° | openEMS slope | openEMS flat | NEC flat | NEC bluff method | NEC lowered plane |
|---|---|---|---|---|---|---|
| 80 m | OUTSIDE 0.3 dB (0.67) | -6.4 / -3.3 / -2.1 / -1.7 | -7.4 / -4.1 / -2.8 / -2.1 | -8.2 / -4.9 / -3.6 / -3.0 | -7.1 / -4.7 / -4.1 / -3.5 | -8.8 / -5.5 / -4.2 / -3.5 |
| 40 m | OUTSIDE 0.3 dB (0.51) | -4.3 / -1.1 / -0.3 / -0.5 | -5.4 / -1.8 / -0.4 / +0.1 | -5.5 / -2.0 / -0.6 / -0.0 | -4.4 / -2.5 / -1.9 / -2.1 | -6.0 / -2.8 / -1.9 / -2.1 |
| 30 m | OUTSIDE 0.3 dB (0.54) | -7.1 / -3.3 / -1.6 / -0.5 | -10.8 / -6.7 / -4.7 / -3.4 | -12.3 / -8.3 / -6.3 / -4.9 | -11.1 / -9.7 / -7.9 / -6.6 | -13.8 / -9.8 / -7.9 / -6.7 |
| 20 m | within 0.3 dB (0.20) | -2.9 / +0.5 / +1.5 / +1.7 | -5.3 / -1.4 / +0.3 / +1.3 | -5.7 / -1.8 / -0.0 / +0.9 | -4.6 / -1.9 / -1.0 / -0.4 | -5.2 / -1.9 / -1.0 / -1.1 |
| 17 m | within 0.3 dB (0.20) | -1.3 / +2.1 / +3.4 / +4.0 | -4.9 / -0.8 / +1.1 / +2.4 | -5.3 / -1.2 / +0.7 / +2.0 | -4.4 / -1.2 / +0.4 / +1.7 | -4.8 / -1.2 / +0.4 / +1.2 |
| 15 m | within 0.3 dB (0.17) | -9.3 / -9.3 / -8.1 / -3.5 | -8.0 / -4.9 / -4.6 / -5.3 | -15.8 / -12.0 / -9.8 / -7.9 | -13.8 / -11.3 / -9.2 / -6.9 | -13.3 / -11.3 / -9.1 / -6.4 |
| 12 m | within 0.3 dB (0.18) | +0.1 / +2.9 / +3.3 / +3.1 | -4.6 / -0.7 / +1.0 / +2.0 | -5.7 / -1.7 / +0.2 / +1.4 | -4.0 / -0.8 / +0.1 / +0.9 | -3.9 / -0.8 / -0.1 / -0.1 |
| 10 m | within 0.3 dB (0.18) | -4.2 / -1.0 / -0.3 / -0.6 | -8.7 / -4.1 / -1.4 / +0.7 | -10.7 / -6.4 / -3.4 / -0.4 | -8.4 / -5.6 / -2.6 / +0.0 | -8.2 / -5.6 / -2.5 / -0.5 |

**Around the compass at 10°: openEMS slope minus each NEC version (mean, then RMS about the mean, dB)**

| Band | minus NEC flat | minus NEC bluff method | minus NEC lowered plane | Closer in absolute RMS (flat or bluff) | Feed impedance, openEMS slope |
|---|---|---|---|---|---|
| 80 m | +1.3, 0.5 | +1.2, 0.5 | +1.4, 0.6 | bluff (1.4 vs 1.3) | 16-40j |
| 40 m | +0.1, 0.6 | +0.3, 0.6 | +0.7, 0.5 | flat (0.6 vs 0.7) | 24-68j |
| 30 m | +1.9, 3.1 | +0.7, 2.6 | -1.4, 3.3 | bluff (3.6 vs 2.7) | 110-370j |
| 20 m | +0.7, 1.5 | +0.7, 1.6 | +0.8, 1.5 | flat (1.7 vs 1.7) | 14-66j |
| 17 m | +1.1, 1.7 | +0.6, 1.5 | -0.1, 2.0 | bluff (2.1 vs 1.6) | 16-51j |
| 15 m | +3.7, 1.3 | +1.8, 2.7 | -0.2, 2.6 | bluff (3.9 vs 3.2) | 21-33j |
| 12 m | +1.5, 2.3 | +0.6, 1.7 | -0.5, 2.5 | bluff (2.7 vs 1.8) | 17-35j |
| 10 m | +2.9, 3.0 | +0.9, 2.8 | -2.4, 3.7 | bluff (4.1 vs 2.9) | 8-75j |

## Analysis
1. **Terrain effect, modelled directly.** At 10° on 20 m it runs from +2.6 dB at 350° to -2.5 dB at 135°. On 17 m: +3.5 to -2.4 dB. On 12 m: ±4.0 dB.
   On 10 m: +6.3 to -3.1 dB. The outside ground falls 9 to 10 m toward 330° to 0° and rises 4 to 6 m toward 90° to 150°, and the
   effect follows it on every band. It is largest at 5° and fades by 20°, as a tilted ground should behave.
2. **Leg or terrain?** Terrain. The flat openEMS run has the leg at 324° and swings 0.8 (20 m), 1.3 (17 m) and 1.9 dB (12 m) at 10°;
   the terrain effect alone swings 5.1, 5.9 and 8.0 dB. On 30, 15 and 10 m the antenna itself has deep nulls on flat ground (4 to 6 dB swing),
   so there the two add.
3. **Toward Europe (40°) the two methods roughly agree** on 20, 17 and 12 m at 10° to 20° (within 0.4 dB). The bluff method gives more
   at 5° on 15, 12 and 10 m (by 1.5 to 4.4 dB) than the direct model does.
4. **Toward Japan (325°) the direct model gives more than the bluff method** on 20, 17, 12 and 10 m at 10°: +1.9, +3.0, +3.6, +3.1 dB
   against -0.1, 0.0, +0.9, +0.8 dB. Japan lies down the steepest fall.
5. **15 m toward Japan is a null, not a terrain result.** The flat pattern has a sharp minimum at that bearing, the slope moves it
   (-4.4 dB at 10°), and the two engines differ by 7 dB there on flat ground. No 15 m figure toward Japan is settled by either model.
6. **Why the bluff method differs.** It keeps flat-ground currents and blends in a lowered plane where the ground drops, with a tilt credit
   capped at 3° and no uphill penalty. It cannot produce loss, and it treats the drop as a step, not a slope. Around the compass at 10° its
   terrain effect differs from the direct one by 1.6 to 2.6 dB RMS on 30 to 10 m.
7. **Engine disagreement on flat ground.** 80 m +0.8 dB and 40 m +0.2 dB with identical shape; 20 m +0.5 dB (shape 0.1 dB RMS); 17 m +0.6 (0.3);
   30 m +0.9 (0.4); 12 m +1.2 (0.4). Of the level difference, 0.2 to 0.4 dB is the thick radials; the rest is unexplained.
   15 m: +3.2 dB mean, 1.6 RMS (the resonance offset). 10 m: +1.6 dB mean, 3.1 RMS, 12.6 dB at worst: both models are far off resonance there
   (7-79j) with deep nulls that sit at slightly different bearings. This is the first 10 m and 12 m comparison with correct field sampling.
8. **10 m on flat ground: the cause is a 0.4% resonance offset** (NEC sweeps on 9 December 2026: `tests/sweep_band.py`, `tests/offset.py`,
   `tests/res10.py`; nothing was tuned, only NEC's solve frequency was changed). Three estimates that do not depend on each other agree:

   | Estimate | 10 m | 12 m |
   |---|---|---|
   | Frequency scale that lays NEC's impedance curve on openEMS's | 0.40 to 0.45% (misfit in reflection coefficient 0.29 unshifted, 0.05 shifted) | 0.25 to 0.30% (0.21, 0.04) |
   | Where NEC's reactance equals openEMS's at the band frequency | -79 Ω at 28.16 MHz: 0.48% | -32 Ω at 24.97 MHz: 0.29% |
   | NEC frequency whose 10° ring is closest in shape to openEMS's | 28.15 MHz: 0.45% | 24.95 MHz: 0.22% |
   | Shape difference at 10°, same frequency, then shifted | 3.1 dB RMS (12.6 at worst), then 0.43 dB RMS (1.0 at worst) | 0.4 dB RMS, then 0.22 |
   | Series resonance, openEMS and NEC | 28.344 and 28.454 MHz | 25.048 and 25.117 MHz |

   - **Why 10 m is so sensitive.** 28.025 MHz lies between an anti-resonance (27.0 to 27.2 MHz) and the series resonance, where the feed
     resistance is lowest (7 to 9 Ω) and currents on several wires nearly cancel. In NEC the gain at 10° toward Japan goes from -8.6 dBi at
     28.08 MHz to -2.6 dBi at 28.24 MHz (about 0.5 dB per 10 kHz), and toward Europe from -6.8 dBi at 28.00 MHz to -1.0 dBi at 28.24 MHz.
     **No single-frequency 10 m gain, from either engine, is the band's result.**
   - **Not explained: the 0.4% offset itself.** NEC's own segment length gives 0.05% of it (resonance 28.454, 28.444, 28.440 MHz with
     segments at 1.0, 0.7 and 0.5 times the published length). openEMS's stepped 40 m wire gives none (solved in NEC: 28.442 MHz). A single
     insulated 10 m wire agreed within 0.1% between the engines, so the rest comes from the coupled wires and the 80 m leg, in one engine
     or both. Nothing here says which engine is nearer the real antenna.
   - **Not explained: a level difference that remains after the shift.** openEMS is higher by 1.9 dB on 10 m and 1.1 dB on 12 m, against 0.2 to
     0.8 dB on the lower bands. Its feed resistance is lower at the same reactance (7.1 against about 8.8 Ω on 10 m, 18.9 against about 21 Ω
     on 12 m). If that difference is loss it accounts for 0.9 and 0.4 dB. That is a guess, not a result.
   - Not tested: the current on each wire in openEMS. The run stores the port record and the far-field box only.
   - The 10 m terrain effect (slope minus flat) is taken inside one engine at one frequency, so the offset does not enter it. It still
     describes a model that is far off resonance, at one frequency in a band where the flat pattern changes quickly.
9. **What would settle it:** analyzer readings on the real antenna (which resonance is right on 15 and 10 m; a sweep from 27 to 29.5 MHz
   would place the real antenna on the 10 m impedance curve), and on-air comparison of
   signals from the downhill and uphill sides. Neither model has been checked against a measurement.

## What may be said, and what may not
- May: on 20, 17, 12 and 10 m at 5° to 20°, the real slope favours 300° to 30° and penalises 100° to 150° by a few dB each, per this model.
- May: the bluff method understates the effect toward Japan on those bands and misses the uphill loss.
- May not: quote absolute gains on 15 m or 10 m from either engine as agreed, or any single-frequency 10 m gain as the band's result; quote 40, 30 or 80 m terrain effects as tested; quote anything above 30°.
