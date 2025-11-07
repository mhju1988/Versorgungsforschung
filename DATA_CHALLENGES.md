# Data Integration Challenges in Healthcare Accessibility Research

This document details the realistic data challenges demonstrated in this example project and how to address them.

## Overview

Healthcare accessibility research involves integrating data from multiple sources with varying quality, formats, and update frequencies. This example includes intentional data quality issues that mirror real-world challenges.

## 1. Missing Geographic Data

### Challenge

**Prevalence**: 14-15% of records missing coordinates

**Impact**:
- Cannot calculate travel distances
- Cannot map patient/provider locations
- Spatial analyses incomplete

**Demonstrated in**:
- `providers.csv`: 7 providers (14%) missing lat/long
- `patients.csv`: 71 patients (14.2%) missing lat/long

### Root Causes

1. **Address geocoding failures**: Invalid or incomplete addresses
2. **Rural/new addresses**: Not in geocoding databases
3. **PO Box addresses**: Cannot be geocoded
4. **Data entry errors**: Malformed addresses

### Solutions Demonstrated

```python
# In load_data.py
if patient["latitude"] and provider["latitude"]:
    # Calculate distance
else:
    # Handle missing data
    distance = None
```

**Real-world approaches**:
1. Manual geocoding review
2. Alternative geocoding services
3. Use zip code centroids as fallback
4. Imputation based on similar records
5. Sensitivity analysis excluding missing data

### Code Example

```sql
-- Find records with missing coordinates
SELECT
    census_tract,
    COUNT(*) as patients,
    COUNT(latitude) as with_coords,
    COUNT(*) - COUNT(latitude) as missing_coords
FROM patients
GROUP BY census_tract
HAVING COUNT(*) - COUNT(latitude) > 0;
```

---

## 2. Inconsistent Identifiers

### Challenge

**Prevalence**: Census tract identifiers missing for 8.4% of patients

**Impact**:
- Cannot link to census data
- Social determinants analysis incomplete
- Area-level metrics unavailable

**Demonstrated in**:
- `patients.csv`: 42 patients missing census tract

### Root Causes

1. **Address quality**: Cannot determine tract
2. **Geocoding precision**: Insufficient for tract assignment
3. **Boundary changes**: Census tracts redefined
4. **Data source differences**: Different geographic standards

### Solutions Demonstrated

```sql
-- Census data join with NULL handling
LEFT JOIN census_data cd ON p.census_tract = cd.census_tract
WHERE p.census_tract IS NOT NULL
```

**Real-world approaches**:
1. Crosswalk tables for changing boundaries
2. ZIP to tract mapping (with caveats)
3. Point-in-polygon spatial joins
4. Administrative data linkage

---

## 3. Temporal Misalignment

### Challenge

**Data sources update at different frequencies**:
- EHR data: Daily
- Census data: Annually
- Provider directories: Quarterly
- Transit data: Semi-annually

**Demonstrated in**:
- `data_sources.csv`: Update frequency field

### Impact

- Snapshots may not align temporally
- Provider addresses may be outdated
- Demographic data lags reality
- Service availability changes

### Solutions Demonstrated

```sql
-- Track data freshness
CREATE TABLE data_sources (
    last_update_date DATE,
    update_frequency VARCHAR(50)
);
```

**Real-world approaches**:
1. Version all data sources with timestamps
2. Document temporal assumptions
3. Sensitivity analyses with different time windows
4. Regular data refresh schedules
5. Lag-aware modeling

---

## 4. Measurement Challenges

### Challenge: Distance Calculation Methods

**Multiple valid approaches**:
- Euclidean (straight-line) distance
- Road network distance
- Travel time
- Transit-accessible distance

**Demonstrated in**:
```python
# Simplified Euclidean distance
distance_miles = ((lat_diff ** 2 + lng_diff ** 2) ** 0.5) * 69
```

### Impact

- Results vary by method (2-3x differences common)
- Urban/rural differences
- Mode of transport matters
- Time-of-day variation

### Solutions Demonstrated

```sql
-- Store multiple distance metrics
CREATE TABLE travel_matrix (
    distance_miles DECIMAL(8, 2),
    drive_time_minutes INTEGER,
    transit_time_minutes INTEGER,
    has_transit_route BOOLEAN
);
```

**Real-world approaches**:
1. Use multiple distance measures
2. Road network routing (OSRM, Google Maps API)
3. Account for mode of transport
4. Time-varying accessibility
5. Sensitivity analyses

---

## 5. Provider Data Quality

### Challenge

**Missing or incomplete provider information**:
- Contact information (2% missing phones)
- Service offerings
- Capacity constraints
- Acceptance policies

**Demonstrated in**:
- `providers.csv`: Missing phone numbers
- Variable service listings

### Root Causes

1. **Voluntary reporting**: Providers don't update listings
2. **Multiple sources**: Conflicting information
3. **Rapid changes**: Staffing, services change frequently
4. **Private practices**: Limited public data

### Solutions Demonstrated

```sql
-- Track data quality issues
CREATE TABLE data_quality_issues (
    issue_type VARCHAR(100),
    issue_description TEXT,
    detected_date TIMESTAMP
);
```

**Real-world approaches**:
1. Primary data collection (surveys)
2. Cross-reference multiple directories
3. Regular validation calls
4. Administrative claims data
5. Web scraping with validation

---

## 6. Appointment No-Shows

### Challenge

**High no-show rates** (17.6% in this example) driven by barriers

**Modeled factors**:
- Transportation access (+10% no-show risk)
- Insurance status (+8% for uninsured)
- Distance to provider

**Demonstrated in**:
```python
no_show_risk = 0.15  # Base rate
if patient["has_transportation"] == False:
    no_show_risk += 0.1
if patient["insurance_type"] == "Uninsured":
    no_show_risk += 0.08
```

### Impact

- Inflated appointment demand
- Provider capacity planning
- Access measurement bias
- Outcome disparities

### Analysis Approaches

```sql
-- No-show analysis by barriers
SELECT
    has_transportation,
    insurance_type,
    AVG(CASE WHEN appointment_status = 'No-Show' THEN 1 ELSE 0 END) as no_show_rate
FROM appointments a
JOIN patients p ON a.patient_id = p.patient_id
GROUP BY has_transportation, insurance_type;
```

---

## 7. Small Numbers Problem

### Challenge

**Rural areas** and **specialized services** have:
- Few providers
- Small patient populations
- Unstable rates
- Privacy concerns

### Impact

- Statistical unreliability
- Privacy risks (cell sizes < 11)
- Outlier sensitivity
- Comparative difficulties

### Solutions Demonstrated

```sql
-- Suppress small cells
HAVING COUNT(DISTINCT p.patient_id) >= 5
```

**Real-world approaches**:
1. Geographic aggregation
2. Bayesian smoothing
3. Confidence intervals
4. Multi-year pooling
5. Cell suppression rules

---

## 8. Referential Integrity

### Challenge

**Orphaned records** from data integration:
- Appointments without valid patient IDs
- Outcomes for non-existent patients
- Services for closed providers

### Solutions Demonstrated

```sql
-- Foreign key constraints
CREATE TABLE appointments (
    patient_id VARCHAR(50) REFERENCES patients(patient_id),
    provider_id VARCHAR(50) REFERENCES providers(provider_id)
);

-- Detect orphaned records
SELECT COUNT(*)
FROM appointments
WHERE patient_id NOT IN (SELECT patient_id FROM patients);
```

---

## 9. Multiple Chronic Conditions

### Challenge

**Patients with multiple conditions**:
- Comma-separated strings
- Complex querying
- Comorbidity modeling

**Demonstrated in**:
```
chronic_conditions: "Diabetes Type 2,Hypertension,COPD"
```

### Better Approaches

```sql
-- Normalized many-to-many table
CREATE TABLE patient_conditions (
    patient_id VARCHAR(50),
    condition_code VARCHAR(20),
    diagnosis_date DATE
);

-- Query patients with specific conditions
SELECT DISTINCT patient_id
FROM patient_conditions
WHERE condition_code = 'DIABETES_TYPE_2';
```

---

## 10. Composite Metrics

### Challenge

**Multi-dimensional accessibility** requires combining:
- Geographic access
- Provider availability
- Transportation
- Insurance coverage
- Socioeconomic factors

**Demonstrated in**:
```sql
-- Composite access index
SELECT
    (geographic_access_score * 0.25 +
     provider_availability_score * 0.20 +
     transportation_score * 0.20 +
     insurance_coverage_score * 0.15 +
     economic_score * 0.10 +
     hpsa_score * 0.10) as composite_access_index
```

### Challenges

- Weight selection (subjective)
- Scale differences
- Missing components
- Validation difficulty

### Solutions

1. **Principal Component Analysis**: Data-driven weights
2. **Equal weighting**: Defensible baseline
3. **Stakeholder input**: Participatory weighting
4. **Sensitivity analysis**: Test weight variations
5. **Multiple indices**: Report components separately

---

## Data Quality Workflow

### 1. Detection

```python
# Automated checks
def check_completeness(table, column):
    null_count = df[column].isna().sum()
    total = len(df)
    print(f"{column}: {null_count}/{total} missing ({null_count/total*100:.1f}%)")
```

### 2. Documentation

```sql
-- Log all issues
INSERT INTO data_quality_issues (
    table_name, issue_type, issue_description, detected_date
) VALUES (
    'providers', 'Missing data', 'Missing phone number', NOW()
);
```

### 3. Resolution

Options:
1. **Correct**: Get true value
2. **Impute**: Fill with estimated value
3. **Exclude**: Remove from analysis
4. **Flag**: Keep but mark as problematic
5. **Accept**: Document limitation

### 4. Monitoring

```sql
-- Quality dashboard
SELECT
    table_name,
    issue_type,
    COUNT(*) as issue_count,
    SUM(CASE WHEN resolved THEN 1 ELSE 0 END) as resolved_count
FROM data_quality_issues
GROUP BY table_name, issue_type;
```

---

## Best Practices

### 1. Expect Messiness

Real data is always imperfect. Budget time for cleaning and integration.

### 2. Document Everything

Track:
- Data sources and dates
- Known issues
- Decisions made
- Assumptions

### 3. Validate Continuously

- Descriptive statistics
- Range checks
- Logic checks
- Comparisons to published estimates

### 4. Use Multiple Measures

Don't rely on single metric:
- Distance AND time
- Multiple access dimensions
- Sensitivity analyses

### 5. Preserve Raw Data

- Never overwrite original data
- Document all transformations
- Enable reproducibility

### 6. Plan for Updates

- Automated pipelines
- Version control
- Update schedules
- Deprecation policies

---

## Example Validation Queries

### Check for outliers

```sql
-- Unusually long travel distances
SELECT patient_id, provider_id, travel_distance_miles
FROM appointments
WHERE travel_distance_miles > 200
ORDER BY travel_distance_miles DESC;
```

### Verify distributions

```sql
-- Age distribution (should be reasonable)
SELECT
    FLOOR((2024 - birth_year) / 10) * 10 as age_group,
    COUNT(*) as count
FROM patients
GROUP BY age_group
ORDER BY age_group;
```

### Cross-table consistency

```sql
-- Patients with outcomes should have appointments
SELECT
    COUNT(DISTINCT ho.patient_id) as patients_with_outcomes,
    COUNT(DISTINCT a.patient_id) as patients_with_appointments
FROM health_outcomes ho
LEFT JOIN appointments a ON ho.patient_id = a.patient_id;
```

---

## Resources

### Tools

- **PostgreSQL**: Robust relational database
- **PostGIS**: Spatial data extension
- **Python pandas**: Data manipulation
- **QGIS**: Geographic visualization
- **OpenRefine**: Data cleaning

### Methods

- **Geocoding**: Census Geocoder, Google Maps API
- **Routing**: OSRM, OpenTripPlanner
- **Spatial joins**: PostGIS, GeoPandas
- **Imputation**: MICE, k-NN, regression

### Standards

- **FHIR**: Healthcare data exchange
- **OMOP CDM**: Observational health data
- **Census geography**: TIGER/Line files
- **USPS**: Address standardization

---

## Conclusion

This example demonstrates 10+ common data challenges in healthcare accessibility research. Understanding these issues and their solutions is critical for:

1. **Valid research**: Appropriate methods for messy data
2. **Reproducibility**: Documented decisions and processes
3. **Generalizability**: Understanding limitations
4. **Action**: Reliable evidence for policy

The synthetic data includes these challenges intentionally to provide a realistic learning environment. In real research, expect similar (or worse!) data quality issues.

**Remember**: Perfect data doesn't exist. Good research acknowledges and addresses data limitations transparently.
