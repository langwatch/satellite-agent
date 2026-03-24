from dataclasses import dataclass


@dataclass
class StationRecord:
    country: str
    region: str
    city: str
    company: str
    field: str
    zone: str
    did: str
    station_type: str
    last_data_point: str
    battery: str
