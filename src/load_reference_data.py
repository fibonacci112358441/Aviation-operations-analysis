import csv
from pathlib import Path

import psycopg
from psycopg import sql


# Locate the original reference datasets
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR.parent / "Assign2-V1"

TABLES = {
    "airports": "airport_id",
    "airlines": "airline_id",
    "routes": "route_id"
}


def load_csv(cursor, table, primary_key):
    file_path = DATA_DIR / f"{table}.csv"

    with file_path.open(
        encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames

        if not columns or primary_key not in columns:
            raise ValueError(f"Invalid CSV: {file_path}")

        rows = [
            tuple(row[column] for column in columns)
            for row in reader
        ]

    query = sql.SQL("""
        INSERT INTO {table} ({columns})
        VALUES ({values})
        ON CONFLICT ({primary_key}) DO NOTHING
    """).format(
        table=sql.Identifier(table),
        columns=sql.SQL(", ").join(
            map(sql.Identifier, columns)
        ),
        values=sql.SQL(", ").join(
            sql.Placeholder() for _ in columns
        ),
        primary_key=sql.Identifier(primary_key)
    )

    cursor.executemany(query, rows)

    print(
        f"{table}: {len(rows)} rows read, "
        f"{cursor.rowcount} rows inserted"
    )


def main():
    with psycopg.connect("dbname=aviation_db") as conn:
        with conn.cursor() as cursor:
            for table, primary_key in TABLES.items():
                load_csv(cursor, table, primary_key)

    print("Reference data loading completed.")


if __name__ == "__main__":
    main()