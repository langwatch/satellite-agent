from datetime import datetime

from .loader import load_stations
from .models import StationRecord

_stations: list[StationRecord] = []


def _ensure_loaded():
    global _stations
    if not _stations:
        _stations = load_stations()


def _parse_battery(value: str) -> float | None:
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _parse_date(value: str) -> datetime | None:
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except (ValueError, TypeError):
            continue
    return None


def _matches(field_value: str, filter_value: str) -> bool:
    return filter_value.lower() in field_value.lower()


def _battery_status(voltage: float | None) -> str:
    if voltage is None:
        return "unknown"
    if voltage >= 4.0:
        return "good"
    if voltage >= 3.0:
        return "moderate"
    return "low"


def _station_to_dict(record: StationRecord) -> dict:
    voltage = _parse_battery(record.battery)
    last_date = _parse_date(record.last_data_point)
    days_since = None
    if last_date:
        days_since = (datetime.now() - last_date).days

    return {
        "country": record.country,
        "region": record.region,
        "city": record.city,
        "company": record.company,
        "field": record.field,
        "zone": record.zone,
        "did": record.did,
        "station_type": record.station_type,
        "last_data_point": record.last_data_point,
        "battery": record.battery,
        "battery_status": _battery_status(voltage),
        "days_since_last_report": days_since,
    }


def search_stations(
    query: str = "",
    did: str = "",
    company: str = "",
    region: str = "",
    city: str = "",
    country: str = "",
    field: str = "",
    zone: str = "",
    station_type: str = "",
    low_battery_only: bool = False,
    battery_threshold: float = 3.0,
    stale_only: bool = False,
    stale_days: int = 90,
) -> list[dict]:
    _ensure_loaded()

    results = []
    now = datetime.now()

    for station in _stations:
        if did and not _matches(station.did, did):
            continue
        if company and not _matches(station.company, company):
            continue
        if region and not _matches(station.region, region):
            continue
        if city and not _matches(station.city, city):
            continue
        if country and not _matches(station.country, country):
            continue
        if field and not _matches(station.field, field):
            continue
        if zone and not _matches(station.zone, zone):
            continue
        if station_type and not _matches(station.station_type, station_type):
            continue

        if query:
            searchable = " ".join([
                station.zone, station.company, station.field,
                station.city, station.did, station.region,
            ]).lower()
            if query.lower() not in searchable:
                continue

        voltage = _parse_battery(station.battery)

        if low_battery_only:
            if voltage is None or voltage >= battery_threshold:
                continue

        if stale_only:
            last_date = _parse_date(station.last_data_point)
            if last_date is None:
                pass  # include stations with no date — they're definitely stale
            elif (now - last_date).days < stale_days:
                continue

        results.append(_station_to_dict(station))

    return results
