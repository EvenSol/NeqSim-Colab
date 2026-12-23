# Calculation types tested with the NeqSim plugin

This list keeps the continuous test task from repeating work. Each run takes the first types marked **next**, tests them, files issues for confirmed problems and updates this file. The order is from light to heavy. Issue numbers refer to EvenSol/NeqSim-Colab.

**Status:** `checked` means the result agreed with an independent check. `issue` means a confirmed problem was filed. `ran` means it ran but was not checked. `next` means not tested yet.

| No. | Calculation type | Status | Last tested | Notes |
| --- | --- | --- | --- | --- |
| 1 | TP flash, phase compositions | checked | 2026-12-23 | Gallery case 1 |
| 2 | Phase envelope | checked | 2026-12-23 | Gallery case 2 |
| 3 | Dew and bubble points, property tables | next | | The shipped examples have not been run with correct arguments |
| 4 | Gas quality: ISO 6976, Wobbe index, water and hydrocarbon dew point, sales specifications | issue | 2026-12-23 | 647. Values not checked against ISO 6976 examples |
| 5 | Pure component properties: CO2, water and steam, hydrogen, ammonia | next | | Compare with CoolProp |
| 6 | Oil characterization from TBP and plus fraction | next | | |
| 7 | PVT experiments: CME, CVD, differential liberation, separator test, swelling, viscosity | next | | CME ran. The reply has the misspelled key "Yf actor", gas Z and Bg above the bubble point, and separator test values without units |
| 8 | Hydrate temperature and margin | checked | 2026-12-23 | Used in gallery case 5. Not compared with measured data |
| 9 | Hydrate inhibitor dose: MEG and methanol | ran | 2026-12-23 | |
| 10 | Wax, asphaltene, emulsion viscosity | ran | 2026-12-23 | |
| 11 | Scale, pH and brine chemistry | issue | 2026-12-23 | 645. Scale results not checked |
| 12 | CO2 and H2S corrosion | issue | 2026-12-23 | 634, 635, 645 |
| 13 | Compression, parametric study | checked | 2026-12-23 | Gallery case 3 |
| 14 | Model comparison | checked | 2026-12-23 | Gallery case 4 |
| 15 | Multistage separation and stabilization, RVP and TVP | issue | 2026-12-23 | 646. Stage pressure optimization is next |
| 16 | Optimization and closed-loop sweeps | issue | 2026-12-23 | 647. `runProcessLoop` agreed with the parametric study |
| 17 | TEG dehydration | next | | A plugin library case exists |
| 18 | Amine and CO2 removal | next | | |
| 19 | Distillation, NGL recovery, turboexpander, LNG | next | | |
| 20 | Heat exchangers, refrigeration, utilities, heat integration | ran | 2026-12-23 | Boiler and refrigeration agreed with hand checks |
| 21 | Equipment sizing: separators, scrubbers, valves, exchangers | ran | 2026-12-23 | Separator velocity agreed. Two different lengths in one reply: 3.891 and 5.188 m |
| 22 | Compressor maps, anti-surge, speed control | next | | |
| 23 | Pumps, ejectors, flow meters | next | | |
| 24 | Pipeline pressure and temperature | issue | 2026-12-23 | 648. Two-fluid solver checked in gallery case 5. `erosionalVelocityMargin` looks like velocity divided by limit, not a margin |
| 25 | Multiphase pipelines, slugging, risers | next | | |
| 26 | Water hammer | issue | 2026-12-23 | 641 |
| 27 | Pipeline shutdown, cooldown, blowdown | issue | 2026-12-23 | 635 for cooldown. Blowdown is next |
| 28 | CO2 transport and injection with impurities | next | | |
| 29 | Hydrogen: blending, compression, electrolysis | next | | |
| 30 | Relief valves and fire case | checked | 2026-12-23 | Gallery case 6. Two-phase relief not checked |
| 31 | Flare network and radiation | ran | 2026-12-23 | Point source radiation agreed. Network not checked |
| 32 | HAZOP, LOPA, SIL, risk matrix | ran | 2026-12-23 | LOPA and SIL formulas agreed. No common cause factor in SIL |
| 33 | Reservoir and material balance | ran | 2026-12-23 | Gas-only case gives oil in place "NaN" as text |
| 34 | Wells, inflow, lift curves, gas lift | next | | |
| 35 | Subsea networks and SURF | next | | Heavy. One case can take several minutes |
| 36 | Field economics and Norwegian tax | issue | 2026-12-23 | 638, 639 |
| 37 | Dynamic simulation with control | issue | 2026-12-23 | 649. Gallery case 7 checked with a given valve opening |
| 38 | Dynamic trips, emergency shutdown, compressor transients | next | | |
| 39 | Operational studies, data reconciliation, bottlenecks | next | | |
| 40 | Workflows across several tools | issue | 2026-12-23 | 644 |
| 41 | Emissions and energy use | next | | |
| 42 | Biogas, gasification, bioprocess | issue | 2026-12-23 | 640 |
| 43 | Charts from the plugin | issue | 2026-12-23 | 637, 643 |
| 44 | Reports: process study report, flow diagrams, Word and Excel | issue | 2026-12-23 | 636. `process-report` is next |
| 45 | Session, saved models, plugin process library | next | | |
| 46 | Examples and schemas in the server | issue | 2026-12-23 | 642 |
| 47 | Full field study: reservoir to export, with report | next | | Heavy |

When nothing is marked **next**, start again with the oldest date and use another fluid, another range and the newest NeqSim release.

## Runs

| Date | Types | Issues filed |
| --- | --- | --- |
| 2026-12-23 | Broad first pass and gallery | 634 to 649 |
