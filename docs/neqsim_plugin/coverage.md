# Calculation types tested with the NeqSim plugin

This list keeps the continuous test task from repeating work. Each run takes the first two calculation types and the first community entry marked **next**, tests them, files issues for confirmed problems and updates this file. The order is from light to heavy. Issue numbers refer to EvenSol/NeqSim-Colab.

"Gallery case" in the notes means the calculation gallery for plugin users, `docs/calculation-gallery/` in `equinor/neqsim-plugins`. It is prepared in the branch `docs/calculation-gallery` of `EvenSol/neqsim-plugins`.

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

## Community agents and skills

The catalog has 84 community agents and 171 community skills. There are no usage figures, so this list has the agents closest to everyday oil and gas work and the skills that most other agents depend on. For each one, follow the agent's own instructions on an invented case and check four things:

- the instructions can be followed, and every skill, file and link they need exists
- the calculation runs with the NeqSim release the plugin uses
- the numbers agree with NeqSim or a hand calculation
- the result says what is a screening method and what is not checked

Compare with the newest version in the community repositories before filing an issue. Name `EvenSol/neqsim-community-agents` or `EvenSol/neqsim-community-skills` as the target repository.

| No. | Work | Agents | Status | Last tested | Notes |
| --- | --- | --- | --- | --- | --- |
| C1 | Routing a plain question to the right agent | `community-router-agent` | next | | Try 20 ordinary oil and gas questions and count correct first choices |
| C2 | Fluid quality check and PVT review | `pvt-agent` | next | | `neqsim-fluid-quality-check` is used by 9 agents |
| C3 | Line velocity, pressure drop and wall thickness | `piping-integrity-agent` | next | | Compare with types 21 and 24 |
| C4 | Hydrate screening and MEG | `hydrate-screening-agent` | next | | Compare with types 8 and 9 |
| C5 | Produced water and scale | `produced-water-scale-agent` | next | | Compare with type 11 |
| C6 | Subsea cooldown | `subsea-cooldown-agent` | next | | Compare with type 27 |
| C7 | Utilities and gas turbines | `utilities-screening-agent`, `gas-turbine-screening-agent` | next | | Compare with type 20 |
| C8 | Energy use and emissions | `energy-emissions-agent` | next | | Compare with type 41 |
| C9 | Gas export pipeline | `gas-export-pipeline-agent` | next | | Compare with type 24 |
| C10 | Gas treatment and TEG | `gas-treatment-agent`, `teg-dehydration-agent` | next | | Compare with type 17 |
| C11 | Compressor anti-surge | `compressor-antisurge-agent` | next | | Compare with type 22 |
| C12 | CO2 transport | `ccs-transport-agent` | next | | Compare with type 28 |
| C13 | Relief and depressurization | `process-safety-agent` | next | | Compare with types 27 and 30 |
| C14 | Bottlenecks and production optimization | `debottlenecking-agent`, `production-optimization-agent` | next | | Compare with type 16 |
| C15 | Economics: cost, NPV, uncertainty | `asset-economics-agent` | next | | `neqsim-asset-value-npv-screening` is used by 11 agents. Compare with type 36 |
| C16 | Fluid characterization and E300 files | `fluid-characterization-agent`, `e300-fluid-agent` | next | | Compare with type 6 |
| C17 | Lift curves and injectivity | `vfp-lift-curve-agent`, `near-well-injectivity-agent` | next | | Compare with type 34 |
| C18 | Dynamic model preparation and control | `dynamic-process-preparation-agent`, `control-authority-agent` | next | | Compare with types 37 and 38 |
| C19 | Subsea layout and illustrations | `surf-layout-design-agent`, `subsea-illustration-agent` | next | | Heavy. Look at the drawings |
| C20 | Concept selection, reservoir to market | `concept-selection-agent`, `field-development-economics-agent` | next | | Heavy. Look at the report |

Continue with the rest of the catalog when these are done. Leave out agents that need licensed software, such as OLGA.

## Runs

| Date | Types | Issues filed |
| --- | --- | --- |
| 2026-12-23 | Broad first pass and gallery | 634 to 649 |
