"""پشتیبانی کامل دوزبانه (فارسی و انگلیسی) و لیست شهرهای مرجع ساعت."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ClockCity:
    """تعریف شهر مرجع برای نمایش ساعت در ویجت و System Tray."""

    tz_iana: str
    name_fa: str
    name_en: str
    code: str


CLOCK_CITIES: tuple[ClockCity, ...] = (
    ClockCity("Asia/Tehran", "تهران", "Tehran", "IR"),
    ClockCity("Europe/London", "لندن", "London", "GB"),
    ClockCity("Europe/Berlin", "برلین", "Berlin", "DE"),
    ClockCity("Europe/Amsterdam", "آمستردام", "Amsterdam", "NL"),
    ClockCity("Europe/Paris", "پاریس", "Paris", "FR"),
    ClockCity("Europe/Istanbul", "استانبول", "Istanbul", "TR"),
    ClockCity("Asia/Dubai", "دبی", "Dubai", "AE"),
    ClockCity("America/New_York", "نیویورک", "New York", "US"),
    ClockCity("America/Los_Angeles", "لس‌آنجلس", "Los Angeles", "US"),
    ClockCity("America/Toronto", "تورنتو", "Toronto", "CA"),
    ClockCity("Asia/Tokyo", "توکیو", "Tokyo", "JP"),
    ClockCity("Asia/Singapore", "سنگاپور", "Singapore", "SG"),
    ClockCity("Australia/Sydney", "سیدنی", "Sydney", "AU"),
    ClockCity("UTC", "ساعت جهانی (UTC)", "UTC Global", "UTC"),
)


def get_city_by_tz(tz_iana: str) -> ClockCity:
    """یافتن مشخصات شهر براساس شناسه‌ی IANA."""
    for city in CLOCK_CITIES:
        if city.tz_iana == tz_iana:
            return city
    return CLOCK_CITIES[0]


TRANSLATIONS: dict[str, dict[str, str]] = {
    "fa": {
        "app_title": "RegionSync",
        "admin_badge": "ADMIN",
        "elevate_btn": "🔓 ادمین",
        "win_clock_label": "ساعت سیستم ویندوز",
        "ip_card_title": "وضعیت IP و VPN",
        "ip_label": "آدرس IP",
        "loc_label": "موقعیت",
        "tz_label": "تایم‌زون",
        "detecting": "در حال بررسی...",
        "no_internet": "عدم دسترسی به اینترنت",
        "sync_btn": "🔄  همگام‌سازی ریجن با VPN",
        "sync_busy": "⏳  در حال اعمال تنظیمات...",
        "restore_btn": "🇮🇷 بازگشت به تهران",
        "culture_chk": "تغییر فرمت (Culture)",
        "sys_state_label": "تنظیم فعلی ویندوز",
        "ready_msg": "آماده‌ی همگام‌سازی",
        "checking_msg": "در حال بررسی IP و اعمال تنظیمات...",
        "restoring_msg": "در حال بازگردانی به تنظیمات تهران...",
        "restored_ok": "تنظیمات به تهران بازگردانده شد",
        "sync_ok": "همگام‌سازی کامل با موفقیت انجام شد",
        "need_admin": "برای تغییر تایم‌زون دسترسی Administrator لازم است",
        "elevate_cancelled": "اجرا با دسترسی Admin لغو شد",
        "ip_failed": "دریافت اطلاعات IP ناموفق بود",
        "conn_error": "خطا در اتصال",
        "settings_title": "⚙️ تنظیمات",
        "back_btn": "بازگشت",
        "lang_label": "زبان برنامه",
        "hour_format_label": "فرمت ساعت",
        "city_label": "ساعت شهر مرجع (ویجت و تسکبار)",
        "startup_switch": "اجرا با بالا آمدن ویندوز",
        "tray_switch": "مینیمایز کنار ساعت ویندوز (Tray)",
        "start_min_switch": "شروع مخفی در کنار ساعت ویندوز",
        "culture_switch_set": "همگام‌سازی Regional Format (Culture)",
        "overlay_bg_label": "رنگ پس‌زمینه ساعت مینیمایز",
        "custom_color_btn": "🎨 رنگ دلخواه",
        "app_font_label": "اندازه فونت برنامه (۱۰ تا ۱۵)",
        "overlay_font_label": "اندازه فونت مینی‌ساعت (۹ تا ۱۶)",
        "check_update_btn": "🔄 بررسی آپدیت",
        "checking_update": "در حال بررسی نسخه جدید...",
        "up_to_date": "برنامه به آخرین نسخه به‌روز است",
        "update_available": "نسخه‌ی جدید v{ver} آماده است!",
        "update_now_btn": "⬇ آپدیت مستقیم",
        "downloading_update": "در حال دانلود آپدیت... {pct}%",
        "applying_update": "در حال اعمال آپدیت و اجرای مجدد...",
        "update_err": "خطا در بررسی یا دانلود آپدیت",
        "settings_saved": "تنظیمات ذخیره شد",
        "startup_on": "اجرای خودکار با ویندوز فعال شد",
        "startup_off": "اجرای خودکار با ویندوز غیرفعال شد",
        "startup_err": "خطا در تنظیم استارتاپ ویندوز",
        "tray_show": "نمایش / مخفی کردن ویجت",
        "tray_sync": "همگام‌سازی فوری با VPN",
        "tray_restore": "بازگشت به تهران",
        "tray_quit": "خروج کامل",
        "tray_hint": "ویجت کنار ساعت ویندوز فعال است",
    },
    "en": {
        "app_title": "RegionSync",
        "admin_badge": "ADMIN",
        "elevate_btn": "🔓 Admin",
        "win_clock_label": "Windows System Clock",
        "ip_card_title": "IP & VPN Status",
        "ip_label": "Public IP",
        "loc_label": "Location",
        "tz_label": "Target TZ",
        "detecting": "Detecting...",
        "no_internet": "No internet access",
        "sync_btn": "🔄  Sync Region with VPN",
        "sync_busy": "⏳  Applying settings...",
        "restore_btn": "🇮🇷 Restore Tehran",
        "culture_chk": "Sync Format (Culture)",
        "sys_state_label": "Current Windows State",
        "ready_msg": "Ready to sync",
        "checking_msg": "Checking IP & applying region settings...",
        "restoring_msg": "Restoring Tehran timezone...",
        "restored_ok": "Restored to Tehran defaults",
        "sync_ok": "Region & timezone synced successfully",
        "need_admin": "Administrator privileges required for timezone",
        "elevate_cancelled": "Admin elevation was cancelled",
        "ip_failed": "Failed to detect public IP",
        "conn_error": "Connection error",
        "settings_title": "⚙️ Settings",
        "back_btn": "Back",
        "lang_label": "Language",
        "hour_format_label": "Clock Format",
        "city_label": "Reference Clock City (Widget & Taskbar)",
        "startup_switch": "Run on Windows Startup",
        "tray_switch": "Minimize to System Tray",
        "start_min_switch": "Start minimized in Tray",
        "culture_switch_set": "Sync Regional Format (Culture)",
        "overlay_bg_label": "Minimized Clock Background",
        "custom_color_btn": "🎨 Custom",
        "app_font_label": "App Font Size (10–15px)",
        "overlay_font_label": "Mini Clock Font Size (9–16px)",
        "check_update_btn": "🔄 Check Updates",
        "checking_update": "Checking for updates...",
        "up_to_date": "You are on the latest version",
        "update_available": "New version v{ver} is available!",
        "update_now_btn": "⬇ Update Now",
        "downloading_update": "Downloading update... {pct}%",
        "applying_update": "Applying update & restarting...",
        "update_err": "Failed to check or download update",
        "settings_saved": "Settings saved",
        "startup_on": "Windows startup enabled",
        "startup_off": "Windows startup disabled",
        "startup_err": "Failed to update Windows startup",
        "tray_show": "Show / Hide Widget",
        "tray_sync": "Quick Sync with VPN",
        "tray_restore": "Restore Tehran",
        "tray_quit": "Quit Completely",
        "tray_hint": "Running in Windows System Tray",
    },
}


def t(lang: str, key: str) -> str:
    """دریافت متن ترجمه‌شده براساس کلید و زبان."""
    table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return table.get(key, TRANSLATIONS["en"].get(key, key))
