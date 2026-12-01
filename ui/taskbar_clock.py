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


def _compute_overlay_palette(bg_hex: str) -> tuple[str, str, str]:
    """محاسبه‌ی رنگ پس‌زمینه، رنگ هاور و رنگ متن خوانا از روی کد رنگ هگز."""
    clean = bg_hex.strip().lstrip("#")
    if len(clean) != 6:
        clean = "202020"
    try:
        r = int(clean[0:2], 16)
        g = int(clean[2:4], 16)
        b = int(clean[4:6], 16)
    except ValueError:
        r, g, b = 32, 32, 32

    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    is_light = luminance > 0.58
    text_color = "#0f172a" if is_light else "#ffffff"
    delta = -18 if is_light else 16
    hr = max(0, min(255, r + delta))
    hg = max(0, min(255, g + delta))
    hb = max(0, min(255, b + delta))
    return f"#{r:02x}{g:02x}{b:02x}", f"#{hr:02x}{hg:02x}{hb:02x}", text_color


class TaskbarClockOverlay(ctk.CTkToplevel):
    """ساعت شناور با ظاهر، فونت و فرمت دقیق ساعت ویندوز ۱۱ طبق ریجن انتخابی."""

    MIN_W = 72
    MIN_H = 34
    MAX_W = 220
    MAX_H = 72
    MIN_FONT = 9
    MAX_FONT = 16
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
        bg_color: str,
        base_font_size: int,
        on_click_open: Callable[[], None],
        on_geometry_save: Callable[[int, int, int, int], None],
    ) -> None:
        super().__init__(master)
        self._lang = lang
        self._clock_tz = clock_tz
        self._use_24h = use_24h
        self._base_font_size = max(self.MIN_FONT, min(self.MAX_FONT, base_font_size))
        self._bg_color, self._hover_color, self._text_color = _compute_overlay_palette(
            bg_color
        )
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
        default_x = sw - self._width - 42
        default_y = tb_top + 3

        pos_x = saved_x if saved_x is not None else default_x
        pos_y = saved_y if saved_y is not None else default_y

        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(fg_color=self._bg_color)
        self.geometry(f"{self._width}x{self._height}+{pos_x}+{pos_y}")

        self.box = ctk.CTkFrame(
            self,
            fg_color=self._bg_color,
            corner_radius=5,
            border_width=0,
        )
        self.box.pack(fill="both", expand=True)

        self.inner = ctk.CTkFrame(self.box, fg_color="transparent")
        self.inner.pack(expand=True, fill="both", padx=(4, 10), pady=(2, 3))

        self.time_lbl = ctk.CTkLabel(
            self.inner,
            text="--:--",
            font=ctk.CTkFont(family=self.WIN_FONT, size=12),
            text_color=self._text_color,
            height=16,
        )
        self.time_lbl.pack(anchor="e", pady=(1, 0))

        self.date_lbl = ctk.CTkLabel(
            self.inner,
            text="",
            font=ctk.CTkFont(family=self.WIN_FONT, size=12),
            text_color=self._text_color,
            height=16,
        )
        self.date_lbl.pack(anchor="e", pady=(0, 1))

        # دستگیره‌ی ریسایز فقط هنگام هاور دیده می‌شود
        self.grip = ctk.CTkLabel(
            self.box,
            text="⌟",
            font=ctk.CTkFont(family=self.WIN_FONT, size=8),
            text_color=self._bg_color,
            width=8,
            height=8,
            cursor="size_nw_se",
        )
        self.grip.place(relx=1.0, rely=1.0, anchor="se", x=0, y=1)

        # دستگیره‌ی مخفی لبه‌ی چپ برای تنظیم عرض بدون تداخل با آیکون صدا
        self.left_grip = ctk.CTkFrame(
            self.box,
            fg_color="transparent",
            width=5,
            cursor="sb_h_double_arrow",
        )
        self.left_grip.place(relx=0.0, rely=0.0, relheight=1.0, anchor="nw")
        self._resizing_left = False
        self._start_x = 0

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

        self.left_grip.bind("<ButtonPress-1>", self._on_left_resize_press)
        self.left_grip.bind("<B1-Motion>", self._on_left_resize_motion)
        self.left_grip.bind("<ButtonRelease-1>", self._on_left_resize_release)
        self.left_grip.bind("<Enter>", self._on_hover_enter)
        self.left_grip.bind("<Leave>", self._on_hover_leave)

        self.withdraw()
        self._apply_dynamic_font()
        self.refresh_clock()

    def _on_hover_enter(self, _event) -> None:
        self.box.configure(fg_color=self._hover_color)
        self.grip.configure(text_color="#9ca3af")

    def _on_hover_leave(self, _event) -> None:
        self.box.configure(fg_color=self._bg_color)
        self.grip.configure(text_color=self._bg_color)

    def set_bg_color(self, bg_color: str) -> None:
        """تغییر آنی رنگ پس‌زمینه و رنگ متن مینی‌ساعت."""
        self._bg_color, self._hover_color, self._text_color = _compute_overlay_palette(
            bg_color
        )
        self.configure(fg_color=self._bg_color)
        self.box.configure(fg_color=self._bg_color)
        self.time_lbl.configure(text_color=self._text_color)
        self.date_lbl.configure(text_color=self._text_color)
        self.grip.configure(text_color=self._bg_color)

    def _apply_dynamic_font(self) -> None:
        scale = min(self._width / 82, self._height / 42)
        sz = max(self.MIN_FONT, min(18, int(round(self._base_font_size * max(0.85, scale)))))
        font = ctk.CTkFont(family=self.WIN_FONT, size=sz)
        self.time_lbl.configure(font=font)
        self.date_lbl.configure(font=font)

    def set_font_size(self, font_size: int) -> None:
        """تغییر آنی اندازه‌ی فونت مینی‌ساعت با محدودیت min/max."""
        self._base_font_size = max(self.MIN_FONT, min(self.MAX_FONT, font_size))
        self._apply_dynamic_font()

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

    def _on_left_resize_press(self, event) -> None:
        self._resizing_left = True
        self._drag_start_x = event.x_root
        self._start_w = self._width
        self._start_x = self.winfo_x()
        return "break"

    def _on_left_resize_motion(self, event) -> None:
        if not self._resizing_left:
            return "break"
        dx = event.x_root - self._drag_start_x
        new_w = max(self.MIN_W, min(self.MAX_W, self._start_w - dx))
        actual_dx = self._start_w - new_w
        new_x = self._start_x + actual_dx
        self._width = new_w
        self.geometry(f"{new_w}x{self._height}+{new_x}+{self.winfo_y()}")
        self._apply_dynamic_font()
        return "break"

    def _on_left_resize_release(self, event) -> None:
        self._resizing_left = False
        self._on_geometry_save(
            self.winfo_x(), self.winfo_y(), self._width, self._height
        )
        return "break"
