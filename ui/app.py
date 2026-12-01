"""پنجره‌ی اصلی ویجت RegionSync با پشتیبانی دوزبانه، تنظیمات و System Tray."""

import ctypes
from pathlib import Path
import sys
import threading
import customtkinter as ctk

from core.i18n import t
from core.ip_detector import IPGeoInfo, detect_ip_geo
from core.region_sync import (
    apply_region_sync,
    get_current_system_region,
    is_admin,
    relaunch_as_admin,
    restore_tehran_region,
)
from core.settings import AppSettings, load_settings, save_settings
from core.startup import is_startup_enabled, set_startup_enabled
from core.tz_mapping import resolve_windows_timezone
from core.updater import (
    UpdateInfo,
    check_for_update,
    download_update,
    launch_update_and_prepare_exit,
)
from ui.action_bar import ActionBar
from ui.clock_card import ClockCard
from ui.header_bar import HeaderBar
from ui.ip_card import IPCard
from ui.settings_view import SettingsView
from ui.status_bar import StatusBar
from ui.taskbar_clock import TaskbarClockOverlay
from ui.theme import COLORS, CORNER_RADIUS, WINDOW_WIDTH, load_bundled_fonts
from ui.tray_manager import TrayManager

COMPACT_HEIGHT = 204
MIN_WINDOW_W = 375
MIN_WINDOW_H = 380
MAX_WINDOW_W = 680
MAX_WINDOW_H = 820


class RegionSyncApp(ctk.CTk):
    """ویجت شناور همیشه-بالا با ساعت زنده در کنار آیکون‌های ویندوز (System Tray)."""

    def __init__(self, start_minimized: bool = False) -> None:
        super().__init__()

        ctk.set_appearance_mode("dark")
        load_bundled_fonts()
        self._settings: AppSettings = load_settings()
        self._settings.run_on_startup = is_startup_enabled()

        self._is_topmost = True
        self._is_compact = False
        self._showing_settings = False
        self._is_busy = False
        self._is_updating = False
        self._latest_ip: IPGeoInfo | None = None
        self._latest_update: UpdateInfo | None = None
        self._last_fg_hwnd = 0
        self._drag_x = 0
        self._drag_y = 0
        self._drag_win_x = 0
        self._drag_win_y = 0
        self._dragging = False
        self._tick_count = 0
        self._win_w = max(MIN_WINDOW_W, min(MAX_WINDOW_W, self._settings.window_width))
        self._win_h = max(MIN_WINDOW_H, min(MAX_WINDOW_H, self._settings.window_height))
        self._resizing = False
        self._resize_start_x = 0
        self._resize_start_y = 0
        self._resize_start_w = self._win_w
        self._resize_start_h = self._win_h

        self._configure_window()
        self._build_ui()

        self.taskbar_clock = TaskbarClockOverlay(
            self,
            lang=self._settings.language,
            clock_tz=self._settings.clock_timezone,
            use_24h=self._settings.use_24h,
            saved_x=self._settings.overlay_x,
            saved_y=self._settings.overlay_y,
            saved_w=self._settings.overlay_width,
            saved_h=self._settings.overlay_height,
            bg_color=self._settings.overlay_bg_color,
            base_font_size=self._settings.overlay_font_size,
            on_click_open=self._show_from_tray,
            on_geometry_save=self._on_overlay_geometry_saved,
        )

        self.tray = TrayManager(
            lang=self._settings.language,
            clock_tz=self._settings.clock_timezone,
            dispatch_ui=lambda fn: self.after(0, fn),
            on_toggle_window=self._toggle_visibility,
            on_quick_sync=self._handle_sync_click,
            on_restore_tehran=self._handle_restore_click,
            on_quit=self._quit_completely,
        )
        self.tray.start()

        self._start_clock_loop()
        self._refresh_system_status()
        self.refresh_ip_async()
        self.after(4000, lambda: self.check_updates_async(silent=True))

        if start_minimized or self._settings.start_minimized:
            self.after(50, self._hide_to_tray)

    def _configure_window(self) -> None:
        self.title("RegionSync")
        base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        icon_path = base_dir / "assets" / "icon.ico"
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
            except Exception:
                pass

        screen_w = self.winfo_screenwidth()
        default_x = max(16, screen_w - self._win_w - 24)
        default_y = 36
        x_pos = self._settings.window_x if self._settings.window_x is not None else default_x
        y_pos = self._settings.window_y if self._settings.window_y is not None else default_y
        self.geometry(f"{self._win_w}x{self._win_h}+{x_pos}+{y_pos}")

        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", 1.0)

        t_key = COLORS["transparent_key"]
        self.configure(fg_color=t_key)
        self.wm_attributes("-transparentcolor", t_key)

    def _build_ui(self) -> None:
        lang = self._settings.language
        self.card = ctk.CTkFrame(
            self,
            fg_color=COLORS["card_bg"],
            corner_radius=CORNER_RADIUS,
            border_width=1,
            border_color=COLORS["card_border"],
        )
        self.card.pack(fill="both", expand=True, padx=4, pady=4)

        self.header = HeaderBar(
            self.card,
            lang=lang,
            is_admin_mode=is_admin(),
            on_toggle_topmost=self._toggle_topmost,
            on_toggle_language=self._toggle_language,
            on_toggle_settings=self._toggle_settings,
            on_minimize_tray=self._hide_to_tray,
            on_toggle_compact=self._toggle_compact,
            on_elevate=self._handle_elevate,
            on_close=self._handle_close_btn,
        )
        self.header.pack(fill="x", padx=8, pady=(8, 4))
        self.header.bind_drag(self._start_drag, self._on_drag)

        self.clock_card = ClockCard(
            self.card,
            lang=lang,
            clock_tz=self._settings.clock_timezone,
            use_24h=self._settings.use_24h,
        )
        self.clock_card.pack(fill="x", padx=12, pady=(2, 8))

        self.body_frame = ctk.CTkScrollableFrame(
            self.card,
            fg_color="transparent",
            scrollbar_button_color=COLORS["btn_secondary_hover"],
            scrollbar_button_hover_color=COLORS["accent_cyan"],
        )
        self.body_frame.pack(fill="both", expand=True, padx=4, pady=(0, 8))

        self.update_banner = ctk.CTkFrame(
            self.body_frame,
            fg_color="#0c2a42",
            corner_radius=10,
            border_width=1,
            border_color=COLORS["accent_cyan"],
        )
        self.update_banner_lbl = ctk.CTkLabel(
            self.update_banner,
            text="",
            font=ctk.CTkFont(family="Vazirmatn", size=11, weight="bold"),
            text_color=COLORS["accent_cyan"],
        )
        self.update_banner_lbl.pack(side="right", padx=(6, 10), pady=6)
        self.update_now_btn = ctk.CTkButton(
            self.update_banner,
            text="",
            command=self._start_direct_update,
            height=24,
            corner_radius=7,
            fg_color=COLORS["accent_cyan"],
            hover_color=COLORS["accent_cyan_hover"],
            text_color="#082f49",
            font=ctk.CTkFont(family="Vazirmatn", size=10, weight="bold"),
        )
        self.update_now_btn.pack(side="left", padx=(8, 4), pady=6)

        self.ip_card = IPCard(
            self.body_frame, lang=lang, on_refresh=self.refresh_ip_async
        )
        self.ip_card.pack(fill="x", padx=8, pady=(0, 8))

        self.action_bar = ActionBar(
            self.body_frame,
            lang=lang,
            sync_culture=self._settings.sync_culture,
            on_sync=self._handle_sync_click,
            on_restore=self._handle_restore_click,
            on_culture_change=self._on_culture_toggle,
        )
        self.action_bar.pack(fill="x", padx=8, pady=(0, 8))

        self.status_bar = StatusBar(self.body_frame, lang=lang)
        self.status_bar.pack(fill="x", padx=8, pady=(0, 6))

        self.settings_view = SettingsView(
            self.card,
            settings=self._settings,
            on_back=self._toggle_settings,
            on_language_change=self._on_language_change,
            on_hour_format_change=self._on_hour_format_change,
            on_city_change=self._on_city_change,
            on_startup_toggle=self._on_startup_toggle,
            on_tray_toggle=self._on_tray_toggle,
            on_start_min_toggle=self._on_start_min_toggle,
            on_culture_toggle=self._on_culture_toggle,
            on_overlay_bg_change=self._on_overlay_bg_change,
            on_app_font_change=self._on_app_font_change,
            on_overlay_font_change=self._on_overlay_font_change,
            on_check_update=self._handle_manual_update_check,
        )
        self._apply_app_font_size(self._settings.app_font_size)

        # دستگیره‌ی ریسایز در گوشه‌ی پایین-راست ویجت
        self.resize_grip = ctk.CTkLabel(
            self.card,
            text="⌟",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["text_muted"],
            width=16,
            height=16,
            cursor="size_nw_se",
        )
        self.resize_grip.place(relx=1.0, rely=1.0, anchor="se", x=-4, y=-2)
        self.resize_grip.bind("<ButtonPress-1>", self._start_resize)
        self.resize_grip.bind("<B1-Motion>", self._on_resize)
        self.resize_grip.bind("<ButtonRelease-1>", self._end_resize)

        # فعال‌سازی جابجایی نرم از تمام بخش‌های غیرتعاملی ویجت
        self._bind_drag_recursive(self.card)

    def _bind_drag_recursive(self, widget) -> None:
        interactive_types = (
            ctk.CTkButton,
            ctk.CTkCheckBox,
            ctk.CTkSwitch,
            ctk.CTkOptionMenu,
            ctk.CTkSegmentedButton,
            ctk.CTkScrollbar,
        )
        if widget is self.resize_grip or isinstance(widget, interactive_types):
            return
        widget.bind("<ButtonPress-1>", self._start_drag, add="+")
        widget.bind("<B1-Motion>", self._on_drag, add="+")
        widget.bind("<ButtonRelease-1>", self._end_drag, add="+")
        for child in widget.winfo_children():
            self._bind_drag_recursive(child)

    def _start_drag(self, event) -> None:
        if self._resizing:
            return
        self._dragging = True
        self._drag_x = event.x_root
        self._drag_y = event.y_root
        self._drag_win_x = self.winfo_x()
        self._drag_win_y = self.winfo_y()

    def _on_drag(self, event) -> None:
        if not self._dragging or self._resizing:
            return
        new_x = self._drag_win_x + (event.x_root - self._drag_x)
        new_y = self._drag_win_y + (event.y_root - self._drag_y)
        self.geometry(f"+{new_x}+{new_y}")

    def _end_drag(self, _event) -> None:
        if not self._dragging:
            return
        self._dragging = False
        self._settings.window_x = self.winfo_x()
        self._settings.window_y = self.winfo_y()
        save_settings(self._settings)

    def _toggle_topmost(self) -> bool:
        self._is_topmost = not self._is_topmost
        self.attributes("-topmost", self._is_topmost)
        return self._is_topmost

    def _toggle_compact(self) -> None:
        if self._showing_settings:
            self._toggle_settings()
        self._is_compact = not self._is_compact
        self.header.set_compact_icon(self._is_compact)
        x, y = self.winfo_x(), self.winfo_y()
        if self._is_compact:
            self.body_frame.pack_forget()
            self.geometry(f"{self._win_w}x{COMPACT_HEIGHT}+{x}+{y}")
        else:
            self.body_frame.pack(fill="both", expand=True, padx=4, pady=(0, 8))
            self.geometry(f"{self._win_w}x{self._win_h}+{x}+{y}")

    def _toggle_settings(self) -> None:
        if self._is_compact:
            self._is_compact = False
            self.header.set_compact_icon(False)
            self.geometry(f"{self._win_w}x{self._win_h}+{self.winfo_x()}+{self.winfo_y()}")

        self._showing_settings = not self._showing_settings
        self.header.set_settings_active(self._showing_settings)
        if self._showing_settings:
            self.body_frame.pack_forget()
            self.settings_view.sync_vars(self._settings)
            self.settings_view.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        else:
            self.settings_view.pack_forget()
            self.body_frame.pack(fill="both", expand=True, padx=4, pady=(0, 8))

    def _hide_to_tray(self) -> None:
        self.withdraw()
        self.taskbar_clock.show_overlay()
        self._schedule_overlay_topmost()

    def _schedule_overlay_topmost(self) -> None:
        if self.state() != "withdrawn":
            return
        try:
            fg = ctypes.windll.user32.GetForegroundWindow()
            if fg != self._last_fg_hwnd:
                self._last_fg_hwnd = fg
                self.taskbar_clock.keep_on_top()
        except Exception:
            self.taskbar_clock.keep_on_top()
        self.after(300, self._schedule_overlay_topmost)

    def _show_from_tray(self) -> None:
        self.taskbar_clock.hide_overlay()
        self.deiconify()
        self.lift()
        self.attributes("-topmost", self._is_topmost)

    def _on_overlay_geometry_saved(self, x: int, y: int, w: int, h: int) -> None:
        self._settings.overlay_x = x
        self._settings.overlay_y = y
        self._settings.overlay_width = w
        self._settings.overlay_height = h
        save_settings(self._settings)

    def _start_resize(self, event) -> None:
        self._resizing = True
        self._resize_start_x = event.x_root
        self._resize_start_y = event.y_root
        self._resize_start_w = self._win_w
        self._resize_start_h = self._win_h

    def _on_resize(self, event) -> None:
        if not self._resizing:
            return
        new_w = max(MIN_WINDOW_W, min(MAX_WINDOW_W, self._resize_start_w + (event.x_root - self._resize_start_x)))
        new_h = max(MIN_WINDOW_H, min(MAX_WINDOW_H, self._resize_start_h + (event.y_root - self._resize_start_y)))
        self._win_w = new_w
        if not self._is_compact:
            self._win_h = new_h
            self.geometry(f"{new_w}x{new_h}")
        else:
            self.geometry(f"{new_w}x{COMPACT_HEIGHT}")

    def _end_resize(self, event) -> None:
        self._resizing = False
        self._settings.window_width = self._win_w
        self._settings.window_height = self._win_h
        save_settings(self._settings)

    def _toggle_visibility(self) -> None:
        if self.state() == "withdrawn":
            self._show_from_tray()
        else:
            self._hide_to_tray()

    def _handle_close_btn(self) -> None:
        if self._settings.minimize_to_tray:
            self._hide_to_tray()
        else:
            self._quit_completely()

    def _quit_completely(self) -> None:
        self.taskbar_clock.hide_overlay()
        self.tray.stop()
        self.destroy()

    def _toggle_language(self) -> None:
        next_lang = "en" if self._settings.language == "fa" else "fa"
        self._on_language_change(next_lang)

    def _on_language_change(self, lang: str) -> None:
        self._settings.language = lang
        save_settings(self._settings)
        self.header.apply_language(lang)
        self.clock_card.apply_config(lang, self._settings.clock_timezone, self._settings.use_24h)
        self.ip_card.apply_language(lang)
        self.action_bar.apply_language(lang)
        self.status_bar.apply_language(lang)
        self.settings_view.apply_language(lang, self._settings.clock_timezone)
        self.taskbar_clock.set_config(lang, self._settings.clock_timezone, self._settings.use_24h)
        self.tray.set_config(lang, self._settings.clock_timezone)
        if self._latest_update and self._latest_update.has_update:
            self._render_update_banner(self._latest_update)

    def _on_hour_format_change(self, use_24h: bool) -> None:
        self._settings.use_24h = use_24h
        save_settings(self._settings)
        self.clock_card.apply_config(
            self._settings.language, self._settings.clock_timezone, use_24h
        )
        self.taskbar_clock.set_config(
            self._settings.language, self._settings.clock_timezone, use_24h
        )

    def _on_city_change(self, tz_iana: str) -> None:
        self._settings.clock_timezone = tz_iana
        save_settings(self._settings)
        self.clock_card.apply_config(self._settings.language, tz_iana, self._settings.use_24h)
        self.taskbar_clock.set_config(self._settings.language, tz_iana, self._settings.use_24h)
        self.tray.set_config(self._settings.language, tz_iana)

    def _on_startup_toggle(self, enabled: bool) -> None:
        ok, _ = set_startup_enabled(
            enabled, start_minimized=self._settings.start_minimized
        )
        if ok:
            self._settings.run_on_startup = enabled
            save_settings(self._settings)
            msg_key = "startup_on" if enabled else "startup_off"
            self.status_bar.set_message(
                t(self._settings.language, msg_key), "success", msg_key=msg_key
            )
        else:
            self.settings_view.sync_vars(self._settings)
            self.status_bar.set_message(
                t(self._settings.language, "startup_err"), "error", msg_key="startup_err"
            )

    def _on_tray_toggle(self, enabled: bool) -> None:
        self._settings.minimize_to_tray = enabled
        save_settings(self._settings)

    def _on_start_min_toggle(self, enabled: bool) -> None:
        self._settings.start_minimized = enabled
        save_settings(self._settings)
        if self._settings.run_on_startup:
            set_startup_enabled(True, start_minimized=enabled)

    def _on_culture_toggle(self, enabled: bool) -> None:
        self._settings.sync_culture = enabled
        save_settings(self._settings)
        self.action_bar.set_sync_culture(enabled)
        self.settings_view.sync_vars(self._settings)

    def _on_overlay_bg_change(self, bg_color: str) -> None:
        self._settings.overlay_bg_color = bg_color
        save_settings(self._settings)
        self.taskbar_clock.set_bg_color(bg_color)

    def _apply_app_font_size(self, size: int) -> None:
        self.clock_card.apply_font_size(size)
        self.ip_card.apply_font_size(size)
        self.action_bar.apply_font_size(size)
        self.status_bar.apply_font_size(size)
        self.settings_view.apply_font_size(size)

    def _on_app_font_change(self, size: int) -> None:
        self._settings.app_font_size = size
        save_settings(self._settings)
        self._apply_app_font_size(size)

    def _on_overlay_font_change(self, size: int) -> None:
        self._settings.overlay_font_size = size
        save_settings(self._settings)
        self.taskbar_clock.set_font_size(size)

    def _handle_elevate(self) -> None:
        if relaunch_as_admin():
            self._quit_completely()
        else:
            self.status_bar.set_message(
                t(self._settings.language, "elevate_cancelled"),
                "warning",
                msg_key="elevate_cancelled",
            )

    def _start_clock_loop(self) -> None:
        self._tick_count += 1
        # آپدیت ساعت اصلی فقط وقتی پنجره نمایان است (کاهش مصرف CPU در حالت مینیمایز)
        if self.state() != "withdrawn":
            self.clock_card.refresh_clock()
        else:
            self.taskbar_clock.refresh_clock()

        self.tray.update_clock()
        self.after(1000, self._start_clock_loop)

    def _refresh_system_status(self) -> None:
        state = get_current_system_region()
        self.status_bar.update_system_state(state)

    def refresh_ip_async(self) -> None:
        if self._is_busy:
            return
        self.ip_card.set_loading()

        def worker() -> None:
            try:
                info = detect_ip_geo()
                self.after(0, lambda: self._on_ip_loaded(info))
            except Exception:
                self.after(0, self._on_ip_failed)

        threading.Thread(target=worker, daemon=True).start()

    def _on_ip_loaded(self, info: IPGeoInfo) -> None:
        self._latest_ip = info
        self.ip_card.set_info(info)

    def _on_ip_failed(self) -> None:
        lang = self._settings.language
        self.ip_card.set_error(t(lang, "no_internet"))
        self.status_bar.set_message(t(lang, "ip_failed"), "error", msg_key="ip_failed")

    def _handle_sync_click(self) -> None:
        if self._is_busy:
            return
        lang = self._settings.language
        self._is_busy = True
        self.action_bar.set_busy(True)
        self.ip_card.set_loading()
        self.status_bar.set_message(
            t(lang, "checking_msg"), "info", msg_key="checking_msg"
        )
        sync_culture = self.action_bar.should_sync_culture()

        def worker() -> None:
            try:
                info = detect_ip_geo()
                win_tz = resolve_windows_timezone(
                    info.timezone_iana, info.offset_seconds
                )
                result = apply_region_sync(
                    win_tz=win_tz,
                    country_code=info.country_code,
                    sync_culture=sync_culture,
                )
                self.after(0, lambda: self._on_sync_done(info, result))
            except Exception as exc:
                self.after(0, lambda: self._on_sync_error(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _handle_restore_click(self) -> None:
        if self._is_busy:
            return
        lang = self._settings.language
        self._is_busy = True
        self.action_bar.set_busy(True)
        self.status_bar.set_message(
            t(lang, "restoring_msg"), "info", msg_key="restoring_msg"
        )
        sync_culture = self.action_bar.should_sync_culture()

        def worker() -> None:
            result = restore_tehran_region(sync_culture=sync_culture)
            self.after(0, lambda: self._on_restore_done(result))

        threading.Thread(target=worker, daemon=True).start()

    def _on_sync_done(self, info: IPGeoInfo, result) -> None:
        lang = self._settings.language
        self._is_busy = False
        self.action_bar.set_busy(False)
        self._latest_ip = info
        self.ip_card.set_info(info)
        self._refresh_system_status()
        level = "success" if result.success else "warning"
        msg = (
            t(lang, result.message_key)
            if result.message_key != "raw"
            else result.message
        )
        self.status_bar.set_message(
            msg, level, msg_key=result.message_key if result.message_key != "raw" else ""
        )

    def _on_sync_error(self, err: str) -> None:
        lang = self._settings.language
        self._is_busy = False
        self.action_bar.set_busy(False)
        self.ip_card.set_error(t(lang, "conn_error"))
        self.status_bar.set_message(err.splitlines()[0], "error")

    def _on_restore_done(self, result) -> None:
        lang = self._settings.language
        self._is_busy = False
        self.action_bar.set_busy(False)
        self._refresh_system_status()
        level = "success" if result.success else "warning"
        key = "restored_ok" if result.success else result.message_key
        msg = t(lang, key) if key != "raw" else result.message
        self.status_bar.set_message(msg, level, msg_key=key if key != "raw" else "")

    def _handle_manual_update_check(self) -> None:
        if self._showing_settings:
            self._toggle_settings()
        self.check_updates_async(silent=False)

    def check_updates_async(self, silent: bool = True) -> None:
        if self._is_updating:
            return
        if not silent:
            lang = self._settings.language
            self.status_bar.set_message(
                t(lang, "checking_update"), "info", msg_key="checking_update"
            )

        def worker() -> None:
            try:
                info = check_for_update()
                self.after(0, lambda: self._on_update_checked(info, silent))
            except Exception:
                if not silent:
                    self.after(
                        0,
                        lambda: self.status_bar.set_message(
                            t(self._settings.language, "update_err"),
                            "error",
                            msg_key="update_err",
                        ),
                    )

        threading.Thread(target=worker, daemon=True).start()

    def _render_update_banner(self, info: UpdateInfo) -> None:
        lang = self._settings.language
        msg = t(lang, "update_available").format(ver=info.latest_version)
        self.update_banner_lbl.configure(text=f"🔔 {msg}")
        self.update_now_btn.configure(text=t(lang, "update_now_btn"))
        if not self.update_banner.winfo_ismapped():
            self.update_banner.pack(
                fill="x", padx=8, pady=(0, 8), before=self.ip_card
            )

    def _on_update_checked(self, info: UpdateInfo, silent: bool) -> None:
        lang = self._settings.language
        self._latest_update = info
        if info.has_update:
            self._render_update_banner(info)
            msg = t(lang, "update_available").format(ver=info.latest_version)
            self.status_bar.set_message(f"🔔 {msg}", "info")
            if silent:
                self.tray.notify(msg)
        elif not silent:
            self.status_bar.set_message(
                t(lang, "up_to_date"), "success", msg_key="up_to_date"
            )

    def _start_direct_update(self) -> None:
        if self._is_updating or not self._latest_update or not self._latest_update.has_update:
            return
        info = self._latest_update
        lang = self._settings.language
        self._is_updating = True
        self.update_now_btn.configure(state="disabled")
        self.status_bar.set_message(
            t(lang, "downloading_update").format(pct=0), "info"
        )

        def on_progress(pct: int) -> None:
            self.after(
                0,
                lambda p=pct: self.status_bar.set_message(
                    t(self._settings.language, "downloading_update").format(pct=p),
                    "info",
                ),
            )

        def worker() -> None:
            try:
                downloaded = download_update(info, on_progress=on_progress)
                self.after(0, lambda: self._apply_downloaded_update(downloaded, info))
            except Exception as exc:
                self.after(0, lambda e=str(exc): self._on_update_failed(e))

        threading.Thread(target=worker, daemon=True).start()

    def _apply_downloaded_update(self, downloaded_file, info: UpdateInfo) -> None:
        lang = self._settings.language
        self.status_bar.set_message(
            t(lang, "applying_update"), "success", msg_key="applying_update"
        )
        launch_update_and_prepare_exit(downloaded_file, info.is_installed)
        self.after(300, self._quit_completely)

    def _on_update_failed(self, err: str) -> None:
        self._is_updating = False
        self.update_now_btn.configure(state="normal")
        self.status_bar.set_message(
            f"{t(self._settings.language, 'update_err')}: {err.splitlines()[0]}",
            "error",
        )
