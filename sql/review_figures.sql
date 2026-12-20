
WITH data AS (
    SELECT
        CAST(complaint_date AS DATE) AS complaint_date,
        category,
        zone,
        CAST(complaints AS BIGINT) AS complaints
    FROM read_csv_auto(
        'public_data/complaints_aggregate.csv',
        header = TRUE
    )
)

SELECT
    'Total complaints' AS review_figure,
    SUM(complaints) AS figure_value
FROM data
WHERE complaint_date BETWEEN DATE '2025-11-01'
                         AND DATE '2026-10-31'

UNION ALL

SELECT
    'LEAKAGE complaints',
    SUM(complaints)
FROM data
WHERE complaint_date BETWEEN DATE '2025-11-01'
                         AND DATE '2026-10-31'
  AND category = 'LEAKAGE'

UNION ALL

SELECT
    'LEAKAGE complaints in Z-01',
    SUM(complaints)
FROM data
WHERE complaint_date BETWEEN DATE '2025-11-01'
                         AND DATE '2026-10-31'
  AND category = 'LEAKAGE'
  AND zone = 'Z-01';
