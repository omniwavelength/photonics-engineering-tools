"""Zero-dependency photonics engineering calculations for laser & fiber-optic systems.

Web calculators: https://omniwavelength.com/en/tools
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass

SPEED_OF_LIGHT_M_S = 299_792_458.0


@dataclass(frozen=True)
class PulsedMetrics:
    pulse_energy_j: float
    peak_power_w: float
    duty_cycle: float


@dataclass(frozen=True)
class LinewidthMetrics:
    linewidth_hz: float
    linewidth_nm: float
    coherence_length_m: float


@dataclass(frozen=True)
class LinkBudgetResult:
    launch_dbm: float
    launch_mw: float
    total_loss_db: float
    received_dbm: float
    received_mw: float


def pulsed_laser_metrics(
    avg_power_w: float,
    rep_rate_hz: float,
    pulse_width_s: float,
) -> PulsedMetrics:
    """Compute pulse energy, rectangular-pulse peak power, and duty cycle."""
    if avg_power_w < 0:
        raise ValueError("avg_power_w must be non-negative")
    if rep_rate_hz <= 0:
        raise ValueError("rep_rate_hz must be positive")
    if pulse_width_s <= 0:
        raise ValueError("pulse_width_s must be positive")
    duty = rep_rate_hz * pulse_width_s
    if duty > 1.0:
        raise ValueError("rep_rate_hz * pulse_width_s cannot exceed 1.0 (CW limit)")

    energy_j = avg_power_w / rep_rate_hz
    peak_w = energy_j / pulse_width_s
    return PulsedMetrics(pulse_energy_j=energy_j, peak_power_w=peak_w, duty_cycle=duty)


def linewidth_hz_to_nm(linewidth_hz: float, wavelength_nm: float) -> float:
    """Convert frequency linewidth (Hz) to wavelength bandwidth (nm) around wavelength_nm."""
    if linewidth_hz < 0:
        raise ValueError("linewidth_hz must be non-negative")
    if wavelength_nm <= 0:
        raise ValueError("wavelength_nm must be positive")
    lam_m = wavelength_nm * 1e-9
    dlam_m = (lam_m * lam_m / SPEED_OF_LIGHT_M_S) * linewidth_hz
    return dlam_m * 1e9


def linewidth_nm_to_hz(linewidth_nm: float, wavelength_nm: float) -> float:
    """Convert wavelength bandwidth (nm) to frequency linewidth (Hz) around wavelength_nm."""
    if linewidth_nm < 0:
        raise ValueError("linewidth_nm must be non-negative")
    if wavelength_nm <= 0:
        raise ValueError("wavelength_nm must be positive")
    lam_m = wavelength_nm * 1e-9
    dlam_m = linewidth_nm * 1e-9
    return (SPEED_OF_LIGHT_M_S / (lam_m * lam_m)) * dlam_m


def coherence_length_m(
    linewidth_hz: float,
    lineshape: str = "lorentzian",
    refractive_index: float = 1.0,
) -> float:
    """Compute optical coherence length in meters for Lorentzian or Gaussian spectra."""
    if linewidth_hz <= 0:
        raise ValueError("linewidth_hz must be positive")
    if refractive_index <= 0:
        raise ValueError("refractive_index must be positive")

    shape = lineshape.strip().lower()
    if shape == "lorentzian":
        return SPEED_OF_LIGHT_M_S / (math.pi * refractive_index * linewidth_hz)
    if shape == "gaussian":
        factor = math.sqrt((2.0 * math.log(2.0)) / math.pi)
        return factor * SPEED_OF_LIGHT_M_S / (refractive_index * linewidth_hz)
    raise ValueError("lineshape must be 'lorentzian' or 'gaussian'")


def dbm_to_mw(dbm: float) -> float:
    """Convert optical power in dBm to milliwatts (mW)."""
    return 10.0 ** (dbm / 10.0)


def mw_to_dbm(mw: float) -> float:
    """Convert optical power in milliwatts (mW) to dBm."""
    if mw <= 0:
        raise ValueError("mw must be positive")
    return 10.0 * math.log10(mw)


def fiber_link_budget(
    launch_dbm: float,
    fiber_km: float,
    atten_db_per_km: float,
    connector_pairs: int = 2,
    connector_loss_db: float = 0.3,
    splices: int = 0,
    splice_loss_db: float = 0.1,
    margin_db: float = 3.0,
) -> LinkBudgetResult:
    """Calculate received optical power after fiber attenuation, connectors, splices, and margin."""
    if fiber_km < 0 or atten_db_per_km < 0:
        raise ValueError("fiber_km and atten_db_per_km must be non-negative")
    if connector_pairs < 0 or splices < 0:
        raise ValueError("connector_pairs and splices must be non-negative")

    total_loss = (
        fiber_km * atten_db_per_km
        + connector_pairs * connector_loss_db
        + splices * splice_loss_db
        + margin_db
    )
    rx_dbm = launch_dbm - total_loss
    return LinkBudgetResult(
        launch_dbm=launch_dbm,
        launch_mw=dbm_to_mw(launch_dbm),
        total_loss_db=total_loss,
        received_dbm=rx_dbm,
        received_mw=dbm_to_mw(rx_dbm),
    )


def _build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Omni Wavelength Photonics Engineering Calculators")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pulse = sub.add_parser("pulse", help="Pulsed laser peak power and pulse energy")
    p_pulse.add_argument("--avg-mw", type=float, required=True, help="Average output power (mW)")
    p_pulse.add_argument("--prf-khz", type=float, required=True, help="Repetition rate (kHz)")
    p_pulse.add_argument("--pulse-ns", type=float, required=True, help="Pulse duration (ns)")

    p_lw = sub.add_parser("linewidth", help="Linewidth conversion and coherence length")
    p_lw.add_argument("--linewidth-khz", type=float, required=True, help="Spectral linewidth (kHz)")
    p_lw.add_argument("--wavelength-nm", type=float, default=1550.0, help="Center wavelength (nm)")
    p_lw.add_argument("--lineshape", choices=["lorentzian", "gaussian"], default="lorentzian")
    p_lw.add_argument("--index", type=float, default=1.0, help="Medium refractive index (1.0=air, ~1.468=SMF)")

    p_bgt = sub.add_parser("budget", help="Fiber link dBm/mW power budget")
    p_bgt.add_argument("--launch-dbm", type=float, required=True, help="Launch power (dBm)")
    p_bgt.add_argument("--km", type=float, required=True, help="Fiber length (km)")
    p_bgt.add_argument("--atten-db-km", type=float, default=0.20, help="Fiber attenuation (dB/km)")
    p_bgt.add_argument("--connectors", type=int, default=2, help="Number of mated connector pairs")
    p_bgt.add_argument("--connector-loss", type=float, default=0.3, help="Loss per connector pair (dB)")
    p_bgt.add_argument("--splices", type=int, default=0, help="Number of fusion splices")
    p_bgt.add_argument("--splice-loss", type=float, default=0.1, help="Loss per splice (dB)")
    p_bgt.add_argument("--margin", type=float, default=3.0, help="System design margin (dB)")
    return parser


def main() -> None:
    args = _build_cli().parse_args()
    if args.cmd == "pulse":
        m = pulsed_laser_metrics(args.avg_mw * 1e-3, args.prf_khz * 1e3, args.pulse_ns * 1e-9)
        print(f"Pulse Energy : {m.pulse_energy_j * 1e6:.4f} uJ")
        print(f"Peak Power   : {m.peak_power_w:.4f} W")
        print(f"Duty Cycle   : {m.duty_cycle * 100:.6f} %")
    elif args.cmd == "linewidth":
        lw_hz = args.linewidth_khz * 1e3
        dlam_pm = linewidth_hz_to_nm(lw_hz, args.wavelength_nm) * 1e3
        lc = coherence_length_m(lw_hz, args.lineshape, args.index)
        print(f"Linewidth (pm)    : {dlam_pm:.6e} pm")
        print(f"Coherence Length  : {lc:.2f} m ({lc / 1000.0:.4f} km)")
    elif args.cmd == "budget":
        res = fiber_link_budget(
            args.launch_dbm,
            args.km,
            args.atten_db_km,
            args.connectors,
            args.connector_loss,
            args.splices,
            args.splice_loss,
            args.margin,
        )
        print(f"Launch Power   : {res.launch_dbm:.2f} dBm ({res.launch_mw:.4f} mW)")
        print(f"Total Loss     : {res.total_loss_db:.2f} dB")
        print(f"Received Power : {res.received_dbm:.2f} dBm ({res.received_mw:.6f} mW)")


if __name__ == "__main__":
    main()
