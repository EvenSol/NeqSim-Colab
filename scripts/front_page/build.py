#!/usr/bin/env python3
"""Build the front-page prototype: card images, the start page and one catalog page.

Run from the repository root: python scripts/front_page/build.py
The code cell of the start page keeps its outputs while its source is unchanged.
"""
import base64
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
NB = ROOT / "notebooks"
FIG = ROOT / "figures" / "front_page"
# Change BRANCH to "master" before this is merged.
BRANCH = "claude/dreamy-cori-ngsi95"
REPO = "EvenSol/NeqSim-Colab"
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/figures/front_page"
START = "start_here_prototype.ipynb"
PART1 = "catalog/part1_getting_started_prototype.ipynb"
FULL = "examples_of_NeqSim_in_Colab.ipynb"


def colab(path, branch="master"):
    return f"https://colab.research.google.com/github/{REPO}/blob/{branch}/notebooks/{path}"


# name, title, subtitle, colour
CARDS = [
    ("basics", "Getting started", "Part 1", "#2563eb"),
    ("thermo", "Thermodynamics", "Parts 2-3", "#7c3aed"),
    ("reservoir", "Reservoir", "Part 4", "#92400e"),
    ("wells", "Wells & subsea", "Part 5", "#0f766e"),
    ("equipment", "Equipment", "Part 6", "#c2410c"),
    ("process", "Processing", "Part 7", "#b45309"),
    ("dynamics", "Dynamics & control", "Part 8", "#4f46e5"),
    ("transport", "Transport & sales", "Part 9", "#0369a1"),
    ("safety", "Safety", "Part 10", "#b91c1c"),
    ("energy", "Energy transition", "Part 11", "#15803d"),
    ("digital", "Digital twins & AI", "Part 12", "#0e7490"),
    ("field", "Field development", "Parts 13-14", "#475569"),
]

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
    figures = [
        "".join(o["data"]["image/png"])
        for cell in json.loads((NB / notebook).read_text(encoding="utf-8"))["cells"]
        for o in cell.get("outputs", [])
        if "image/png" in o.get("data", {})
    ]
    return Image.open(io.BytesIO(base64.b64decode(figures[index]))).convert("RGB")


def thumbnail(name, notebook, index):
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


def start_page():
    cards = []
    for name, title, subtitle, _ in CARDS:
        target = colab(PART1, BRANCH) if name == "basics" else colab(FULL)
        cards.append(f"[![{title}, {subtitle}]({RAW}/card_{name}.png)]({target})")
    best = [f"[![{title}]({RAW}/thumb_{name}.png)]({colab(path)})<br>**{title}**<br>{level}"
            for name, path, _, title, level in BEST]

    def link(path, text):
        return f"[{text}]({colab(path)})"

    readers = "\n".join([
        "| I am… | Start with | Then |",
        "|:---|:---|:---|",
        f"| **New to NeqSim** | {link('howtouseneqsim.ipynb', 'How to use NeqSim')} | {link('test/first_test_neqsim.ipynb', 'First steps')} → {link('process/Separators.ipynb', 'a separator')} |",
        f"| **A student** | {link('valuechain/complete_oil_and_gas_value_chain_with_neqsim.ipynb', 'The value chain')} | {link('thermodynamics/LawsOfThermodynamics.ipynb', 'Laws of thermodynamics')} → {link('excercise/calculationofphaseenvelopes.ipynb', 'an exercise')} |",
        f"| **A process engineer** | {link('process/comparesimulations.ipynb', 'Build a process model')} | {link('process/unitOps.ipynb', 'Unit operations')} → {link('process/neqsim_process_safety_design.ipynb', 'process safety')} |",
        f"| **A field development engineer** | {link('fielddevelopment/npv.ipynb', 'Gas tie-back NPV')} | {link('well/wellcalcs.ipynb', 'Wells')} → {link('fielddevelopment/rich_gas_field_power_from_shore.ipynb', 'a full field study')} |",
    ])
    source = EXAMPLE
    cells = [
        md("title", badge(START) + "\n\n# NeqSim in Colab\n\n"
           "**Learn energy, oil and gas with Python.** Calculate fluids, equipment and whole processes "
           "in your browser, with nothing to install on your computer.\n\n"
           "> Prototype of a new front page. The current page is the "
           f"[full catalog]({colab(FULL)})."),
        md("readers", "## Start here\n\n" + readers),
        md("chain", "## Browse by topic\n\nFrom reservoir to market. Click a card. In this prototype only "
           "**Getting started** has its new page; the other cards open the current catalog.\n\n"
           + grid(cards, 4)),
        md("best", "## Good first notebooks\n\n" + grid(best, 3)),
        md("try", "## Try it now\n\nPress ▶ on the cell below. The first run installs NeqSim. Double-click the cell to see the code."),
        {"cell_type": "code", "id": "example", "metadata": {"cellView": "form"}, "execution_count": None,
         "outputs": [], "source": source.splitlines(True)},
        md("more", "## More\n\n"
           f"[Full catalog]({colab(FULL)}) · [NeqSim home page](https://equinor.github.io/neqsimhome/) · "
           f"[Ask a question](https://github.com/{REPO}/discussions) · "
           f"[Report a problem](https://github.com/{REPO}/issues) · "
           f"[Contribute a notebook]({colab('template.ipynb')})"),
    ]
    write(START, cells, "NeqSim in Colab")


def part_page():
    data = json.loads((Path(__file__).parent / "part1.json").read_text(encoding="utf-8"))
    mark = {"Beginner": "🟢 Beginner", "Intermediate": "🟡 Intermediate", "Advanced": "🔴 Advanced"}
    cells = [md("title", badge(PART1) + f'\n\n<img src="{RAW}/card_basics.png" width="260" alt="Getting started">\n\n'
                "# Part 1 · Getting started\n\n"
                f"[← Start page]({colab(START, BRANCH)})\n\n"
                "Start with the 🟢 notebooks. 🟡 assumes you can already make and flash a fluid; "
                "🔴 combines many tools. The levels are a first proposal.")]
    for number, section in enumerate(data["sections"], 1):
        rows = ["| Level | Notebook | What you learn |", "|:---|:---|:---|"]
        for level, path, title, summary in section["items"]:
            if not (NB / path).is_file():
                raise FileNotFoundError(path)
            rows.append(f"| {mark[level]} | [{title}]({colab(path)}) | {summary} |")
        cells.append(md(f"section{number}", f"## {section['title']}\n\n{section['intro']}\n\n" + "\n".join(rows)))
    write(PART1, cells, "Part 1 - Getting started")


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


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    for card in CARDS:
        draw_card(*card)
    for name, path, index, _, _ in BEST:
        thumbnail(name, path, index)
    start_page()
    part_page()
