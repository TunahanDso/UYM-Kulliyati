"""Ideal interface model; not a target driver or physical acceptance test."""
from math import exp, floor, isclose, log
from pathlib import Path
import csv
import unittest


def adc_code(u, bits=12):
    """Input in ideal LSB units; endpoint codes cannot distinguish clipping."""
    if bits < 1:
        raise ValueError("invalid resolution")
    return min((1 << bits) - 1, max(0, floor(u)))


def settling_lsb(t, tau, bits=12):
    if t < 0 or tau <= 0:
        raise ValueError("invalid timing")
    return (1 << bits) * exp(-t / tau)


def pwm_mean(compare, ticks, vdc):
    if ticks <= 0 or not 0 <= compare <= ticks:
        raise ValueError("invalid compare")
    return vdc * compare / ticks


def quadrature(old, new):
    order = (0, 1, 3, 2)
    delta = (order.index(new) - order.index(old)) % 4
    if delta == 2:
        raise ValueError("ambiguous transition")
    return (0, 1, 0, -1)[delta]


def signed_delta(old, new, bits=16):
    if bits < 2:
        raise ValueError("invalid width")
    modulus = 1 << bits
    if not (0 <= old < modulus and 0 <= new < modulus):
        raise ValueError("invalid count")
    delta = (new - old) % modulus
    if delta == modulus // 2:
        raise ValueError("ambiguous half range")
    return delta if delta < modulus // 2 else delta - modulus


class InterfaceTests(unittest.TestCase):
    def test_adc_edges(self):
        u = [-1, 0, 2047.75, 2048, 2048.25, 4095.75, 4096]
        self.assertEqual([adc_code(x) for x in u],
                         [0, 0, 2047, 2048, 2048, 4095, 4095])
        for k in range(4096):
            self.assertEqual(adc_code(k + 0.5), k)

    def test_settling(self):
        tau = 100e-9
        self.assertTrue(isclose(settling_lsb(tau * log(8192), tau), .5))
        self.assertGreater(settling_lsb(.5e-6, tau), 27)
        self.assertLess(settling_lsb(1e-6, tau), .2)

    def test_pwm(self):
        for ticks in (2100, 4200):
            for c in range(ticks + 1):
                self.assertTrue(isclose(pwm_mean(c, ticks, 48), 48*c/ticks))
            self.assertEqual(pwm_mean(0, ticks, 48), 0)
            self.assertEqual(pwm_mean(ticks, ticks, 48), 48)
        with self.assertRaises(ValueError):
            pwm_mean(4201, 4200, 48)

    def test_quadrature_all_states(self):
        expected = ((0,1,-1,None),(-1,0,None,1),
                    (1,None,0,-1),(None,-1,1,0))
        for a in range(4):
            for b in range(4):
                if expected[a][b] is None:
                    with self.assertRaises(ValueError):
                        quadrature(a,b)
                else:
                    self.assertEqual(quadrature(a,b), expected[a][b])

    def test_modular_delta(self):
        for old in (0, 1, 32768, 65530, 65535):
            for d in range(-32767, 32768):
                self.assertEqual(signed_delta(old, (old+d)%65536), d)
            with self.assertRaises(ValueError):
                signed_delta(old, (old+32768)%65536)

    def test_case(self):
        self.assertTrue(isclose(3.3/4096/.2, .0040283203125))
        self.assertTrue(isclose(48*.6*.4*50e-6/.001, .576))
        self.assertEqual(120*4096, 491520)
        self.assertEqual(50-13, 37)


def generate():
    dest = Path(__file__).resolve().parents[1] / "data"
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "ch09_interfaces.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frequency_hz","compare","ticks","duty",
                    "mean_voltage_v","ripple_a_pp"])
        for freq in (20000, 40000):
            ticks = 84000000 // freq
            for c in range(0, ticks+1, ticks//20):
                duty = c/ticks
                w.writerow([freq,c,ticks,duty,pwm_mean(c,ticks,48),
                            48*duty*(1-duty)/(freq*.001)])


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(InterfaceTests))
    if not result.wasSuccessful():
        raise SystemExit(1)
    generate()
