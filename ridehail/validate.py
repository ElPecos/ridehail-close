
import csv
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path("/data")
REFERENCE_DIR = DATA_DIR / "reference"
INCOMING_DIR = DATA_DIR / "incoming"
REPORTS_DIR = Path("/reports")


class StatusError(ValueError):
    """Status is not one of the three allowed values."""

class CityError(ValueError):
    """City is not in city.csv."""

def date_formatting(date_time):
    try:
        if date_time.isdigit():
            formated_date_time = datetime.fromtimestamp(int(date_time), tz=timezone.utc)
        else:
            formated_date_time = datetime.fromisoformat(date_time.replace("Z", "+00:00"))
        return formated_date_time
    except (ValueError, TypeError, OverflowError):
        return None

def cities_to_check():
    path = REFERENCE_DIR / "cities.csv"
    cities = set()
    with open(path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cities.add(row["city"].strip().capitalize())
    return cities

def format_cities(Dicts):
    for row in Dicts:
        row["city"] = row["city"].strip().capitalize()
        row["voivodeship"] = row["voivodeship"].strip().lower()
    return Dicts


def format_drivers(Dicts):
    for row in Dicts:
        row["name"] = row["name"].strip()
        row["home_city"] = row["home_city"].strip().capitalize()
        row["commission_rate"] = float(row["commission_rate"])
        row["joined_at"] = datetime.strptime(row["joined_at"], "%Y-%m-%d").date()
    return Dicts


def format_trip(Dicts):
    valid_rows = []
    rejected_rows = []
    required_fields = [
        "trip_id",
        "driver_id",
        "city",
        "requested_at",
        "updated_at",
        "status",
    ]

    cities = cities_to_check()
    for row in Dicts:
        original_row = row.copy()
        try:
            for field in required_fields:
                if not row[field].strip():
                    raise ValueError(f"{field} is required")

            row["requested_at"] = date_formatting(row["requested_at"])
            if row["requested_at"] is None:
                raise ValueError("Invalid requested_at")
            row["updated_at"] = date_formatting(row["updated_at"])
            if row["updated_at"] is None:
                raise ValueError("Invalid updated_at")
            row["city"] = row["city"].strip().capitalize()
            if row["city"] not in cities:
                raise CityError(f'City {row["city"]} not in cities.csv')
            if row["status"] == 'cancelled':   
                row["completed_at"] = None
                row["distance_km"] = None
                row["fare_pln"] = None
            elif row["status"] not in ["completed", "refunded"]:
                raise StatusError(f'Status {row["status"]} is not allowed.')
            else:
                row["distance_km"] = float(row["distance_km"])
                row["fare_pln"] = float(row["fare_pln"])
                row["completed_at"] = date_formatting(row["completed_at"])
                if row["completed_at"] is None and row["status"] != 'cancelled':
                    raise ValueError("Invalid completed_at") 
            valid_rows.append(row)
        except ValueError as e:
            rejected_rows.append({
                "source_file" : row["source_file"],
                "line_no" : row["line_no"],
                "error" : str(e),
                "raw_row" : original_row
            })
            continue
    return valid_rows, rejected_rows
