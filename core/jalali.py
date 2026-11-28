"""تبدیل دقیق تاریخ میلادی به تقویم رسمی هجری شمسی (جلالی)."""

from datetime import datetime

PERSIAN_MONTHS = (
    "فروردین",
    "اردیبهشت",
    "خرداد",
    "تیر",
    "مرداد",
    "شهریور",
    "مهر",
    "آبان",
    "آذر",
    "دی",
    "بهمن",
    "اسفند",
)

# Monday=0 .. Sunday=6 در پایتون
PERSIAN_WEEKDAYS = (
    "دوشنبه",
    "سه‌شنبه",
    "چهارشنبه",
    "پنج‌شنبه",
    "جمعه",
    "شنبه",
    "یک‌شنبه",
)

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_persian_digits(text: str | int) -> str:
    """تبدیل ارقام انگلیسی به ارقام فارسی."""
    return str(text).translate(PERSIAN_DIGITS)


def gregorian_to_jalali(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """الگوریتم استاندارد تبدیل تاریخ میلادی به شمسی."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666
        + (365 * gy)
        + ((gy2 + 3) // 4)
        - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400)
        + gd
        + g_d_m[gm - 1]
    )
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)
    return jy, jm, jd


def format_jalali_date(dt: datetime) -> str:
    """خروجی خوانای تاریخ شمسی مثل: جمعه ۷ آذر ۱۴۰۵."""
    jy, jm, jd = gregorian_to_jalali(dt.year, dt.month, dt.day)
    weekday = PERSIAN_WEEKDAYS[dt.weekday()]
    month = PERSIAN_MONTHS[jm - 1]
    return f"{weekday} {to_persian_digits(jd)} {month} {to_persian_digits(jy)}"
