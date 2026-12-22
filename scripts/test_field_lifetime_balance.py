"""Check the field notebook's retry diagnostics without running the 25-year study."""

import ast
import json
import unittest
from pathlib import Path
from unittest.mock import Mock

NOTEBOOK = (
    Path(__file__).resolve().parents[1]
    / "notebooks/production/production_optimization_field_lifetime.ipynb"
)


def diagnostic_nodes():
    """Select just the measurement function and the finding that uses it."""
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] != "code" or "REJECTED_ATTEMPTS" not in source:
            continue
        for node in ast.parse(source).body:
            if isinstance(node, ast.FunctionDef) and node.name == "missing_discharges":
                yield node
            if isinstance(node, ast.If) and isinstance(node.test, ast.Name):
                if node.test.id == "REJECTED_ATTEMPTS":
                    yield node


def stream(rate):
    result = Mock()
    result.getFlowRate.return_value = rate
    return result


def equipment(name, inlet, outlet):
    unit = Mock()
    unit.getName.return_value = name
    unit.isActive.return_value = False
    unit.getInletStream.return_value = stream(inlet)
    unit.getOutletStream.return_value = stream(outlet)
    return unit


class FieldLifetimeBalanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        module = ast.Module(body=list(diagnostic_nodes()), type_ignores=[])
        cls.code = compile(module, str(NOTEBOOK), "exec")
        context = {"REJECTED_ATTEMPTS": []}
        exec(cls.code, context)
        cls.snapshot = staticmethod(context["missing_discharges"])

    def setUp(self):
        self.scrubber = equipment("LP scrubber", 0, 0)
        self.scrubber.getInletStreams.return_value = [stream(0)]
        self.scrubber.getGasOutStream.return_value = stream(0)
        self.scrubber.getLiquidOutStream.return_value = stream(0)
        self.model = {
            "pumps": [],
            "coolers": [],
            "lp_heater": equipment("heater", 200, 200),
            "compressors": [equipment("compressor", 0, 0)],
            "scrubbers": [self.scrubber],
        }

    def test_retry_cannot_overwrite_failed_pump_readings(self):
        pump = equipment("produced water pump", 24686.376, 1e-24)
        self.model["pumps"].append(pump)
        before = self.snapshot(self.model)
        pump.getOutletStream.return_value = stream(24686.376)
        pump.isActive.return_value = True
        self.assertEqual([], self.snapshot(self.model))
        self.assertEqual(
            [
                {
                    "unit": "produced water pump",
                    "active": False,
                    "inlet_kg_h": 24686.376,
                    "outlet_kg_h": 1e-24,
                }
            ],
            before,
        )
        pump.getInletStream().getFlowRate.assert_called_with("kg/hr")
        json.dumps(before, allow_nan=False)

    def test_starved_scrubber_does_not_hide_cooler_loss(self):
        self.model["coolers"].append(equipment("LP gas cooler", 43365.030, 0))
        self.assertEqual(["LP gas cooler"], [r["unit"] for r in self.snapshot(self.model)])

    def test_finding_reports_only_observed_units_or_an_unlocalized_loss(self):
        for names in ([], ["produced water pump"], ["LP gas cooler", "LP compressor"]):
            with self.subTest(names=names):
                finding = Mock()
                attempts = [{"missing_discharges": [{"unit": n} for n in names]}]
                exec(self.code, {"REJECTED_ATTEMPTS": attempts, "finding": finding})
                finding.assert_called_once()
                evidence = finding.call_args.args[2]
                self.assertNotIn("scrubber", evidence.lower())
                for name in names:
                    self.assertIn(name, evidence)
                if not names:
                    self.assertIn("not localized", evidence.lower())

    def test_scrubber_counts_all_inlets_and_both_outlets(self):
        self.scrubber.getInletStreams.return_value = [stream(10), stream(20)]
        self.assertEqual(30, self.snapshot(self.model)[0]["inlet_kg_h"])
        for gas, liquid in [(30, 0), (0, 30), (10, 20)]:
            with self.subTest(gas=gas, liquid=liquid):
                self.scrubber.getGasOutStream.return_value = stream(gas)
                self.scrubber.getLiquidOutStream.return_value = stream(liquid)
                self.assertEqual([], self.snapshot(self.model))

    def test_dry_and_partial_flows_do_not_imply_a_missing_discharge(self):
        self.model["pumps"] = [equipment("dry", 1, 0), equipment("partial", 500, 320)]
        self.assertEqual([], self.snapshot(self.model))


if __name__ == "__main__":
    unittest.main()
