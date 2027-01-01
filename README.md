# NeqSim in Colab

**Learn energy, oil and gas with Python.** More than 400 notebooks that calculate fluids, equipment and whole processes with [NeqSim](https://equinor.github.io/neqsimhome/), the open-source library for thermodynamics and process simulation. They run in your browser, with nothing to install.

[![Open the start page in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/examples_of_NeqSim_in_Colab.ipynb) **← start here**

| I am… | Start with |
|:---|:---|
| New to NeqSim | [How to use NeqSim](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/howtouseneqsim.ipynb) |
| A student | [The value chain](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/valuechain/complete_oil_and_gas_value_chain_with_neqsim.ipynb) |
| A process engineer | [Build a process model](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/process/comparesimulations.ipynb) |
| Interested in refining | [Introduction to refining](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/refining/01_introduction_to_refining.ipynb) |
| A field development engineer | [Gas tie-back NPV](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/fielddevelopment/npv.ipynb) |

## Browse by topic

| [<img src="figures/front_page/card_basics.png" width="160" alt="Getting started">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part1_getting_started.ipynb) | [<img src="figures/front_page/card_thermo.png" width="160" alt="Thermodynamics">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part2_thermo.ipynb) | [<img src="figures/front_page/card_flow.png" width="160" alt="Flow & heat">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part3_flow.ipynb) | [<img src="figures/front_page/card_reservoir.png" width="160" alt="Reservoir">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part4_reservoir.ipynb) | [<img src="figures/front_page/card_wells.png" width="160" alt="Wells & subsea">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part5_wells.ipynb) |
|:---:|:---:|:---:|:---:|:---:|
| [<img src="figures/front_page/card_equipment.png" width="160" alt="Equipment">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part6_equipment.ipynb) | [<img src="figures/front_page/card_process.png" width="160" alt="Processing">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part7_process.ipynb) | [<img src="figures/front_page/card_refining.png" width="160" alt="Oil refining">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part15_refining.ipynb) | [<img src="figures/front_page/card_dynamics.png" width="160" alt="Dynamics & control">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part8_dynamics.ipynb) | [<img src="figures/front_page/card_transport.png" width="160" alt="Transport & sales">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part9_transport.ipynb) |
| [<img src="figures/front_page/card_safety.png" width="160" alt="Safety">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part10_safety.ipynb) | [<img src="figures/front_page/card_energy.png" width="160" alt="Energy transition">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part11_energy.ipynb) | [<img src="figures/front_page/card_digital.png" width="160" alt="Digital twins & AI">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part12_digital.ipynb) | [<img src="figures/front_page/card_field.png" width="160" alt="Field development">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part13_field.ipynb) | [<img src="figures/front_page/card_exercises.png" width="160" alt="Exercises">](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/catalog/part14_exercises.ipynb) |

See also the [full catalog](https://colab.research.google.com/github/EvenSol/NeqSim-Colab/blob/master/notebooks/full_catalog.ipynb) with detailed descriptions and learning paths, and the [featured notebooks](docs/featured_notebooks.md).

## Advanced notebooks

Some advanced notebooks use JPype directly and build the current [`equinor/neqsim`](https://github.com/equinor/neqsim) `master`. They record the commit and SHA-256 of that build and check that the Java classes come from it before they calculate.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and start from the [notebook template](notebooks/template.ipynb). To list a new notebook, add one line to the right `scripts/front_page/part*.json`, run `python scripts/front_page/build.py --pages-only`, and add it to the [full catalog](notebooks/full_catalog.ipynb). This mode uses the checked-in PNGs and only needs Python’s standard library. To regenerate cards or thumbnails after changing their inputs, run `python scripts/front_page/build.py` with Matplotlib and Pillow installed.

Notebook integrity is checked with `python scripts/check_notebook.py --all`. New main-source notebooks must also pass `python scripts/check_notebook.py PATH --require-main-source` after clean execution.

## NeqSim plugin

[The coverage list](docs/neqsim_plugin/coverage.md) shows which calculation types have been tested with the NeqSim plugin. Checked examples for plugin users belong in [equinor/neqsim-plugins](https://github.com/equinor/neqsim-plugins).
