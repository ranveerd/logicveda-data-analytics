
-- Table: fact_complaints
-- Purpose: Stores analytical complaint records linked to dimensions.
-- Grain: One row per accepted source complaint record.
-- Privacy: CONSUMER and MOBILE are intentionally excluded.
-- Note: Resolution calculations await client confirmation.

CREATE OR REPLACE TABLE fact_complaints AS

WITH parsed_complaints AS (
    SELECT
        COMP_NO,
        source_row_number,
        source_file,
        pipeline_run_id,

        COALESCE(
            TRY_STRPTIME(TRIM(REG_DT), '%d-%m-%Y %H:%M'),
            TRY_STRPTIME(TRIM(REG_DT), '%Y-%m-%dT%H:%M:%S'),
            TRY_STRPTIME(TRIM(REG_DT), '%d/%m/%y %I:%M %p')
        ) AS registration_datetime,

        COALESCE(
            TRY_STRPTIME(TRIM(CLOSE_DT), '%d-%m-%Y %H:%M'),
            TRY_STRPTIME(TRIM(CLOSE_DT), '%Y-%m-%dT%H:%M:%S'),
            TRY_STRPTIME(TRIM(CLOSE_DT), '%d/%m/%y %I:%M %p')
        ) AS closing_datetime,

        COALESCE(
            TRY_STRPTIME(TRIM(RESOLVED_DT), '%d-%m-%Y %H:%M'),
            TRY_STRPTIME(TRIM(RESOLVED_DT), '%Y-%m-%dT%H:%M:%S'),
            TRY_STRPTIME(TRIM(RESOLVED_DT), '%d/%m/%y %I:%M %p')
        ) AS resolution_datetime,

        UPPER(TRIM(COMP_TYPE)) AS normalized_type,

        COALESCE(
            NULLIF(UPPER(TRIM(ZONE)), ''),
            'UNALLOCATED'
        ) AS normalized_zone,

        CASE
            WHEN LOWER(TRIM(LOCALITY)) = 'freeganj'
                THEN 'Freeganj'
            ELSE COALESCE(
                NULLIF(TRIM(LOCALITY), ''),
                'UNALLOCATED'
            )
        END AS normalized_locality,

        COALESCE(
            NULLIF(UPPER(TRIM(SOURCE)), ''),
            'UNALLOCATED'
        ) AS normalized_source,

        UPPER(TRIM(STATUS)) AS normalized_status

    FROM raw_complaints r

    WHERE UPPER(TRIM(r.COMP_TYPE)) NOT IN ('BILLING', 'TEST')

        AND NOT EXISTS (
            SELECT 1
            FROM rejected_complaints rej
            WHERE rej.source_file = r.source_file
                AND rej.source_row_number = r.source_row_number
        )
)

SELECT
    p.COMP_NO,
    p.source_row_number,
    p.registration_datetime,
    p.closing_datetime,
    p.resolution_datetime,

    ct.complaint_type_id,
    z.zone_id,
    l.locality_id,
    s.source_id,

    p.normalized_status AS status,

    NULL::DOUBLE AS resolution_hours,
    ct.TIME_ALLOWED_HRS AS time_allowed_hours,
    ct.CLOCK AS sla_clock,
    NULL::BOOLEAN AS within_target,
    NULL::BIGINT AS incident_id,

    p.source_file,
    p.pipeline_run_id

FROM parsed_complaints p

LEFT JOIN dim_complaint_type ct
    ON p.normalized_type = UPPER(TRIM(ct.COMP_TYPE))

LEFT JOIN dim_zone z
    ON p.normalized_zone = z.ZONE

LEFT JOIN dim_locality l
    ON p.normalized_locality = l.LOCALITY

LEFT JOIN dim_source s
    ON p.normalized_source = s.SOURCE;
