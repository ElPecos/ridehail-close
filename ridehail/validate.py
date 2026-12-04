
import csv
from datetime import datetime, timezone
from pathlib import Path
from .load import load_cities
from .load import load_drivers
from .load import format_cities
from .load import format_drivers


DATA_DIR = Path("data")
REFERENCE_DIR = DATA_DIR / "reference"
INCOMING_DIR = DATA_DIR / "incoming"
REPORTS_DIR = Path("/reports")

def validate_drivers(Dicts):
    




def formatting_cities(path):
    with open(path / "cities.csv", encoding="utf-8") as file:
        DictCities = csv.DictReader(file)
        Cities_used = set()

        for row in DictCities:
            row["city"] = row["city"].strip().capitalize()
            row["voivodeship"] = row["voivodeship"].strip().lower()
            Cities_used.add(row["city"].strip().capitalize())
    return DictCities, Cities_used

DictCities = formatting_cities(REFERENCE_DIR)
print(DictCities)



def formatting_drivers(path):
    with open(path / "drivers.csv", encoding="utf-8") as file:
        DictDrivers = csv.DictReader(file)

        Ids_of_drivers = set()
        for row in DictDrivers:
            Ids_of_drivers.add(row["driver_id"])
            row["name"] = row["name"].strip()
            row["home_city"] = row["home_city"]
            row["commission_rate"] = float(row["commission_rate"])
            row["joined_at"] = datetime.strptime(row["joined_at"], "%Y-%m-%d").date()
    return DictDrivers
formatting_drivers(REFERENCE_DIR)


def date_fromatting(date_time):
    try:
        if date_time.isdigit():
            formated_date_time = datetime.fromtimestamp(int(date_time), tz=timezone.utc)
        else:
            formated_date_time = datetime.fromisoformat(date_time.replace("Z", "+00:00"))
        return formated_date_time
    except (ValueError, TypeError, OverflowError):
        print(f"Nieprawidłowa data: {date_time}")


def trips_formatting(path):
    with open(path / "trips_2026-10-20.csv", encoding="utf-8") as file:
        Trips1 = csv.DictReader(file)

        valid_rows = []
        rejected_rows = []

        Ids_of_trips = set()
        for row in Trips1:
            try:
                if row["trip_id"] in Ids_of_trips:
                    print(f"Uwaga, duplikat ID: {row["trip_id"]}")
                Ids_of_trips.add(row["trip_id"])
                row["requested_at"] = date_fromatting(row["requested_at"])
                if row["completed_at"] == '':   
                    row["completed_at"] = None
                else:
                    row["completed_at"] = date_fromatting(row["completed_at"])
                row["updated_at"] = date_fromatting(row["updated_at"])
                if row["distance_km"] == '': 
                    row["distance_km"] = None
                else:
                    row["distance_km"] = float(row["distance_km"])
                if row["fare_pln"] == '':
                    row["fare_pln"] = None
                else:
                    row["fare_pln"] = float(row["fare_pln"])
                valid_rows.append(row)
            except ValueError as e:
                rejected_rows.append({
                    "row" : row,
                    "error" : str(e),
                    })
                continue
        #print(valid_rows)
        print(rejected_rows)
        print(len(rejected_rows))



trips_formatting(INCOMING_DIR)