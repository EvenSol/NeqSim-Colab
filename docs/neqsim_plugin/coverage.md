# Calculation types tested with the NeqSim plugin

This list keeps the continuous test task from repeating work. Each run takes the first two calculation types and the first community entry marked **next**, tests them, files issues for confirmed problems and updates this file. The order is from light to heavy. Issue numbers refer to EvenSol/NeqSim-Colab.

"Gallery case" in the notes means the calculation gallery for plugin users, `docs/calculation-gallery/` in `equinor/neqsim-plugins`. It was merged on 2026-12-23.

**Status:** `checked` means the result agreed with an independent check. `issue` means a confirmed problem was filed. `ran` means it ran but was not checked. `next` means not tested yet. A note marked **To file** is a confirmed problem without an issue. A later run files it when it has fewer than two new issues.

| No. | Calculation type | Status | Last tested | Notes |
| --- | --- | --- | --- | --- |
| 1 | TP flash, phase compositions | checked | 2026-12-23 | Gallery case 1 |
| 2 | Phase envelope | checked | 2026-12-23 | Gallery case 2 |
| 3 | Dew and bubble points, property tables | issue | 2026-12-23 | Property tables agree with CoolProp (density: GERG-2008 within 0.01 %, SRK 0.4 %, PR 3 % at 250 bara). Mixture dew and bubble points agree with TP flashes on both sides (SRK, PR). Units and wrong inputs handled. Bubble and dew pressure of a pure component is wrong for CPA and other models: 652. Dew point pressure gives only the lower branch and does not say so. Small: `points: 1` becomes 2, and a point at 0 bara is dropped without naming it |
| 4 | Gas quality: ISO 6976, Wobbe index, water and hydrocarbon dew point, sales specifications | issue | 2026-12-23 | 647. Values not checked against ISO 6976 examples |
| 5 | Pure component properties: CO2, water and steam, hydrogen, ammonia | issue | 2026-12-23 | GERG-2008 density within 0.4 % of CoolProp. SRK and PR saturation pressures within 1 to 3 % (water with SRK 8.8 % low at 100 °C). Ammonia is refused by the server: 653. 660: viscosity of liquid water is wrong with GERG-2008, 0.010 cP against 0.369 at 350 K and 1 bara, 0.53 against 0.85 at 300 K, with the quality gate passed. The phase is typed LIQUID, so `PhysicalPropertyHandler` uses the oil model. SRK, PR and CPA are right |
| 6 | Oil characterization from TBP and plus fraction | checked | 2026-12-23 | `characterizeFluid` with black, volatile and heavy oil, PR and SRK: amount and molar mass of the plus fraction are kept, and the E300 deck read back gives the same bubble point. The fit to GOR and bubble point works, and says so when it fails. Gas condensate fails in 3.32.0 but works on master (532). **To file:** 1 to 5 groups always fail with "Incomplete Pedersen split" (6 also without a C6 cut), although the text allows 1 to 40. Unknown keys such as `plusModel` are ignored without a warning. A plus density of 0.50 g/cm3 at 240 g/mol is accepted without a warning |
| 7 | PVT experiments: CME, CVD, differential liberation, separator test, swelling, viscosity | issue | 2026-12-23 | CME, CVD, differential liberation, separator test and swelling agree with an independent flash-by-flash calculation to four digits. Wrong saturation points reported as passed: 659. Gallery case 8 is ready in branch `docs/gallery-pvt`. **To file (enhancement):** `runPVT` takes only database components, so an oil from `characterizeFluid` or an E300 deck cannot be tested. Small: the key "Yf actor", and density and Z of the liquid in the gas columns above the bubble point. Viscosity not compared with a reference |
| 8 | Hydrate temperature and margin | checked | 2026-12-23 | Used in gallery case 5. Not compared with measured data |
| 9 | Hydrate inhibitor dose: MEG and methanol | ran | 2026-12-23 | |
| 10 | Wax, asphaltene, emulsion viscosity | ran | 2026-12-23 | |
| 11 | Scale, pH and brine chemistry | issue | 2026-12-23 | 645. `checkScalePotential` compared with solubility at 25 °C from general literature values (1.0 is right, 3.32.0 only): BaSO4 0.81, SrSO4 1.11 and gypsum 1.51 in pure water, gypsum 0.70 and 0.71 in 1 and 4 mol/kg NaCl, NaCl 1.80. Usable for screening. The NaCl and gypsum values need a closer look before filing |
| 12 | CO2 and H2S corrosion | issue | 2026-12-23 | 634, 635, 645 |
| 13 | Compression, parametric study | checked | 2026-12-23 | Gallery case 3 |
| 14 | Model comparison | checked | 2026-12-23 | Gallery case 4 |
| 15 | Multistage separation and stabilization, RVP and TVP | issue | 2026-12-23 | 646. Stage pressure optimization is next |
| 16 | Optimization and closed-loop sweeps | issue | 2026-12-23 | 647. `runProcessLoop` agreed with the parametric study |
| 17 | TEG dehydration | checked | 2026-12-23 | Library case at 190, 200 and 230 °C reboiler and 100 and 150 t/h gas: 98.2, 98.5 and 99.3 wt% lean TEG and 81, 64 and 33 ppm water in the dry gas. Water balance closes within 0.7 kg/h of 112 kg/h. Not compared with measured dew points. Reboiler `[200, "C"]` is read as 200 K in 3.32.0 and still passes, fixed on master (529). Changed cases took 40 s (master) to 88 s (3.32.0) side by side, close to the 120 s client limit (621). Gallery candidate. **To file:** a negative feed rate is accepted, run as zero flow and passed. `solveTask` for dehydration always stops at the water content step with `MISSING_ANALYSIS` |
| 18 | Amine and CO2 removal | issue | 2026-12-23 | 666: regenerator duty and water balance. 665: amine and membrane units through the process JSON. In Python the absorber balance is right. CO2 pressure over 4 M MDEA is within a factor of 1.5 of published data at 40 °C from loading 0.38 to 0.65, but 3 to 8 times too low below 0.2 (the data scatter there). MEA and regenerator temperatures not compared with data. **To file (enhancement):** the validated CO2 solubility and the rate-based absorber cannot be reached from the plugin |
| 19 | Distillation, NGL recovery, turboexpander, LNG | issue | 2026-12-23 | 669: a column that did not converge returns estimated products and still passes. The depropanizer at 16.5 bara closes mass, components and energy (1 kW of 6,072 kW). `"solverType": "AUTO"` solved one case the default solver did not. Methane expander: -90.6 °C and 2,185 kW against -88.8 °C and 2,206 kW in CoolProp. LNG cooling duty within 1 %, density within 2 %. Turboexpander and its compressor balance at 463.8 kW. Gallery candidate (depropanizer). **To file:** an efficiency above 1, such as 75 or 85 typed as percent, is silently used as 100 %, for compressor and expander. An expander with outlet pressure above inlet pressure runs as a compressor and passes. A negative reflux ratio only gives a warning. **Not explained yet:** a deethanizer at 28 bara (reflux 1.5 and 3) is marked solved, with the energy balance about 160 kW off |
| 20 | Heat exchangers, refrigeration, utilities, heat integration | ran | 2026-12-23 | Boiler and refrigeration agreed with hand checks |
| 21 | Equipment sizing: separators, scrubbers, valves, exchangers | ran | 2026-12-23 | Separator velocity agreed. Two different lengths in one reply: 3.891 and 5.188 m |
| 22 | Compressor maps, anti-surge, speed control | ran | 2026-12-23 | Three-speed map: head and efficiency agree with the map within 0.3 % and 0.5 points inside it, and discharge pressure is met by speed control. Different point counts and an unknown head unit are refused with a clear message. Overspeed is marked in the utilization section (277 %), but not in warnings or the quality gate. **To file:** 140 bara is "reached" at 27,672 rpm on a map that ends at 10,000 rpm, and the gate passes. `chartExtrapolated` stays false when only the speed is outside; master has `isSpeedExtrapolated()`, but `OperatingReport` does not use it. Chart type `interpolate` asked for 60 bara gives 56.0 without a warning. `interpolate and extrapolate` extends head linearly with speed: 11,190 rpm for 60 bara where the fan law needs 10,460. Single-speed maps: see 657. Anti-surge recycle not tested in this round |
| 23 | Pumps, ejectors, flow meters | issue | 2026-12-23 | 671: pump power 32 % too high for water with SRK, and an efficiency of 75 is accepted. 672: the ejector delivers any discharge pressure and loses energy. Orifice and venturi flow agree with ISO 5167 by hand, and a wrong diameter ratio or too large pressure drop is marked. SRK-CPA pump power agrees with CoolProp within 2.4 %. A pump with pure gas at the inlet runs, and the gate passes (part of 671). Ejector with fixed geometry not tested |
| 24 | Pipeline pressure and temperature | issue | 2026-12-23 | 648. Two-fluid solver checked in gallery case 5. `erosionalVelocityMargin` looks like velocity divided by limit, not a margin |
| 25 | Multiphase pipelines, slugging, risers | checked | 2026-12-23 | Beggs and Brill agrees with an own calculation from the published equations in eight cases (flat, riser, uphill, downhill, high and low rate, oil through its bubble point): outlet pressure within 0.2 bar, same flow regimes. Both solvers agree with hand calculation for gas and for water within 2 %. For gas and oil in a flat 10 km line the two-fluid solver gives 3.1 bar and Beggs and Brill 5.6 bar, with nearly the same liquid holdup. Not explained. `wellToTopsideSlugControl` ran for 90 s (80 s of computing) and closes its mass balance. Severe slugging not tested. **To file:** a negative flow rate gives zero pressure drop, `success` and a passed gate. Elevation larger than length, and a flow too large for the line, give the same message, "Failed to run unit operation Pipeline", without the cause. The two solvers use different names for the same result (`pressureDrop_bara`, `pressureDropBar`) |
| 26 | Water hammer | issue | 2026-12-23 | 641 |
| 27 | Pipeline shutdown, cooldown, blowdown | issue | 2026-12-23 | 635 for cooldown. Blowdown is next |
| 28 | CO2 transport and injection with impurities | issue | 2026-12-23 | 674: the injection well analysis reports safe for pure CO2 at any pressure. A 100 km dense CO2 line agrees with CoolProp and hand calculation when `model` is `GERG2008` (101.94 against 101.90 bara). SRK, the default, gives 101.28 bara, and its dense CO2 density is 4 to 11 % too low, so the bottom pressure of a 2000 m well is 236 bara against 244. **To file:** no warning about this when SRK or PR is used for dense CO2. **To file:** a valve to 1.5 bara gives -81 °C and liquid, where CO2 forms dry ice (triple point 5.18 bara). The gate passes without a warning. Impurity reactions and corrosion not tested in this round |
| 29 | Hydrogen: blending, compression, electrolysis | issue | 2026-12-23 | 673: pipeline wall too thin for X60 and stronger steel, and the materials review ignores the steel grade. Density agrees with CoolProp within 0.1 % at 100 bara and 1.3 % at 350 bara (SRK, 3.7 % at 700). Compressor power agrees within 0.5 %, and hydrogen warms up over a valve as it should. Heating value of pure hydrogen is 12.10 MJ/Sm3 as expected. Electrolyzer energy agrees with Faraday's law. The default current efficiency for PEM is 0.65, so it shows 74 kWh/kg; NeqSim says itself that this value is not qualified (its issue 4682). **To file:** in process JSON an electrolyzer runs, but its hydrogen and oxygen cannot be connected to other units, and the reply shows no products and no power. `calculateStandard` with ISO 6976 says `isOnSpec: true` for pure hydrogen, without any specification |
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

Compare with the newest version in the community repositories before filing an issue. Name `equinor/neqsim-community-agents` or `equinor/neqsim-community-skills` as the target repository.

| No. | Work | Agents | Status | Last tested | Notes |
| --- | --- | --- | --- | --- | --- |
| C1 | Routing a plain question to the right agent | `community-router-agent` | ran | 2026-12-23 | All agents named in the routing table exist. **To file (community agents):** 9 agents are missing from the table and from `coordinated_agents`: anp-regulatory, engineering-3d-illustration, flare-helideck-dispersion, jv-cost-control, onshore-pipeline-design, subsea-illustration, technology-qualification, well-design-study, well-planning-engineer. **To file (plugin):** `scripts/route.py` selected a suitable agent for 4 of 22 plain questions (suitable agents judged by the tester, with some core agents accepted after the first run). Words such as "compress", "export", "well" and "subsea" in `ROLES` of `orchestrate.py` choose a general study plan before the catalog is searched, so antisurge, gas turbine, relief, CCS pipeline and lift curve questions miss their specialist |
| C2 | Fluid quality check and PVT review | `pvt-agent` | ran | 2026-12-23 | Agent and skill can be followed, both examples run and all 29 skill tests pass. Limits are stated clearly. **To file (community skills):** `FluidQualityChecker` keeps only the last of two names that differ in case, space, `-` or `_`. Methane 0.9, Methane 1.0 and CO2 0.1 add up to 2.0 but are reported as 1.0 and usable. It also accepts names NeqSim does not have, and CO2 together with carbon dioxide |
| C3 | Line velocity, pressure drop and wall thickness | `piping-integrity-agent` | ran | 2026-12-23 | All six required skills exist, tests pass, examples run. On a 12 inch gas line the erosional velocity, wall thickness and rho v2 agree with hand calculation, and the pressure drop is 4.76 bar against 4.97 bar with Beggs and Brill in NeqSim, which includes gas expansion. Limits are stated clearly. **To file (community skills):** the wall thickness skill uses the thin-wall formula without a warning when the wall is above one sixth of the diameter (17.4 mm on 60.3 mm) |
| C4 | Hydrate screening and MEG | `hydrate-screening-agent` | issue | 2026-12-23 | 670: the screening skill says `low` for gas below its hydrate temperature, and the MEG loop loses its result above 70 wt% rich MEG. Both skills exist, all 31 tests pass and the examples run. Below 70 wt% the MEG loop agrees with a hand balance (49.4 against 49.8 wt%) and with Hammerschmidt (48.8). NeqSim gives 10.8 °C for methane hydrate at 80 bara. A stream without water stops with a Java exception and no advice |
| C5 | Produced water and scale | `produced-water-scale-agent` | ran | 2026-12-23 | The skill exists, all 14 tests pass and the example runs. Limits are stated clearly. **To file (community skills):** the Davies activity formula is used far above its range, and the scale index becomes much too high in salty water. Water just saturated with gypsum should give an index near 0. The skill gives 0.14 in pure water, 0.94 with 1 mol/kg NaCl and 4.32 (`high`) with 4 mol/kg NaCl. There is a warning ("indicative only"), but the risk is still `high`, and `mixing_incompatibility` drops the warning. NeqSim's `checkScalePotential` gives 0.71 times saturation for the last case |
| C6 | Subsea cooldown | `subsea-cooldown-agent` | ran | 2026-12-23 | The skill exists, all 7 tests pass, and the agent's example agrees with a hand calculation (11.5 h). NeqSim's `SurfCooldownAnalyzer` agrees too (9.48 against 9.52 h). **To file (NeqSim and community skills):** a missing or failed hydrate temperature gives the verdict "no hydrate risk" in both. In NeqSim a fluid without water does this, with only a line in the Java log. It should be "not evaluated". In the skill, a hydrate temperature just below the seabed temperature also gives no risk, although the 3 °C margin is not kept. The skill's time constant leaves out steel and insulation: 1.5 h against 8.8 h for a gas line. That is on the safe side, but it is not mentioned |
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
| 2026-12-23 | 3, 5, C1 | 652, 653 |
| 2026-12-23 | 6, 7, C2 | 659, 660 |
| 2026-12-23 | 17, 18, C3 | 665, 666 |
| 2026-12-23 | 19, 22, C4 | 669, 670 |
| 2026-12-23 | 23, 25, 11 (scale), C5 | 671, 672 |
| 2026-12-23 | 28, 29, C6 | 673, 674 |
