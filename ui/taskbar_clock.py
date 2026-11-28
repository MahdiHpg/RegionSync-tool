"""مینی‌کلاک کپی برابر اصل ساعت ویندوز ۱۱ روی نوار تسکبار."""

import ctypes
from ctypes import wintypes
from datetime import datetime
from typing import Callable
from zoneinfo import ZoneInfo
import customtkinter as ctk

from core.jalali import gregorian_to_jalali


def get_taskbar_geometry() -> tuple[int, int, int]:
    """برگرداندن (عرض صفحه، ارتفاع شروع تسکبار، ارتفاع تسکبار)."""
    user32 = ctypes.windll.user32
    wa = wintypes.RECT()
    user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(wa), 0)
    sw = user32.GetSystemMetrics(0)
    sh = user32.GetSystemMetrics(1)
    tb_top = wa.bottom if wa.bottom < sh else sh - 48
    tb_h = max(36, sh - tb_top)
    return sw, tb_top, tb_h


class TaskbarClockOverlay(ctk.CTkToplevel):
    """ساعت شناور با ظاهر، فونت و فرمت دقیق ساعت ویندوز ۱۱ طبق ریجن انتخابی."""

    MIN_W = 76
    MIN_H = 34
    MAX_W = 220
    MAX_H = 72
    WIN_FONT = "Segoe UI"

    def __init__(
        self,
        master: ctk.CTk,
        lang: str,
        clock_tz: str,
        use_24h: bool,
        saved_x: int | None,
        saved_y: int | None,
        saved_w: int,
        saved_h: int | None,
        on_click_open: Callable[[], None],
        on_geometry_save: Callable[[int, int, int, int], None],
    ) -> None:
        super().__init__(master)
        self._lang = lang
        self._clock_tz = clock_tz
        self._use_24h = use_24h
        self._on_click_open = on_click_open
        self._on_geometry_save = on_geometry_save
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._start_w = saved_w
        self._start_h = saved_h or 42
        self._moved = False
        self._resizing = False
        self._last_time_str = ""
        self._last_date_str = ""

        sw, tb_top, tb_h = get_taskbar_geometry()
        self._width = max(self.MIN_W, min(self.MAX_W, saved_w))
        default_h = max(36, tb_h - 6)
        self._height = max(self.MIN_H, min(self.MAX_H, saved_h or default_h))
        default_x = sw - self._width - 46
        default_y = tb_top + 3

        pos_x = saved_x if saved_x is not None else default_x
        pos_y = saved_y if saved_y is not None else default_y

        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(fg_color="#202020")
        self.geometry(f"{self._width}x{self._height}+{pos_x}+{pos_y}")

        self.box = ctk.CTkFrame(
            self,
            fg_color="#202020",
            corner_radius=5,
            border_width=0,
        )
        self.box.pack(fill="both", expand=True)

        self.inner = ctk.CTkFrame(self.box, fg_color="transparent")
        self.inner.pack(expand=True, fill="both", padx=8, pady=3)

        self.time_lbl = ctk.CTkLabel(
            self.inner,
            text="--:--",
            font=ctk.CTkFont(family=self.WIN_FONT, size=12),
            text_color="#ffffff",
            height=16,
        )
        self.time_lbl.pack(anchor="e", pady=(1, 0))

        self.date_lbl = ctk.CTkLabel(
            self.inner,
            text="",
            font=ctk.CTkFont(family=self.WIN_FONT, size=12),
            text_color="#ffffff",
            height=16,
        )
        self.date_lbl.pack(anchor="e", pady=(0, 1))

        # دستگیره‌ی ریسایز فقط هنگام هاور دیده می‌شود
        self.grip = ctk.CTkLabel(
            self.box,
            text="⌟",
            font=ctk.CTkFont(family=self.WIN_FONT, size=9),
            text_color="#202020",
            width=10,
            height=10,
            cursor="size_nw_se",
        )
        self.grip.place(relx=1.0, rely=1.0, anchor="se", x=-1, y=0)

        for w in (self, self.box, self.inner, self.time_lbl, self.date_lbl):
            w.bind("<ButtonPress-1>", self._on_press)
            w.bind("<B1-Motion>", self._on_motion)
            w.bind("<ButtonRelease-1>", self._on_release)
            w.bind("<Enter>", self._on_hover_enter)
            w.bind("<Leave>", self._on_hover_leave)

        self.grip.bind("<ButtonPress-1>", self._on_resize_press)
        self.grip.bind("<B1-Motion>", self._on_resize_motion)
        self.grip.bind("<ButtonRelease-1>", self._on_resize_release)
        self.grip.bind("<Enter>", self._on_hover_enter)
        self.grip.bind("<Leave>", self._on_hover_leave)

        self.withdraw()
        self._apply_dynamic_font()
        self.refresh_clock()

    def _on_hover_enter(self, _event) -> None:
        self.box.configure(fg_color="#2d2d2d")
        self.grip.configure(text_color="#9ca3af")

    def _on_hover_leave(self, _event) -> None:
        self.box.configure(fg_color="#202020")
        self.grip.configure(text_color="#202020")

    def _apply_dynamic_font(self) -> None:
        scale = min(self._width / 88, self._height / 42)
        sz = max(11, min(18, int(12 * scale)))
        font = ctk.CTkFont(family=self.WIN_FONT, size=sz)
        self.time_lbl.configure(font=font)
        self.date_lbl.configure(font=font)

    def set_config(self, lang: str, clock_tz: str, use_24h: bool | None = None) -> None:
        self._lang = lang
        self._clock_tz = clock_tz
        if use_24h is not None:
            self._use_24h = use_24h
        self._apply_dynamic_font()
        self.refresh_clock()

    def refresh_clock(self) -> None:
        try:
            tz = ZoneInfo(self._clock_tz)
        except Exception:
            tz = ZoneInfo("Asia/Tehran")
        now = datetime.now(tz)

        # فرمت ساعت مطابق تنظیمات کاربر: ۱۲ ساعته (10:24 PM) یا ۲۴ ساعته (22:24)
        if self._use_24h:
            time_str = now.strftime("%H:%M")
        else:
            time_str = now.strftime("%I:%M %p").lstrip("0")

        # فرمت تاریخ طبق ریجن انتخابی (برای تهران/حالت فارسی: شمسی دو رقمی مثل 1405/09/06)
        if self._clock_tz == "Asia/Tehran" and self._lang == "fa":
            jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
            date_str = f"{jy}/{jm:02d}/{jd:02d}"
        else:
            date_str = f"{now.month:02d}/{now.day:02d}/{now.year}"

        if time_str != self._last_time_str:
            self._last_time_str = time_str
            self.time_lbl.configure(text=time_str)
        if date_str != self._last_date_str:
            self._last_date_str = date_str
            self.date_lbl.configure(text=date_str)

    def show_overlay(self) -> None:
        self.refresh_clock()
        self.deiconify()
        self.lift()
        self.attributes("-topmost", True)

    def hide_overlay(self) -> None:
        self.withdraw()

    def keep_on_top(self) -> None:
        if self.state() != "withdrawn":
            self.lift()
            self.attributes("-topmost", True)

    def _on_press(self, event) -> None:
        self._drag_start_x = event.x
        self._drag_start_y = event.y
        self._moved = False

    def _on_motion(self, event) -> None:
        dx = event.x - self._drag_start_x
        dy = event.y - self._drag_start_y
        if abs(dx) > 3 or abs(dy) > 3:
            self._moved = True
        if self._moved:
            self.geometry(f"+{self.winfo_x() + dx}+{self.winfo_y() + dy}")

    def _on_release(self, event) -> None:
        if self._moved:
            self._on_geometry_save(
                self.winfo_x(), self.winfo_y(), self._width, self._height
            )
        else:
            self._on_click_open()

    def _on_resize_press(self, event) -> None:
        self._resizing = True
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root
        self._start_w = self._width
        self._start_h = self._height
        return "break"

    def _on_resize_motion(self, event) -> None:
        if not self._resizing:
            return "break"
        new_w = max(self.MIN_W, min(self.MAX_W, self._start_w + (event.x_root - self._drag_start_x)))
        new_h = max(self.MIN_H, min(self.MAX_H, self._start_h + (event.y_root - self._drag_start_y)))
        self._width = new_w
        self._height = new_h
        self.geometry(f"{new_w}x{new_h}")
        self._apply_dynamic_font()
        return "break"

    def _on_resize_release(self, event) -> None:
        self._resizing = False
        self._on_geometry_save(
            self.winfo_x(), self.winfo_y(), self._width, self._height
        )
        return "break"
