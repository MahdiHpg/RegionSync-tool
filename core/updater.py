"""بررسی خودکار و امن آپدیت از GitHub Releases با پشتیبانی مجزا از نسخه‌ی نصبی و پرتابل."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import ssl
import subprocess
import sys
import tempfile
from typing import Callable
from urllib.request import Request, urlopen
import winreg

from core.settings import APP_VERSION

try:
    import certifi

    _SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except Exception:
    _SSL_CONTEXT = ssl.create_default_context()

GITHUB_LATEST_API = "https://api.github.com/repos/MahdiHpg/RegionSync-tool/releases/latest"
RELEASES_PAGE_URL = "https://github.com/MahdiHpg/RegionSync-tool/releases"
INNO_APP_ID = "{9F3B8A21-7C4E-4D19-8B2E-55A9C3F1E012}_is1"
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
DETACHED_PROCESS = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)


@dataclass(frozen=True)
class UpdateInfo:
    """اطلاعات وضعیت نسخه جدید برنامه."""

    has_update: bool
    latest_version: str
    current_version: str
    release_url: str
    download_url: str
    asset_name: str
    asset_size: int
    is_installed: bool


def parse_version(ver: str) -> tuple[int, ...]:
    """تبدیل رشته‌ی نسخه مثل v1.2.0 به تاپل عددی قابل مقایسه."""
    nums = [int(x) for x in re.findall(r"\d+", ver or "")]
    return tuple(nums) if nums else (0,)


def is_newer_version(remote_ver: str, current_ver: str = APP_VERSION) -> bool:
    """بررسی جدیدتر بودن نسخه‌ی آنلاین نسبت به نسخه‌ی فعلی."""
    r_parts = parse_version(remote_ver)
    c_parts = parse_version(current_ver)
    max_len = max(len(r_parts), len(c_parts))
    r_pad = r_parts + (0,) * (max_len - len(r_parts))
    c_pad = c_parts + (0,) * (max_len - len(c_parts))
    return r_pad > c_pad


def is_installed_mode() -> bool:
    """تشخیص اینکه برنامه از طریق نصاب نصب شده یا به‌صورت پرتابل اجرا می‌شود."""
    if getattr(sys, "frozen", False):
        exe_path = Path(sys.executable).resolve()
        if (exe_path.parent / "unins000.exe").exists():
            return True
        if "program files" in str(exe_path).lower():
            return True

    reg_paths = (
        rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{INNO_APP_ID}",
        rf"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\{INNO_APP_ID}",
    )
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for path in reg_paths:
            try:
                with winreg.OpenKey(hive, path):
                    return True
            except OSError:
                continue
    return False


def _pick_release_asset(assets: list[dict], installed: bool) -> tuple[str, str, int]:
    """انتخاب فایل مناسب از Release (نصاب Setup.exe برای نصبی، یا RegionSync.exe برای پرتابل)."""
    exe_assets = [
        a for a in assets if str(a.get("name", "")).lower().endswith(".exe")
    ]
    if not exe_assets:
        return "", "", 0

    if installed:
        for asset in exe_assets:
            name = str(asset.get("name", ""))
            if "setup" in name.lower():
                return (
                    name,
                    str(asset.get("browser_download_url", "")),
                    int(asset.get("size", 0) or 0),
                )

    for asset in exe_assets:
        name = str(asset.get("name", ""))
        if "setup" not in name.lower():
            return (
                name,
                str(asset.get("browser_download_url", "")),
                int(asset.get("size", 0) or 0),
            )

    first = exe_assets[0]
    return (
        str(first.get("name", "")),
        str(first.get("browser_download_url", "")),
        int(first.get("size", 0) or 0),
    )


def check_for_update(timeout: float = 6.0) -> UpdateInfo:
    """استعلام سبک آخرین نسخه از GitHub Releases."""
    req = Request(
        GITHUB_LATEST_API,
        headers={
            "User-Agent": f"RegionSync/{APP_VERSION}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urlopen(req, timeout=timeout, context=_SSL_CONTEXT) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    tag = str(data.get("tag_name") or "").strip()
    clean_ver = tag.lstrip("vV") or APP_VERSION
    release_url = str(data.get("html_url") or RELEASES_PAGE_URL)
    installed = is_installed_mode()
    asset_name, download_url, asset_size = _pick_release_asset(
        data.get("assets") or [], installed
    )
    has_update = bool(tag and is_newer_version(clean_ver, APP_VERSION) and download_url)

    return UpdateInfo(
        has_update=has_update,
        latest_version=clean_ver,
        current_version=APP_VERSION,
        release_url=release_url,
        download_url=download_url,
        asset_name=asset_name,
        asset_size=asset_size,
        is_installed=installed,
    )


def download_update(
    info: UpdateInfo,
    on_progress: Callable[[int], None] | None = None,
    timeout: float = 25.0,
) -> Path:
    """دانلود استریم (کم‌مصرف از نظر RAM) و اعتبارسنجی فایل اجرایی."""
    update_dir = Path(tempfile.gettempdir()) / "RegionSyncUpdate"
    update_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(info.asset_name or "RegionSync-update.exe").name
    dest = update_dir / safe_name

    req = Request(info.download_url, headers={"User-Agent": f"RegionSync/{APP_VERSION}"})
    with urlopen(req, timeout=timeout, context=_SSL_CONTEXT) as resp:
        total = int(resp.headers.get("Content-Length") or info.asset_size or 0)
        downloaded = 0
        chunk_size = 65536
        with dest.open("wb") as fh:
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                fh.write(chunk)
                downloaded += len(chunk)
                if on_progress and total > 0:
                    pct = min(100, int((downloaded * 100) / total))
                    on_progress(pct)

    if not dest.exists() or dest.stat().st_size < 512 * 1024:
        raise RuntimeError("Downloaded update file is incomplete or corrupted.")
    with dest.open("rb") as fh:
        if fh.read(2) != b"MZ":
            raise RuntimeError("Downloaded update file is not a valid Windows executable.")
    return dest


def launch_update_and_prepare_exit(downloaded_file: Path, is_installed: bool) -> None:
    """اجرای امن آپدیت پس از خروج برنامه‌ی فعلی (نصبی یا جایگزینی پرتابل)."""
    is_frozen = bool(getattr(sys, "frozen", False))
    current_exe = Path(sys.executable).resolve()
    update_dir = downloaded_file.parent

    if is_installed or not is_frozen:
        if "setup" in downloaded_file.name.lower():
            bat_path = update_dir / "apply_installer_update.bat"
            launch_after = f'start "" "{current_exe}"' if is_frozen else ""
            bat_content = (
                "@echo off\r\n"
                "echo Updating RegionSync...\r\n"
                "ping 127.0.0.1 -n 3 >nul\r\n"
                f'start /wait "" "{downloaded_file}" /SP- /SILENT /CLOSEAPPLICATIONS\r\n'
                f"{launch_after}\r\n"
                f'del /f /q "{downloaded_file}" >nul 2>&1\r\n'
                'del /f /q "%~f0" >nul 2>&1\r\n'
            )
            bat_path.write_text(bat_content, encoding="ascii", errors="ignore")
            subprocess.Popen(
                ["cmd.exe", "/c", str(bat_path)],
                creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS,
                close_fds=True,
            )
            return

    # حالت پرتابل: جایگزینی ایمن exe در صورت داشتن دسترسی نوشتن، وگرنه ذخیره در Downloads
    target_exe = current_exe if is_frozen else (Path.home() / "Downloads" / downloaded_file.name)
    try:
        writable = os.access(target_exe.parent, os.W_OK)
    except Exception:
        writable = False

    if not writable:
        fallback = Path.home() / "Downloads" / downloaded_file.name
        downloaded_file.replace(fallback)
        subprocess.Popen(
            [str(fallback)],
            creationflags=DETACHED_PROCESS,
            close_fds=True,
        )
        return

    bat_path = update_dir / "apply_portable_update.bat"
    bat_content = (
        "@echo off\r\n"
        "echo Applying RegionSync portable update...\r\n"
        "set /a tries=0\r\n"
        ":retry\r\n"
        "ping 127.0.0.1 -n 2 >nul\r\n"
        f'move /Y "{downloaded_file}" "{target_exe}" >nul 2>&1\r\n'
        "if errorlevel 1 (\r\n"
        "  set /a tries+=1\r\n"
        "  if %tries% LSS 15 goto retry\r\n"
        "  goto cleanup\r\n"
        ")\r\n"
        f'start "" "{target_exe}"\r\n'
        ":cleanup\r\n"
        'del /f /q "%~f0" >nul 2>&1\r\n'
    )
    bat_path.write_text(bat_content, encoding="ascii", errors="ignore")
    subprocess.Popen(
        ["cmd.exe", "/c", str(bat_path)],
        creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS,
        close_fds=True,
    )
