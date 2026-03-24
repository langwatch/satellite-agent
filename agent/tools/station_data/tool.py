from strands import tool

from .search import search_stations


@tool
def check_station_status(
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
    stale_only: bool = False,
    stale_days: int = 90,
) -> dict:
    """Check deployment status, battery levels, and last-reported dates for weather stations in the fleet inventory.

    Use this tool to answer questions about station deployments, battery health, and reporting status.
    You can filter by device ID, company, region, country, city, zone, field, or station type.
    Set low_battery_only=True to find stations needing battery replacement (below 3.0V).
    Set stale_only=True to find stations that haven't reported data recently.

    Args:
        query: Free-text search across station zone, company, field, city, and device ID.
        did: Filter by device ID (exact or partial match, e.g. "25_101").
        company: Filter by company name (partial match, e.g. "Greenfields").
        region: Filter by region name (partial match, e.g. "Noord-Holland").
        city: Filter by city name (partial match, e.g. "Aalsmeer").
        country: Filter by country code (e.g. "NL" for Netherlands, "BE" for Belgium, "DE" for Germany).
        field: Filter by field name (partial match).
        zone: Filter by zone name (partial match).
        station_type: Filter by station type code.
        low_battery_only: If true, only return stations with battery below 3.0V.
        stale_only: If true, only return stations that haven't reported in the last stale_days days.
        stale_days: Number of days without data to consider a station stale (default: 90).
    """
    results = search_stations(
        query=query,
        did=did,
        company=company,
        region=region,
        city=city,
        country=country,
        field=field,
        zone=zone,
        station_type=station_type,
        low_battery_only=low_battery_only,
        stale_only=stale_only,
        stale_days=stale_days,
    )
    return {
        "stations": results,
        "count": len(results),
    }
