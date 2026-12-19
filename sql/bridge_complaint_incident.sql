
-- Table: bridge_complaint_incident
-- Purpose: Links complaint records to identified incidents.
-- Grain: One row per complaint-incident relationship.
-- Note: Population awaits approved incident grouping rules.

CREATE OR REPLACE TABLE bridge_complaint_incident (
    COMP_NO VARCHAR,
    incident_id BIGINT
);

