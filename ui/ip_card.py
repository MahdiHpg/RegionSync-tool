"""کارت نمایش اطلاعات IP عمومی، موقعیت VPN و تایم‌زون تشخیصی."""

from typing import Callable
import customtkinter as ctk

from core.i18n import t
from core.ip_detector import IPGeoInfo
from core.tz_mapping import format_utc_offset, resolve_windows_timezone
from ui.theme import COLORS, FONT_FA, FONT_UI


class IPCard(ctk.CTkFrame):
    """نمایش داده‌های جغرافیایی IP و دکمه‌ی بروزرسانی."""

    def __init__(self, master: ctk.CTkBaseClass, lang: str, on_refresh: Callable[[], None]) -> None:
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["card_border"],
        )
        self._lang = lang
        self._last_info: IPGeoInfo | None = None

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(8, 4))

        self.refresh_btn = ctk.CTkButton(
            header,
            text="↻",
            command=on_refresh,
            width=26,
            height=22,
            corner_radius=6,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["accent_cyan"],
            font=ctk.CTkFont(family=FONT_UI, size=13, weight="bold"),
        )
        self.refresh_btn.pack(side="left")

        self.title_lbl = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11, weight="bold"),
            text_color=COLORS["text_secondary"],
        )
        self.title_lbl.pack(side="right")

        self.ip_key, self.ip_val = self._create_info_row("---")
        self.loc_key, self.loc_val = self._create_info_row("---")
        self.tz_key, self.tz_val = self._create_info_row("---", bottom_pad=8)

        self.apply_language(lang)

    def _create_info_row(
        self, initial_val: str, bottom_pad: int = 3
    ) -> tuple[ctk.CTkLabel, ctk.CTkLabel]:
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(1, bottom_pad))

        key_lbl = ctk.CTkLabel(
            row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_muted"],
        )
        key_lbl.pack(side="right")

        val_lbl = ctk.CTkLabel(
            row,
            text=initial_val,
            font=ctk.CTkFont(family=FONT_UI, size=11, weight="bold"),
            text_color=COLORS["text_primary"],
        )
        val_lbl.pack(side="left")
        return key_lbl, val_lbl

    def apply_font_size(self, base_size: int) -> None:
        delta = max(-2, min(3, base_size - 12))
        sz = 11 + delta
        self.title_lbl.configure(font=ctk.CTkFont(family=FONT_FA, size=sz, weight="bold"))
        for lbl in (self.ip_key, self.loc_key, self.tz_key):
            lbl.configure(font=ctk.CTkFont(family=FONT_FA, size=sz))
        for lbl in (self.ip_val, self.loc_val, self.tz_val):
            lbl.configure(font=ctk.CTkFont(family=FONT_UI, size=sz, weight="bold"))

    def apply_language(self, lang: str) -> None:
        self._lang = lang
        self.title_lbl.configure(text=t(lang, "ip_card_title"))
        self.ip_key.configure(text=t(lang, "ip_label"))
        self.loc_key.configure(text=t(lang, "loc_label"))
        self.tz_key.configure(text=t(lang, "tz_label"))
        if self._last_info is not None:
            self.set_info(self._last_info)

    def set_loading(self) -> None:
        self.refresh_btn.configure(state="disabled")
        self.ip_val.configure(text=t(self._lang, "detecting"), text_color=COLORS["accent_amber"])

    def set_info(self, info: IPGeoInfo) -> None:
        self._last_info = info
        self.refresh_btn.configure(state="normal")
        win_tz = resolve_windows_timezone(info.timezone_iana, info.offset_seconds)
        offset_str = format_utc_offset(info.offset_seconds)
        city_part = f" · {info.city}" if info.city else ""

        self.ip_val.configure(text=info.ip, text_color=COLORS["accent_cyan"])
        self.loc_val.configure(
            text=f"[{info.country_code}] {info.country}{city_part}",
            text_color=COLORS["text_primary"],
        )
        self.tz_val.configure(
            text=f"{win_tz} ({offset_str})",
            text_color=COLORS["accent_green"],
        )

    def set_error(self, message: str | None = None) -> None:
        self.refresh_btn.configure(state="normal")
        self.ip_val.configure(
            text=message or t(self._lang, "conn_error"),
            text_color=COLORS["accent_red"],
        )
        self.loc_val.configure(text="---", text_color=COLORS["text_muted"])
        self.tz_val.configure(text="---", text_color=COLORS["text_muted"])
