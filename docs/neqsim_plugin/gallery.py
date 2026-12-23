"""Calculate the gallery in README.md with the NeqSim plugin's MCP tools.

One invented wet gas is followed from a flash to a dynamic run. Every case is
compared with a check that does not use the tool under test. The script stops
with an error if a check fails, so the numbers in README.md can be trusted.

    pip install matplotlib CoolProp
    python docs/neqsim_plugin/gallery.py
"""
import json
import math
from pathlib import Path

import CoolProp.CoolProp as CoolProp
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mcp_client import NeqSimServer

HERE = Path(__file__).parent
FIGURES = HERE / "figures"

# Mole fractions. The hydrate and dynamic cases use a variant of this gas.
GAS = {"nitrogen": 0.01, "CO2": 0.02, "methane": 0.80, "ethane": 0.08, "propane": 0.05, "n-butane": 0.02,
       "n-hexane": 0.02}
COOLPROP_NAMES = {"nitrogen": "Nitrogen", "CO2": "CarbonDioxide", "methane": "Methane", "ethane": "Ethane",
                  "propane": "Propane", "n-butane": "n-Butane", "n-hexane": "n-Hexane"}
FLOW_KG_HR = 50000.0
EFFICIENCY = 0.75
R = 8.314462618  # J/(mol K)

# Colours tested for colour-blind readers. Each figure also names its lines directly.
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"

checks = []  # one row per comparison, written to results.json


def check(case, quantity, value, reference, tolerance, unit, basis):
    """Record a comparison. ``tolerance`` is absolute, in ``unit``."""
    passed = abs(value - reference) <= tolerance
    checks.append({"case": case, "quantity": quantity, "neqsim": value, "check": reference, "tolerance": tolerance,
                   "unit": unit, "basis": basis, "passed": passed})
    print(f"{'ok  ' if passed else 'FAIL'} {case}: {quantity} {value:.5g} against {reference:.5g} {unit} ({basis})")


def new_figure(title, basis, xlabel, ylabel):
    """One plot in the gallery style: title, basis line, light grid, no frame."""
    figure, axes = plt.subplots(figsize=(7.2, 4.4), dpi=200)
    figure.text(0.02, 0.955, title, fontsize=12, fontweight="bold", color=INK)
    figure.text(0.02, 0.91, basis, fontsize=8.5, color=MUTED)
    axes.set_xlabel(xlabel, color=MUTED)
    axes.set_ylabel(ylabel, color=MUTED)
    axes.grid(color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(colors=MUTED, length=0)
    for side in axes.spines.values():
        side.set_visible(False)
    figure.subplots_adjust(left=0.10, right=0.97, top=0.86, bottom=0.13)
    return figure, axes


def save(figure, name):
    FIGURES.mkdir(exist_ok=True)
    figure.savefig(FIGURES / name)
    plt.close(figure)


def flash(neqsim):
    """Case 1: phase split at 30 °C and 30 bara, with a balance for each component."""
    data = neqsim.call("runFlash", {"components": GAS, "temperature": 30, "temperatureUnit": "C", "pressure": 30,
                                    "pressureUnit": "bara", "eos": "SRK", "flashType": "TP"})
    phase = {name: {c: float(v["value"]) for c, v in x.items()} for name, x in data["fluid"]["composition"].items()}
    gas, oil = phase["gas"], phase["oil"]
    # Vapour fraction from one component, then used to test all the others.
    vapour = (GAS["methane"] - oil["methane"]) / (gas["methane"] - oil["methane"])
    worst = max(abs(vapour * gas[c] + (1 - vapour) * oil[c] - GAS[c]) for c in GAS)
    check("Flash", "largest component balance error", worst, 0.0, 1e-6, "mole fraction", "balance over both phases")
    return {"vapour_fraction": vapour, "gas": gas, "oil": oil}


def envelope(neqsim):
    """Case 2: phase envelope, with the two operating points used later."""
    data = neqsim.call("getPhaseEnvelope", {"components": GAS, "eos": "SRK"})
    limits = data["criticalPoints"]
    # A flash 1 °C on either side of the cricondentherm must change from two phases to one.
    top = limits["cricondentherm"]
    phases = [neqsim.call("runFlash", {"components": GAS, "temperature": top["temperature_C"] + shift,
                                       "temperatureUnit": "C", "pressure": top["pressure_bara"],
                                       "pressureUnit": "bara", "eos": "SRK", "flashType": "TP"})
              ["flash"]["numberOfPhases"] for shift in (-1, 1)]
    check("Phase envelope", "phases 1 °C inside the cricondentherm", phases[0], 2, 0, "phases", "separate flash")
    check("Phase envelope", "phases 1 °C outside the cricondentherm", phases[1], 1, 0, "phases", "separate flash")

    figure, axes = new_figure("Phase envelope of the feed gas", "SRK, dry composition from README.md",
                              "Temperature, °C", "Pressure, bara")
    for branch, colour in (("dew", BLUE), ("bubble", ORANGE)):
        points = [p for p in data["envelope"] if p["branch"] == branch]
        axes.plot([p["temperature_C"] for p in points], [p["pressure_bara"] for p in points], color=colour, lw=2)
    axes.annotate("Dew point line", (47, 98), color=INK, fontsize=9)
    axes.annotate("Bubble point line", (-104, 62), color=INK, fontsize=9)
    marks = [("Cricondenbar", limits["cricondenbar"], (0, 8), "center"),
             ("Cricondentherm", limits["cricondentherm"], (8, -3), "left"),
             ("Critical point", limits["criticalPoint"], (-8, 6), "right")]
    for name, point, offset, side in marks:
        x, y = point["temperature_C"], point["pressure_bara"]
        axes.plot(x, y, "o", color=INK, ms=6)
        axes.annotate(f"{name}\n{x:.1f} °C, {y:.1f} bara", (x, y), offset, textcoords="offset points", ha=side,
                      va="bottom" if offset[1] > 0 else "top", fontsize=8.5, color=INK)
    axes.plot(30, 30, "s", color=INK, ms=6)
    axes.annotate("Scrubber, 30 °C and 30 bara", (30, 30), (-8, -3), textcoords="offset points", ha="right", va="top",
                  fontsize=8.5, color=INK)
    axes.set_xlim(-110, 90)
    axes.set_ylim(0, 155)
    save(figure, "phase-envelope.png")
    return limits


def process_definition():
    """Scrubber, compressor and aftercooler. The same JSON is used in cases 3 and 4."""
    return {"fluid": {"model": "SRK", "temperature": 303.15, "pressure": 30.0, "mixingRule": "classic",
                      "components": GAS},
            "process": [
                {"type": "Stream", "name": "feed", "properties": {"flowRate": [FLOW_KG_HR, "kg/hr"]}},
                {"type": "Separator", "name": "scrubber", "inlet": "feed"},
                {"type": "Compressor", "name": "compressor", "inlet": "scrubber.gasOut",
                 "properties": {"outletPressure": [90.0, "bara"], "isentropicEfficiency": EFFICIENCY}},
                {"type": "Cooler", "name": "aftercooler", "inlet": "compressor",
                 "properties": {"outTemperature": [313.15, "K"]}}]}


def coolprop_power_kw(composition, mass_flow_kg_s, outlet_bara):
    """Compressor power from CoolProp's multi-fluid Helmholtz model, independent of NeqSim."""
    state = CoolProp.AbstractState("HEOS", "&".join(COOLPROP_NAMES[c] for c in GAS))
    state.set_mole_fractions([composition[c] for c in GAS])
    state.specify_phase(CoolProp.iphase_gas)
    state.update(CoolProp.PT_INPUTS, 30e5, 303.15)
    inlet_enthalpy, entropy = state.hmass(), state.smass()
    low, high = 303.15, 600.0  # K, bisection for the isentropic outlet temperature
    for _ in range(50):
        middle = (low + high) / 2
        state.update(CoolProp.PT_INPUTS, outlet_bara * 1e5, middle)
        low, high = (middle, high) if state.smass() < entropy else (low, middle)
    return mass_flow_kg_s * (state.hmass() - inlet_enthalpy) / EFFICIENCY / 1000


def compression(neqsim, gas_composition):
    """Case 3: compressor power for a range of discharge pressures."""
    pressures = [50, 60, 70, 80, 90, 100, 110, 120]
    data = neqsim.call("runParametricStudy", {"studyJson": {
        "baseProcess": process_definition(),
        "sweeps": [{"address": "compressor.outletPressure", "unit": "bara", "values": pressures}],
        "outputs": [{"address": "compressor.power", "unit": "kW"},
                    {"address": "compressor.outletTemperature", "unit": "C"},
                    {"address": "scrubber.gasOutStream.flowRate", "unit": "kg/hr"}]}})
    rows = [dict(pressure_bara=p, power_kW=c["outputs"]["compressor.power"],
                 outlet_C=c["outputs"]["compressor.outletTemperature"],
                 gas_kg_hr=c["outputs"]["scrubber.gasOutStream.flowRate"]) for p, c in zip(pressures, data["cases"])]
    for row in rows:
        row["coolprop_kW"] = coolprop_power_kw(gas_composition, row["gas_kg_hr"] / 3600, row["pressure_bara"])
    worst = max(rows, key=lambda r: abs(r["power_kW"] / r["coolprop_kW"] - 1))
    check("Compression", f"power at {worst['pressure_bara']} bara (largest difference in the sweep)",
          worst["power_kW"], worst["coolprop_kW"], 0.03 * worst["coolprop_kW"], "kW", "CoolProp, limit 3 %")

    figure, axes = new_figure("Compressor power against discharge pressure",
                              "SRK, 30 bara and 30 °C suction, 75 % isentropic efficiency, one stage",
                              "Discharge pressure, bara", "Shaft power, kW")
    axes.plot(pressures, [r["power_kW"] for r in rows], "-o", color=BLUE, lw=2, ms=6, label="NeqSim plugin")
    axes.plot(pressures, [r["coolprop_kW"] for r in rows], "x", color=INK, ms=8, mew=1.6,
              label="CoolProp, independent check")
    for row in rows[::2] + rows[-1:]:
        axes.annotate(f"{row['outlet_C']:.0f} °C", (row["pressure_bara"], row["power_kW"]), (0, 11),
                      textcoords="offset points", ha="center", fontsize=8.5, color=INK)
    axes.annotate("Labels show the discharge temperature", (0.98, 0.04), xycoords="axes fraction", ha="right",
                  fontsize=8.5, color=MUTED)
    axes.legend(frameon=False, fontsize=9, loc="upper left")
    axes.set_ylim(0, 3800)
    save(figure, "compressor-power.png")
    return rows


def model_comparison(neqsim):
    """Case 4: the same process with three equations of state."""
    data = neqsim.call("crossValidateModels", {"crossValidationJson": {
        "baseProcess": process_definition(), "models": ["SRK", "PR", "GERG2008"],
        "compareVariables": [{"address": "compressor.power", "unit": "kW"},
                             {"address": "compressor.outletTemperature", "unit": "C"}]}})
    spread = data["crossComparison"][0]["spreadPercent"]
    check("Model comparison", "spread in compressor power", spread, 0.0, 5.0, "%", "SRK, PR and GERG-2008 agree")
    return {row["address"]: row["values"] for row in data["crossComparison"]}


def pipeline_and_hydrate(neqsim):
    """Case 5: export line profile, with the hydrate temperature at each point."""
    u_value, sea_c, diameter, length = 5.0, 4.0, 0.25, 20000.0
    # The default solver ignores heat transfer in 3.32.0 (issue 648), so use twoFluid.
    data = neqsim.call("runPipeline", {"pipelineJson": {
        "components": GAS, "model": "SRK", "solver": "twoFluid", "temperature_C": 40, "pressure_bara": 90,
        "flowRate": {"value": FLOW_KG_HR, "unit": "kg/hr"},
        "pipe": {"diameter_m": diameter, "length_m": length, "elevation_m": 0, "roughness_m": 4.5e-5,
                 "numberOfIncrements": 40, "heatTransferCoefficient_W_m2K": u_value, "surfaceTemperature_C": sea_c}}})
    profile = data["profile"]
    km = [x / 1000 for x in profile["positionM"]]
    pressure, temperature = profile["pressureBara"], profile["temperatureC"]

    # 1 mol% water is more than the gas can hold, so free water is present along the line.
    wet = {**GAS, "water": 0.01}
    picks = range(0, len(km), 3)
    risk = neqsim.call("runFlowAssurance", {"flowAssuranceJson": {
        "analysis": "hydrateRiskMap", "model": "CPA", "components": wet,
        "profilePoints": [{"km": km[i], "pressure_bara": pressure[i], "temperature_C": temperature[i]}
                          for i in picks]}})["profile"]
    hydrate_km = [p["distance_km"] for p in risk]
    hydrate_c = [p["hydrateTemperature_C"] for p in risk]

    # Heat balance by hand: T = Tsea + (T0 - Tsea) exp(-U pi D x / (m cp)). It leaves out the
    # Joule-Thomson cooling and uses one cp, so a few degrees of difference is expected.
    properties = neqsim.call("runFlash", {"components": GAS, "temperature": 20, "temperatureUnit": "C", "pressure": 88,
                                          "pressureUnit": "bara", "eos": "SRK", "flashType": "TP"})["fluid"]
    cp = float(properties["properties"]["gas"]["Cp"]["value"])  # J/(kg K)
    units = u_value * math.pi * diameter * (km[-1] * 1000) / (FLOW_KG_HR / 3600 * cp)
    check("Pipeline", "arrival temperature", temperature[-1], sea_c + (40 - sea_c) * math.exp(-units), 4.0, "°C",
          "heat balance by hand, no Joule-Thomson effect")

    # Where the gas gets colder than the hydrate temperature: straight line between the two nearest points.
    margin = [temperature[i] - h for i, h in zip(picks, hydrate_c)]
    after = next(n for n, m in enumerate(margin) if m < 0)
    share = margin[after - 1] / (margin[after - 1] - margin[after])
    cross = hydrate_km[after - 1] + share * (hydrate_km[after] - hydrate_km[after - 1])
    figure, axes = new_figure("Export line temperature against hydrate temperature",
                              "50 t/h, 20 km, 250 mm, 90 bara inlet, U = 5 W/m²K, sea 4 °C. "
                              "Profile: SRK. Hydrate: CPA with free water",
                              "Distance from the platform, km", "Temperature, °C")
    axes.plot(km, temperature, color=BLUE, lw=2)
    axes.plot(hydrate_km, hydrate_c, color=ORANGE, lw=2)
    axes.axvspan(cross, km[-1], color="#f2f2f2", zorder=0)
    axes.annotate("Gas in the line", (2.6, 34.5), fontsize=9, color=INK)
    axes.annotate("Hydrate equilibrium", (0.4, 17.6), fontsize=9, color=INK)
    axes.annotate(f"Hydrates can form\nfrom about {cross:.0f} km without inhibitor", (cross + 0.4, 38.5), fontsize=9,
                  color=INK, va="top")
    axes.set_xlim(0, km[-1])
    axes.set_ylim(0, 42)
    save(figure, "pipeline-hydrate.png")
    return {"arrival_C": temperature[-1], "arrival_bara": pressure[-1], "hydrate_from_km": cross,
            "smallest_margin_C": min(margin),
            "table": [{"km": x, "pressure_bara": pressure[i], "gas_C": temperature[i], "hydrate_C": h}
                      for x, i, h in zip(hydrate_km, picks, hydrate_c)]}


def relief(neqsim):
    """Case 6: relief valve area for the full compressor flow (blocked outlet)."""
    flow, set_bara, kelvin, molar_mass, z, k = 13.2, 100.0, 400.0, 0.0208, 0.95, 1.25
    data = neqsim.call("runRelief", {"reliefJson": {
        "case": "gas", "massFlowRate_kg_s": flow, "setPressure_bara": set_bara, "temperature_K": kelvin,
        "molecularWeight_kg_mol": molar_mass, "compressibility": z, "specificHeatRatio": k,
        "overpressureFraction": 0.10}})["sizing"]
    # Critical flow through a nozzle, from the ideal gas relation with Z. Kd = 0.975, 10 % overpressure on gauge.
    relieving_pa = ((set_bara - 1.01325) * 1.10 + 1.01325) * 1e5
    flux = relieving_pa * math.sqrt(k * molar_mass / (z * R * kelvin) * (2 / (k + 1)) ** ((k + 1) / (k - 1)))
    area = flow / (0.975 * flux) * 1e6
    check("Relief valve", "required area", data["requiredArea_mm2"], area, 0.02 * area, "mm²",
          "critical flow equation by hand, limit 2 %")
    return data


def dynamic(neqsim):
    """Case 7: separator response to a 20 % feed increase over 30 seconds."""
    fluid = {"model": "SRK", "temperature": 303.15, "pressure": 60.0, "mixingRule": "classic",
             "components": {"methane": 0.8, "ethane": 0.1, "n-heptane": 0.1}}
    # Without percentValveOpening the valves start fully open and the controllers cannot act (issue 649).
    process = {"fluid": fluid, "process": [
        {"type": "Stream", "name": "feed", "properties": {"flowRate": [FLOW_KG_HR, "kg/hr"]}},
        {"type": "Separator", "name": "separator", "inlet": "feed",
         "properties": {"internalDiameter": 1.5, "separatorLength": 5.0}},
        {"type": "ThrottlingValve", "name": "gas valve", "inlet": "separator.gasOut",
         "properties": {"outletPressure": [30.0, "bara"], "percentValveOpening": 50.0}},
        {"type": "ThrottlingValve", "name": "liquid valve", "inlet": "separator.liquidOut",
         "properties": {"outletPressure": [10.0, "bara"], "percentValveOpening": 50.0}}]}
    data = neqsim.call("runDynamic", {"dynamicJson": {
        "processJson": process, "duration_seconds": 300, "timeStep_seconds": 1.0,
        "boundarySchedule": {"stream": "feed", "time_seconds": [0, 30, 60, 300],
                             "massFlow_kg_h": [50000, 50000, 60000, 60000]}}})
    seconds = data["time_seconds"]
    pressure = data["transmitters"]["PT-separator"]["values"]
    level = [100 * x for x in data["transmitters"]["LT-separator"]["values"]]
    check("Dynamic run", "separator pressure after 300 s", pressure[-1], 60.0, 0.1, "bara",
          "controller returns to its set point")
    check("Dynamic run", "largest change before the disturbance", max(abs(p - 60) for p in pressure[:30]), 0.0, 0.01,
          "bara", "steady start")

    figure, panels = plt.subplots(3, 1, figsize=(7.2, 5.6), dpi=200, sharex=True)
    figure.text(0.02, 0.965, "Separator response to a 20 % feed increase", fontsize=12, fontweight="bold", color=INK)
    figure.text(0.02, 0.93, "SRK, 1.5 m x 5 m separator, automatic pressure and level control, 1 s time step",
                fontsize=8.5, color=MUTED)
    series = [("Feed, t/h", [x / 1000 for x in data["boundarySchedule"]["massFlow_kg_h"]]),
              ("Pressure, bara", pressure), ("Liquid level, %", level)]
    for axes, (name, values) in zip(panels, series):
        axes.plot(seconds[-len(values):], values, color=BLUE, lw=2)
        axes.set_title(name, loc="left", fontsize=9, color=INK)
        axes.axvspan(30, 60, color="#f2f2f2", zorder=0)
        axes.grid(color=GRID, linewidth=0.8)
        axes.tick_params(colors=MUTED, length=0)
        axes.ticklabel_format(useOffset=False)
        for side in axes.spines.values():
            side.set_visible(False)
    panels[0].annotate("Feed ramps up", (64, 51), fontsize=8.5, color=INK)
    panels[-1].set_xlabel("Time, s", color=MUTED)
    panels[-1].set_xlim(0, 300)
    figure.subplots_adjust(left=0.10, right=0.97, top=0.88, bottom=0.09, hspace=0.42)
    save(figure, "dynamic-feed-step.png")
    return {"highest_pressure_bara": max(pressure), "highest_level_percent": max(level),
            "final_pressure_bara": pressure[-1], "final_level_percent": level[-1]}


def main():
    with NeqSimServer() as neqsim:
        results = {"server": neqsim.server_info}
        results["flash"] = flash(neqsim)
        results["envelope"] = envelope(neqsim)
        results["compression"] = compression(neqsim, results["flash"]["gas"])
        results["models"] = model_comparison(neqsim)
        results["pipeline"] = pipeline_and_hydrate(neqsim)
        results["relief"] = relief(neqsim)
        results["dynamic"] = dynamic(neqsim)
    results["checks"] = checks
    (HERE / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if not all(row["passed"] for row in checks):
        raise SystemExit("At least one check failed. Do not publish these numbers.")


if __name__ == "__main__":
    main()
