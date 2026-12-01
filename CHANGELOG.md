# Changelog

All notable changes to **RegionSync** are documented here.

## [1.2.1] - 2026-12-01

### Fixed
- Fixed Settings panel RTL alignment for Persian (`anchor="e"`, `justify="right"`) and ensured the Reference City selector label is always clearly visible

## [1.2.0] - 2026-12-01

### Added
- Built-in automatic & manual **Update Checker** (`core/updater.py`) with direct in-app update banner and progress indicator
- Smart update routing: detects **Installed** mode (`Setup.exe` silent in-place upgrade) vs **Portable** mode (streamed download + clean swap without process/file lock conflicts)
- **"🔄 Check Updates"** button inside Settings

### Performance & Size Optimization
- Replaced `requests` with Python stdlib `urllib.request` in `core/ip_detector.py` and excluded unused heavy binaries (`numpy`, `cryptography`, `qh3`, `jh2`, `brotlicffi`, `PIL._avif`, `PIL._webp`) from `RegionSync.spec` — dramatically shrinking `RegionSync.exe` size and speeding up launch
- Gated taskbar overlay Z-order refresh on `GetForegroundWindow()` changes to eliminate unnecessary idle DWM/GPU redraws

## [1.1.0] - 2026-12-01

### Added
- Quick **`EN / فا`** language switcher button directly inside the top navbar
- Customizable background color for the minimized Taskbar Clock Overlay (presets + custom color picker with automatic contrasting text)
- Min/max clamped **Font Size** steppers in Settings for both the main widget (`10–15px`) and the minimized taskbar clock (`9–16px`)
- Left-edge resize handle on the Taskbar Clock Overlay + compact `72px` minimum width
- Official Inno Setup 6 Windows Installer (`RegionSync-Setup-1.1.0.exe`) with zero prerequisites and `shellexec` elevation support
- Persian-first `README.md` with complete section-by-section user guide and SEO search keywords

### Fixed
- Scoped single-instance Windows Mutex to `Local\` instead of `Global\` so secondary Windows user accounts launch immediately without blocking
- Disabled UPX compression in `RegionSync.spec` and `build.bat` to eliminate cold-start Defender scan delays
- Enforced `375x380` minimum main window size so navbar buttons never clip or hide
- Restored native taskbar Z-order pinning on a fast `250ms` interval while minimized

## [1.0.0] - 2026-11-27

### Added
- Floating, always-on-top, draggable desktop widget with compact & expanded modes
- Live reference city clock (default: Tehran) with accurate Jalali & Gregorian dates
- Public IP geolocation detection via `ip-api.com` with automatic `ipwho.is` fallback
- One-click Windows Timezone, GeoID, and Culture synchronization + instant `WM_SETTINGCHANGE` broadcast
- One-click restore to Tehran with initial system state backup
- Dynamic System Tray live clock icon (displays chosen city's time next to the Windows clock/volume area)
- Full bilingual UI (`English` / `فارسی`) with instant switching
- In-widget Settings panel: language, reference clock city, Windows startup toggle, System Tray behavior, Culture sync
- Inno Setup 6 Windows Installer script (`installer/RegionSync.iss`) and local `install.bat` / `uninstall.bat`
- GitHub Actions CI & automated release build workflow
