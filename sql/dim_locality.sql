
-- Table: dim_locality
-- Purpose: Stores distinct complaint localities.
-- Grain: One row per distinct locality.
-- Note: Standardizes Freeganj capitalization only.

CREATE OR REPLACE TABLE dim_locality AS

WITH localities AS (
    SELECT DISTINCT
        CASE
            WHEN LOWER(TRIM(LOCALITY)) = 'freeganj'
                THEN 'Freeganj'
            ELSE COALESCE(
                NULLIF(TRIM(LOCALITY), ''),
                'UNALLOCATED'
            )
        END AS LOCALITY
    FROM raw_complaints
)

SELECT
    ROW_NUMBER() OVER (ORDER BY LOCALITY)::INTEGER AS locality_id,
    LOCALITY
FROM localities;
