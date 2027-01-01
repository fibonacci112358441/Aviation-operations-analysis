import argparse
import gzip
import json
import math
import re

from pathlib import Path
from datetime import datetime, timezone

import psycopg


PROJECT_DIR = Path(__file__).resolve().parents[1]
ASSIGNMENT_DIR = PROJECT_DIR.parent / "Assignment1-V1.1"

START = datetime(2026, 10, 1, 21, tzinfo=timezone.utc)
END = datetime(2026, 10, 1, 23, tzinfo=timezone.utc)

BATCH_SIZE = 5000


def to_number(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (ValueError, TypeError, OverflowError):
        return None


def read_trace(path):
    content = path.read_bytes()

    if content.startswith(b"\x1f\x8b"):
        content = gzip.decompress(content)

    return json.loads(content)


def extract_rows(path, trace_dir):
    data = read_trace(path)

    icao24 = str(data.get("icao", "")).strip().lower()
    base_time = to_number(data.get("timestamp"))

    if not re.fullmatch(r"~?[0-9a-f]{6}", icao24):
        return

    if base_time is None:
        return

    source_file = (
        "2026-10-01/traces/"
        + path.relative_to(trace_dir).as_posix()
    )

    for index, point in enumerate(data["trace"]):

        if not isinstance(point, list) or len(point) < 5:
            continue

        offset = to_number(point[0])

        if offset is None:
            continue

        epoch = base_time + offset

        if not START.timestamp() <= epoch < END.timestamp():
            continue

        observed_at = datetime.fromtimestamp(
            epoch, tz=timezone.utc
        )

        latitude = to_number(point[1])
        longitude = to_number(point[2])
        is_ground = point[3] == "ground"
        altitude = to_number(point[3])
        speed = to_number(point[4])

        # Validate coordinates
        if latitude is None or longitude is None:
            continue

        if not -90 <= latitude <= 90:
            continue

        if not -180 <= longitude <= 180:
            continue

        # Validate flight measurements
        if speed is not None and not 0 <= speed <= 1500:
            continue

        if altitude is not None and not -1500 <= altitude <= 70000:
            altitude = None

        if is_ground:
            altitude = None

        details = (
            point[8]
            if len(point) > 8 and isinstance(point[8], dict)
            else {}
        )

        callsign = str(
            details.get("flight") or ""
        ).strip() or None

        yield (
            icao24, callsign, observed_at,
            latitude, longitude, altitude,
            speed, is_ground, source_file, index
        )


INSERT_SQL = """
    INSERT INTO historical_observations (
        icao24, callsign, observed_at,
        latitude, longitude, altitude_ft,
        ground_speed_knots, is_ground,
        source_file, source_row
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (source_file, source_row) DO NOTHING
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("trace_dir", type=Path)
    parser.add_argument("--max-files", type=int, default=100)
    args = parser.parse_args()

    trace_dir = args.trace_dir.resolve()

    if not trace_dir.is_dir():
        raise FileNotFoundError(trace_dir)

    files = sorted(
        p for p in trace_dir.rglob("*")
        if p.is_file()
        and p.name.endswith((".json", ".json.gz"))
        and not p.name.startswith("._")
    )

    if args.max_files > 0:
        files = files[:args.max_files]

    if not files:
        raise ValueError("No trace files found")

    print(f"Processing {len(files)} trace files")

    batch = []
    inserted = 0

    with psycopg.connect("dbname=aviation_db") as conn:
        with conn.cursor() as cursor:

            for path in files:
                for row in extract_rows(path, trace_dir):
                    batch.append(row)

                    if len(batch) >= BATCH_SIZE:
                        cursor.executemany(INSERT_SQL, batch)
                        inserted += cursor.rowcount
                        conn.commit()
                        batch.clear()

            if batch:
                cursor.executemany(INSERT_SQL, batch)
                inserted += cursor.rowcount

    print(f"Inserted historical records: {inserted}")


if __name__ == "__main__":
    main()