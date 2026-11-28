"""تشخیص IP عمومی، موقعیت جغرافیایی و تایم‌زون با پشتیبانی از سرورهای جایگزین."""

from dataclasses import dataclass
import requests


@dataclass(frozen=True)
class IPGeoInfo:
    """مدل داده‌ی اطلاعات مکان و تایم‌زون حاصل از IP."""

    ip: str
    country: str
    country_code: str
    region_name: str
    city: str
    timezone_iana: str
    offset_seconds: int
    source: str


def _fetch_from_ip_api(timeout: float = 5.0) -> IPGeoInfo | None:
    """دریافت اطلاعات از سرویس اصلی ip-api.com."""
    url = (
        "http://ip-api.com/json/"
        "?fields=status,message,country,countryCode,regionName,city,timezone,offset,query"
    )
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "success":
        return None
    return IPGeoInfo(
        ip=data.get("query", ""),
        country=data.get("country", "Unknown"),
        country_code=data.get("countryCode", "").upper(),
        region_name=data.get("regionName", ""),
        city=data.get("city", ""),
        timezone_iana=data.get("timezone", ""),
        offset_seconds=int(data.get("offset", 0)),
        source="ip-api.com",
    )


def _fetch_from_ipwhois(timeout: float = 5.0) -> IPGeoInfo | None:
    """سرویس پشتیبان ipwho.is در صورت در دسترس نبودن سرویس اول."""
    resp = requests.get("https://ipwho.is/", timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success", False):
        return None
    tz = data.get("timezone") or {}
    return IPGeoInfo(
        ip=data.get("ip", ""),
        country=data.get("country", "Unknown"),
        country_code=data.get("country_code", "").upper(),
        region_name=data.get("region", ""),
        city=data.get("city", ""),
        timezone_iana=tz.get("id", ""),
        offset_seconds=int(tz.get("offset", 0)),
        source="ipwho.is",
    )


def detect_ip_geo(timeout: float = 5.0) -> IPGeoInfo:
    """تشخیص IP و موقعیت فعلی با تلاش خودکار روی سرویس‌های جایگزین."""
    errors: list[str] = []
    for fetcher in (_fetch_from_ip_api, _fetch_from_ipwhois):
        try:
            info = fetcher(timeout=timeout)
            if info and info.timezone_iana and info.country_code:
                return info
        except Exception as exc:
            errors.append(str(exc))

    raise RuntimeError(
        "خطا در دریافت اطلاعات IP. اتصال اینترنت یا VPN را بررسی کنید.\n"
        + " | ".join(errors)
    )
