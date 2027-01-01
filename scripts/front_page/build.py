#!/usr/bin/env python3
"""Build the main page: card images, the start page and one catalog page per topic.

Run from the repository root: python scripts/front_page/build.py --pages-only
Omit --pages-only to render the cards and thumbnails as well.
The code cell of the start page keeps its outputs while its source is unchanged.
"""
import argparse
import base64
import io
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
NB = ROOT / "notebooks"
FIG = ROOT / "figures" / "front_page"
BRANCH = "master"  # the links and images on the pages point at this branch
REPO = "EvenSol/NeqSim-Colab"
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/figures/front_page"
START = "examples_of_NeqSim_in_Colab.ipynb"
FULL = "full_catalog.ipynb"


def colab(path, branch="master"):
    return f"https://colab.research.google.com/github/{REPO}/blob/{branch}/notebooks/{quote(path)}"


# name, title, parts, colour; one card and one catalog page each
CARDS = [
    ("basics", "Getting started", [1], "#2563eb"),
    ("thermo", "Thermodynamics", [2], "#7c3aed"),
    ("flow", "Flow & heat", [3], "#9333ea"),
    ("reservoir", "Reservoir", [4], "#92400e"),
    ("wells", "Wells & subsea", [5], "#0f766e"),
    ("equipment", "Equipment", [6], "#c2410c"),
    ("process", "Processing", [7], "#b45309"),
    ("refining", "Oil refining", [15], "#9f1239"),
    ("dynamics", "Dynamics & control", [8], "#4f46e5"),
    ("transport", "Transport & sales", [9], "#0369a1"),
    ("safety", "Safety", [10], "#b91c1c"),
    ("energy", "Energy transition", [11], "#15803d"),
    ("digital", "Digital twins & AI", [12], "#0e7490"),
    ("field", "Field development", [13], "#475569"),
    ("exercises", "Exercises", [14], "#3f6212"),
]

PART_TITLES = {
    1: "Getting started",
    2: "Thermodynamic fundamentals",
    3: "Heat transfer, mass transfer and fluid flow",
    4: "Exploration, reservoir fluids and reservoirs",
    5: "Wells, subsea and flow assurance",
    6: "Process equipment",
    7: "Process simulation and gas processing",
    8: "Dynamic simulation, control and optimization",
    9: "Transport, product quality, metering and sales",
    10: "Safety, risk, materials and standards",
    11: "Power, emissions and the energy transition",
    12: "Operations, digital twins and AI",
    13: "Field development and value chain studies",
    14: "Exercises and course material",
    15: "Oil refining",
}

PLANNED = [
    "Material selection in gas processing",
    "Machine learning and PVT",
    "Process design basis, and process design in a field development scenario",
    "Field development case 3 (sales gas and power from shore)",
    "Field development case 4 (hydrogen production with power from shore or wind)",
    "Offshore field and onshore NGL process",
    "Energy Institute guideline for flow-induced vibration (FIV) control in production",
    "NORSOK I-106 fiscal metering systems for hydrocarbon liquid and gas",
    "ISO 13703 design and installation of piping systems on offshore production platforms",
    "Monitoring of the cricondenbar of natural gas and of TEG dehydration processes",
    "AI for anomaly detection, virtual measurements, self-adjusting control and leak prediction",
]


def subtitle(parts):
    return f"Part {parts[0]}" if len(parts) == 1 else f"Parts {parts[0]}-{parts[-1]}"


def page(name, parts):
    numbers = "_".join(str(n) for n in parts)
    stem = "getting_started" if name == "basics" else name
    return f"catalog/part{numbers}_{stem}.ipynb"


# start-page thumbnails: name, notebook, index of the saved figure, caption
BEST = [
    ("first_fluid", "howtouseneqsim.ipynb", 3, "How to use NeqSim", "Beginner"),
    ("txy", "test/first_test_neqsim.ipynb", 3, "First steps with NeqSim", "Beginner"),
    ("separator", "process/Separators.ipynb", 0, "Three-phase separators", "Intermediate"),
    ("well", "well/oil_well_performance_nodal_analysis_and_gas_lift.ipynb", 0, "Oil-well performance", "Intermediate"),
    ("pipeline", "fluidflow/pipeflow.ipynb", 0, "Gas export pipeline", "Intermediate"),
    ("compressor", "process/dynamiccompressor_dyn.ipynb", 1, "Compressor maps", "Advanced"),
]


def draw_card(name, title, subtitle, colour):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    fig = plt.figure(figsize=(4, 2.2), dpi=110)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.08, 0.08), 3.84, 2.04, boxstyle="round,pad=0,rounding_size=0.18",
                                facecolor=colour, edgecolor="none"))
    size = 21 if len(title) < 16 else 18
    ax.text(2, 1.28, title, color="white", ha="center", va="center", fontsize=size, fontweight="bold")
    ax.text(2, 0.62, subtitle, color="white", ha="center", va="center", fontsize=14, alpha=0.85)
    fig.savefig(FIG / f"card_{name}.png", transparent=True)
    plt.close(fig)


def saved_figure(notebook, index):
    from PIL import Image

    figures = [
        "".join(o["data"]["image/png"])
        for cell in json.loads((NB / notebook).read_text(encoding="utf-8"))["cells"]
        for o in cell.get("outputs", [])
        if "image/png" in o.get("data", {})
    ]
    return Image.open(io.BytesIO(base64.b64decode(figures[index]))).convert("RGB")


def thumbnail(name, notebook, index):
    from PIL import ImageOps

    image = ImageOps.pad(saved_figure(notebook, index), (600, 400), color="white")
    image.save(FIG / f"thumb_{name}.png", optimize=True)


def grid(cells, columns):
    """A Markdown table used as an image grid."""
    rows = [cells[i:i + columns] for i in range(0, len(cells), columns)]
    lines = ["| " + " | ".join(row + [""] * (columns - len(row))) + " |" for row in rows]
    lines.insert(1, "|" + ":---:|" * columns)
    return "\n".join(lines)


def md(cell_id, text):
    return {"cell_type": "markdown", "id": cell_id, "metadata": {}, "source": text.splitlines(True)}


def badge(path):
    return (f'<a href="{colab(path, BRANCH)}" target="_parent">'
            '<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>')


EXAMPLE = '''#@title Flash a natural gas and plot its phase envelope
%pip install -q neqsim

import matplotlib.pyplot as plt
from neqsim.thermo import TPflash, fluid
from neqsim import jneqsim

# 1. Make a natural gas (mole fractions)
gas = fluid("srk")
for name, fraction in [("methane", 0.85), ("ethane", 0.08), ("propane", 0.04), ("n-butane", 0.02), ("n-pentane", 0.01)]:
    gas.addComponent(name, fraction)
gas.setMixingRule("classic")

# 2. Flash it at 25 °C and 70 bara and read a property
gas.setTemperature(25.0, "C")
gas.setPressure(70.0, "bara")
TPflash(gas)
gas.initProperties()
print(f"Density at 25 °C and 70 bara: {gas.getDensity('kg/m3'):.1f} kg/m3")

# 3. Plot where liquid can form
plt.figure(figsize=(7, 4))
ops = jneqsim.thermodynamicoperations.ThermodynamicOperations(gas)
ops.calcPTphaseEnvelope()
env = ops.getOperation()
for key, label in [("dew", "dew point"), ("bub", "bubble point")]:
    plt.plot([t - 273.15 for t in env.get(key + "T")], list(env.get(key + "P")), label=label)
plt.plot(25, 70, "o", label="flash point")
plt.xlabel("Temperature (°C)")
plt.ylabel("Pressure (bara)")
plt.title("Phase envelope of the gas")
plt.legend()
plt.grid(alpha=0.3)
plt.show()'''


def notebook_link(path):
    if path.startswith("http"):
        return path
    if not (NB / path).is_file():
        raise FileNotFoundError(path)
    return colab(path)


def start_page():
    cards = []
    for name, title, parts, _ in CARDS:
        target = colab(page(name, parts), BRANCH)
        cards.append(f"[![{title}, {subtitle(parts)}]({RAW}/card_{name}.png)]({target})")
    best = [f"[![{title}]({RAW}/thumb_{name}.png)]({colab(path)})<br>**{title}**<br>{level}"
            for name, path, _, title, level in BEST]

    def link(path, text):
        return f"[{text}]({notebook_link(path)})"

    readers = "\n".join([
        "| I am… | Start with | Then |",
        "|:---|:---|:---|",
        f"| **New to NeqSim** | {link('howtouseneqsim.ipynb', 'How to use NeqSim')} | {link('test/first_test_neqsim.ipynb', 'First steps')} → {link('process/Separators.ipynb', 'a separator')} |",
        f"| **A student** | {link('valuechain/complete_oil_and_gas_value_chain_with_neqsim.ipynb', 'The value chain')} | {link('thermodynamics/LawsOfThermodynamics.ipynb', 'Laws of thermodynamics')} → {link('exercises/calculationofphaseenvelopes.ipynb', 'an exercise')} |",
        f"| **A process engineer** | {link('process/comparesimulations.ipynb', 'Build a process model')} | {link('process/unitOps.ipynb', 'Unit operations')} → {link('process/neqsim_process_safety_design.ipynb', 'process safety')} |",
        f"| **Interested in refining** | {link('refining/01_introduction_to_refining.ipynb', 'Introduction to refining')} | {link('refining/02_crude_distillation_column.ipynb', 'Crude distillation')} → {link('refining/04_product_quality_and_blending.ipynb', 'blending')} |",
        f"| **A field development engineer** | {link('fielddevelopment/npv.ipynb', 'Gas tie-back NPV')} | {link('well/wellcalcs.ipynb', 'Wells')} → {link('fielddevelopment/rich_gas_field_power_from_shore.ipynb', 'a full field study')} |",
        f"| **Working with CO₂ storage** | {link('process/co2_chain_from_compression_to_pipeline.ipynb', 'CO₂ compression and pipeline')} | {link('reservoir/co2_injection_and_storage_neqsim_opm_flow.ipynb', 'CO₂ injection and storage with OPM Flow')} |",
    ])
    source = EXAMPLE
    cells = [
        md("title", badge(START) + "\n\n# NeqSim in Colab\n\n"
           "**Learn energy, oil and gas with Python.** Calculate fluids, equipment and whole processes "
           "in your browser, with nothing to install on your computer.\n\n"
           f"Looking for something specific? The [full catalog]({colab(FULL, BRANCH)}) lists every notebook "
           "with a detailed description and suggested learning paths."),
        md("readers", "## Start here\n\n" + readers),
        md("chain", "## Browse by topic\n\nFrom reservoir to market. Click a card.\n\n"
           + grid(cards, 5)),
        md("best", "## Good first notebooks\n\n" + grid(best, 3)),
        md("try", "## Try it now\n\nPress ▶ on the cell below. The first run installs NeqSim. Double-click the cell to see the code."),
        {"cell_type": "code", "id": "example", "metadata": {"cellView": "form"}, "execution_count": None,
         "outputs": [], "source": source.splitlines(True)},
        md("more", "## More\n\n"
           f"[Full catalog]({colab(FULL, BRANCH)}) · [NeqSim home page](https://equinor.github.io/neqsimhome/) · "
           f"[Ask a question](https://github.com/{REPO}/discussions) · "
           f"[Report a problem](https://github.com/{REPO}/issues) · "
           f"[Contribute a notebook]({colab('template.ipynb')})"),
    ]
    write(START, cells, "NeqSim in Colab")


def cell_text(text):
    return text.replace("|", "\\|")


def catalog_page(index):
    name, title, parts, _ = CARDS[index]
    mark = {"Beginner": "🟢 Beginner", "Intermediate": "🟡 Intermediate",
            "Advanced": "🔴 Advanced", "": "🔗 Resource"}

    def other(card):
        return colab(page(card[0], card[2]), BRANCH)

    navigation = [f"[⌂ Start page]({colab(START, BRANCH)})"]
    if index:
        navigation.insert(0, f"[← {CARDS[index - 1][1]}]({other(CARDS[index - 1])})")
    if index + 1 < len(CARDS):
        navigation.append(f"[{CARDS[index + 1][1]} →]({other(CARDS[index + 1])})")
    navigation = " · ".join(navigation)
    path = page(name, parts)
    cells = [md("title", badge(path)
                + f'\n\n<img src="{RAW}/card_{name}.png" width="260" alt="{title}">\n\n'
                f"# {title}\n\n{navigation}\n\n"
                "🟢 Beginner · 🟡 assumes you can already make and flash a fluid · "
                "🔴 combines many tools or goes deep · 🔗 outside this repository. "
                "The levels are a first proposal.")]
    for part in parts:
        data = json.loads((Path(__file__).parent / f"part{part}.json").read_text(encoding="utf-8"))
        cells.append(md(f"part{part}", f"# Part {part} · {PART_TITLES[part]}"))
        for number, section in enumerate(data["sections"], 1):
            rows = ["| Level | Notebook | What you learn |", "|:---|:---|:---|"]
            for level, target, item, summary in section["items"]:
                rows.append(f"| {mark[level]} | [{cell_text(item)}]({notebook_link(target)}) "
                            f"| {cell_text(summary)} |")
            intro = section["intro"] + "\n\n" if section["intro"] else ""
            cells.append(md(f"part{part}-section{number}",
                            f"## {section['title']}\n\n{intro}" + "\n".join(rows)))
    if 14 in parts:
        cells.append(md("planned", "## Planned topics\n\nNo notebook yet. Contributions are welcome.\n\n"
                        + "\n".join(f"* {topic}" for topic in PLANNED)))
    cells.append(md("foot", navigation))
    write(path, cells, title)


def write(name, cells, title):
    path = NB / name
    path.parent.mkdir(exist_ok=True)
    if path.is_file():
        old = {c["id"]: c for c in json.loads(path.read_text(encoding="utf-8"))["cells"] if "id" in c}
        for cell in cells:
            previous = old.get(cell["id"])
            if cell["cell_type"] == "code" and previous and "".join(previous["source"]) == "".join(cell["source"]):
                cell["outputs"] = previous["outputs"]
                cell["execution_count"] = previous["execution_count"]
    notebook = {"cells": cells, "nbformat": 4, "nbformat_minor": 5, "metadata": {
        "colab": {"name": title},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"}}}
    path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pages-only", action="store_true",
                        help="rebuild the start and topic pages using existing PNGs")
    args = parser.parse_args(argv)
    if args.pages_only:
        images = [f"card_{name}.png" for name, *_ in CARDS]
        images += [f"thumb_{name}.png" for name, *_ in BEST]
        missing = [name for name in images if not (FIG / name).is_file()]
        if missing:
            parser.error(f"missing front-page images: {', '.join(missing)}. "
                         "Run without --pages-only to regenerate them.")
    else:
        FIG.mkdir(parents=True, exist_ok=True)
        for name, title, parts, colour in CARDS:
            draw_card(name, title, subtitle(parts), colour)
        for name, path, index, _, _ in BEST:
            thumbnail(name, path, index)
    start_page()
    for index in range(len(CARDS)):
        catalog_page(index)


if __name__ == "__main__":
    main()
