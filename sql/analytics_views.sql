-- View 1: Latest aircraft snapshot

CREATE OR REPLACE VIEW v_latest_aircraft AS

SELECT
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
    is_ground

FROM aircraft_observations

WHERE captured_at = (
    SELECT MAX(captured_at)
    FROM aircraft_observations
);

-- View 2: Air traffic monitoring metrics

CREATE OR REPLACE VIEW v_air_traffic_trends AS

SELECT
    captured_at,

    COUNT(DISTINCT icao24) AS total_aircraft,

    COUNT(*) FILTER (
        WHERE is_ground = FALSE
    ) AS airborne_aircraft,

    COUNT(*) FILTER (
        WHERE is_ground = TRUE
    ) AS ground_aircraft,

    COUNT(*) FILTER (
        WHERE is_ground IS NULL
    ) AS unknown_status,

    ROUND(
        AVG(altitude_ft) FILTER (
            WHERE is_ground = FALSE
        )::numeric, 2
    ) AS avg_altitude_ft,

    ROUND(
        AVG(ground_speed_knots)::numeric, 2
    ) AS avg_speed_knots

FROM aircraft_observations

GROUP BY captured_at;

-- View 3: Aircraft type distribution

CREATE OR REPLACE VIEW v_aircraft_type_distribution AS

SELECT
    COALESCE(
        NULLIF(TRIM(aircraft_type), ''),
        'Unknown'
    ) AS aircraft_type,

    COUNT(*) AS aircraft_count,

    ROUND(
        AVG(ground_speed_knots)::numeric, 2
    ) AS avg_speed_knots

FROM v_latest_aircraft

GROUP BY 1;

-- View 4: Airline activity

CREATE OR REPLACE VIEW v_airline_activity AS

SELECT
    COALESCE(
        a.name,
        'Unmatched / Unknown'
    ) AS airline_name,

    a.icao_code,

    COUNT(*) AS aircraft_count,

    COUNT(*) FILTER (
        WHERE o.is_ground = FALSE
    ) AS airborne_aircraft,

    COUNT(*) FILTER (
        WHERE o.is_ground = TRUE
    ) AS ground_aircraft

FROM v_latest_aircraft AS o

LEFT JOIN airlines AS a
    ON UPPER(LEFT(TRIM(o.callsign), 3)) = a.icao_code
    AND UPPER(TRIM(o.callsign)) ~ '^[A-Z]{3}[0-9]'

GROUP BY
    a.name,
    a.icao_code;


-- View 5: Route network details

CREATE OR REPLACE VIEW v_route_network AS

SELECT
    r.route_id,

    a.name AS airline_name,

    o.name AS origin_airport,
    o.iata_code AS origin_iata,
    o.city AS origin_city,
    o.latitude AS origin_latitude,
    o.longitude AS origin_longitude,

    d.name AS destination_airport,
    d.iata_code AS destination_iata,
    d.city AS destination_city,
    d.latitude AS destination_latitude,
    d.longitude AS destination_longitude,

    r.stops,
    r.equipment

FROM routes AS r

LEFT JOIN airlines AS a
    ON r.airline_id = a.airline_id

LEFT JOIN airports AS o
    ON r.origin_airport_id = o.airport_id

LEFT JOIN airports AS d
    ON r.destination_airport_id = d.airport_id;


-- View 6: Airport connectivity analysis

CREATE OR REPLACE VIEW v_airport_connectivity AS

WITH outbound AS (
    SELECT
        origin_airport_id AS airport_id,
        COUNT(*) AS outbound_routes,
        COUNT(DISTINCT destination_airport_id)
            AS outbound_destinations
    FROM routes
    GROUP BY origin_airport_id
),

inbound AS (
    SELECT
        destination_airport_id AS airport_id,
        COUNT(*) AS inbound_routes,
        COUNT(DISTINCT origin_airport_id)
            AS inbound_origins
    FROM routes
    GROUP BY destination_airport_id
)

SELECT
    a.airport_id,
    a.name AS airport_name,
    a.iata_code,
    a.city,

    COALESCE(o.outbound_routes, 0)
        AS outbound_routes,

    COALESCE(i.inbound_routes, 0)
        AS inbound_routes,

    COALESCE(o.outbound_destinations, 0)
        AS outbound_destinations,

    COALESCE(i.inbound_origins, 0)
        AS inbound_origins

FROM airports AS a

LEFT JOIN outbound AS o
    ON a.airport_id = o.airport_id

LEFT JOIN inbound AS i
    ON a.airport_id = i.airport_id;


-- View 7: Historical tracking continuity

CREATE OR REPLACE VIEW v_historical_tracking_quality AS

WITH unique_points AS (
    SELECT DISTINCT
        icao24,
        source_file,
        observed_at
    FROM historical_observations
),

tracking_gaps AS (
    SELECT
        icao24,
        source_file,
        observed_at,

        EXTRACT(EPOCH FROM (
            observed_at - LAG(observed_at) OVER (
                PARTITION BY icao24, source_file
                ORDER BY observed_at
            )
        )) AS gap_seconds

    FROM unique_points
)

SELECT
    icao24,
    source_file,

    COUNT(*) AS observation_count,

    COUNT(gap_seconds) AS interval_count,

    MIN(observed_at) AS first_observation,

    MAX(observed_at) AS last_observation,

    ROUND(AVG(gap_seconds)::numeric, 2)
        AS avg_gap_seconds,

    ROUND(MAX(gap_seconds)::numeric, 2)
        AS max_gap_seconds,

    COUNT(*) FILTER (
        WHERE gap_seconds > 60
    ) AS long_gap_count

FROM tracking_gaps

GROUP BY icao24, source_file;


-- View 8: Historical ACAS message distribution

CREATE OR REPLACE VIEW v_acas_hourly_analysis AS

SELECT
    DATE_TRUNC(
        'hour',
        event_time AT TIME ZONE 'UTC'
    ) AS event_hour_utc,

    COUNT(*) AS message_count,

    COUNT(DISTINCT icao24) AS aircraft_count

FROM acas_events

WHERE event_time IS NOT NULL

GROUP BY 1;