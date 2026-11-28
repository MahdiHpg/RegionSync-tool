"""مدیریت همگام‌سازی تایم‌زون، لوکیشن و فرمت منطقه‌ای ویندوز."""

from dataclasses import dataclass
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import winreg

from core.settings import BACKUP_PATH
from core.tz_mapping import COUNTRY_REGION_MAP

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)


@dataclass(frozen=True)
class SystemRegionState:
    """وضعیت فعلی ریجن و تایم‌زون ویندوز."""

    timezone_id: str
    geo_id: int | None
    geo_name: str
    culture: str


@dataclass(frozen=True)
class SyncResult:
    """نتیجه‌ی عملیات تغییر ریجن."""

    success: bool
    timezone_applied: bool
    location_applied: bool
    culture_applied: bool
    message: str
    message_key: str = "sync_ok"


def is_admin() -> bool:
    """بررسی اجرای برنامه با دسترسی Administrator."""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> bool:
    """اجرای مجدد برنامه با درخواست دسترسی UAC."""
    try:
        if getattr(sys, "frozen", False):
            executable = sys.executable
            params = " ".join(f'"{arg}"' for arg in sys.argv[1:])
        else:
            executable = sys.executable
            script = str(Path(sys.argv[0]).resolve())
            rest = " ".join(f'"{arg}"' for arg in sys.argv[1:])
            params = f'"{script}" {rest}'.strip()

        ret = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", executable, params, None, 1
        )
        return ret > 32
    except Exception:
        return False


def _run_hidden(cmd: list[str], timeout: float = 8.0) -> subprocess.CompletedProcess[str]:
    """اجرای دستور بدون نمایش پنجره کنسول."""
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        creationflags=CREATE_NO_WINDOW,
    )


def _read_registry_str(root: int, subkey: str, value_name: str) -> str:
    """خواندن ایمن مقدار رشته‌ای از رجیستری."""
    try:
        with winreg.OpenKey(root, subkey) as key:
            val, _ = winreg.QueryValueEx(key, value_name)
            return str(val).strip()
    except OSError:
        return ""


def get_current_system_region() -> SystemRegionState:
    """دریافت تایم‌زون، GeoID و Culture فعلی سیستم."""
    tz_id = ""
    try:
        res = _run_hidden(["tzutil", "/g"], timeout=3.0)
        if res.returncode == 0:
            tz_id = res.stdout.strip()
    except Exception:
        tz_id = "Unknown"

    nation_str = _read_registry_str(
        winreg.HKEY_CURRENT_USER, r"Control Panel\International\Geo", "Nation"
    )
    geo_name = _read_registry_str(
        winreg.HKEY_CURRENT_USER, r"Control Panel\International\Geo", "Name"
    )
    culture = _read_registry_str(
        winreg.HKEY_CURRENT_USER, r"Control Panel\International", "LocaleName"
    )

    if not culture:
        try:
            ps_res = _run_hidden(
                ["powershell", "-NoProfile", "-Command", "(Get-Culture).Name"],
                timeout=4.0,
            )
            if ps_res.returncode == 0:
                culture = ps_res.stdout.strip()
        except Exception:
            culture = "en-US"

    geo_id = int(nation_str) if nation_str.isdigit() else None
    return SystemRegionState(
        timezone_id=tz_id or "Unknown",
        geo_id=geo_id,
        geo_name=geo_name or "",
        culture=culture or "en-US",
    )


def save_initial_backup_if_missing() -> None:
    """ذخیره‌ی تنظیمات اولیه ویندوز قبل از اولین تغییر."""
    if BACKUP_PATH.exists():
        return
    try:
        state = get_current_system_region()
        payload = {
            "timezone_id": state.timezone_id,
            "geo_id": state.geo_id,
            "geo_name": state.geo_name,
            "culture": state.culture,
        }
        BACKUP_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except Exception:
        pass


def load_initial_backup() -> dict | None:
    """خواندن بکاپ تنظیمات اولیه در صورت وجود."""
    if not BACKUP_PATH.exists():
        return None
    try:
        return json.loads(BACKUP_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def resolve_country_geo_and_culture(country_code: str) -> tuple[int | None, str | None]:
    """یافتن GeoID و Culture مناسب برای کد کشور دوحرفی."""
    code = country_code.strip().upper()
    if code in COUNTRY_REGION_MAP:
        return COUNTRY_REGION_MAP[code]

    # فال‌بک داینامیک با .NET RegionInfo در صورت نبود در جدول
    ps_script = (
        f"$c = [System.Globalization.CultureInfo]::GetCultures("
        f"[System.Globalization.CultureTypes]::SpecificCultures) | "
        f"Where-Object {{ try {{ (New-Object System.Globalization.RegionInfo($_.Name)).TwoLetterISORegionName -eq '{code}' }} catch {{ $false }} }} | "
        f"Select-Object -First 1; "
        f"if ($c) {{ $r = New-Object System.Globalization.RegionInfo($c.Name); \"$($r.GeoId)|$($c.Name)\" }}"
    )
    try:
        res = _run_hidden(["powershell", "-NoProfile", "-Command", ps_script], timeout=5.0)
        out = res.stdout.strip()
        if "|" in out:
            geo_part, cult_part = out.split("|", 1)
            if geo_part.isdigit():
                return int(geo_part), cult_part.strip()
    except Exception:
        pass

    return None, None


def _broadcast_setting_change() -> None:
    """اطلاع‌رسانی به ویندوز و برنامه‌های باز برای اعمال فوری تنظیمات ساعت و ریجن."""
    try:
        HWND_BROADCAST = 0xFFFF
        WM_SETTINGCHANGE = 0x001A
        SMTO_ABORTIFHUNG = 0x0002
        for param in ("Intl", "TimeZone"):
            ctypes.windll.user32.SendMessageTimeoutW(
                HWND_BROADCAST,
                WM_SETTINGCHANGE,
                0,
                param,
                SMTO_ABORTIFHUNG,
                1000,
                None,
            )
    except Exception:
        pass


def apply_region_sync(
    win_tz: str,
    country_code: str,
    sync_culture: bool = True,
    override_geo_id: int | None = None,
    override_culture: str | None = None,
) -> SyncResult:
    """اعمال هم‌زمان Timezone ویندوز، GeoLocation و Culture."""
    save_initial_backup_if_missing()

    tz_ok = False
    loc_ok = False
    culture_ok = False
    errors: list[str] = []

    # ۱. تنظیم Timezone با tzutil
    try:
        tz_res = _run_hidden(["tzutil", "/s", win_tz], timeout=5.0)
        if tz_res.returncode == 0:
            tz_ok = True
        else:
            err = (tz_res.stderr or tz_res.stdout).strip()
            errors.append(f"Timezone: {err or 'Access denied'}")
    except Exception as exc:
        errors.append(f"Timezone: {exc}")

    # ۲. یافتن GeoID و Culture
    geo_id, culture = resolve_country_geo_and_culture(country_code)
    if override_geo_id is not None:
        geo_id = override_geo_id
    if override_culture is not None:
        culture = override_culture

    ps_commands: list[str] = []
    if geo_id is not None:
        ps_commands.append(f"Set-WinHomeLocation -GeoId {geo_id}")
    if sync_culture and culture:
        ps_commands.append(f"Set-Culture -CultureInfo '{culture}'")

    if ps_commands:
        ps_full = "; ".join(ps_commands)
        try:
            ps_res = _run_hidden(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_full],
                timeout=8.0,
            )
            if ps_res.returncode == 0:
                loc_ok = geo_id is not None
                culture_ok = sync_culture and bool(culture)
            else:
                err = ps_res.stderr.strip() or "PowerShell error"
                errors.append(f"Region: {err}")
        except Exception as exc:
            errors.append(f"Region: {exc}")

    _broadcast_setting_change()

    if tz_ok and (loc_ok or geo_id is None):
        return SyncResult(
            success=True,
            timezone_applied=tz_ok,
            location_applied=loc_ok,
            culture_applied=culture_ok,
            message="همگام‌سازی کامل با موفقیت انجام شد",
            message_key="sync_ok",
        )

    if not is_admin() and not tz_ok:
        return SyncResult(
            success=False,
            timezone_applied=tz_ok,
            location_applied=loc_ok,
            culture_applied=culture_ok,
            message="برای تغییر تایم‌زون دسترسی Administrator لازم است",
            message_key="need_admin",
        )

    return SyncResult(
        success=False,
        timezone_applied=tz_ok,
        location_applied=loc_ok,
        culture_applied=culture_ok,
        message=" | ".join(errors) if errors else "برخی تنظیمات اعمال نشدند",
        message_key="raw",
    )


def restore_tehran_region(sync_culture: bool = True) -> SyncResult:
    """بازگردانی تایم‌زون به تهران و بازیابی فرمت اولیه کاربر."""
    backup = load_initial_backup()
    target_culture = (backup or {}).get("culture") or "en-US"

    return apply_region_sync(
        win_tz="Iran Standard Time",
        country_code="IR",
        sync_culture=sync_culture,
        override_geo_id=116,
        override_culture=target_culture,
    )
