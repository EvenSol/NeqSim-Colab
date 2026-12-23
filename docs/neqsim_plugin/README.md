# What you can calculate with the NeqSim plugin

This page follows one gas from a simple flash to a dynamic run. For each step it shows what you can ask, the answer NeqSim gave and how the answer was checked. All data are invented.

The numbers and figures come from `gallery.py`, which calls the same calculation tools as the plugin (NeqSim 3.32.0). It stops with an error if a check fails. The checks show that the calculations are consistent. They do not validate the models against measurements.

**The gas**, in mol%: nitrogen 1, CO2 2, methane 80, ethane 8, propane 5, n-butane 2, n-hexane 2.

| Step | Calculation | Tool | Result | Check |
| --- | --- | --- | --- | --- |
| 1 | Flash | `runFlash` | 98.4 mol% gas at 30 °C and 30 bara | Component balance closes |
| 2 | Phase envelope | `getPhaseEnvelope` | Cricondentherm 51.2 °C, cricondenbar 129.5 bara | Separate flashes find two phases 1 °C inside the cricondentherm and one phase 1 °C outside |
| 3 | Compression sweep | `runParametricStudy` | 2,435 kW to 90 bara | CoolProp gives 2,416 kW (0.8 % lower) |
| 4 | Choice of model | `crossValidateModels` | 2,375 to 2,435 kW for PR, GERG-2008 and SRK | Spread 2.5 % |
| 5 | Pipeline and hydrates | `runPipeline`, `runFlowAssurance` | Arrival 10.8 °C, hydrates possible from about 10 km | Heat balance by hand gives 10.1 °C |
| 6 | Relief valve | `runRelief` | 729 mm², orifice J | Critical flow equation by hand gives 730 mm² |
| 7 | Dynamic run | `runDynamic` | Highest pressure 60.16 bara after a 20 % feed increase | Pressure returns to the 60 bara set point |

## Light: fluid properties

### 1. Flash

> Flash this gas at 30 °C and 30 bara with SRK. Give both phase compositions and check the component balances.

The scrubber conditions give 98.4 mol% gas. The liquid is mostly n-hexane.

### 2. Phase envelope

> Draw the phase envelope for this gas with SRK. Mark the cricondentherm, the cricondenbar and my scrubber at 30 °C and 30 bara.

![Phase envelope with the critical point, cricondenbar, cricondentherm and scrubber conditions marked](figures/phase-envelope.png)

The scrubber point is inside the envelope, so liquid must be removed there.

## Medium: process and pipeline

### 3. Compression

> Remove the liquid at 30 bara and compress 50 t/h of feed. Show power and discharge temperature from 50 to 120 bara, with 75 % isentropic efficiency.

![Compressor power against discharge pressure, with discharge temperatures and an independent check](figures/compressor-power.png)

One stage to 120 bara gives 153 °C at the discharge. A real design would normally use intercooling.

### 4. How much does the model matter?

> Run the same process with SRK, PR and GERG-2008 and show how much the power changes.

| Model | Power, kW | Discharge temperature, °C |
| --- | --- | --- |
| SRK | 2,435 | 126.5 |
| PR | 2,375 | 126.2 |
| GERG-2008 | 2,416 | 126.2 |

### 5. Pipeline and hydrates

> Send 50 t/h of this gas through a 20 km, 250 mm line. Inlet 90 bara and 40 °C, U-value 5 W/m²K, sea temperature 4 °C. Show where hydrates can form if free water is present.

![Gas temperature along the export line against the hydrate equilibrium temperature](figures/pipeline-hydrate.png)

The gas arrives at 10.8 °C and 85.8 bara, about 9 °C inside the hydrate region. This case uses the whole feed, not only the scrubbed gas.

## Heavy: safety and dynamics

### 6. Relief valve

> Size a relief valve for a blocked compressor outlet: 13.2 kg/s, set pressure 100 bara, 10 % overpressure, 400 K, molar mass 20.8 g/mol.

NeqSim asks for 729 mm² and selects orifice J (830 mm²). This is a screening result, not a certified design.

### 7. Dynamic run

> Run a separator at 60 bara and increase the feed from 50 to 60 t/h over 30 seconds. Show pressure and level for five minutes. Use valves that are 50 % open at the start.

![Feed, pressure and liquid level during a feed increase](figures/dynamic-feed-step.png)

The pressure is back at the set point after five minutes. The level controller is slower: the level is 52.5 % and has not returned to 50 %. This case uses a simpler fluid with methane, ethane and n-heptane.

## Results to be careful with in 3.32.0

These calculations run and report success, but the result was wrong or incomplete when we checked it.

| If you ask for | Problem | Do this | Issue |
| --- | --- | --- | --- |
| Pipeline temperature | The default solver ignores the U-value and the sea temperature | Ask for the two-fluid solver | [648](https://github.com/EvenSol/NeqSim-Colab/issues/648) |
| Several steps in one workflow | Results are not passed to the next step | Run the steps one at a time | [644](https://github.com/EvenSol/NeqSim-Colab/issues/644) |
| Dynamic run with control valves | Valves start fully open, so pressure control cannot act | Give a start opening, for example 50 % | [649](https://github.com/EvenSol/NeqSim-Colab/issues/649) |
| CO2 corrosion | The composition is ignored, or the rate is far too low | See the issues | [634](https://github.com/EvenSol/NeqSim-Colab/issues/634), [635](https://github.com/EvenSol/NeqSim-Colab/issues/635), [645](https://github.com/EvenSol/NeqSim-Colab/issues/645) |
| Water hammer | The wave speed for water is too high | Do not use it for water yet | [641](https://github.com/EvenSol/NeqSim-Colab/issues/641) |
| Norwegian petroleum tax and field economics | Old tax rules and hidden default tariffs | Check against your own cash flow | [638](https://github.com/EvenSol/NeqSim-Colab/issues/638), [639](https://github.com/EvenSol/NeqSim-Colab/issues/639) |
| Product specification check | An off-spec product is reported as a failed calculation | Read the values in the reply | [647](https://github.com/EvenSol/NeqSim-Colab/issues/647) |
| Vapour pressure of the liquid in a wet gas | Shown as 0.0 bara | Use the separated liquid stream | [646](https://github.com/EvenSol/NeqSim-Colab/issues/646) |
| Report or chart from the MCP report tools | Empty report, swapped axes in the phase envelope | Ask for a process study report, or for charts drawn from the results | [636](https://github.com/EvenSol/NeqSim-Colab/issues/636), [637](https://github.com/EvenSol/NeqSim-Colab/issues/637) |

## Run it yourself

Run one plugin calculation first, so that the NeqSim runner is downloaded. You also need Java 21.

```sh
pip install matplotlib CoolProp
python docs/neqsim_plugin/gallery.py
```

The script writes the figures and `results.json`. Set `NEQSIM_MCP_JAR` to test another NeqSim build.

[coverage.md](coverage.md) lists which calculation types have been tested and which are next.
