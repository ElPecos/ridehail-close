
CREATE TABLE IF NOT EXISTS raw.cities (
    city TEXT,
    voivodeship TEXT
);


CREATE TABLE IF NOT EXISTS raw.drivers (
    driver_id TEXT,
    name TEXT,
    home_city TEXT,
    commission_rate NUMERIC,
    joined_at DATE
);


CREATE TABLE IF NOT EXISTS raw.trips (
    source_file TEXT,
    line_no INTEGER,
    trip_id TEXT,
    driver_id TEXT,
    city TEXT,
    requested_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    distance_km NUMERIC,
    fare_pln NUMERIC(10,2),
    status TEXT
);

CREATE TABLE IF NOT EXISTS raw.rejected (
    source_file TEXT,
    line_no INTEGER,
    error TEXT,
    raw_row JSONB
);

CREATE TABLE IF NOT EXISTS raw.loaded_files (
    file_name TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL,

    PRIMARY KEY (file_name, sha256)
);

