"""مدیریت اجرای خودکار با بالا آمدن ویندوز (Task Scheduler XML و Registry Run)."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import winreg
from xml.sax.saxutils import escape

from core.region_sync import is_admin

TASK_NAME = "RegionSyncStartup"
RUN_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "RegionSync"
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)


def _ensure_local_exe_copy(exe_path: Path) -> Path:
    """کپی خودکار تک‌فایل exe در درایو ویندوز تا استارتاپ بدون وابستگی به درایوهای دیگر اجرا شود."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return exe_path
    target_dir = Path(local_app_data) / "Programs" / "RegionSync"
    target_exe = target_dir / exe_path.name
    try:
        if exe_path.resolve() != target_exe.resolve():
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(exe_path, target_exe)
        return target_exe
    except Exception:
        return exe_path


def _get_launch_command(start_minimized: bool = True) -> tuple[str, str, str]:
    """برگرداندن (مسیر اجرایی، آرگومان‌ها، پوشه‌ی کاری)."""
    flag = "--minimized" if start_minimized else ""
    if getattr(sys, "frozen", False):
        exe_path = _ensure_local_exe_copy(Path(sys.executable).resolve())
        return str(exe_path), flag, str(exe_path.parent)

    python_dir = Path(sys.executable).resolve().parent
    pythonw = python_dir / "pythonw.exe"
    interp = str(pythonw if pythonw.exists() else Path(sys.executable).resolve())
    script = (Path(__file__).resolve().parent.parent / "main.py").resolve()
    args = f'"{script}" {flag}'.strip()
    return interp, args, str(script.parent)


def _build_task_xml(exe_path: str, args: str, work_dir: str) -> str:
    """ساخت XML استاندارد Task Scheduler با تاخیر ۵ ثانیه و بدون محدودیت باتری."""
    args_xml = f"<Arguments>{escape(args)}</Arguments>" if args else ""
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <Triggers>
    <LogonTrigger>
      <Enabled>true</Enabled>
      <Delay>PT5S</Delay>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{escape(exe_path)}</Command>
      {args_xml}
      <WorkingDirectory>{escape(work_dir)}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""


def _is_task_enabled() -> bool:
    try:
        res = subprocess.run(
            ["schtasks", "/Query", "/TN", TASK_NAME],
            capture_output=True,
            text=True,
            timeout=4.0,
            creationflags=CREATE_NO_WINDOW,
        )
        return res.returncode == 0
    except Exception:
        return False


def _is_registry_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH) as key:
            winreg.QueryValueEx(key, RUN_VALUE_NAME)
            return True
    except OSError:
        return False


def is_startup_enabled() -> bool:
    """بررسی فعال بودن استارتاپ در ویندوز (Task Scheduler یا Registry)."""
    return _is_task_enabled() or _is_registry_enabled()


def set_startup_enabled(enabled: bool, start_minimized: bool = True) -> tuple[bool, str]:
    """فعال یا غیرفعال کردن اجرای خودکار در استارتاپ ویندوز."""
    if not enabled:
        try:
            subprocess.run(
                ["schtasks", "/Delete", "/TN", TASK_NAME, "/F"],
                capture_output=True,
                text=True,
                timeout=4.0,
                creationflags=CREATE_NO_WINDOW,
            )
        except Exception:
            pass
        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_SET_VALUE
            ) as key:
                winreg.DeleteValue(key, RUN_VALUE_NAME)
        except OSError:
            pass
        return True, "disabled"

    exe, args, work_dir = _get_launch_command(start_minimized=start_minimized)
    full_cmd = f'"{exe}" {args}'.strip()

    # اولویت با Task Scheduler XML (اجرا با دسترسی Admin بدون UAC و با تاخیر ۵ ثانیه)
    if is_admin():
        xml_content = _build_task_xml(exe, args, work_dir)
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".xml", encoding="utf-16", delete=False
            ) as tmp:
                tmp.write(xml_content)
                tmp_path = tmp.name

            res = subprocess.run(
                ["schtasks", "/Create", "/TN", TASK_NAME, "/XML", tmp_path, "/F"],
                capture_output=True,
                text=True,
                timeout=6.0,
                creationflags=CREATE_NO_WINDOW,
            )
            if res.returncode == 0:
                return True, "task"
        except Exception:
            pass
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass

    # فال‌بک استاندارد رجیستری HKCU Run
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_SET_VALUE
        ) as key:
            winreg.SetValueEx(key, RUN_VALUE_NAME, 0, winreg.REG_SZ, full_cmd)
        return True, "registry"
    except OSError as exc:
        return False, str(exc)
