import csv
from pathlib import Path

from ridehail import db


def write_report(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_reports(reports_dir: Path) -> None:
    reports_dir.mkdir(parents=True, exist_ok=True)

    rows = db.fetch_all("""
        SELECT
            business_date,
            city,
            completed_trips,
            revenue_pln
        FROM mart.daily_city_revenue
        ORDER BY business_date, city;
    """)

    write_report(
        reports_dir / "daily_city_revenue.csv",
        rows,
        [
            "business_date",
            "city",
            "completed_trips",
            "revenue_pln",
        ],
    )

    rows = db.fetch_all("""
        SELECT
            business_date,
            driver_id,
            completed_trips,
            gross_pln,
            payout_pln
        FROM mart.driver_payouts
        ORDER BY business_date, driver_id;
    """)

    write_report(
        reports_dir / "driver_payouts.csv",
        rows,
        [
            "business_date",
            "driver_id",
            "completed_trips",
            "gross_pln",
            "payout_pln",
        ],
    )

    rows = db.fetch_all("""
        SELECT
            business_date,
            city,
            rank_in_city,
            driver_id,
            payout_pln
        FROM mart.driver_leaderboard
        ORDER BY business_date, city, rank_in_city, driver_id;
    """)

    write_report(
        reports_dir / "driver_leaderboard.csv",
        rows,
        [
            "business_date",
            "city",
            "rank_in_city",
            "driver_id",
            "payout_pln",
        ],
    )