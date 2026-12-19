-- Table: dim_locality
-- Purpose: Stores distinct complaint localities.
-- Grain: One row per distinct locality.

CREATE OR REPLACE TABLE dim_locality AS

WITH localities AS (
    SELECT DISTINCT
        COALESCE(
            NULLIF(TRIM(LOCALITY), ''),
            'UNALLOCATED'
        ) AS LOCALITY
    FROM raw_complaints
)

SELECT
    ROW_NUMBER() OVER (ORDER BY LOCALITY)::INTEGER AS locality_id,
    LOCALITY
FROM localities;