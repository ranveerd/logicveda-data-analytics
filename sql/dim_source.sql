-- Table: dim_source
-- Purpose: Stores distinct complaint registration channels.
-- Grain: One row per distinct complaint source.

CREATE OR REPLACE TABLE dim_source AS

WITH sources AS (
    SELECT DISTINCT
        COALESCE(
            NULLIF(UPPER(TRIM(SOURCE)), ''),
            'UNALLOCATED'
        ) AS SOURCE
    FROM raw_complaints
)

SELECT
    ROW_NUMBER() OVER (ORDER BY SOURCE)::INTEGER AS source_id,
    SOURCE
FROM sources;