
-- Table: daily_complaint_metrics
-- Purpose: Stores daily complaint volume and service metrics.
-- Grain: One row per registration date, complaint type and zone.
-- Note: Resolution and target metrics await client confirmation.

CREATE OR REPLACE TABLE daily_complaint_metrics AS

SELECT
    CAST(registration_datetime AS DATE) AS metric_date,
    complaint_type_id,
    zone_id,

    COUNT(*) AS total_complaints,
    COUNT(*) AS registered_complaints,

    NULL::BIGINT AS resolved_complaints,
    NULL::BIGINT AS pending_complaints,
    NULL::BIGINT AS beyond_time_complaints,

    NULL::DOUBLE AS median_resolution_hours,
    NULL::DOUBLE AS p90_resolution_hours,

    NULL::BIGINT AS within_target_complaints,
    NULL::DOUBLE AS within_target_percentage

FROM fact_complaints

WHERE registration_datetime IS NOT NULL

GROUP BY
    CAST(registration_datetime AS DATE),
    complaint_type_id,
    zone_id;
