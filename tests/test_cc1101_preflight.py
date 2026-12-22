import tempfile
import unittest
from pathlib import Path

from tools.cc1101_preflight import readiness_issues, spi_overlay_state


class SpiOverlayStateTests(unittest.TestCase):
    def test_detects_enabled_spi_and_ignores_comments(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.txt"
            config.write_text("#dtparam=spi=off\ndtparam=spi=on\n", encoding="utf-8")
            self.assertEqual(
                {"config": str(config), "enabled": True},
                spi_overlay_state((config,)),
            )

    def test_reports_missing_boot_config(self):
        missing = Path(tempfile.gettempdir()) / "pi-somfy-does-not-exist.txt"
        self.assertEqual(
            {"config": None, "enabled": None},
            spi_overlay_state((missing,)),
        )


class ReadinessIssueTests(unittest.TestCase):
    def test_ready_report_has_no_issues(self):
        report = {
            "spi_overlay": {"enabled": True},
            "spi_devices": ["/dev/spidev0.0"],
            "modules": {"pigpio": True, "spidev": True, "cc1101": True},
        }
        self.assertEqual([], readiness_issues(report))

    def test_reports_every_missing_requirement(self):
        report = {
            "spi_overlay": {"enabled": False},
            "spi_devices": [],
            "modules": {"pigpio": False, "spidev": False, "cc1101": False},
        }
        issues = readiness_issues(report)
        self.assertEqual(5, len(issues))


if __name__ == "__main__":
    unittest.main()
