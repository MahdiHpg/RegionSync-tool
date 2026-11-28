"""مدیریت آیکون System Tray ویندوز با نمایش ساعت زنده‌ی شهر منتخب کنار ساعت/صدا."""

from datetime import datetime
from pathlib import Path
import sys
import threading
from typing import Callable
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw
import pystray

from core.i18n import get_city_by_tz, t


def render_clock_icon(hour_str: str = "", minute_str: str = "") -> Image.Image:
    """لود لوگوی باکیفیت RegionSync برای System Tray بدون متن ریز و ناخوانا."""
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    icon_path = base_dir / "assets" / "icon.ico"
    if icon_path.exists():
        try:
            with Image.open(icon_path) as ico:
                return ico.convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
        except Exception:
            pass

    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([4, 4, size - 5, size - 5], radius=14, fill=(17, 24, 39, 255), outline=(56, 189, 248, 255), width=4)
    draw.ellipse([16, 16, size - 17, size - 17], outline=(56, 189, 248, 255), width=3)
    return img


class TrayManager:
    """کنترلر System Tray با آپدیت لحظه‌ای ساعت و منوی دوزبانه."""

    def __init__(
        self,
        lang: str,
        clock_tz: str,
        dispatch_ui: Callable[[Callable[[], None]], None],
        on_toggle_window: Callable[[], None],
        on_quick_sync: Callable[[], None],
        on_restore_tehran: Callable[[], None],
        on_quit: Callable[[], None],
    ) -> None:
        self._lang = lang
        self._clock_tz = clock_tz
        self._dispatch_ui = dispatch_ui
        self._on_toggle_window = on_toggle_window
        self._on_quick_sync = on_quick_sync
        self._on_restore_tehran = on_restore_tehran
        self._on_quit = on_quit

        self._last_hhmm = ""
        self._icon: pystray.Icon | None = None
        self._started = False
        self._lock = threading.Lock()

    def start(self) -> None:
        """راه‌اندازی آیکون Tray در پس‌زمینه."""
        with self._lock:
            if self._started:
                return
            now = self._get_city_now()
            hhmm = now.strftime("%H:%M")
            self._last_hhmm = hhmm
            image = render_clock_icon(now.strftime("%H"), now.strftime("%M"))

            self._icon = pystray.Icon(
                name="RegionSync",
                icon=image,
                title=self._build_tooltip(now),
                menu=self._build_menu(),
            )
            self._icon.run_detached()
            self._started = True

    def stop(self) -> None:
        """توقف تمیز آیکون Tray هنگام خروج کامل."""
        with self._lock:
            if self._icon is not None:
                try:
                    self._icon.stop()
                except Exception:
                    pass
                self._icon = None
            self._started = False

    def set_config(self, lang: str, clock_tz: str) -> None:
        """بروزرسانی زبان منو و شهر مرجع بدون ریستارت Tray."""
        self._lang = lang
        self._clock_tz = clock_tz
        self._last_hhmm = ""
        if self._icon is not None:
            self._icon.menu = self._build_menu()
            self.update_clock(force=True)

    def update_clock(self, force: bool = False) -> None:
        """بروزرسانی Tooltip در هر ثانیه با ساعت زنده‌ی شهر منتخب."""
        if self._icon is None:
            return
        now = self._get_city_now()
        self._icon.title = self._build_tooltip(now)

    def notify(self, message: str) -> None:
        """نمایش اعلان کوتاه ویندوز از طریق Tray در صورت پشتیبانی."""
        if self._icon is not None:
            try:
                self._icon.notify(message, "RegionSync")
            except Exception:
                pass

    def _get_city_now(self) -> datetime:
        try:
            tz = ZoneInfo(self._clock_tz)
        except Exception:
            tz = ZoneInfo("Asia/Tehran")
        return datetime.now(tz)

    def _build_tooltip(self, now: datetime) -> str:
        city = get_city_by_tz(self._clock_tz)
        city_name = city.name_fa if self._lang == "fa" else city.name_en
        return f"RegionSync | {city_name}: {now.strftime('%H:%M:%S')}"

    def _build_menu(self) -> pystray.Menu:
        return pystray.Menu(
            pystray.MenuItem(
                t(self._lang, "tray_show"),
                lambda icon, item: self._dispatch_ui(self._on_toggle_window),
                default=True,
            ),
            pystray.MenuItem(
                t(self._lang, "tray_sync"),
                lambda icon, item: self._dispatch_ui(self._on_quick_sync),
            ),
            pystray.MenuItem(
                t(self._lang, "tray_restore"),
                lambda icon, item: self._dispatch_ui(self._on_restore_tehran),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                t(self._lang, "tray_quit"),
                lambda icon, item: self._dispatch_ui(self._on_quit),
            ),
        )
