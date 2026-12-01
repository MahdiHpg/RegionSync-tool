"""کارت نمایش ساعت زنده شهر مرجع، تاریخ شمسی/میلادی و ساعت سیستم ویندوز."""

from datetime import datetime
from zoneinfo import ZoneInfo
import customtkinter as ctk

from core.i18n import get_city_by_tz, t
from core.jalali import format_jalali_date, to_persian_digits
from ui.theme import COLORS, FONT_FA, FONT_UI


class ClockCard(ctk.CTkFrame):
    """کارت ساعت شهر مرجع (پیش‌فرض تهران) مستقل از تایم‌زون ویندوز."""

    def __init__(
        self, master: ctk.CTkBaseClass, lang: str, clock_tz: str, use_24h: bool = False
    ) -> None:
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["card_border"],
        )
        self._lang = lang
        self._clock_tz = clock_tz
        self._use_24h = use_24h
        self._last_date_key = ""

        top_row = ctk.CTkFrame(self, fg_color="transparent")
        top_row.pack(fill="x", padx=14, pady=(10, 2))

        self.city_tag = ctk.CTkLabel(
            top_row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=12, weight="bold"),
            text_color=COLORS["accent_cyan"],
        )
        self.city_tag.pack(side="right", anchor="s", pady=(0, 6))

        self.clock_time_label = ctk.CTkLabel(
            top_row,
            text="--:--:--",
            font=ctk.CTkFont(family=FONT_UI, size=30, weight="bold"),
            text_color=COLORS["text_primary"],
        )
        self.clock_time_label.pack(side="left")

        self.date_label = ctk.CTkLabel(
            self,
            text="...",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
        )
        self.date_label.pack(anchor="e", padx=14, pady=(0, 6))

        divider = ctk.CTkFrame(self, height=1, fg_color=COLORS["card_border"])
        divider.pack(fill="x", padx=12, pady=(2, 6))

        win_row = ctk.CTkFrame(self, fg_color="transparent")
        win_row.pack(fill="x", padx=14, pady=(2, 12))

        self.win_title = ctk.CTkLabel(
            win_row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_muted"],
        )
        self.win_title.pack(side="right")

        self.win_time_label = ctk.CTkLabel(
            win_row,
            text="--:--",
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
            text_color=COLORS["accent_purple"],
        )
        self.win_time_label.pack(side="left")

        self.apply_config(lang, clock_tz, use_24h)

    def apply_font_size(self, base_size: int) -> None:
        delta = max(-2, min(3, base_size - 12))
        self.city_tag.configure(font=ctk.CTkFont(family=FONT_FA, size=12 + delta, weight="bold"))
        self.clock_time_label.configure(
            font=ctk.CTkFont(family=FONT_UI, size=30 + delta * 2, weight="bold")
        )
        self.date_label.configure(font=ctk.CTkFont(family=FONT_FA, size=11 + delta))
        self.win_title.configure(font=ctk.CTkFont(family=FONT_FA, size=11 + delta))
        self.win_time_label.configure(
            font=ctk.CTkFont(family=FONT_UI, size=12 + delta, weight="bold")
        )

    def apply_config(self, lang: str, clock_tz: str, use_24h: bool | None = None) -> None:
        self._lang = lang
        self._clock_tz = clock_tz
        if use_24h is not None:
            self._use_24h = use_24h
        self._last_date_key = ""
        city = get_city_by_tz(clock_tz)
        city_name = city.name_fa if lang == "fa" else city.name_en
        self.city_tag.configure(text=f"{city_name} ({city.code})")
        self.win_title.configure(text=t(lang, "win_clock_label"))
        self.refresh_clock()

    def refresh_clock(self) -> None:
        try:
            tz = ZoneInfo(self._clock_tz)
        except Exception:
            tz = ZoneInfo("Asia/Tehran")

        city_now = datetime.now(tz)
        if self._use_24h:
            self.clock_time_label.configure(text=city_now.strftime("%H:%M:%S"))
        else:
            self.clock_time_label.configure(text=city_now.strftime("%I:%M:%S %p").lstrip("0"))

        date_key = f"{self._lang}:{self._clock_tz}:{city_now.date()}"
        if date_key != self._last_date_key:
            self._last_date_key = date_key
            if self._lang == "fa":
                jalali = format_jalali_date(city_now)
                greg = city_now.strftime("%Y-%m-%d")
                self.date_label.configure(text=f"{jalali}  |  {greg}")
            else:
                self.date_label.configure(text=city_now.strftime("%A, %b %d, %Y"))

        win_now = datetime.now()
        win_clock = (
            win_now.strftime("%H:%M")
            if self._use_24h
            else win_now.strftime("%I:%M %p").lstrip("0")
        )
        if self._lang == "fa":
            date_part = to_persian_digits(win_now.strftime("%m/%d"))
        else:
            date_part = win_now.strftime("%m/%d")
        self.win_time_label.configure(text=f"{win_clock}  ({date_part})")
