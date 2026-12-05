
import csv
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
from .validate import format_cities
from .validate import format_drivers
from .validate import format_trip
from .db import _connection
from .db import execute

DATA_DIR = Path("/data")
REFERENCE_DIR = DATA_DIR / "reference"
INCOMING_DIR = DATA_DIR / "incoming"
REPORTS_DIR = Path("/reports")


def calculate_sha256(path: Path) -> str:
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        while chunk := file.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()


def insert_loaded_file(file_name: str, sha256: str) -> None:
    loaded_at = datetime.now(timezone.utc)

    with _connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO raw.loaded_files (
                    file_name,
                    sha256,
                    loaded_at
                )
                VALUES (%s, %s, %s)
                """,
                (
                    file_name,
                    sha256,
                    loaded_at,
                ),
            )
        conn.commit()

def is_file_loaded(file_name, sha256):
    with _connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 1
                FROM raw.loaded_files
                WHERE file_name = %s
                  AND sha256 = %s
                """,
                (file_name, sha256),
            )

            return cur.fetchone() is not None

def load_cities(path):
    path = path / "cities.csv"
    sha = calculate_sha256(path)
    if is_file_loaded(path.name, sha) is False:
        with open(path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            rows = list(reader)
        return rows, path.name, sha
    else:
        print("Cities already loaded")
        return None

def load_drivers(path):
    path = path / "drivers.csv"
    sha = calculate_sha256(path)
    if is_file_loaded(path.name, sha) is False:
        with open(path, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            rows = list(reader)
        return rows, path.name, sha
    else:
        print("Drivers already loaded")
        return None



def load_trip(path):
    path = INCOMING_DIR / path
    sha = calculate_sha256(path)

    if is_file_loaded(path.name, sha):
        print(f"{path.name} skipped (already loaded).")
        return None
    
    with open(path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = []
        for line_no, row in enumerate(reader, start=2):
            new_row = {
            "source_file": path.name,
            "line_no": line_no,
            **row,
            }
            rows.append(new_row)

    return rows, path.name, sha


def upload_all_trips(folder_path):
    for path in folder_path.iterdir():
        if path.is_file():
            trips_data = load_trip(path.name)

            if trips_data is None:
                continue

            rows, file_name, sha = trips_data

            valid_rows, rejected_rows = format_trip(rows)
            print(
                f"{file_name}: valid={len(valid_rows)}, rejected={len(rejected_rows)}"
            )
    
            print(
                "empty driver_id in valid:",
                sum(row["driver_id"] == "" for row in valid_rows)
            )
            insert_trips(valid_rows)
            insert_rejected(rejected_rows)

            insert_loaded_file(file_name, sha)

def upload_trip(file_name):
    trips_data = load_trip(file_name)

    if trips_data is None:
        return

    rows, loaded_file_name, sha = trips_data

    valid_rows, rejected_rows = format_trip(rows)

    insert_trips(valid_rows)
    insert_rejected(rejected_rows)
    insert_loaded_file(loaded_file_name, sha)

    print(f"{loaded_file_name} lines={len(rows)} loaded={len(valid_rows)} rejected={len(rejected_rows)}")

def upload_cities(path):
    cities_data = load_cities(path)
    if cities_data is None:
        return
    
    rows, file_name, sha = cities_data
    rows = format_cities(rows)
    execute("TRUNCATE TABLE raw.cities")
    insert_cities(rows)
    insert_loaded_file(file_name, sha)

def upload_drivers(path):
    drivers_data = load_drivers(path)
    if drivers_data is None:
        return
    
    rows, file_name, sha = drivers_data
    rows = format_drivers(rows)
    execute("TRUNCATE TABLE raw.drivers")
    insert_drivers(rows)
    insert_loaded_file(file_name, sha)

def insert_trips(Dicts) -> None:
    with _connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO raw.trips (
                    source_file,
                    line_no,
                    trip_id,
                    driver_id,
                    city,
                    requested_at,
                    completed_at,
                    updated_at,
                    distance_km,
                    fare_pln,
                    status
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                """,
                [
                    (
                        row["source_file"],
                        row["line_no"],
                        row["trip_id"],
                        row["driver_id"],
                        row["city"],
                        row["requested_at"],
                        row["completed_at"],
                        row["updated_at"],
                        row["distance_km"],
                        row["fare_pln"],
                        row["status"]
                    )
                    for row in Dicts
                ],
            )
        conn.commit()

def insert_cities(rows: list[dict]) -> None:
    with _connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO raw.cities (
                    city,
                    voivodeship
                )
                VALUES (%s, %s)
                """,
                [
                    (
                        row["city"],
                        row["voivodeship"],
                    )
                    for row in rows
                ],
            )
        conn.commit()

def insert_drivers(rows: list[dict]) -> None:
    with _connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO raw.drivers (
                    driver_id,
                    name,
                    home_city,
                    commission_rate,
                    joined_at
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                [
                    (
                        row["driver_id"],
                        row["name"],
                        row["home_city"],
                        row["commission_rate"],
                        row["joined_at"],
                    )
                    for row in rows
                ],
            )
        conn.commit()


def insert_rejected(rows: list[dict]) -> None:
    with _connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO raw.rejected (
                    source_file,
                    line_no,
                    error,
                    raw_row
                )
                VALUES (%s, %s, %s, %s)
                """,
                [
                    (
                        row["source_file"],
                        row["line_no"],
                        row["error"],
                        json.dumps(row["raw_row"]),
                    )
                    for row in rows
                ],
            )
        conn.commit()



