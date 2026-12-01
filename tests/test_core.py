"""تست‌های واحد برای هسته‌ی RegionSync."""

import json
from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from core.i18n import CLOCK_CITIES, TRANSLATIONS, get_city_by_tz, t
from core.ip_detector import IPGeoInfo, detect_ip_geo
from core.jalali import format_jalali_date, gregorian_to_jalali, to_persian_digits
from core.settings import AppSettings
from core.tz_mapping import (
    COUNTRY_REGION_MAP,
    format_utc_offset,
    resolve_windows_timezone,
)
from ui.tray_manager import render_clock_icon


class TestJalali(unittest.TestCase):
    def test_known_dates(self) -> None:
        # 2026-03-21 -> 1405-01-01 (Nowruz)
        self.assertEqual(gregorian_to_jalali(2026, 3, 21), (1405, 1, 1))
        # 2026-11-27 -> 1405-09-06
        self.assertEqual(gregorian_to_jalali(2026, 11, 27), (1405, 9, 6))
        # Leap year 1403 end: 2025-03-20 -> 1403-12-30
        self.assertEqual(gregorian_to_jalali(2025, 3, 20), (1403, 12, 30))

    def test_format_and_digits(self) -> None:
        self.assertEqual(to_persian_digits("1405/09/06"), "۱۴۰۵/۰۹/۰۶")
        dt = datetime(2026, 11, 27, 21, 30)
        self.assertEqual(format_jalali_date(dt), "جمعه ۶ آذر ۱۴۰۵")


class TestTimezoneMapping(unittest.TestCase):
    def test_direct_mappings(self) -> None:
        self.assertEqual(resolve_windows_timezone("Asia/Tehran"), "Iran Standard Time")
        self.assertEqual(resolve_windows_timezone("America/New_York"), "Eastern Standard Time")
        self.assertEqual(resolve_windows_timezone("Europe/Berlin"), "W. Europe Standard Time")
        self.assertEqual(resolve_windows_timezone("Asia/Tokyo"), "Tokyo Standard Time")

    def test_fallback_by_offset(self) -> None:
        self.assertEqual(resolve_windows_timezone("Unknown/Zone", 12600), "Iran Standard Time")
        self.assertEqual(resolve_windows_timezone("Unknown/Zone", -18000), "Eastern Standard Time")

    def test_offset_formatting(self) -> None:
        self.assertEqual(format_utc_offset(12600), "UTC+03:30")
        self.assertEqual(format_utc_offset(-18000), "UTC-5")
        self.assertEqual(format_utc_offset(0), "UTC+0")

    def test_country_region_map_integrity(self) -> None:
        for code in ("IR", "US", "DE", "GB", "NL", "TR", "JP"):
            geo_id, culture = COUNTRY_REGION_MAP[code]
            self.assertIsInstance(geo_id, int)
            self.assertIn("-", culture)


class TestI18n(unittest.TestCase):
    def test_translation_keys_parity(self) -> None:
        fa_keys = set(TRANSLATIONS["fa"].keys())
        en_keys = set(TRANSLATIONS["en"].keys())
        self.assertEqual(fa_keys, en_keys)

    def test_translation_lookup_and_cities(self) -> None:
        self.assertTrue(len(CLOCK_CITIES) >= 10)
        self.assertEqual(get_city_by_tz("Asia/Tehran").code, "IR")
        self.assertEqual(get_city_by_tz("Invalid/Zone").tz_iana, "Asia/Tehran")
        self.assertNotEqual(t("fa", "sync_btn"), t("en", "sync_btn"))


class TestIPDetector(unittest.TestCase):
    @patch("core.ip_detector._fetch_from_ipwhois")
    @patch("core.ip_detector._fetch_from_ip_api")
    def test_fallback_when_primary_fails(self, mock_primary, mock_backup) -> None:
        mock_primary.side_effect = ConnectionError("timeout")
        expected = IPGeoInfo(
            ip="1.2.3.4",
            country="Germany",
            country_code="DE",
            region_name="Hesse",
            city="Frankfurt",
            timezone_iana="Europe/Berlin",
            offset_seconds=3600,
            source="ipwho.is",
        )
        mock_backup.return_value = expected
        result = detect_ip_geo()
        self.assertEqual(result, expected)


class TestSettingsAndTrayIcon(unittest.TestCase):
    def test_settings_serialization_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            s = AppSettings(
                language="en",
                clock_timezone="Europe/Berlin",
                sync_culture=False,
                minimize_to_tray=True,
                start_minimized=True,
                run_on_startup=False,
            )
            path.write_text(json.dumps(s.__dict__), encoding="utf-8")
            loaded = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["language"], "en")
            self.assertEqual(loaded["clock_timezone"], "Europe/Berlin")

    def test_font_size_clamping_bounds(self) -> None:
        from core.settings import (
            MAX_APP_FONT_SIZE,
            MAX_OVERLAY_FONT_SIZE,
            MIN_APP_FONT_SIZE,
            MIN_OVERLAY_FONT_SIZE,
            _clamp_int,
        )

        self.assertEqual(_clamp_int(5, MIN_APP_FONT_SIZE, MAX_APP_FONT_SIZE, 12), MIN_APP_FONT_SIZE)
        self.assertEqual(_clamp_int(99, MIN_APP_FONT_SIZE, MAX_APP_FONT_SIZE, 12), MAX_APP_FONT_SIZE)
        self.assertEqual(_clamp_int(3, MIN_OVERLAY_FONT_SIZE, MAX_OVERLAY_FONT_SIZE, 11), MIN_OVERLAY_FONT_SIZE)
        self.assertEqual(_clamp_int(40, MIN_OVERLAY_FONT_SIZE, MAX_OVERLAY_FONT_SIZE, 11), MAX_OVERLAY_FONT_SIZE)
        self.assertEqual(_clamp_int("bad", MIN_APP_FONT_SIZE, MAX_APP_FONT_SIZE, 12), 12)

    def test_render_clock_icon(self) -> None:
        img = render_clock_icon("21", "30")
        self.assertEqual(img.size, (64, 64))
        self.assertEqual(img.mode, "RGBA")


class TestUpdater(unittest.TestCase):
    def test_version_comparison(self) -> None:
        from core.updater import is_newer_version, parse_version

        self.assertEqual(parse_version("v1.2.0"), (1, 2, 0))
        self.assertTrue(is_newer_version("v1.3.0", "1.2.0"))
        self.assertFalse(is_newer_version("1.2.0", "1.2.0"))
        self.assertFalse(is_newer_version("v1.1.9", "1.2.0"))

    def test_asset_selection_installed_vs_portable(self) -> None:
        from core.updater import _pick_release_asset

        assets = [
            {"name": "RegionSync.exe", "browser_download_url": "https://example.com/RegionSync.exe", "size": 100},
            {"name": "RegionSync-Setup-1.2.0.exe", "browser_download_url": "https://example.com/Setup.exe", "size": 200},
        ]
        name_inst, url_inst, _ = _pick_release_asset(assets, installed=True)
        self.assertEqual(name_inst, "RegionSync-Setup-1.2.0.exe")
        self.assertTrue(url_inst.endswith("Setup.exe"))

        name_port, url_port, _ = _pick_release_asset(assets, installed=False)
        self.assertEqual(name_port, "RegionSync.exe")
        self.assertTrue(url_port.endswith("RegionSync.exe"))


if __name__ == "__main__":
    unittest.main()
