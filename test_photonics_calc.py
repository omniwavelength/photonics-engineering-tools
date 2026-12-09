import math
import unittest

from photonics_calc import (
    SPEED_OF_LIGHT_M_S,
    coherence_length_m,
    dbm_to_mw,
    fiber_link_budget,
    linewidth_hz_to_nm,
    linewidth_nm_to_hz,
    mw_to_dbm,
    pulsed_laser_metrics,
)
from scpi_laser_example import LaserController, MockLaserTransport


class TestPhotonicsCalc(unittest.TestCase):
    def test_pulsed_metrics(self) -> None:
        m = pulsed_laser_metrics(avg_power_w=0.1, rep_rate_hz=100_000.0, pulse_width_s=10e-9)
        self.assertAlmostEqual(m.pulse_energy_j, 1e-6, places=12)
        self.assertAlmostEqual(m.peak_power_w, 100.0, places=9)
        self.assertAlmostEqual(m.duty_cycle, 1e-3, places=12)

    def test_linewidth_roundtrip(self) -> None:
        bw_nm = linewidth_hz_to_nm(3_000.0, 1550.0)
        hz_back = linewidth_nm_to_hz(bw_nm, 1550.0)
        self.assertAlmostEqual(hz_back, 3_000.0, places=6)

    def test_coherence_length_lorentzian(self) -> None:
        lc = coherence_length_m(3_000.0, lineshape="lorentzian", refractive_index=1.0)
        expected = SPEED_OF_LIGHT_M_S / (math.pi * 3_000.0)
        self.assertAlmostEqual(lc, expected, places=6)
        self.assertGreater(lc, 31_000.0)

    def test_dbm_mw_and_budget(self) -> None:
        self.assertAlmostEqual(dbm_to_mw(0.0), 1.0)
        self.assertAlmostEqual(dbm_to_mw(10.0), 10.0)
        self.assertAlmostEqual(mw_to_dbm(100.0), 20.0)
        b = fiber_link_budget(launch_dbm=13.0, fiber_km=20.0, atten_db_per_km=0.20, connector_pairs=2, connector_loss_db=0.3, splices=0, margin_db=3.0)
        self.assertAlmostEqual(b.total_loss_db, 7.6, places=9)
        self.assertAlmostEqual(b.received_dbm, 5.4, places=9)

    def test_scpi_mock_sequence(self) -> None:
        ctrl = LaserController(MockLaserTransport())
        self.assertIn("OMNI_WAVELENGTH", ctrl.query("*IDN?"))
        ctrl.query("LAS:OUT 1")
        ctrl.ramp_power(30.0, step_mw=15.0, delay_s=0.0)
        self.assertEqual(ctrl.query("LAS:POW?"), "30.00")
        ctrl.safe_shutdown()
        self.assertEqual(ctrl.query("LAS:POW?"), "0.00")


if __name__ == "__main__":
    unittest.main()
