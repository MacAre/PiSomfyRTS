#!/usr/bin/env python3
"""Read-only Raspberry Pi / CC1101 readiness report.

This tool deliberately does not open the SPI device and does not transmit or
write any CC1101 register.  It can therefore be run before the radio is wired.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import sys
from pathlib import Path


BOOT_CONFIGS = (Path("/boot/firmware/config.txt"), Path("/boot/config.txt"))
REQUIRED_MODULES = ("pigpio", "spidev", "cc1101")


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def spi_overlay_state(paths=BOOT_CONFIGS):
    """Return the first boot config found and whether SPI is enabled there."""
    for path in paths:
        content = _read_text(path)
        if content is None:
            continue
        enabled = any(
            line.strip().lower() == "dtparam=spi=on"
            for line in content.splitlines()
            if not line.lstrip().startswith("#")
        )
        return {"config": str(path), "enabled": enabled}
    return {"config": None, "enabled": None}


def module_availability(names=REQUIRED_MODULES):
    return {name: importlib.util.find_spec(name) is not None for name in names}


def collect_report():
    model_path = Path("/proc/device-tree/model")
    model = _read_text(model_path)
    if model is not None:
        model = model.rstrip("\x00\n")

    spi_devices = sorted(str(path) for path in Path("/dev").glob("spidev*"))
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "model": model,
        "is_root": hasattr(os, "geteuid") and os.geteuid() == 0,
        "spi_overlay": spi_overlay_state(),
        "spi_devices": spi_devices,
        "modules": module_availability(),
    }


def readiness_issues(report):
    issues = []
    if sys.version_info < (3, 10):
        issues.append("Python 3.10 ou plus recent est requis")
    if report["spi_overlay"]["enabled"] is False:
        issues.append("SPI est desactive dans la configuration de demarrage")
    if not report["spi_devices"]:
        issues.append("aucun peripherique /dev/spidev* n'est visible")
    for name, available in report["modules"].items():
        if not available:
            issues.append("module Python manquant: " + name)
    return issues


def render_text(report):
    issues = readiness_issues(report)
    lines = [
        "PiSomfyRTS - prediagnostic CC1101 (lecture seule)",
        "Modele       : " + (report["model"] or "inconnu / hors Raspberry Pi"),
        "Python       : " + report["python"],
        "Config boot  : " + (report["spi_overlay"]["config"] or "introuvable"),
        "SPI active   : " + str(report["spi_overlay"]["enabled"]),
        "SPI devices  : " + (", ".join(report["spi_devices"]) or "aucun"),
        "Modules      : " + ", ".join(
            f"{name}={'ok' if available else 'manquant'}"
            for name, available in report["modules"].items()
        ),
    ]
    if issues:
        lines.append("Etat          : NON PRET")
        lines.extend("- " + issue for issue in issues)
    else:
        lines.append("Etat          : PRET POUR LE TEST MATERIEL")
    lines.append("Aucun acces SPI et aucune emission radio n'ont ete effectues.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    args = parser.parse_args(argv)
    report = collect_report()
    if args.json:
        print(json.dumps({**report, "issues": readiness_issues(report)}, indent=2))
    else:
        print(render_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
