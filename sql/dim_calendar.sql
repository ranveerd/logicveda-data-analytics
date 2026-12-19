
-- Table: dim_calendar
-- Purpose: Stores calendar attributes for complaint registration dates.
-- Grain: One row per calendar date.

CREATE OR REPLACE TABLE dim_calendar AS

WITH complaint_dates AS (
    SELECT
        CAST(
            COALESCE(
                TRY_STRPTIME(TRIM(REG_DT), '%d-%m-%Y %H:%M'),
                TRY_STRPTIME(TRIM(REG_DT), '%Y-%m-%dT%H:%M:%S'),
                TRY_STRPTIME(TRIM(REG_DT), '%d/%m/%y %I:%M %p')
            ) AS DATE
        ) AS calendar_date
    FROM raw_complaints
),

valid_dates AS (
    SELECT DISTINCT calendar_date
    FROM complaint_dates
    WHERE calendar_date IS NOT NULL
)

SELECT
    calendar_date,
    EXTRACT(YEAR FROM calendar_date)::INTEGER AS year,
    EXTRACT(MONTH FROM calendar_date)::INTEGER AS month,
    STRFTIME(calendar_date, '%B') AS month_name,
    WEEK(calendar_date)::INTEGER AS week_number,
    DAYOFWEEK(calendar_date)::INTEGER AS day_of_week,
    NULL::BOOLEAN AS is_working_day,
    NULL::BOOLEAN AS is_public_holiday,
    NULL::VARCHAR AS holiday_name

FROM valid_dates;
