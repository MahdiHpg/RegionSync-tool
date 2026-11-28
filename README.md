<div align="center">

<img src="assets/icon.ico" alt="RegionSync Icon" width="84" />

# 🌐 RegionSync

**One-Click Windows Timezone, GeoLocation & Region Synchronizer for VPN Users**

[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-4ade80.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-c084fc.svg)](https://www.microsoft.com/windows)
[![Release](https://img.shields.io/badge/Release-v1.0.0-fbbf24.svg)](https://github.com/MahdiHpg/RegionSync-tool/releases/tag/v1.0.0)

[📦 Download EXE (v1.0.0)](https://github.com/MahdiHpg/RegionSync-tool/releases/tag/v1.0.0) • [🇮🇷 Persian Guide (README.fa.md)](README.fa.md) • [🐛 Report Bug](.github/ISSUE_TEMPLATE/bug_report.md)

</div>

---

<details open>
<summary><b>🇬🇧 English Documentation (Click to Collapse / Expand)</b></summary>

## 🎯 Why RegionSync?

Many apps and services (Microsoft Store, Xbox App, regional software, AI tools, and strict web platforms) cross-check **more than just your IP address**. Even with a VPN connected, they fail or block access if your **Windows Timezone**, **Home Location (GeoID)**, or **Regional Format** still point to a different country.

**RegionSync** sits cleanly on your desktop or right over your Windows taskbar clock, keeps your **reference city clock** (e.g., Tehran) always visible, and syncs your entire Windows regional identity to your active VPN IP in **one click**.

## ✨ Key Features

- **🔄 One-Click VPN Region Sync:** Detects your active VPN's public IP, country, and timezone, then applies Windows Timezone (`tzutil /s`), Home Location (`Set-WinHomeLocation`), and optional Regional Format (`Set-Culture`) with instant `WM_SETTINGCHANGE` broadcast.
- **🕒 Native Windows-Style Taskbar Clock:** Minimize the widget (`—`) to place a crisp, native-looking clock overlay right over the Windows taskbar clock — draggable and resizable (`⌟` grip on hover) with `12h`/`24h` format and Jalali/Gregorian dates.
- **🌍 Bilingual Interface (English / فارسی):** Instant live switching between English and Persian with bundled **Vazirmatn** fonts (no manual font installation needed).
- **🏙️ Customizable Reference City:** Choose Tehran, London, Berlin, Amsterdam, New York, Tokyo, Dubai, Istanbul, and more.
- **🚀 Self-Contained Windows Startup:** Enable in Settings (`⚙`) to automatically copy the EXE to `%LOCALAPPDATA%\Programs\RegionSync` and register a reliable Windows Task Scheduler startup task.
- **🇮🇷 One-Click Restore:** Saves a backup of your initial regional settings in `%LOCALAPPDATA%\RegionSync\region_backup.json` and restores Tehran defaults anytime.
- **📦 Standalone Single-File EXE:** Download `RegionSync.exe` from Releases — no Python or extra files required.

## 📖 How to Use

1. **Download & Run:** Download **`RegionSync.exe`** from [Releases](https://github.com/MahdiHpg/RegionSync-tool/releases/tag/v1.0.0) and double-click it (accept the Windows UAC prompt).
2. **Sync with VPN:** Connect your VPN, wait 1 second for automatic IP detection (or click `↻`), then click **`🔄 Sync Region with VPN`**.
3. **Minimize to Taskbar Clock:** Click **`—`** to hide the main widget and show the native Windows-style clock overlay over the taskbar clock. Left-click it to reopen, drag to move, or drag `⌟` on hover to resize.
4. **Settings (`⚙`):** Switch language (`فارسی / English`), toggle **`12h` / `24h`** format, pick your reference city, or enable **Run on Windows Startup**.
5. **Restore Tehran:** Click **`🇮🇷 Restore Tehran`** anytime to revert Windows back to your original state.

## 🖥️ Widget Preview

```text
╭────────────────────────────────────╮
│ 🌐 RegionSync [ADMIN]  📌 ⚙ ▾ — ✕ │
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

<details>
<summary><b>🇮🇷 مستندات و آموزش فارسی (برای باز / بسته شدن کلیک کنید)</b></summary>

<div dir="rtl">

## 🎯 این ابزار چه مشکلی را حل می‌کند؟

بسیاری از سرویس‌ها و برنامه‌های ویندوزی (مثل Microsoft Store، Xbox، برخی ابزارهای هوش مصنوعی و پلتفرم‌های حساس به منطقه) حتی با VPN روشن هم درست کار نمی‌کنند؛ چون **ساعت، تایم‌زون و ریجن ویندوز** با کشورِ آیپی VPN هم‌خوانی ندارد.

**RegionSync** یک ویجت سبک روی دسکتاپ (و تسکبار ویندوز) است که:
1. همیشه **ساعت زنده‌ی تهران** (یا هر شهر منتخب شما) را نمایش می‌دهد — حتی وقتی ساعت ویندوز روی کشور دیگری تنظیم شده باشد!
2. با **یک کلیک** آیپی VPN را تشخیص می‌دهد و **Timezone**، **GeoLocation** و **Regional Format** ویندوز را دقیقاً مطابق کشور VPN تنظیم می‌کند.
3. هنگام مینیمایز، با ظاهر **کپی برابر اصل ساعت ویندوز ۱۱** روی ساعت تسکبار قرار می‌گیرد و ساعت (`12h` / `24h`) و تاریخ شمسی (`1405/09/06`) را نمایش می‌دهد.

## 📖 آموزش گام‌به‌گام استفاده

1. **دانلود و اجرا (بدون نیاز به Python):** به بخش [Releases](https://github.com/MahdiHpg/RegionSync-tool/releases/tag/v1.0.0) بروید و فقط فایل **`RegionSync.exe`** را دانلود و اجرا کنید (پنجره‌ی UAC را تأیید کنید).
2. **همگام‌سازی با VPN:** ابتدا VPN را به کشور دلخواه وصل کنید، سپس روی دکمه‌ی **`🔄 همگام‌سازی ریجن با VPN`** کلیک کنید تا تایم‌زون، لوکیشن و فرمت ویندوز فوراً و بدون ریستارت تغییر کند.
3. **مینیمایز روی ساعت ویندوز:** با زدن **`—`** ویجت مینیمایز می‌شود و ساعت هم‌استایل ویندوز روی ساعت تسکبار قرار می‌گیرد. با **کلیک چپ** دوباره باز می‌شود، با **کشیدن** جابجا می‌شود و از گوشه‌ی پایین-راست (`⌟`) **ریسایز** می‌شود.
4. **شخصی‌سازی در تنظیمات (`⚙`):** تغییر آنی زبان (**فارسی / English**)، تغییر فرمت ساعت (**`12h` / `24h`**)، انتخاب شهر مرجع، و فعال/غیرفعال‌سازی **اجرا با بالا آمدن ویندوز**.
5. **بازگشت به تهران:** پس از قطع VPN با یک کلیک روی **`🇮🇷 بازگشت به تهران`** تنظیمات ویندوز به حالت اولیه برمی‌گردد.

</div>

</details>

---

## 🔒 Privacy & Safety

- **Zero telemetry or tracking.**
- Queries `ip-api.com` (fallback `ipwho.is`) only on launch, manual refresh, or Sync.
- Stores user settings and initial backup safely in `%LOCALAPPDATA%\RegionSync\`.

## 👤 Author

**Mahdi Heydarpour** — [mahdi-hp.ir](https://mahdi-hp.ir/) • [GitHub](https://github.com/MahdiHpg)

If you find this project useful, please consider giving it a ⭐ on GitHub!

