import argparse
import sys
from pathlib import Path

from ridehail import db
from .load import upload_cities
from .load import upload_drivers
from .load import upload_all_trips
from .load import upload_trip
from .report import write_reports

DATA_DIR = Path("/data")
REFERENCE_DIR = DATA_DIR / "reference"
INCOMING_DIR = DATA_DIR / "incoming"
REPORTS_DIR = Path("/reports")
SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def cmd_close(args: argparse.Namespace) -> int:
    print(db.describe())
    applied = db.apply_schema()
    print(f"schema {len(applied)} file{'s' if len(applied) != 1 else ''} applied")

    upload_cities(REFERENCE_DIR)
    upload_drivers(REFERENCE_DIR)
    upload_all_trips(INCOMING_DIR)

    db.execute((SQL_DIR / "03_core.sql").read_text(encoding="utf-8"))
    db.execute((SQL_DIR / "04_marts.sql").read_text(encoding="utf-8"))
    
    write_reports(REPORTS_DIR)
    print("Reports saved in csv files.")
    return 0


def cmd_load(args: argparse.Namespace) -> int:
    db.apply_schema()

    upload_cities(REFERENCE_DIR)
    upload_drivers(REFERENCE_DIR)
    upload_trip(args.path)

    db.execute(
        (SQL_DIR / "03_core.sql").read_text(encoding="utf-8")
    )

    db.execute(
        (SQL_DIR / "04_marts.sql").read_text(encoding="utf-8")
    )

    return 


def cmd_report(args: argparse.Namespace) -> int:
    write_reports(REPORTS_DIR)
    print("Reports saved in csv files.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ridehail", description="Ridehail Daily Close")
    sub = parser.add_subparsers(dest="command", metavar="command")

    p = sub.add_parser("close", help="run the full daily close (default)")
    p.set_defaults(func=cmd_close)

    p = sub.add_parser("load", help="load one trip file")
    p.add_argument("path", type=Path, help="e.g. /data/incoming/trips_2026-10-19.csv")
    p.set_defaults(func=cmd_load)

    p = sub.add_parser("report", help="write the report CSVs")
    p.set_defaults(func=cmd_report)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        args = parser.parse_args(["close"])
    try:
        return args.func(args)
    except db.DatabaseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()
