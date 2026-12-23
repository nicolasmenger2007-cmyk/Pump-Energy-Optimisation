import unittest
from model import compare, friction, pump, system, operating_point


class TestPump(unittest.TestCase):
    def test_laminar(self):
        self.assertAlmostEqual(friction(1000, 0), .064)

    def test_static(self):
        self.assertEqual(system(0, 65, 150, 8), 8)

    def test_duty(self):
        pipe = dict(diameter=65, length=150, lift=8)
        for q in (5, 10, 18, 22):
            s = compare(target=q)['speed']
            self.assertAlmostEqual(operating_point(s, **pipe), q)
            self.assertAlmostEqual(pump(q, s), system(q, **pipe))

    def test_power_balance(self):
        d = compare()
        self.assertAlmostEqual(d['valve_kw'], 998*9.81*.005*29.52/.7/1000)
        self.assertAlmostEqual(d['saving'], d['kwh']*.25)

    def test_infeasible(self):
        with self.assertRaises(ValueError):
            compare(target=40)

    def test_drive_losses(self):
        pipe = dict(diameter=65, length=150, lift=8)
        q = operating_point(1, **pipe)
        self.assertLess(compare(target=q-.01)['saving'], 0)
