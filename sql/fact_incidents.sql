
-- Table: fact_incidents
-- Purpose: Stores grouped service incidents.
-- Grain: One row per identified incident.
-- Note: Incident grouping awaits client confirmation.

CREATE OR REPLACE TABLE fact_incidents (
    incident_id BIGINT,
    incident_type VARCHAR,
    zone_id INTEGER,
    locality_id INTEGER,
    incident_start_datetime TIMESTAMP,
    incident_end_datetime TIMESTAMP,
    incident_status VARCHAR,
    related_complaint_count BIGINT
);
