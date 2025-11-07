-- Healthcare Accessibility Research Database Schema
-- Demonstrates real-world data modeling challenges in healthcare research

-- ============================================================================
-- PROVIDER DATA
-- ============================================================================

-- Healthcare providers and facilities
CREATE TABLE providers (
    provider_id VARCHAR(50) PRIMARY KEY,
    provider_name VARCHAR(255) NOT NULL,
    provider_type VARCHAR(100), -- Hospital, Clinic, Specialist, etc.
    specialty VARCHAR(100),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(2),
    zip_code VARCHAR(10),
    phone VARCHAR(20),
    accepts_medicare BOOLEAN,
    accepts_medicaid BOOLEAN,
    capacity_beds INTEGER, -- For hospitals
    operating_hours VARCHAR(100),
    languages_spoken TEXT, -- Comma-separated
    wheelchair_accessible BOOLEAN,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Provider services offered (many-to-many relationship)
CREATE TABLE provider_services (
    service_id SERIAL PRIMARY KEY,
    provider_id VARCHAR(50) REFERENCES providers(provider_id),
    service_name VARCHAR(200),
    service_category VARCHAR(100), -- Primary Care, Cardiology, Emergency, etc.
    average_wait_days INTEGER,
    accepts_new_patients BOOLEAN,
    requires_referral BOOLEAN
);

-- ============================================================================
-- PATIENT DATA
-- ============================================================================

-- Patient demographics and characteristics
CREATE TABLE patients (
    patient_id VARCHAR(50) PRIMARY KEY,
    birth_year INTEGER,
    gender VARCHAR(20),
    race_ethnicity VARCHAR(100),
    latitude DECIMAL(10, 8), -- Home location
    longitude DECIMAL(11, 8),
    zip_code VARCHAR(10),
    census_tract VARCHAR(20),
    insurance_type VARCHAR(50), -- Medicare, Medicaid, Private, Uninsured
    income_bracket VARCHAR(50), -- <20k, 20-40k, 40-60k, 60-100k, >100k
    education_level VARCHAR(50),
    employment_status VARCHAR(50),
    household_size INTEGER,
    has_transportation BOOLEAN,
    has_internet_access BOOLEAN,
    primary_language VARCHAR(50),
    chronic_conditions TEXT, -- Comma-separated conditions
    disability_status VARCHAR(100),
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- APPOINTMENTS AND UTILIZATION
-- ============================================================================

-- Patient appointments and visits
CREATE TABLE appointments (
    appointment_id SERIAL PRIMARY KEY,
    patient_id VARCHAR(50) REFERENCES patients(patient_id),
    provider_id VARCHAR(50) REFERENCES providers(provider_id),
    appointment_date DATE,
    appointment_time TIME,
    visit_type VARCHAR(100), -- Preventive, Urgent, Follow-up, Emergency
    appointment_status VARCHAR(50), -- Scheduled, Completed, Cancelled, No-Show
    cancellation_reason VARCHAR(200),
    scheduled_date TIMESTAMP, -- When appointment was scheduled
    travel_distance_miles DECIMAL(6, 2),
    travel_time_minutes INTEGER,
    wait_time_minutes INTEGER, -- Time in waiting room
    visit_duration_minutes INTEGER,
    telehealth BOOLEAN DEFAULT FALSE,
    same_day BOOLEAN DEFAULT FALSE
);

-- ============================================================================
-- HEALTH OUTCOMES
-- ============================================================================

-- Health outcomes and quality metrics
CREATE TABLE health_outcomes (
    outcome_id SERIAL PRIMARY KEY,
    patient_id VARCHAR(50) REFERENCES patients(patient_id),
    outcome_date DATE,
    outcome_type VARCHAR(100), -- HbA1c, Blood Pressure, Hospitalization, etc.
    outcome_value DECIMAL(10, 2),
    outcome_unit VARCHAR(50),
    is_controlled BOOLEAN, -- Whether condition is well-controlled
    hospitalization BOOLEAN,
    er_visit BOOLEAN,
    preventable_hospitalization BOOLEAN,
    notes TEXT
);

-- ============================================================================
-- SOCIAL DETERMINANTS OF HEALTH (CENSUS DATA)
-- ============================================================================

-- Census tract level social determinants
CREATE TABLE census_data (
    census_tract VARCHAR(20) PRIMARY KEY,
    state VARCHAR(2),
    county VARCHAR(100),
    population INTEGER,
    median_income DECIMAL(12, 2),
    poverty_rate DECIMAL(5, 2), -- Percentage
    unemployment_rate DECIMAL(5, 2),
    no_vehicle_rate DECIMAL(5, 2), -- % households without vehicle
    broadband_access_rate DECIMAL(5, 2),
    uninsured_rate DECIMAL(5, 2),
    college_educated_rate DECIMAL(5, 2),
    median_age DECIMAL(4, 1),
    minority_population_rate DECIMAL(5, 2),
    rural_urban_code INTEGER, -- USDA rural-urban continuum code
    food_desert BOOLEAN,
    health_professional_shortage_area BOOLEAN,
    data_year INTEGER
);

-- ============================================================================
-- TRANSPORTATION DATA
-- ============================================================================

-- Public transportation accessibility
CREATE TABLE public_transit_stops (
    stop_id VARCHAR(50) PRIMARY KEY,
    stop_name VARCHAR(200),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    transit_type VARCHAR(50), -- Bus, Train, Light Rail
    routes TEXT, -- Comma-separated route numbers
    wheelchair_accessible BOOLEAN,
    operating_hours VARCHAR(100)
);

-- Distance matrix from census tracts to providers
CREATE TABLE travel_matrix (
    matrix_id SERIAL PRIMARY KEY,
    origin_census_tract VARCHAR(20) REFERENCES census_data(census_tract),
    destination_provider_id VARCHAR(50) REFERENCES providers(provider_id),
    distance_miles DECIMAL(8, 2),
    drive_time_minutes INTEGER,
    transit_time_minutes INTEGER,
    has_transit_route BOOLEAN,
    calculation_date DATE
);

-- ============================================================================
-- DATA QUALITY AND INTEGRATION TRACKING
-- ============================================================================

-- Track data sources and integration issues (demonstrates real-world challenges)
CREATE TABLE data_sources (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(200),
    source_type VARCHAR(100), -- EHR, Claims, Survey, Public Dataset
    data_tables TEXT, -- Which tables this source feeds
    last_update_date DATE,
    update_frequency VARCHAR(50),
    data_quality_score DECIMAL(3, 2), -- 0-1 score
    completeness_rate DECIMAL(3, 2),
    known_issues TEXT,
    contact_info VARCHAR(200)
);

-- Data quality issues log
CREATE TABLE data_quality_issues (
    issue_id SERIAL PRIMARY KEY,
    table_name VARCHAR(100),
    record_id VARCHAR(100),
    issue_type VARCHAR(100), -- Missing data, Invalid value, Duplicate, Inconsistency
    issue_description TEXT,
    detected_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved BOOLEAN DEFAULT FALSE,
    resolution_date TIMESTAMP,
    resolution_notes TEXT
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

CREATE INDEX idx_providers_location ON providers(latitude, longitude);
CREATE INDEX idx_providers_specialty ON providers(specialty);
CREATE INDEX idx_patients_location ON patients(latitude, longitude);
CREATE INDEX idx_patients_census ON patients(census_tract);
CREATE INDEX idx_patients_insurance ON patients(insurance_type);
CREATE INDEX idx_appointments_patient ON appointments(patient_id);
CREATE INDEX idx_appointments_provider ON appointments(provider_id);
CREATE INDEX idx_appointments_date ON appointments(appointment_date);
CREATE INDEX idx_appointments_status ON appointments(appointment_status);
CREATE INDEX idx_outcomes_patient ON health_outcomes(patient_id);
CREATE INDEX idx_outcomes_date ON health_outcomes(outcome_date);
CREATE INDEX idx_travel_matrix_tract ON travel_matrix(origin_census_tract);

-- ============================================================================
-- VIEWS FOR COMMON ANALYSES
-- ============================================================================

-- Patient accessibility summary
CREATE VIEW patient_accessibility_summary AS
SELECT
    p.patient_id,
    p.zip_code,
    p.census_tract,
    p.insurance_type,
    p.has_transportation,
    COUNT(DISTINCT a.appointment_id) as total_appointments,
    COUNT(DISTINCT CASE WHEN a.appointment_status = 'Completed' THEN a.appointment_id END) as completed_appointments,
    COUNT(DISTINCT CASE WHEN a.appointment_status = 'No-Show' THEN a.appointment_id END) as no_show_count,
    AVG(a.travel_distance_miles) as avg_travel_distance,
    AVG(a.travel_time_minutes) as avg_travel_time,
    MIN(a.travel_distance_miles) as min_distance_to_provider,
    cd.median_income,
    cd.poverty_rate,
    cd.no_vehicle_rate,
    cd.health_professional_shortage_area
FROM patients p
LEFT JOIN appointments a ON p.patient_id = a.patient_id
LEFT JOIN census_data cd ON p.census_tract = cd.census_tract
GROUP BY p.patient_id, p.zip_code, p.census_tract, p.insurance_type,
         p.has_transportation, cd.median_income, cd.poverty_rate,
         cd.no_vehicle_rate, cd.health_professional_shortage_area;

-- Provider utilization summary
CREATE VIEW provider_utilization_summary AS
SELECT
    pr.provider_id,
    pr.provider_name,
    pr.provider_type,
    pr.specialty,
    pr.city,
    pr.zip_code,
    COUNT(DISTINCT a.appointment_id) as total_appointments,
    COUNT(DISTINCT a.patient_id) as unique_patients,
    AVG(a.wait_time_minutes) as avg_wait_time,
    COUNT(DISTINCT CASE WHEN a.appointment_status = 'No-Show' THEN a.appointment_id END) as no_show_count,
    AVG(a.travel_distance_miles) as avg_patient_travel_distance
FROM providers pr
LEFT JOIN appointments a ON pr.provider_id = a.provider_id
GROUP BY pr.provider_id, pr.provider_name, pr.provider_type,
         pr.specialty, pr.city, pr.zip_code;
