
CREATE OR REPLACE VIEW mart.daily_city_revenue AS
SELECT
    (completed_at AT TIME ZONE 'Europe/Warsaw')::date AS business_date,
    city,
    COUNT(*) AS completed_trips,
    SUM(fare_pln) AS revenue_pln
FROM core.trips
WHERE status = 'completed'
GROUP BY
    (completed_at AT TIME ZONE 'Europe/Warsaw')::date,
    city;


CREATE OR REPLACE VIEW mart.driver_payouts AS
SELECT
    (t.completed_at AT TIME ZONE 'Europe/Warsaw')::date AS business_date,
    t.driver_id,
    COUNT(*) AS completed_trips,
    SUM(t.fare_pln) AS gross_pln,
    SUM(
        ROUND(t.fare_pln * (1 - COALESCE(d.commission_rate, 0.25)), 2)) AS payout_pln
FROM core.trips t
LEFT JOIN core.drivers d
    ON d.driver_id = t.driver_id
WHERE t.status = 'completed'
GROUP BY
    (t.completed_at AT TIME ZONE 'Europe/Warsaw')::date,
    t.driver_id;

CREATE OR REPLACE VIEW mart.driver_leaderboard AS
SELECT
    business_date,
    city,
    driver_id,
    payout_pln,
    RANK() OVER (
        PARTITION BY business_date, city
        ORDER BY payout_pln DESC
    ) AS rank_in_city
FROM (
    SELECT
        (t.completed_at AT TIME ZONE 'Europe/Warsaw')::date AS business_date,
        t.city,
        t.driver_id,
        SUM(ROUND(t.fare_pln * (1 - COALESCE(d.commission_rate, 0.25)),2)) AS payout_pln
    FROM core.trips t
    LEFT JOIN core.drivers d
        ON d.driver_id = t.driver_id
    WHERE t.status = 'completed'
    GROUP BY
        (t.completed_at AT TIME ZONE 'Europe/Warsaw')::date,
        t.city,
        t.driver_id
) x;


