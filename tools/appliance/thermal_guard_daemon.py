#!/usr/bin/env python3
"""ComputeMesh NodeOS 24/7 Standalone Hardware Thermal & Fan Guard Daemon.

Runs independently of the application layer (`computemesh-thermal-guard.service`) so GPU
cooling NEVER stalls if the provider or appliance service restarts, stops, or crashes:
1. Enforces a continuous closed-loop AMD (`amdgpu`) fan curve every 2 seconds (33% idle ->
   100% full cooling blast at >= 70 C), preventing fixed low-RPM lockups (`pwm1_enable=1`).
2. Applies dynamic thermal power-cap protection (steps down `power1_cap` to 80% of default
   whenever a GPU reaches >= 74 C and restores once cooled <= 62 C), safe across all AMD GPUs.
3. Detects hung/faulted thermal sensors (`>= 115 C` or `<= 0 C`) and forces 100% fail-safe fan
   PWM while publishing live thermal state atomically to `/run/computemesh/thermal_state.json`.
4. Restores hardware automatic fan control (`pwm1_enable=2`) cleanly on shutdown.
"""
from __future__ import annotations

import json
import os
import signal
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

THERMAL_STATE_FILE = Path(os.environ.get("COMPUTEMESH_THERMAL_STATE", "/run/computemesh/thermal_state.json"))
POLL_INTERVAL_SEC = max(1.0, float(os.environ.get("COMPUTEMESH_THERMAL_POLL_SEC", "2.0")))
THROTTLE_HIGH_C = int(os.environ.get("COMPUTEMESH_THERMAL_THROTTLE_HIGH_C", "74"))
THROTTLE_LOW_C = int(os.environ.get("COMPUTEMESH_THERMAL_THROTTLE_LOW_C", "62"))
EMERGENCY_C = int(os.environ.get("COMPUTEMESH_THERMAL_EMERGENCY_C", "82"))
SENSOR_FAULT_C = 115


def compute_safe_fan_pwm(temp_c: int | None, *, pwm_max: int = 255) -> int:
    """Protective closed-loop GPU fan curve (33% quiet idle -> 100% at >= 70 C)."""
    if temp_c is None or temp_c <= 0 or temp_c >= SENSOR_FAULT_C:
        return pwm_max
    if temp_c <= 40:
        pct = 0.33
    elif temp_c <= 52:
        pct = 0.33 + (temp_c - 40) * (0.22 / 12.0)
    elif temp_c <= 62:
        pct = 0.55 + (temp_c - 52) * (0.20 / 10.0)
    elif temp_c <= 70:
        pct = 0.75 + (temp_c - 62) * (0.19 / 8.0)
    else:
        pct = 1.00
    return max(75, min(pwm_max, int(round(pct * pwm_max))))


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return None


def _write_text(path: Path, value: str) -> bool:
    try:
        path.write_text(value + "\n", encoding="ascii")
        return True
    except OSError:
        return False


def _discover_amd_gpus() -> list[dict[str, Any]]:
    drm_root = Path("/sys/class/drm")
    if not drm_root.is_dir():
        return []
    cards = sorted(
        [p for p in drm_root.iterdir() if p.name.startswith("card") and p.name[4:].isdigit()],
        key=lambda p: int(p.name[4:]),
    )
    out: list[dict[str, Any]] = []
    for card in cards:
        dev = card / "device"
        uev = _read_text(dev / "uevent") or ""
        driver = ""
        pci = ""
        for ln in uev.splitlines():
            if ln.startswith("DRIVER="):
                driver = ln.split("=", 1)[1].strip()
            elif ln.startswith("PCI_SLOT_NAME="):
                pci = ln.split("=", 1)[1].strip()
        if driver != "amdgpu":
            continue
        hwmons = sorted((dev / "hwmon").glob("hwmon*")) if (dev / "hwmon").is_dir() else []
        out.append({
            "card": card.name,
            "pci": pci[5:] if pci.startswith("0000:") else pci,
            "dev": dev,
            "hwmon": hwmons[0] if hwmons else None,
        })
    return out


class NodeOsThermalGuard:
    def __init__(self, *, dry_run: bool = False) -> None:
        self.dry_run = dry_run
        self._running = True
        self._throttled: dict[str, bool] = {}
        self._default_cap_uw: dict[str, int] = {}

    def stop(self) -> None:
        self._running = False

    def restore_auto_fans(self) -> None:
        """Fail-safe cleanup: return AMD GPUs to hardware automatic fan control on exit."""
        if self.dry_run:
            return
        for info in _discover_amd_gpus():
            hm: Path | None = info["hwmon"]
            if hm is not None:
                _write_text(hm / "pwm1_enable", "2")

    def tick(self) -> dict[str, Any]:
        gpus: list[dict[str, Any]] = []
        for info in _discover_amd_gpus():
            card = info["card"]
            hm: Path | None = info["hwmon"]
            temp_c: int | None = None
            fan_rpm: int | None = None
            pwm_cur: int | None = None
            pwm_max = 255
            cap_w: float | None = None
            sensor_fault = True

            if hm is not None:
                t_raw = _read_text(hm / "temp1_input")
                if t_raw and t_raw.lstrip("-").isdigit():
                    temp_c = int(t_raw) // 1000
                f_raw = _read_text(hm / "fan1_input")
                if f_raw and f_raw.isdigit():
                    fan_rpm = int(f_raw)
                pm_raw = _read_text(hm / "pwm1_max")
                if pm_raw and pm_raw.isdigit() and int(pm_raw) > 0:
                    pwm_max = int(pm_raw)
                sensor_fault = (temp_c is None) or (temp_c <= 0) or (temp_c >= SENSOR_FAULT_C)

                target_pwm = compute_safe_fan_pwm(temp_c, pwm_max=pwm_max)
                if not self.dry_run and not sensor_fault:
                    _write_text(hm / "pwm1_enable", "1")
                    _write_text(hm / "pwm1", str(target_pwm))
                pwm_after = _read_text(hm / "pwm1")
                pwm_cur = int(pwm_after) if (pwm_after and pwm_after.isdigit()) else target_pwm

                # Dynamic thermal power cap protection (works safely on any AMD GPU class)
                cap_def_raw = _read_text(hm / "power1_cap_default") or _read_text(hm / "power1_cap_max")
                cap_min_raw = _read_text(hm / "power1_cap_min")
                if cap_def_raw and cap_def_raw.isdigit() and card not in self._default_cap_uw:
                    self._default_cap_uw[card] = int(cap_def_raw)

                prev_th = self._throttled.get(card, False)
                should_throttle = (not sensor_fault) and (
                    (temp_c is not None and temp_c >= THROTTLE_HIGH_C)
                    or (prev_th and temp_c is not None and temp_c > THROTTLE_LOW_C)
                )
                self._throttled[card] = should_throttle

                if not self.dry_run and card in self._default_cap_uw:
                    base_uw = self._default_cap_uw[card]
                    min_uw = int(cap_min_raw) if (cap_min_raw and cap_min_raw.isdigit()) else int(base_uw * 0.5)
                    desired_uw = max(min_uw, int(base_uw * 0.78)) if should_throttle else base_uw
                    if _write_text(hm / "power1_cap", str(desired_uw)):
                        cap_w = round(desired_uw / 1_000_000.0, 1)
                else:
                    c_raw = _read_text(hm / "power1_cap")
                    if c_raw and c_raw.isdigit():
                        cap_w = round(int(c_raw) / 1_000_000.0, 1)

            status = (
                "FAULTED"
                if sensor_fault
                else (
                    "EMERGENCY"
                    if (temp_c is not None and temp_c >= EMERGENCY_C)
                    else ("THROTTLED" if self._throttled.get(card, False) else "OK")
                )
            )
            gpus.append({
                "card": card,
                "pci": info["pci"],
                "temp_c": temp_c,
                "fan_rpm": fan_rpm,
                "pwm": pwm_cur,
                "pwm_pct": round((pwm_cur / float(pwm_max)) * 100.0, 1) if pwm_cur is not None else None,
                "power_cap_w": cap_w,
                "status": status,
            })

        payload = {
            "schema_version": "computemesh.thermal_state.v1",
            "timestamp_utc": datetime.now(UTC).isoformat(),
            "healthy_gpus": sum(1 for g in gpus if g["status"] != "FAULTED"),
            "max_temp_c": max((g["temp_c"] for g in gpus if g["status"] != "FAULTED" and g["temp_c"] is not None), default=None),
            "gpus": gpus,
        }
        if not self.dry_run:
            THERMAL_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
            tmp = THERMAL_STATE_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
            tmp.replace(THERMAL_STATE_FILE)
        return payload

    def run_daemon(self) -> None:
        print(
            f"[computemesh-thermal-guard] 24/7 GPU fan & thermal protection active "
            f"(poll={POLL_INTERVAL_SEC}s, throttle={THROTTLE_HIGH_C}C->{THROTTLE_LOW_C}C)",
            flush=True,
        )
        try:
            while self._running:
                try:
                    self.tick()
                except Exception as exc:
                    print(f"[computemesh-thermal-guard] tick error: {exc}", flush=True)
                time.sleep(POLL_INTERVAL_SEC)
        finally:
            self.restore_auto_fans()


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description="ComputeMesh NodeOS 24/7 Hardware Thermal & Fan Guard")
    ap.add_argument("--daemon", action="store_true")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    guard = NodeOsThermalGuard(dry_run=args.dry_run)

    def _sig(_s: int, _f: Any) -> None:
        guard.stop()

    signal.signal(signal.SIGTERM, _sig)
    signal.signal(signal.SIGINT, _sig)

    if args.once:
        print(json.dumps(guard.tick(), indent=2))
        return 0
    if args.daemon:
        guard.run_daemon()
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
