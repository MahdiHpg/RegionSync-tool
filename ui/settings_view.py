"""پنل تنظیمات اسکرول‌پذیر و ریسپانسیو ویجت: زبان، فرمت ساعت، شهر مرجع، استارتاپ و Tray."""

from tkinter import colorchooser
from typing import Callable
import customtkinter as ctk

from core.i18n import CLOCK_CITIES, get_city_by_tz, t
from core.settings import (
    APP_VERSION,
    MAX_APP_FONT_SIZE,
    MAX_OVERLAY_FONT_SIZE,
    MIN_APP_FONT_SIZE,
    MIN_OVERLAY_FONT_SIZE,
    AppSettings,
)
from ui.theme import COLORS, FONT_FA, FONT_UI

OVERLAY_COLOR_PRESETS: tuple[str, ...] = (
    "#202020",
    "#000000",
    "#0f172a",
    "#1e1b4b",
    "#14532d",
    "#f8fafc",
)


class SettingsView(ctk.CTkFrame):
    """نمای تنظیمات درون‌ویجت با اسکرول خودکار برای تمام اندازه‌های پنجره."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        settings: AppSettings,
        on_back: Callable[[], None],
        on_language_change: Callable[[str], None],
        on_hour_format_change: Callable[[bool], None],
        on_city_change: Callable[[str], None],
        on_startup_toggle: Callable[[bool], None],
        on_tray_toggle: Callable[[bool], None],
        on_start_min_toggle: Callable[[bool], None],
        on_culture_toggle: Callable[[bool], None],
        on_overlay_bg_change: Callable[[str], None],
        on_app_font_change: Callable[[int], None],
        on_overlay_font_change: Callable[[int], None],
        on_check_update: Callable[[], None],
    ) -> None:
        super().__init__(
            master,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["card_border"],
        )

        self._lang = settings.language
        self._on_language_change = on_language_change
        self._on_hour_format_change = on_hour_format_change
        self._on_city_change = on_city_change
        self._on_startup_toggle = on_startup_toggle
        self._on_tray_toggle = on_tray_toggle
        self._on_start_min_toggle = on_start_min_toggle
        self._on_culture_toggle = on_culture_toggle
        self._on_overlay_bg_change = on_overlay_bg_change
        self._on_app_font_change = on_app_font_change
        self._on_overlay_font_change = on_overlay_font_change
        self._on_check_update = on_check_update
        self._overlay_bg_color = settings.overlay_bg_color
        self._app_font_size = settings.app_font_size
        self._overlay_font_size = settings.overlay_font_size

        # هدر ثابت بالای تنظیمات
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 4))

        self.back_btn = ctk.CTkButton(
            top,
            text="←",
            command=on_back,
            width=64,
            height=24,
            corner_radius=7,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["accent_cyan"],
            font=ctk.CTkFont(family=FONT_FA, size=11, weight="bold"),
        )
        self.back_btn.pack(side="left")

        self.title_lbl = ctk.CTkLabel(
            top,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=13, weight="bold"),
            text_color=COLORS["text_primary"],
        )
        self.title_lbl.pack(side="right")

        # بدنه‌ی اسکرول‌پذیر برای نمایش کامل تنظیمات در هر ارتفاعی
        self.scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["btn_secondary_hover"],
            scrollbar_button_hover_color=COLORS["accent_cyan"],
        )
        self.scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))

        # ۱. انتخاب زبان
        lang_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        lang_row.pack(fill="x", padx=8, pady=(4, 6))

        self.lang_lbl = ctk.CTkLabel(
            lang_row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
        )
        self.lang_lbl.pack(side="right")

        self.lang_seg = ctk.CTkSegmentedButton(
            lang_row,
            values=["فارسی", "English"],
            command=self._handle_lang,
            height=26,
            corner_radius=8,
            selected_color=COLORS["accent_cyan"],
            selected_hover_color=COLORS["accent_cyan_hover"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_FA, size=11, weight="bold"),
        )
        self.lang_seg.set("فارسی" if settings.language == "fa" else "English")
        self.lang_seg.pack(side="left")

        # ۲. انتخاب فرمت ۱۲ / ۲۴ ساعته
        fmt_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        fmt_row.pack(fill="x", padx=8, pady=(2, 6))

        self.fmt_lbl = ctk.CTkLabel(
            fmt_row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
        )
        self.fmt_lbl.pack(side="right")

        self.fmt_seg = ctk.CTkSegmentedButton(
            fmt_row,
            values=["12h", "24h"],
            command=self._handle_hour_format,
            height=26,
            corner_radius=8,
            selected_color=COLORS["accent_cyan"],
            selected_hover_color=COLORS["accent_cyan_hover"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_UI, size=11, weight="bold"),
        )
        self.fmt_seg.set("24h" if settings.use_24h else "12h")
        self.fmt_seg.pack(side="left")

        # ۳. انتخاب شهر ساعت مرجع
        self.city_lbl = ctk.CTkLabel(
            self.scroll,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
            anchor="e",
            justify="right",
        )
        self.city_lbl.pack(fill="x", padx=8, pady=(4, 3))

        self.city_menu = ctk.CTkOptionMenu(
            self.scroll,
            values=[],
            command=self._handle_city,
            height=30,
            corner_radius=9,
            fg_color=COLORS["surface_alt"],
            button_color=COLORS["btn_secondary"],
            button_hover_color=COLORS["btn_secondary_hover"],
            dropdown_fg_color=COLORS["card_bg"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_FA, size=11),
        )
        self.city_menu.pack(fill="x", padx=8, pady=(0, 8))

        # ۴. سوییچ‌های کنترلی
        self.startup_var = ctk.BooleanVar(value=settings.run_on_startup)
        self.startup_sw = self._make_switch(
            self.startup_var, lambda: self._on_startup_toggle(self.startup_var.get())
        )

        self.tray_var = ctk.BooleanVar(value=settings.minimize_to_tray)
        self.tray_sw = self._make_switch(
            self.tray_var, lambda: self._on_tray_toggle(self.tray_var.get())
        )

        self.start_min_var = ctk.BooleanVar(value=settings.start_minimized)
        self.start_min_sw = self._make_switch(
            self.start_min_var, lambda: self._on_start_min_toggle(self.start_min_var.get())
        )

        self.culture_var = ctk.BooleanVar(value=settings.sync_culture)
        self.culture_sw = self._make_switch(
            self.culture_var, lambda: self._on_culture_toggle(self.culture_var.get())
        )

        # ۵. انتخاب رنگ پس‌زمینه ساعت مینیمایز
        self.overlay_bg_lbl = ctk.CTkLabel(
            self.scroll,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
            anchor="e",
            justify="right",
        )
        self.overlay_bg_lbl.pack(fill="x", padx=8, pady=(8, 4))

        color_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        color_row.pack(fill="x", padx=8, pady=(0, 8))

        self._swatch_btns: dict[str, ctk.CTkButton] = {}
        for hex_color in OVERLAY_COLOR_PRESETS:
            btn = ctk.CTkButton(
                color_row,
                text="",
                width=22,
                height=22,
                corner_radius=6,
                fg_color=hex_color,
                hover_color=hex_color,
                border_width=2,
                border_color=COLORS["accent_cyan"]
                if hex_color.lower() == self._overlay_bg_color.lower()
                else COLORS["card_border"],
                command=lambda c=hex_color: self._select_overlay_color(c),
            )
            btn.pack(side="left", padx=2)
            self._swatch_btns[hex_color.lower()] = btn

        self.custom_color_btn = ctk.CTkButton(
            color_row,
            text="",
            command=self._pick_custom_overlay_color,
            height=24,
            corner_radius=7,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_FA, size=10, weight="bold"),
        )
        self.custom_color_btn.pack(side="right", padx=(4, 0))

        # ۶. سلکتور فونت سایز برنامه و مینی‌ساعت (با محدودیت min و max)
        self.app_font_lbl, self.app_font_val_lbl, self.app_font_minus, self.app_font_plus = (
            self._make_font_stepper(
                settings.app_font_size,
                MIN_APP_FONT_SIZE,
                MAX_APP_FONT_SIZE,
                self._step_app_font,
            )
        )
        self.ov_font_lbl, self.ov_font_val_lbl, self.ov_font_minus, self.ov_font_plus = (
            self._make_font_stepper(
                settings.overlay_font_size,
                MIN_OVERLAY_FONT_SIZE,
                MAX_OVERLAY_FONT_SIZE,
                self._step_overlay_font,
            )
        )

        footer_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        footer_row.pack(fill="x", padx=8, pady=(8, 4))

        self.check_update_btn = ctk.CTkButton(
            footer_row,
            text="",
            command=self._on_check_update,
            height=24,
            corner_radius=7,
            fg_color=COLORS["btn_secondary"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["accent_cyan"],
            font=ctk.CTkFont(family=FONT_FA, size=10, weight="bold"),
        )
        self.check_update_btn.pack(side="right")

        self.version_lbl = ctk.CTkLabel(
            footer_row,
            text=f"v{APP_VERSION} • mahdi-hp.ir",
            font=ctk.CTkFont(family=FONT_UI, size=10),
            text_color=COLORS["text_muted"],
        )
        self.version_lbl.pack(side="left")

        self._city_display_to_tz: dict[str, str] = {}
        self.apply_language(settings.language, settings.clock_timezone)
        self.apply_font_size(settings.app_font_size)

    def _make_font_stepper(
        self,
        initial: int,
        min_val: int,
        max_val: int,
        on_step: Callable[[int], None],
    ) -> tuple[ctk.CTkLabel, ctk.CTkLabel, ctk.CTkButton, ctk.CTkButton]:
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", padx=8, pady=4)

        title_lbl = ctk.CTkLabel(
            row,
            text="",
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_secondary"],
        )
        title_lbl.pack(side="right")

        ctrl = ctk.CTkFrame(row, fg_color=COLORS["surface_alt"], corner_radius=8)
        ctrl.pack(side="left")

        minus_btn = ctk.CTkButton(
            ctrl,
            text="−",
            command=lambda: on_step(-1),
            width=24,
            height=24,
            corner_radius=6,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
        )
        minus_btn.pack(side="left", padx=(2, 1), pady=2)

        val_lbl = ctk.CTkLabel(
            ctrl,
            text=f"{initial}px",
            width=38,
            font=ctk.CTkFont(family=FONT_UI, size=11, weight="bold"),
            text_color=COLORS["accent_cyan"],
        )
        val_lbl.pack(side="left", padx=2)

        plus_btn = ctk.CTkButton(
            ctrl,
            text="+",
            command=lambda: on_step(1),
            width=24,
            height=24,
            corner_radius=6,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["text_primary"],
            font=ctk.CTkFont(family=FONT_UI, size=12, weight="bold"),
        )
        plus_btn.pack(side="left", padx=(1, 2), pady=2)

        self._refresh_stepper_state(initial, min_val, max_val, val_lbl, minus_btn, plus_btn)
        return title_lbl, val_lbl, minus_btn, plus_btn

    @staticmethod
    def _refresh_stepper_state(
        value: int,
        min_val: int,
        max_val: int,
        val_lbl: ctk.CTkLabel,
        minus_btn: ctk.CTkButton,
        plus_btn: ctk.CTkButton,
    ) -> None:
        val_lbl.configure(text=f"{value}px")
        minus_btn.configure(state="disabled" if value <= min_val else "normal")
        plus_btn.configure(state="disabled" if value >= max_val else "normal")

    def _step_app_font(self, delta: int) -> None:
        new_val = max(MIN_APP_FONT_SIZE, min(MAX_APP_FONT_SIZE, self._app_font_size + delta))
        if new_val == self._app_font_size:
            return
        self._app_font_size = new_val
        self._refresh_stepper_state(
            new_val,
            MIN_APP_FONT_SIZE,
            MAX_APP_FONT_SIZE,
            self.app_font_val_lbl,
            self.app_font_minus,
            self.app_font_plus,
        )
        self._on_app_font_change(new_val)

    def _step_overlay_font(self, delta: int) -> None:
        new_val = max(
            MIN_OVERLAY_FONT_SIZE, min(MAX_OVERLAY_FONT_SIZE, self._overlay_font_size + delta)
        )
        if new_val == self._overlay_font_size:
            return
        self._overlay_font_size = new_val
        self._refresh_stepper_state(
            new_val,
            MIN_OVERLAY_FONT_SIZE,
            MAX_OVERLAY_FONT_SIZE,
            self.ov_font_val_lbl,
            self.ov_font_minus,
            self.ov_font_plus,
        )
        self._on_overlay_font_change(new_val)

    def apply_font_size(self, base_size: int) -> None:
        delta = max(-2, min(3, base_size - 12))
        lbl_sz = 11 + delta
        self.title_lbl.configure(font=ctk.CTkFont(family=FONT_FA, size=13 + delta, weight="bold"))
        for lbl in (
            self.lang_lbl,
            self.fmt_lbl,
            self.city_lbl,
            self.overlay_bg_lbl,
            self.app_font_lbl,
            self.ov_font_lbl,
        ):
            lbl.configure(font=ctk.CTkFont(family=FONT_FA, size=lbl_sz))
        for sw in (self.startup_sw, self.tray_sw, self.start_min_sw, self.culture_sw):
            sw.configure(font=ctk.CTkFont(family=FONT_FA, size=lbl_sz))

    def _make_switch(
        self, variable: ctk.BooleanVar, command: Callable[[], None]
    ) -> ctk.CTkSwitch:
        sw = ctk.CTkSwitch(
            self.scroll,
            text="",
            variable=variable,
            command=command,
            font=ctk.CTkFont(family=FONT_FA, size=11),
            text_color=COLORS["text_primary"],
            progress_color=COLORS["accent_cyan"],
            button_color=COLORS["text_primary"],
            switch_width=36,
            switch_height=18,
        )
        sw.pack(fill="x", padx=10, pady=5)
        return sw

    def _handle_lang(self, choice: str) -> None:
        lang = "fa" if choice == "فارسی" else "en"
        self._on_language_change(lang)

    def _handle_hour_format(self, choice: str) -> None:
        self._on_hour_format_change(choice == "24h")

    def _handle_city(self, choice: str) -> None:
        tz = self._city_display_to_tz.get(choice)
        if tz:
            self._on_city_change(tz)

    def _select_overlay_color(self, hex_color: str) -> None:
        normalized = hex_color.strip().lower()
        self._overlay_bg_color = normalized
        for code, btn in self._swatch_btns.items():
            btn.configure(
                border_color=COLORS["accent_cyan"]
                if code == normalized
                else COLORS["card_border"]
            )
        self._on_overlay_bg_change(normalized)

    def _pick_custom_overlay_color(self) -> None:
        _rgb, hex_code = colorchooser.askcolor(
            color=self._overlay_bg_color,
            title=t(self._lang, "overlay_bg_label"),
            parent=self,
        )
        if hex_code:
            self._select_overlay_color(hex_code)

    def apply_language(self, lang: str, current_tz: str) -> None:
        """بروزرسانی زبان پنل تنظیمات، جهت RTL/LTR و لیست شهرها."""
        self._lang = lang
        is_fa = lang == "fa"
        lbl_anchor = "e" if is_fa else "w"
        lbl_justify = "right" if is_fa else "left"

        self.lang_seg.set("فارسی" if is_fa else "English")
        self.title_lbl.configure(text=t(lang, "settings_title"))
        self.back_btn.configure(text=f"← {t(lang, 'back_btn')}")
        self.lang_lbl.configure(text=t(lang, "lang_label"))
        self.fmt_lbl.configure(text=t(lang, "hour_format_label"))
        self.city_lbl.configure(
            text=t(lang, "city_label"), anchor=lbl_anchor, justify=lbl_justify
        )
        self.city_menu.configure(anchor=lbl_anchor)
        self.startup_sw.configure(text=t(lang, "startup_switch"))
        self.tray_sw.configure(text=t(lang, "tray_switch"))
        self.start_min_sw.configure(text=t(lang, "start_min_switch"))
        self.culture_sw.configure(text=t(lang, "culture_switch_set"))
        self.overlay_bg_lbl.configure(
            text=t(lang, "overlay_bg_label"), anchor=lbl_anchor, justify=lbl_justify
        )
        self.custom_color_btn.configure(text=t(lang, "custom_color_btn"))
        self.app_font_lbl.configure(text=t(lang, "app_font_label"))
        self.ov_font_lbl.configure(text=t(lang, "overlay_font_label"))
        self.check_update_btn.configure(text=t(lang, "check_update_btn"))

        self._city_display_to_tz.clear()
        display_values: list[str] = []
        selected_display = ""
        current_city = get_city_by_tz(current_tz)
        for city in CLOCK_CITIES:
            label = f"{city.name_fa} ({city.code})" if lang == "fa" else f"{city.name_en} ({city.code})"
            self._city_display_to_tz[label] = city.tz_iana
            display_values.append(label)
            if city.tz_iana == current_city.tz_iana:
                selected_display = label

        self.city_menu.configure(values=display_values)
        if selected_display:
            self.city_menu.set(selected_display)

    def sync_vars(self, settings: AppSettings) -> None:
        """همگام‌سازی مقادیر سوییچ‌ها با تنظیمات جاری."""
        self.startup_var.set(settings.run_on_startup)
        self.tray_var.set(settings.minimize_to_tray)
        self.start_min_var.set(settings.start_minimized)
        self.culture_var.set(settings.sync_culture)
        self._overlay_bg_color = settings.overlay_bg_color
        self._app_font_size = settings.app_font_size
        self._overlay_font_size = settings.overlay_font_size
        self._refresh_stepper_state(
            self._app_font_size,
            MIN_APP_FONT_SIZE,
            MAX_APP_FONT_SIZE,
            self.app_font_val_lbl,
            self.app_font_minus,
            self.app_font_plus,
        )
        self._refresh_stepper_state(
            self._overlay_font_size,
            MIN_OVERLAY_FONT_SIZE,
            MAX_OVERLAY_FONT_SIZE,
            self.ov_font_val_lbl,
            self.ov_font_minus,
            self.ov_font_plus,
        )
        for code, btn in self._swatch_btns.items():
            btn.configure(
                border_color=COLORS["accent_cyan"]
                if code == self._overlay_bg_color.lower()
                else COLORS["card_border"]
            )
