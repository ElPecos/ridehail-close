CREATE TABLE IF NOT EXISTS core.cities (
    city TEXT PRIMARY KEY,
    voivodeship TEXT
);

CREATE TABLE IF NOT EXISTS core.drivers (
    driver_id TEXT PRIMARY KEY,
    name TEXT,
    home_city TEXT,
    commission_rate NUMERIC,
    joined_at DATE
);

CREATE TABLE IF NOT EXISTS core.trips (
    trip_id TEXT PRIMARY KEY,
    driver_id TEXT,
    city TEXT,
    requested_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    distance_km NUMERIC(10,2),
    fare_pln NUMERIC(10,2),
    status TEXT,

    FOREIGN KEY (city)
        REFERENCES core.cities(city)
);

TRUNCATE TABLE
    core.trips,
    core.drivers,
    core.cities;

INSERT INTO core.cities (
    city,
    voivodeship
)
SELECT
    city,
    voivodeship
FROM raw.cities;

INSERT INTO core.drivers (
    driver_id,
    name,
    home_city,
    commission_rate,
    joined_at
)
SELECT
    driver_id,
    name,
    home_city,
    commission_rate,
    joined_at
FROM raw.drivers;

INSERT INTO core.trips (
    trip_id,
    driver_id,
    city,
    requested_at,
    completed_at,
    updated_at,
    distance_km,
    fare_pln,
    status
)
SELECT
    trip_id,
    driver_id,
    city,
    requested_at,
    completed_at,
    updated_at,
    distance_km,
    fare_pln,
    status
FROM (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY trip_id
            ORDER BY updated_at DESC
        ) AS rn
    FROM raw.trips
) AS latest
WHERE rn = 1;