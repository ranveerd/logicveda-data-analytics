
-- Table: dim_complaint_type
-- Purpose: Stores complaint categories and their service-level targets.
-- Grain: One row per complaint category.

CREATE OR REPLACE TABLE dim_complaint_type AS

SELECT
    ROW_NUMBER() OVER (ORDER BY COMP_TYPE)::INTEGER
        AS complaint_type_id,
    TRIM(COMP_TYPE) AS COMP_TYPE,
    CAST(TIME_ALLOWED_HRS AS INTEGER) AS TIME_ALLOWED_HRS,
    UPPER(TRIM(CLOCK)) AS CLOCK

FROM read_csv_auto(
    'dataset/KJSL_complaints_targets.csv',
    header = TRUE
);
