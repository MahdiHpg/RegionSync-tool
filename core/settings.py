"""مدیریت مسیرهای ذخیره‌سازی داده و تنظیمات ماندگار کاربر."""

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path


def get_app_data_dir() -> Path:
    """دریافت مسیر استاندارد داده‌های برنامه در LocalAppData ویندوز."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        base = Path(local_app_data) / "RegionSync"
    else:
        base = Path.home() / ".regionsync"
    base.mkdir(parents=True, exist_ok=True)
    return base


SETTINGS_PATH = get_app_data_dir() / "settings.json"
BACKUP_PATH = get_app_data_dir() / "region_backup.json"


@dataclass
class AppSettings:
    """تنظیمات قابل شخصی‌سازی برنامه."""

    language: str = "fa"
    clock_timezone: str = "Asia/Tehran"
    use_24h: bool = False
    sync_culture: bool = True
    minimize_to_tray: bool = True
    start_minimized: bool = False
    run_on_startup: bool = False
    overlay_x: int | None = None
    overlay_y: int | None = None
    overlay_width: int = 88
    overlay_height: int | None = None
    window_width: int = 340
    window_height: int = 465
    window_x: int | None = None
    window_y: int | None = None


def load_settings() -> AppSettings:
    """خواندن تنظیمات از فایل JSON با مقادیر پیش‌فرض امن."""
    if not SETTINGS_PATH.exists():
        return AppSettings()
    try:
        raw = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        defaults = AppSettings()
        return AppSettings(
            language=raw.get("language", defaults.language)
            if raw.get("language") in ("fa", "en")
            else defaults.language,
            clock_timezone=str(raw.get("clock_timezone") or defaults.clock_timezone),
            use_24h=bool(raw.get("use_24h", defaults.use_24h)),
            sync_culture=bool(raw.get("sync_culture", defaults.sync_culture)),
            minimize_to_tray=bool(raw.get("minimize_to_tray", defaults.minimize_to_tray)),
            start_minimized=bool(raw.get("start_minimized", defaults.start_minimized)),
            run_on_startup=bool(raw.get("run_on_startup", defaults.run_on_startup)),
            overlay_x=raw.get("overlay_x") if isinstance(raw.get("overlay_x"), int) else None,
            overlay_y=raw.get("overlay_y") if isinstance(raw.get("overlay_y"), int) else None,
            overlay_width=max(84, int(raw.get("overlay_width", defaults.overlay_width))),
            overlay_height=raw.get("overlay_height")
            if isinstance(raw.get("overlay_height"), int)
            else None,
            window_width=max(290, int(raw.get("window_width", defaults.window_width))),
            window_height=max(300, int(raw.get("window_height", defaults.window_height))),
            window_x=raw.get("window_x") if isinstance(raw.get("window_x"), int) else None,
            window_y=raw.get("window_y") if isinstance(raw.get("window_y"), int) else None,
        )
    except Exception:
        return AppSettings()


def save_settings(settings: AppSettings) -> None:
    """ذخیره‌ی تنظیمات در دیسک."""
    try:
        SETTINGS_PATH.write_text(
            json.dumps(asdict(settings), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except Exception:
        pass
