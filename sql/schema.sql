/*
   Project: Aviation Data Platform
   Database: PostgreSQL
   Purpose: Define database tables
*/

-- Part 1: Reference Data

CREATE TABLE IF NOT EXISTS airports (
    airport_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    iata_code VARCHAR(3) UNIQUE NOT NULL,
    icao_code VARCHAR(4) UNIQUE NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    altitude INTEGER NOT NULL,
    timezone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS airlines (
    airline_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    iata_code VARCHAR(2) UNIQUE NOT NULL,
    icao_code VARCHAR(3) UNIQUE NOT NULL,
    country TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS routes (
    route_id INTEGER PRIMARY KEY,
    airline_id INTEGER REFERENCES airlines(airline_id),
    airline_iata VARCHAR(2),
    origin_airport_id INTEGER REFERENCES airports(airport_id),
    origin_iata VARCHAR(3),
    destination_airport_id INTEGER REFERENCES airports(airport_id),
    destination_iata VARCHAR(3),
    codeshare TEXT,
    stops INTEGER,
    equipment TEXT
);

-- Part 2: Historical Data

CREATE TABLE IF NOT EXISTS historical_observations (
    observation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    icao24 TEXT NOT NULL,
    callsign TEXT,
    observed_at TIMESTAMPTZ NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    altitude_ft DOUBLE PRECISION,
    ground_speed_knots DOUBLE PRECISION,
    is_ground BOOLEAN,
    source_file TEXT NOT NULL,
    source_row INTEGER NOT NULL,
    UNIQUE (source_file, source_row)
);

CREATE TABLE IF NOT EXISTS acas_events (
    event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    icao24 TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    advisory TEXT,
    threat_icao TEXT,
    vertical_rate_fpm DOUBLE PRECISION,
    source_file TEXT NOT NULL,
    source_row INTEGER NOT NULL,
    UNIQUE (source_file, source_row)
);

-- Part 3: Live Data

CREATE TABLE IF NOT EXISTS aircraft_observations (
    observation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    icao24 TEXT NOT NULL,
    callsign TEXT,
    registration TEXT,
    aircraft_type TEXT,
    captured_at TIMESTAMPTZ NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    altitude_ft DOUBLE PRECISION,
    ground_speed_knots DOUBLE PRECISION,
    track DOUBLE PRECISION,
    vertical_rate_fpm DOUBLE PRECISION,
    is_ground BOOLEAN,
    raw_data JSONB,
    UNIQUE (icao24, captured_at)
);