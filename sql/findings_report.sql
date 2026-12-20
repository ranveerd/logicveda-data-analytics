
-- CivicPulse: Findings Report Queries
-- Reporting period: 2025-11-01 to 2026-10-31
-- TEST and Billing records are excluded by the warehouse design.

-- QUERY 1: Zone-wise leakage volume and timestamp completeness
SELECT
    z.ZONE,
    COUNT(*) AS leakage_complaints,
    COUNT(f.resolution_datetime) AS with_resolution_timestamp,
    COUNT(*) FILTER (
        WHERE f.resolution_datetime IS NULL
          AND UPPER(TRIM(f.status)) IN ('CLOSED', 'RESOLVED')
    ) AS closed_resolved_missing_timestamp,
    COUNT(*) FILTER (
        WHERE f.resolution_datetime IS NULL
          AND UPPER(TRIM(f.status)) IN ('OPEN', 'IN PROGRESS')
    ) AS open_in_progress_missing_timestamp
FROM fact_complaints f
JOIN dim_complaint_type c
    ON f.complaint_type_id = c.complaint_type_id
JOIN dim_zone z
    ON f.zone_id = z.zone_id
WHERE c.COMP_TYPE = 'LEAKAGE'
  AND f.registration_datetime >= TIMESTAMP '2025-11-01'
  AND f.registration_datetime < TIMESTAMP '2026-11-01'
GROUP BY z.ZONE
ORDER BY leakage_complaints DESC;

-- QUERY 2: Monthly complaint volume by official complaint category
SELECT
    DATE_TRUNC('month', f.registration_datetime)::DATE AS month,
    c.COMP_TYPE AS complaint_type,
    COUNT(*) AS registered_complaints
FROM fact_complaints f
JOIN dim_complaint_type c
    ON f.complaint_type_id = c.complaint_type_id
WHERE f.registration_datetime >= TIMESTAMP '2025-11-01'
  AND f.registration_datetime < TIMESTAMP '2026-11-01'
GROUP BY 1, 2
ORDER BY 1, 2;

-- QUERY 3: Monthly resolution timestamp completeness
SELECT
    DATE_TRUNC('month', registration_datetime)::DATE AS month,
    COUNT(*) AS total_complaints,
    COUNT(resolution_datetime) AS with_resolution_timestamp,
    COUNT(*) FILTER (
        WHERE resolution_datetime IS NULL
    ) AS missing_resolution_timestamp,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE resolution_datetime IS NULL
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS missing_percentage
FROM fact_complaints
WHERE registration_datetime >= TIMESTAMP '2025-11-01'
  AND registration_datetime < TIMESTAMP '2026-11-01'
GROUP BY 1
ORDER BY 1;

-- QUERY 4: Difference between resolution and administrative closure
SELECT
    UPPER(TRIM(status)) AS status,
    COUNT(*) AS complaints,
    COUNT(DISTINCT date_diff(
        'minute', resolution_datetime, closing_datetime
    )) AS distinct_delays,
    MIN(date_diff(
        'minute', resolution_datetime, closing_datetime
    )) AS minimum_delay_minutes,
    MEDIAN(date_diff(
        'minute', resolution_datetime, closing_datetime
    )) AS median_delay_minutes,
    MAX(date_diff(
        'minute', resolution_datetime, closing_datetime
    )) AS maximum_delay_minutes
FROM fact_complaints
WHERE resolution_datetime IS NOT NULL
  AND closing_datetime IS NOT NULL
GROUP BY 1
ORDER BY 1;
