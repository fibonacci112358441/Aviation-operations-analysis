#!/usr/bin/env bash

set -euo pipefail

# Locate the project directory
cd "$(dirname "$0")/.."

CSV="aviation_demo/aviation_dashboard_snapshot.csv"

echo "Starting dashboard data publishing..."
date

# Verify branch and remote synchronization
if [[ "$(git branch --show-current)" != "main" ]]; then
    echo "Error: not on main branch."
    exit 1
fi

git fetch origin main

if [[ "$(git rev-parse HEAD)" != "$(git rev-parse FETCH_HEAD)" ]]; then
    echo "Local and remote branches differ. Publishing stopped."
    exit 1
fi

if ! git diff --quiet HEAD -- "$CSV"; then
    echo "CSV has uncommitted changes. Publishing stopped."
    exit 1
fi

# Create a temporary export file
TMP=$(mktemp "${CSV}.XXXXXX")
trap 'rm -f "$TMP"' EXIT

# Export aggregate data from PostgreSQL
docker compose exec -T postgres sh -c '
psql -X -v ON_ERROR_STOP=1 \
    -U "$POSTGRES_USER" \
    -d "$POSTGRES_DB" \
    -c "COPY (
        SELECT captured_at,
               total_aircraft,
               airborne_aircraft,
               ground_aircraft,
               unknown_status
        FROM v_air_traffic_trends
        ORDER BY captured_at
    ) TO STDOUT WITH CSV HEADER;"
' > "$TMP"

# Validate exported data
python3 - "$CSV" "$TMP" <<'PY'
import csv
import sys
from datetime import datetime

fields = [
    "captured_at",
    "total_aircraft",
    "airborne_aircraft",
    "ground_aircraft",
    "unknown_status"
]

with open(sys.argv[1]) as f:
    old = list(csv.DictReader(f))

with open(sys.argv[2]) as f:
    reader = csv.DictReader(f)

    if reader.fieldnames != fields:
        sys.exit("Invalid CSV schema.")

    rows = list(reader)

if not rows or len(rows) < len(old):
    sys.exit("Empty or incomplete dataset.")

timestamps = [
    datetime.fromisoformat(r["captured_at"])
    for r in rows
]

if timestamps != sorted(timestamps):
    sys.exit("Invalid timestamp order.")

if old and timestamps[-1] < datetime.fromisoformat(old[-1]["captured_at"]):
    sys.exit("Outdated dataset.")

for row in rows:
    total, air, ground, unknown = [
        int(row[field]) for field in fields[1:]
    ]

    if min(total, air, ground, unknown) < 0:
        sys.exit("Negative aircraft count.")

    if total != air + ground + unknown:
        sys.exit("Aircraft count mismatch.")

print(f"Validation passed: {len(rows)} snapshots.")
PY

# Skip publishing if data has not changed
if cmp -s "$CSV" "$TMP"; then
    echo "No new data to publish."
    exit 0
fi

# Replace and publish the validated dataset
mv "$TMP" "$CSV"

git commit -m "Refresh aviation dashboard data" -- "$CSV"
git push origin main

echo "Dashboard data published successfully."
date