-- 1. Total observations and data freshness
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT icao24) AS unique_aircraft,
    MIN(captured_at) AS first_capture,
    MAX(captured_at) AS latest_capture,
    NOW() - MAX(captured_at) AS data_delay
FROM aircraft_observations;


-- 2. Records collected in each batch
SELECT
    captured_at,
    COUNT(*) AS records
FROM aircraft_observations
GROUP BY captured_at
ORDER BY captured_at DESC
LIMIT 10;


-- 3. Completeness and validity checks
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
    ) AS missing_timestamp

FROM aircraft_observations;


-- 4. Duplicate records check
SELECT
    icao24,
    captured_at,
    COUNT(*) AS duplicate_count
FROM aircraft_observations
GROUP BY icao24, captured_at
HAVING COUNT(*) > 1;