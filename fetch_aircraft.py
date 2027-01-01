import json
import math
import re

from datetime import datetime, timezone
from urllib.request import urlopen, Request

import psycopg
from psycopg.types.json import Jsonb


API_URL = "https://api.adsb.lol/v2/point/-33.946/151.177/50"


# Extract live aircraft data
def fetch_aircraft():

    request = Request(
        API_URL,
        headers={"User-Agent": "AviationDataPlatform/1.0"}
    )

    with urlopen(request, timeout=30) as response:
        data = json.load(response)

    if not isinstance(data.get("ac"), list):
        raise ValueError("Invalid API response")

    print(f"Aircraft records received: {len(data['ac'])}")

    return data


def to_number(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (ValueError, TypeError, OverflowError):
        return None


def clean_text(value):
    return str(value or "").strip() or None


# Transform aircraft observations
# Data cleaning
def transform_data(data):

    captured_at = datetime.fromtimestamp(
        data["now"] / 1000,
        tz=timezone.utc
    )

    rows = []

    for aircraft in data["ac"]:

        icao24 = str(
            aircraft.get("hex") or ""
        ).strip().lower()

        if not re.fullmatch(r"~?[0-9a-f]{6}", icao24):
            continue

        latitude = to_number(aircraft.get("lat"))
        longitude = to_number(aircraft.get("lon"))

        if latitude is None or longitude is None:
            continue

        if not -90 <= latitude <= 90:
            continue

        if not -180 <= longitude <= 180:
            continue

        raw_altitude = aircraft.get("alt_baro")
        is_ground = raw_altitude == "ground"
        altitude = to_number(raw_altitude)

        if raw_altitude is None:
            is_ground = None

        rows.append((
            icao24,
            clean_text(aircraft.get("flight")),
            clean_text(aircraft.get("r")),
            clean_text(aircraft.get("t")),
            captured_at,
            latitude,
            longitude,
            altitude,
            to_number(aircraft.get("gs")),
            to_number(aircraft.get("track")),
            to_number(aircraft.get("baro_rate")),
            is_ground,
            Jsonb(aircraft)
        ))

    print(f"Valid aircraft records: {len(rows)}")

    return rows


# Load observations into PostgreSQL
def load_data(rows):

    query = """
        INSERT INTO aircraft_observations (
            icao24,
            callsign,
            registration,
            aircraft_type,
            captured_at,
            latitude,
            longitude,
            altitude_ft,
            ground_speed_knots,
            track,
            vertical_rate_fpm,
            is_ground,
            raw_data
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (icao24, captured_at) DO NOTHING
    """

    with psycopg.connect("dbname=aviation_db") as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, rows)
            inserted = cursor.rowcount

    print(f"Inserted live records: {inserted}")


def main():
    data = fetch_aircraft()
    rows = transform_data(data)
    load_data(rows)


if __name__ == "__main__":
    main()