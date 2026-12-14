<div align="center">

<img src="assets/icon.ico" alt="RegionSync Icon" width="84" />

# 🌐 RegionSync

**One-Click Windows Timezone, GeoLocation & Region Synchronizer for VPN Users (with Live Taskbar Clock)**

*همگام‌سازی یک‌کلیک تایم‌زون، لوکیشن و ریجن ویندوز با IP فعلی VPN (همراه ساعت زنده تسکبار)*

[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-4ade80.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-c084fc.svg)](https://www.microsoft.com/windows)
[![Release](https://img.shields.io/badge/Release-v1.2.1-fbbf24.svg)](https://github.com/MahdiHpg/RegionSync-tool/releases/latest)

[💿 Download Installer (Setup.exe)](https://github.com/MahdiHpg/RegionSync-tool/releases/latest) • [📦 Portable EXE](https://github.com/MahdiHpg/RegionSync-tool/releases/latest) • [🇮🇷 مستندات کامل فارسی](README.fa.md) • [🐛 Report Bug](.github/ISSUE_TEMPLATE/bug_report.md)

</div>

---

<details>
<summary><b>🇮🇷 مستندات و آموزش کامل فارسی (برای باز / بسته شدن کلیک کنید)</b></summary>

<div dir="rtl">

## 🎯 این ابزار چه مشکلی را حل می‌کند؟

بسیاری از سرویس‌ها و برنامه‌های ویندوزی (مثل Microsoft Store، Xbox، برخی ابزارهای هوش مصنوعی و پلتفرم‌های حساس به منطقه) حتی با VPN روشن هم درست کار نمی‌کنند؛ چون **ساعت، تایم‌زون و ریجن ویندوز** با کشورِ آیپی VPN هم‌خوانی ندارد.

**RegionSync** یک ویجت سبک روی دسکتاپ (و تسکبار ویندوز) است که:
1. همیشه **ساعت زنده‌ی تهران** (یا هر شهر منتخب شما) را نمایش می‌دهد — حتی وقتی ساعت ویندوز روی کشور دیگری تنظیم شده باشد!
2. با **یک کلیک** آیپی VPN را تشخیص می‌دهد و **Timezone**، **GeoLocation** و **Regional Format** ویندوز را دقیقاً مطابق کشور VPN تنظیم می‌کند.
3. هنگام مینیمایز، با ظاهر **کپی برابر اصل ساعت ویندوز ۱۱** روی ساعت تسکبار قرار می‌گیرد و ساعت (`12h` / `24h`) و تاریخ شمسی (`1405/09/06`) را نمایش می‌دهد.

## 📦 نصب آسان (بدون نیاز به هیچ پیش‌نیازی)

برای استفاده از برنامه به **هیچ پیش‌نیازی** (حتی Python یا فونت اضافه) نیاز ندارید:

1. **روش پیشنهادی — نصاب ویندوزی (`RegionSync-Setup-1.2.0.exe`):**
   - فایل نصاب را از بخش [Releases](https://github.com/MahdiHpg/RegionSync-tool/releases) دانلود و اجرا کنید (چند کلیک ساده: Next → Install).
   - شورتکات دسکتاپ و منوی Start ساخته می‌شود و می‌توانید اجرای خودکار با ویندوز را هم همان لحظه فعال کنید.
2. **روش پرتابل — فایل تکی (`RegionSync.exe`):**
   - بدون نصب، فقط فایل `RegionSync.exe` را دانلود و اجرا کنید (پنجره‌ی UAC ویندوز را تأیید کنید).

## 📖 آموزش کامل تمام بخش‌های برنامه

### ۱. نوار بالای ویجت (Navbar)
- **`🌐 RegionSync` و نشانگر `[ADMIN]` / `🔓 ادمین`:** وضعیت دسترسی ادمین را نشان می‌دهد (ویندوز برای تغییر تایم‌زون به دسترسی ادمین نیاز دارد). اگر ادمین نبودید، با کلیک روی `🔓 ادمین` دسترسی را فعال کنید.
- **دکمه‌ی `EN / فا`:** تغییر آنی زبان بین **فارسی** و **English** مستقیم از نوار بالا!
- **دکمه‌ی `📌` (پین):** فعال/غیرفعال کردن حالت **همیشه بالای پنجره‌ها (Always on Top)**.
- **دکمه‌ی `⚙` (تنظیمات):** باز کردن پنل تنظیمات کامل برنامه.
- **دکمه‌ی `▾ / ▸` (حالت فشرده):** جمع‌کردن بخش‌های پایینی تا فقط ساعت زنده روی صفحه بماند.
- **دکمه‌ی `—` (مینیمایز روی تسکبار):** مخفی‌کردن ویجت و نمایش **مینی‌ساعت هم‌استایل ویندوز ۱۱** روی ساعت تسکبار.
- **دکمه‌ی `✕` (بستن):** مینیمایز به System Tray (در صورت فعال‌بودن در تنظیمات) یا خروج کامل.

### ۲. کارت ساعت زنده (Reference Clock)
- ساعت و تاریخ زنده‌ی **شهر مرجع** (مثل تهران با تاریخ شمسی دقیق) را نمایش می‌دهد تا با تغییر ساعت ویندوز، ساعت واقعی خودتان را گم نکنید.
- در پایین همان کارت، **ساعت سیستم ویندوز** نمایش داده می‌شود تا اختلاف ساعت کشور VPN را همزمان ببینید.

### ۳. کارت وضعیت IP و VPN
- پس از اتصال VPN، آدرس **IP عمومی**، **موقعیت (کشور و شهر)** و **تایم‌زون مقصد** را خودکار تشخیص می‌دهد. با دکمه‌ی **`↻`** می‌توانید هر زمان دستی بروزرسانی کنید.

### ۴. بخش اکشن‌ها (Action Bar)
- **`🔄 همگام‌سازی ریجن با VPN`:** با یک کلیک تایم‌زون (`tzutil`)، لوکیشن ویندوز (`GeoID`) و فرمت منطقه‌ای (`Culture`) را بدون نیاز به ریستارت با کشور VPN هماهنگ می‌کند.
- **تیک `تغییر فرمت (Culture)`:** مشخص می‌کند که فرمت تاریخ/اعداد ویندوز هم تغییر کند یا خیر.
- **`🇮🇷 بازگشت به تهران`:** بعد از قطع VPN، با یک کلیک ویندوز را به تنظیمات اولیه‌ی تهران برمی‌گرداند.

### ۵. نوار وضعیت (Status Bar)
- تنظیم فعلی ویندوز (کشور و تایم‌زون فعال) و پیام نتیجه‌ی عملیات را نمایش می‌دهد.

### ۶. مینی‌ساعت روی تسکبار (حالت مینیمایز)
- پس از زدن **`—`** روی ساعت تسکبار ظاهر می‌شود:
  - **کلیک چپ:** باز کردن دوباره ویجت اصلی.
  - **کشیدن (Drag):** جابجایی روی تسکبار.
  - **گوشه‌ی پایین-راست (`⌟` هنگام هاور):** تغییر اندازه (ریسایز).
  - **تغییر رنگ پس‌زمینه:** از بخش تنظیمات (`⚙`) می‌توانید رنگ پس‌زمینه مینی‌ساعت را به هر رنگ دلخواهی (تیره، روشن یا رنگ سفارشی) تغییر دهید!

### ۷. منوی System Tray و پنل تنظیمات (`⚙`)
- **System Tray:** با کلیک راست روی آیکون کنار ساعت ویندوز به گزینه‌های **نمایش/مخفی**، **همگام‌سازی فوری**، **بازگشت به تهران** و **خروج** دسترسی دارید.
- **پنل تنظیمات:** تغییر زبان، فرمت `12h` / `24h`، انتخاب شهر مرجع، **رنگ پس‌زمینه ساعت مینیمایز**، **سلکتور فونت سایز با محدودیت min/max** برای برنامه (`10–15px`) و مینی‌ساعت (`9–16px`)، **بررسی و آپدیت مستقیم نسخه جدید (نصبی و پرتابل)**، اجرا با بالا آمدن ویندوز، مینیمایز به Tray، شروع مخفی و همگام‌سازی Culture.

</div>

</details>

---

<details open>
<summary><b>🇬🇧 English Documentation & Full User Guide (Click to Collapse / Expand)</b></summary>

## 🎯 Why RegionSync?

Many apps and services (Microsoft Store, Xbox App, regional software, AI tools, and strict web platforms) cross-check **more than just your IP address**. Even with a VPN connected, they fail or block access if your **Windows Timezone**, **Home Location (GeoID)**, or **Regional Format** still point to a different country.

**RegionSync** sits cleanly on your desktop or right over your Windows taskbar clock, keeps your **reference city clock** (e.g., Tehran) always visible, and syncs your entire Windows regional identity to your active VPN IP in **one click**.

## 📦 Installation (Zero Prerequisites!)

You do **not** need Python, fonts, or any external runtime installed:

1. **Recommended — Windows Installer (`RegionSync-Setup-1.2.0.exe`):**
   - Download from [Releases](https://github.com/MahdiHpg/RegionSync-tool/releases) and run the setup wizard.
   - Automatically installs RegionSync, adds Start Menu & Desktop shortcuts, and optionally enables auto-start on Windows boot.
2. **Portable — Single EXE (`RegionSync.exe`):**
   - Download and double-click `RegionSync.exe` anywhere without installation (accept the Windows UAC prompt).

## 📖 Complete Guide to Every Section

- **Top Navbar:** `[ADMIN]` / `🔓 Admin` elevation badge, instant **`EN / فا`** language switcher, **`📌`** Always on Top, **`⚙`** Settings, **`▾ / ▸`** Compact mode, **`—`** Minimize to Taskbar Clock, **`✕`** Close.
- **Live Reference Clock Card:** Displays your chosen Reference City (Jalali/Gregorian) alongside the Windows System Clock.
- **IP & VPN Status Card:** Auto-detects public IP, Country/City, and target Windows Timezone (`↻` to refresh).
- **Action Bar:** **`🔄 Sync Region with VPN`**, **`Sync Format (Culture)`** toggle, and **`🇮🇷 Restore Tehran`**.
- **Minimized Taskbar Clock Overlay:** Left-click to reopen, drag to move, drag `⌟` on hover to resize, and customize background color in Settings.
- **System Tray & Settings (`⚙`):** Right-click tray menu + full customization (Language, `12h`/`24h`, Reference City, Minimized Clock Background Color, Min/Max Font Size selectors for App & Mini Clock, Windows Startup, Tray behavior).

## 🖥️ Widget Preview

```text
╭────────────────────────────────────╮
│ 🌐 RegionSync [ADMIN] EN 📌 ⚙ ▾ — ✕│
├────────────────────────────────────┤
│  Tehran (IR)           10:30:45 PM │  <- Reference Clock (Always Accurate)
│  Friday, Nov 27, 2026              │
│  ────────────────────────────────  │
│  Windows System Clock    1:00 PM   │  <- Synced VPN System Time
├────────────────────────────────────┤
│  IP & VPN Status               ↻   │
│  Public IP         149.102.226.117 │
│  Location       [US] United States │
│  Target TZ   Eastern Standard Time │
├────────────────────────────────────┤
│  [ 🔄 Sync Region with VPN      ]  │
│  [ 🇮🇷 Restore Tehran ] [x] Culture│
├────────────────────────────────────┤
│  Current Windows State             │
│  US · Eastern Standard Time        │
│  Region & timezone synced!         │
╰────────────────────────────────────╯
```

## 🛠️ Run from Source & Tests

```bash
git clone https://github.com/MahdiHpg/RegionSync-tool.git
cd RegionSync
pip install -r requirements.txt
python main.py
```

Run unit tests:
```bash
python -m unittest discover -s tests -v
```

</details>

---

## 🔒 حریم خصوصی و امنیت | Privacy & Safety

- **بدون هیچ‌گونه ردیابی یا تله‌متری (Zero telemetry or tracking).**
- استعلام IP فقط هنگام اجرا، بروزرسانی دستی یا همگام‌سازی از `ip-api.com` (و جایگزین `ipwho.is`) انجام می‌شود.
- تنظیمات و بکاپ اولیه در `%LOCALAPPDATA%\RegionSync\` ذخیره می‌شوند.

## 👤 سازنده | Author

**مهدی حیدرپور (Mahdi Heydarpour)** — [mahdi-hp.ir](https://mahdi-hp.ir/) • [GitHub](https://github.com/MahdiHpg)

اگر این ابزار برایتان مفید بود، با دادن یک ⭐ در گیت‌هاب از پروژه حمایت کنید!

---

<!-- Search & Discovery Tags -->
**برچسب‌های جستجو / Search Keywords:**
`تغییر تایم زون ویندوز` · `هماهنگ سازی ساعت ویندوز با VPN` · `تغییر ریجن ویندوز` · `تنظیم لوکیشن ویندوز با آی پی` · `رفع خطای مایکروسافت استور با فیلترشکن` · `ساعت تهران روی تسکبار ویندوز 11` · `ویجت ساعت شمسی ویندوز` · `Windows Timezone Sync VPN` · `Auto Change Windows Region VPN` · `GeoLocation Sync Windows 11` · `Windows 11 Taskbar Clock Overlay` · `VPN Region Changer` · `tzutil GUI` · `Set-WinHomeLocation`
