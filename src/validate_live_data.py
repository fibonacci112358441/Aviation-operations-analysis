import psycopg
from psycopg.rows import dict_row


VALIDATION_SQL = """
SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE icao24 IS NULL OR TRIM(icao24) = ''
    ) AS missing_aircraft_id,

    COUNT(*) FILTER (
        WHERE latitude IS NULL
           OR longitude IS NULL
    ) AS missing_coordinates,

    COUNT(*) FILTER (
        WHERE latitude NOT BETWEEN -90 AND 90
           OR longitude NOT BETWEEN -180 AND 180
    ) AS invalid_coordinates,

    COUNT(*) FILTER (
        WHERE captured_at IS NULL
    ) AS missing_timestamp,

    EXTRACT(EPOCH FROM (
        NOW() - MAX(captured_at)
    )) AS data_delay_seconds

FROM aircraft_observations;
"""


DUPLICATE_SQL = """
SELECT COUNT(*) AS duplicate_groups
FROM (
    SELECT icao24, captured_at
    FROM aircraft_observations
    GROUP BY icao24, captured_at
    HAVING COUNT(*) > 1
) AS duplicates;
"""


def validate_live_data():

    with psycopg.connect(
        "dbname=aviation_db",
        row_factory=dict_row
    ) as conn:

        with conn.cursor() as cursor:

            cursor.execute(VALIDATION_SQL)
            results = cursor.fetchone()

            cursor.execute(DUPLICATE_SQL)
            results.update(cursor.fetchone())

    errors = []

    if results["total_records"] == 0:
        errors.append("No aircraft records found")

    checks = [
        "missing_aircraft_id",
        "missing_coordinates",
        "invalid_coordinates",
        "missing_timestamp",
        "duplicate_groups"
    ]

    for check in checks:
        if results[check] > 0:
            errors.append(f"{check}: {results[check]}")

    delay = results["data_delay_seconds"]

    if delay is None or delay > 600:
        errors.append("Aircraft data is stale")

    print("Data quality results:")

    for key, value in results.items():
        print(f"{key}: {value}")

    if errors:
        raise ValueError(
            "Data quality validation failed: "
            + "; ".join(errors)
        )

    print("Data quality validation passed.")

    return results


if __name__ == "__main__":
    validate_live_data()