"""نگاشت تایم‌زون‌های استاندارد IANA به شناسه‌ی تایم‌زون ویندوز و کد کشور (GeoID)."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# مپینگ IANA به Windows Time Zone ID
IANA_TO_WINDOWS_TZ: dict[str, str] = {
    # ایران و خاورمیانه
    "Asia/Tehran": "Iran Standard Time",
    "Asia/Dubai": "Arabian Standard Time",
    "Asia/Muscat": "Arabian Standard Time",
    "Asia/Riyadh": "Arab Standard Time",
    "Asia/Kuwait": "Arab Standard Time",
    "Asia/Qatar": "Arab Standard Time",
    "Asia/Bahrain": "Arab Standard Time",
    "Asia/Baghdad": "Arabic Standard Time",
    "Asia/Amman": "Jordan Standard Time",
    "Asia/Beirut": "Middle East Standard Time",
    "Asia/Damascus": "Syria Standard Time",
    "Asia/Jerusalem": "Israel Standard Time",
    "Asia/Baku": "Azerbaijan Standard Time",
    "Asia/Tbilisi": "Georgian Standard Time",
    "Asia/Yerevan": "Caucasus Standard Time",
    "Asia/Kabul": "Afghanistan Standard Time",
    "Europe/Istanbul": "Turkey Standard Time",
    "Asia/Istanbul": "Turkey Standard Time",
    # اروپا
    "Europe/London": "GMT Standard Time",
    "Europe/Dublin": "GMT Standard Time",
    "Europe/Lisbon": "GMT Standard Time",
    "Europe/Berlin": "W. Europe Standard Time",
    "Europe/Amsterdam": "W. Europe Standard Time",
    "Europe/Vienna": "W. Europe Standard Time",
    "Europe/Zurich": "W. Europe Standard Time",
    "Europe/Stockholm": "W. Europe Standard Time",
    "Europe/Rome": "W. Europe Standard Time",
    "Europe/Oslo": "W. Europe Standard Time",
    "Europe/Paris": "Romance Standard Time",
    "Europe/Brussels": "Romance Standard Time",
    "Europe/Madrid": "Romance Standard Time",
    "Europe/Copenhagen": "Romance Standard Time",
    "Europe/Prague": "Central Europe Standard Time",
    "Europe/Budapest": "Central Europe Standard Time",
    "Europe/Belgrade": "Central Europe Standard Time",
    "Europe/Ljubljana": "Central Europe Standard Time",
    "Europe/Bratislava": "Central Europe Standard Time",
    "Europe/Warsaw": "Central European Standard Time",
    "Europe/Zagreb": "Central European Standard Time",
    "Europe/Sarajevo": "Central European Standard Time",
    "Europe/Skopje": "Central European Standard Time",
    "Europe/Helsinki": "FLE Standard Time",
    "Europe/Kiev": "FLE Standard Time",
    "Europe/Kyiv": "FLE Standard Time",
    "Europe/Riga": "FLE Standard Time",
    "Europe/Sofia": "FLE Standard Time",
    "Europe/Tallinn": "FLE Standard Time",
    "Europe/Vilnius": "FLE Standard Time",
    "Europe/Athens": "GTB Standard Time",
    "Europe/Bucharest": "GTB Standard Time",
    "Europe/Chisinau": "E. Europe Standard Time",
    "Europe/Moscow": "Russian Standard Time",
    "Europe/Minsk": "Belarus Standard Time",
    "Europe/Samara": "Russia Time Zone 3",
    # آمریکای شمالی
    "America/New_York": "Eastern Standard Time",
    "America/Detroit": "Eastern Standard Time",
    "America/Toronto": "Eastern Standard Time",
    "America/Montreal": "Eastern Standard Time",
    "America/Indiana/Indianapolis": "US Eastern Standard Time",
    "America/Chicago": "Central Standard Time",
    "America/Winnipeg": "Central Standard Time",
    "America/Mexico_City": "Central Standard Time (Mexico)",
    "America/Denver": "Mountain Standard Time",
    "America/Edmonton": "Mountain Standard Time",
    "America/Phoenix": "US Mountain Standard Time",
    "America/Los_Angeles": "Pacific Standard Time",
    "America/Vancouver": "Pacific Standard Time",
    "America/Tijuana": "Pacific Standard Time (Mexico)",
    "America/Anchorage": "Alaskan Standard Time",
    "Pacific/Honolulu": "Hawaiian Standard Time",
    "America/Halifax": "Atlantic Standard Time",
    "America/St_Johns": "Newfoundland Standard Time",
    # آمریکای جنوبی
    "America/Sao_Paulo": "E. South America Standard Time",
    "America/Argentina/Buenos_Aires": "Argentina Standard Time",
    "America/Santiago": "Pacific SA Standard Time",
    "America/Bogota": "SA Pacific Standard Time",
    "America/Lima": "SA Pacific Standard Time",
    "America/Caracas": "Venezuela Standard Time",
    # آسیا و اقیانوسیه
    "Asia/Tokyo": "Tokyo Standard Time",
    "Asia/Seoul": "Korea Standard Time",
    "Asia/Singapore": "Singapore Standard Time",
    "Asia/Kuala_Lumpur": "Singapore Standard Time",
    "Asia/Hong_Kong": "China Standard Time",
    "Asia/Shanghai": "China Standard Time",
    "Asia/Taipei": "Taipei Standard Time",
    "Asia/Bangkok": "SE Asia Standard Time",
    "Asia/Jakarta": "SE Asia Standard Time",
    "Asia/Ho_Chi_Minh": "SE Asia Standard Time",
    "Asia/Manila": "Singapore Standard Time",
    "Asia/Kolkata": "India Standard Time",
    "Asia/Calcutta": "India Standard Time",
    "Asia/Karachi": "Pakistan Standard Time",
    "Asia/Dhaka": "Bangladesh Standard Time",
    "Asia/Tashkent": "West Asia Standard Time",
    "Asia/Almaty": "Qyzylorda Standard Time",
    "Asia/Kathmandu": "Nepal Standard Time",
    "Asia/Colombo": "Sri Lanka Standard Time",
    "Australia/Sydney": "AUS Eastern Standard Time",
    "Australia/Melbourne": "AUS Eastern Standard Time",
    "Australia/Brisbane": "E. Australia Standard Time",
    "Australia/Perth": "W. Australia Standard Time",
    "Australia/Adelaide": "Cen. Australia Standard Time",
    "Pacific/Auckland": "New Zealand Standard Time",
    # آفریقا
    "Africa/Cairo": "Egypt Standard Time",
    "Africa/Johannesburg": "South Africa Standard Time",
    "Africa/Nairobi": "E. Africa Standard Time",
    "Africa/Casablanca": "Morocco Standard Time",
    "Africa/Lagos": "W. Central Africa Standard Time",
    # جهانی
    "UTC": "UTC",
    "Etc/UTC": "UTC",
}

# GeoID رسمی ویندوز و Culture انگلیسی/مناسب برای کشورهای پرکاربرد
COUNTRY_REGION_MAP: dict[str, tuple[int, str]] = {
    "IR": (116, "en-US"),
    "US": (244, "en-US"),
    "GB": (242, "en-GB"),
    "DE": (94, "en-DE"),
    "NL": (176, "en-NL"),
    "FR": (84, "fr-FR"),
    "CA": (39, "en-CA"),
    "TR": (235, "tr-TR"),
    "AE": (224, "en-AE"),
    "JP": (122, "ja-JP"),
    "SG": (215, "en-SG"),
    "SE": (221, "en-SE"),
    "CH": (223, "en-CH"),
    "FI": (77, "en-FI"),
    "AU": (12, "en-AU"),
    "AT": (14, "en-AT"),
    "BE": (21, "en-BE"),
    "DK": (61, "en-DK"),
    "NO": (177, "nb-NO"),
    "PL": (191, "pl-PL"),
    "IT": (118, "it-IT"),
    "ES": (217, "es-ES"),
    "PT": (193, "pt-PT"),
    "IE": (68, "en-IE"),
    "RU": (203, "ru-RU"),
    "UA": (241, "uk-UA"),
    "BR": (32, "pt-BR"),
    "IN": (113, "en-IN"),
    "KR": (134, "ko-KR"),
    "HK": (104, "en-HK"),
    "TW": (237, "zh-TW"),
    "GR": (98, "el-GR"),
    "CZ": (75, "cs-CZ"),
    "RO": (200, "ro-RO"),
    "HU": (109, "hu-HU"),
    "BG": (35, "bg-BG"),
    "IL": (117, "en-IL"),
    "NZ": (183, "en-NZ"),
    "ZA": (209, "en-ZA"),
    "MY": (167, "en-MY"),
    "ID": (111, "id-ID"),
    "TH": (227, "th-TH"),
    "VN": (251, "vi-VN"),
    "SA": (205, "ar-SA"),
    "QA": (197, "ar-QA"),
    "OM": (164, "ar-OM"),
    "AM": (7, "hy-AM"),
    "AZ": (5, "az-Latn-AZ"),
    "GE": (88, "ka-GE"),
}

# فال‌بک براساس آفست استاندارد UTC (بر حسب دقیقه) برای تایم‌زون‌های نادر
OFFSET_MINUTES_FALLBACK: dict[int, str] = {
    -720: "Dateline Standard Time",
    -660: "UTC-11",
    -600: "Hawaiian Standard Time",
    -540: "Alaskan Standard Time",
    -480: "Pacific Standard Time",
    -420: "Mountain Standard Time",
    -360: "Central Standard Time",
    -300: "Eastern Standard Time",
    -240: "Atlantic Standard Time",
    -210: "Newfoundland Standard Time",
    -180: "E. South America Standard Time",
    -120: "UTC-02",
    -60: "Azores Standard Time",
    0: "GMT Standard Time",
    60: "W. Europe Standard Time",
    120: "GTB Standard Time",
    180: "Turkey Standard Time",
    210: "Iran Standard Time",
    240: "Arabian Standard Time",
    270: "Afghanistan Standard Time",
    300: "West Asia Standard Time",
    330: "India Standard Time",
    345: "Nepal Standard Time",
    360: "Central Asia Standard Time",
    390: "Myanmar Standard Time",
    420: "SE Asia Standard Time",
    480: "China Standard Time",
    540: "Tokyo Standard Time",
    570: "Cen. Australia Standard Time",
    600: "AUS Eastern Standard Time",
    660: "Central Pacific Standard Time",
    720: "New Zealand Standard Time",
    780: "Tonga Standard Time",
}


def resolve_windows_timezone(iana_tz: str, offset_seconds: int = 0) -> str:
    """تبدیل شناسه‌ی تایم‌زون IANA به شناسه‌ی معتبر ویندوز."""
    if iana_tz in IANA_TO_WINDOWS_TZ:
        return IANA_TO_WINDOWS_TZ[iana_tz]

    # تلاش برای محاسبه آفست پایه بدون DST در صورت وجود در tzdata
    try:
        tz = ZoneInfo(iana_tz)
        jan_offset = datetime(2026, 1, 15, tzinfo=tz).utcoffset()
        if jan_offset is not None:
            minutes = int(jan_offset.total_seconds() // 60)
            if minutes in OFFSET_MINUTES_FALLBACK:
                return OFFSET_MINUTES_FALLBACK[minutes]
    except Exception:
        pass

    offset_minutes = round(offset_seconds / 60)
    return OFFSET_MINUTES_FALLBACK.get(offset_minutes, "UTC")


def format_utc_offset(offset_seconds: int) -> str:
    """فرمت خوانا مثل UTC+03:30 یا UTC-05:00."""
    sign = "+" if offset_seconds >= 0 else "-"
    total_minutes = abs(offset_seconds) // 60
    hours, minutes = divmod(total_minutes, 60)
    if minutes:
        return f"UTC{sign}{hours:02d}:{minutes:02d}"
    return f"UTC{sign}{hours}"
