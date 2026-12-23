import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from voltage_drop import calc, main


class TestCalc(unittest.TestCase):
    def test_known_values(self):
        # 单程 30m、1.5mm²、2A：R = 2×0.0175×30/1.5 = 0.7Ω，压降 1.4V
        result = calc(length=30, area=1.5, current=2)
        self.assertAlmostEqual(result["resistance"], 0.7)
        self.assertAlmostEqual(result["drop_v"], 1.4)
        self.assertAlmostEqual(result["drop_pct"], 1.4 / 24 * 100)
        self.assertFalse(result["ok"])  # 5.83% > 5%

    def test_end_voltage_and_ok(self):
        # 单程 10m、1.5mm²、2A：压降约 0.467V，末端约 23.533V，在 5% 内
        result = calc(length=10, area=1.5, current=2)
        self.assertAlmostEqual(result["end_v"], 24 - 2 * (2 * 0.0175 * 10 / 1.5))
        self.assertAlmostEqual(result["end_v"], 23.533, places=3)
        self.assertTrue(result["ok"])

    def test_custom_voltage_and_limit(self):
        result = calc(length=30, area=1.5, current=2, voltage=48, limit=3)
        self.assertAlmostEqual(result["drop_pct"], 1.4 / 48 * 100)
        self.assertAlmostEqual(result["end_v"], 46.6)
        self.assertTrue(result["ok"])

    def test_invalid_params_raise(self):
        for kwargs in (
            {"length": 0, "area": 1.5, "current": 2},
            {"length": 30, "area": -1.5, "current": 2},
            {"length": 30, "area": 1.5, "current": 0},
            {"length": 30, "area": 1.5, "current": 2, "voltage": 0},
            {"length": 30, "area": 1.5, "current": 2, "limit": -5},
        ):
            with self.assertRaises(ValueError):
                calc(**kwargs)

    def test_main_invalid_returns_nonzero(self):
        code = main(["--length", "0", "--area", "1.5", "--current", "2"])
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
