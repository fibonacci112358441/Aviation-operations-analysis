import gzip
import json
import math
import argparse

from pathlib import Path
from datetime import datetime, timezone

import psycopg


INSERT_SQL = """
    INSERT INTO acas_events (
        icao24,
        event_time,
        advisory,
        threat_icao,
        vertical_rate_fpm,
        source_file,
        source_row
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (source_file, source_row) DO NOTHING
"""


def to_number(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (ValueError, TypeError, OverflowError):
        return None


def load_acas_data(file_path):

    rows = []

    # Extract and transform ACAS data
    with gzip.open(file_path, "rt", encoding="utf-8") as file:

        for index, line in enumerate(file):

            data = json.loads(line)
            ra = data.get("acas_ra")

            if not isinstance(ra, dict):
                continue

            icao24 = str(
                data.get("hex") or ""
            ).strip().lower()

            timestamp = to_number(
                ra.get("unix_timestamp")
            )

            if not icao24 or timestamp is None:
                continue

            event_time = datetime.fromtimestamp(
                timestamp, tz=timezone.utc
            )

            rows.append((
                icao24,
                event_time,
                ra.get("advisory"),
                ra.get("threat_id_hex"),
                to_number(data.get("baro_rate")),
                "2026-10-01/acas/acas.json.gz",
                index
            ))

    # Load data into PostgreSQL
    with psycopg.connect("dbname=aviation_db") as conn:
        with conn.cursor() as cursor:
            cursor.executemany(INSERT_SQL, rows)
            inserted = cursor.rowcount

    print(f"Valid ACAS records: {len(rows)}")
    print(f"Inserted ACAS records: {inserted}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", type=Path)
    args = parser.parse_args()

    load_acas_data(args.file_path)