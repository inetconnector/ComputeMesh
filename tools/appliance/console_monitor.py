"""Small, secret-free tty1 status monitor for the ComputeMesh NodeOS appliance."""
from __future__ import annotations

import argparse
import json
import socket
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


def _unit_state(unit: str) -> str:
    try:
        result = subprocess.run(
            ["systemctl", "is-active", unit],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    return result.stdout.strip() or "unknown"


def _lan_ip() -> str:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(1.0)
        sock.connect(("192.168.1.1", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return "offline"


def _mem_summary() -> str:
    total_mb = avail_mb = 0
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                if line.startswith("MemTotal:"):
                    total_mb = int(parts[1]) // 1024
                elif line.startswith("MemAvailable:"):
                    avail_mb = int(parts[1]) // 1024
    return f"{avail_mb} MiB free / {total_mb} MiB total" if total_mb else "n/a"


def _temps_summary() -> str:
    vals: list[str] = []
    hwmon = Path("/sys/class/hwmon")
    if hwmon.is_dir():
        for tf in sorted(hwmon.glob("hwmon*/temp1_input")):
            try:
                v = int(tf.read_text(encoding="utf-8").strip()) // 1000
                if 5 <= v <= 130:
                    vals.append(f"{v}C")
            except (OSError, ValueError):
                pass
    return ", ".join(vals[:8]) if vals else "n/a"


def _gpu_lines() -> list[str]:
    lines: list[str] = []
    try:
        out = subprocess.run(["lspci", "-nn"], capture_output=True, text=True, timeout=2, check=False).stdout
        idx = 0
        for row in out.splitlines():
            low = row.lower()
            if "vga" in low or "3d controller" in low:
                idx += 1
                desc = row.split(":", 2)[-1].strip()
                lines.append(f"  GPU #{idx} [{row.split()[0]}]: {desc[:64]}")
    except (OSError, subprocess.SubprocessError):
        pass
    return lines or ["  (no PCI GPUs detected)"]


def read_status(url: str = "http://127.0.0.1:8080/api/status") -> dict[str, object]:
    """Read only the loopback status endpoint; never print response secrets."""
    try:
        with urlopen(url, timeout=2) as response:
            payload = json.loads(response.read(128 * 1024).decode("utf-8"))
        if not isinstance(payload, dict):
            return {"state": "invalid"}
        return {
            "state": str(payload.get("status") or payload.get("state") or "unknown"),
            "model": str(payload.get("model") or payload.get("model_id") or "none"),
        }
    except (OSError, URLError, ValueError, UnicodeError):
        return {"state": "unreachable", "model": "unknown"}


def render_status() -> str:
    status = read_status()
    ip = _lan_ip()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    gpus = "\n".join(_gpu_lines())
    return (
        "==============================================================================\n"
        "  ComputeMesh NodeOS  |  ZERO-FREEZE LIVE STATUS CONSOLE\n"
        "==============================================================================\n"
        f"  LAN IP    : {ip}   |   TIME: {now}\n"
        f"  DASHBOARD : http://{ip}:8080/   (Graphical Kiosk on VT7)\n"
        f"  MEMORY    : {_mem_summary()}\n"
        f"  THERMALS  : {_temps_summary()}\n"
        "------------------------------------------------------------------------------\n"
        f"  appliance: {_unit_state('computemesh-appliance.service')}\n"
        f"  provider:  {_unit_state('computemesh-node.service')}\n"
        f"  kiosk:     {_unit_state('computemesh-kiosk.service')}\n"
        f"  inference: {status.get('state', 'unknown')}\n"
        f"  model:     {status.get('model', 'unknown')}\n"
        "------------------------------------------------------------------------------\n"
        f"{gpus}\n"
        "==============================================================================\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", type=float, default=5.0)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args(argv)
    if args.interval <= 0:
        parser.error("--interval must be positive")
    while True:
        print("\033[2J\033[H" + render_status(), end="", flush=True)
        if args.once:
            return 0
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
