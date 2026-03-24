import os
from pathlib import Path

from openpyxl import load_workbook

from .models import StationRecord

_COLUMN_MAP = {
    11: "country",
    12: "region",
    13: "city",
    14: "company",
    15: "field",
    16: "zone",
    17: "did",
    18: "station_type",
    19: "last_data_point",
    20: "battery",
}

_DEFAULT_PATH = Path(__file__).parent.parent.parent.parent / "data" / "station_inventory.xlsx"


def load_stations(path: Path | None = None) -> list[StationRecord]:
    file_path = path or Path(
        os.environ.get("STATION_DATA_PATH", str(_DEFAULT_PATH))
    )
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb.active

    records = []
    for row in ws.iter_rows(min_row=2, min_col=11, max_col=20):
        values = {
            _COLUMN_MAP[cell.column]: str(cell.value or "").strip()
            for cell in row
        }
        if not values.get("did"):
            continue
        records.append(StationRecord(**values))

    wb.close()
    return records
