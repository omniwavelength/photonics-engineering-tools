"""Generic RS232 / SCPI laser controller template with safe soft-ramping & dry-run mode.

Adapt command strings to your specific unit's RS232 interface specification sheet.
See: https://omniwavelength.com/en/oem-odm
"""

from __future__ import annotations

import argparse
import time
from typing import Protocol


class SerialLike(Protocol):
    def write(self, data: bytes) -> int: ...
    def readline(self) -> bytes: ...
    def close(self) -> None: ...


class MockLaserTransport:
    """In-memory mock transport so the control flow can be tested without hardware."""

    def __init__(self) -> None:
        self._power_mw = 0.0
        self._emission = False
        self._last_resp = b"OK\n"

    def write(self, data: bytes) -> int:
        cmd = data.decode("ascii", errors="ignore").strip()
        if cmd == "*IDN?":
            self._last_resp = b"OMNI_WAVELENGTH,OEM_FIBER_LASER,SN-DEMO,FW1.0\n"
        elif cmd == "STAT:TEMP?":
            self._last_resp = b"25.0\n"
        elif cmd == "LAS:OUT 1":
            self._emission = True
            self._last_resp = b"OK\n"
        elif cmd == "LAS:OUT 0":
            self._emission = False
            self._power_mw = 0.0
            self._last_resp = b"OK\n"
        elif cmd.startswith("LAS:POW "):
            self._power_mw = float(cmd.split()[1])
            self._last_resp = b"OK\n"
        elif cmd == "LAS:POW?":
            self._last_resp = f"{self._power_mw:.2f}\n".encode("ascii")
        else:
            self._last_resp = b"OK\n"
        return len(data)

    def readline(self) -> bytes:
        return self._last_resp

    def close(self) -> None:
        pass


class LaserController:
    def __init__(self, transport: SerialLike, line_ending: str = "\r\n") -> None:
        self.transport = transport
        self.line_ending = line_ending

    def query(self, command: str) -> str:
        self.transport.write((command + self.line_ending).encode("ascii"))
        return self.transport.readline().decode("ascii", errors="ignore").strip()

    def ramp_power(self, target_mw: float, step_mw: float = 10.0, delay_s: float = 0.1) -> None:
        if target_mw < 0 or step_mw <= 0:
            raise ValueError("target_mw must be >= 0 and step_mw > 0")
        current = 0.0
        while current < target_mw:
            current = min(current + step_mw, target_mw)
            resp = self.query(f"LAS:POW {current:.2f}")
            print(f"[RAMP] Set {current:.2f} mW -> {resp}")
            time.sleep(delay_s)

    def safe_shutdown(self) -> None:
        self.query("LAS:POW 0.00")
        resp = self.query("LAS:OUT 0")
        print(f"[SHUTDOWN] Emission disabled -> {resp}")


def open_transport(port: str, baudrate: int, dry_run: bool) -> SerialLike:
    if dry_run:
        return MockLaserTransport()
    try:
        import serial  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Install pyserial (`pip install pyserial`) or pass --dry-run") from exc
    return serial.Serial(port=port, baudrate=baudrate, timeout=1.0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Safe RS232/SCPI laser control sequence example")
    parser.add_argument("--port", default="/dev/ttyUSB0", help="Serial port device path")
    parser.add_argument("--baud", type=int, default=115200, help="RS232 baud rate")
    parser.add_argument("--target-mw", type=float, default=50.0, help="Target optical power (mW)")
    parser.add_argument("--dry-run", action="store_true", help="Run against in-memory mock laser")
    args = parser.parse_args()

    transport = open_transport(args.port, args.baud, args.dry_run)
    ctrl = LaserController(transport)
    try:
        print("[IDN]", ctrl.query("*IDN?"))
        print("[TEMP C]", ctrl.query("STAT:TEMP?"))
        print("[ENABLE]", ctrl.query("LAS:OUT 1"))
        ctrl.ramp_power(args.target_mw, step_mw=10.0, delay_s=0.05)
        print("[ACTUAL mW]", ctrl.query("LAS:POW?"))
    finally:
        ctrl.safe_shutdown()
        transport.close()


if __name__ == "__main__":
    main()
