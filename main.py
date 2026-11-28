"""نقطه‌ی ورود اجرای ویجت RegionSync با جلوگیری از اجرای همزمان دو نسخه."""

import argparse
import ctypes
from ui.app import RegionSyncApp


def _acquire_single_instance_lock() -> object | None:
    """ایجاد Mutex در سطح ویندوز تا دو نسخه‌ی همزمان منابع مصرف نکنند."""
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, "Global\\RegionSyncSingleInstanceMutex")
        ERROR_ALREADY_EXISTS = 183
        if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
            if handle:
                kernel32.CloseHandle(handle)
            return None
        return handle
    except Exception:
        return True


def main() -> None:
    parser = argparse.ArgumentParser(description="RegionSync Desktop Widget")
    parser.add_argument(
        "--minimized",
        action="store_true",
        help="Start hidden in Windows System Tray",
    )
    args = parser.parse_args()

    lock = _acquire_single_instance_lock()
    if lock is None:
        return

    app = RegionSyncApp(start_minimized=args.minimized)
    app.mainloop()


if __name__ == "__main__":
    main()
