
-- Table: dim_zone
-- Purpose: Stores standardized complaint zone information.
-- Grain: One row per distinct zone, including Unallocated.

CREATE OR REPLACE TABLE dim_zone AS

WITH zones AS (
    SELECT DISTINCT
        COALESCE(
            NULLIF(UPPER(TRIM(ZONE)), ''),
            'UNALLOCATED'
        ) AS ZONE
    FROM raw_complaints
)

SELECT
    ROW_NUMBER() OVER (ORDER BY ZONE)::INTEGER AS zone_id,
    ZONE
FROM zones;
