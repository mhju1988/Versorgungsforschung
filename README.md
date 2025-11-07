# Healthcare Accessibility Research - Example Project

A comprehensive, working example demonstrating data modeling and integration challenges in healthcare accessibility research. This project includes realistic sample data, database schema, and analysis scripts that showcase common issues researchers face when working with healthcare data.

## Overview

This project provides a complete example of healthcare accessibility research infrastructure, including:

- **Database Schema**: PostgreSQL schema modeling providers, patients, appointments, health outcomes, and social determinants
- **Sample Data**: Realistic synthetic data with intentional data quality issues
- **Data Integration**: Scripts demonstrating ETL processes and common integration challenges
- **Analysis Scripts**: Multiple analytical approaches for measuring healthcare accessibility
- **Real-world Challenges**: Missing data, inconsistent formats, geographic calculations, and more

## Key Features

### 1. Comprehensive Data Model

The database includes:
- **Provider data**: Hospitals, clinics, specialists with location, capacity, and services
- **Patient data**: Demographics, insurance, chronic conditions, and social determinants
- **Utilization data**: Appointments, outcomes, and healthcare quality metrics
- **Geographic data**: Census tract information, transportation access, distance matrices
- **Data quality tracking**: Issue logging and data source metadata

### 2. Realistic Data Quality Issues

The sample data intentionally includes common real-world problems:
- 15% missing patient geographic coordinates
- 10% missing provider coordinates
- 8% missing census tract assignments
- 5% missing provider phone numbers
- Variable appointment no-show rates based on barriers
- Inconsistent data formats across sources

### 3. Multi-dimensional Accessibility Analysis

Analysis scripts cover key research questions:
- Geographic barriers to care
- Insurance and access disparities
- Social determinants of health impact
- Transportation barriers
- Provider capacity constraints
- Preventable hospitalizations
- Composite accessibility indices

## Project Structure

```
Versorgungsforschung/
├── schema.sql                      # PostgreSQL database schema
├── generate_sample_data.py         # Generate synthetic datasets
├── load_data.py                    # Load data into database
├── analyze_accessibility.py        # Comprehensive analysis suite
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── sample_data/                    # Generated CSV files
│   ├── providers.csv
│   ├── patients.csv
│   ├── appointments.csv
│   ├── health_outcomes.csv
│   ├── census_data.csv
│   ├── public_transit_stops.csv
│   ├── provider_services.csv
│   ├── data_quality_issues.csv
│   └── data_sources.csv
└── analysis_results/               # Analysis outputs
    ├── geographic_barriers.csv
    ├── insurance_access.csv
    ├── social_determinants_outcomes.csv
    ├── transportation_barriers.csv
    ├── provider_capacity.csv
    ├── access_disparities.csv
    ├── preventable_hospitalizations.csv
    └── access_index.csv
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)

### Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up PostgreSQL database**:
```bash
# Create database
createdb healthcare_accessibility

# Or using psql
psql -U postgres -c "CREATE DATABASE healthcare_accessibility;"
```

4. **Update database connection parameters** in `load_data.py` and `analyze_accessibility.py`:
```python
DB_PARAMS = {
    "dbname": "healthcare_accessibility",
    "user": "your_username",
    "password": "your_password",
    "host": "localhost",
    "port": 5432
}
```

## Usage

### Step 1: Generate Sample Data

Generate realistic synthetic data with built-in quality issues:

```bash
python generate_sample_data.py
```

This creates CSV files in the `sample_data/` directory with:
- 50 healthcare providers
- 500 patients
- 2,000 appointments
- 1,500 health outcome records
- 10 census tracts
- 100 public transit stops

**Output**:
```
✓ Generated providers.csv (50 records)
✓ Generated patients.csv (500 records)
✓ Generated appointments.csv (2000 records)
...
```

### Step 2: Load Data into Database

Create the database schema and load all sample data:

```bash
python load_data.py
```

This script:
1. Creates all database tables and indexes
2. Loads CSV data with proper type conversions
3. Handles missing values and data quality issues
4. Calculates derived metrics (distance matrices)
5. Generates data quality report

**Expected output**:
```
✓ Connected to database
✓ Database schema created
✓ Loaded 50 records into providers
✓ Loaded 500 records into patients
...
✓ Calculated 2500 travel matrix entries
```

### Step 3: Run Accessibility Analyses

Execute comprehensive accessibility research analyses:

```bash
python analyze_accessibility.py
```

This runs 8 different analyses:

1. **Geographic Access Barriers**: Distance to nearest provider by census tract
2. **Insurance and Access**: Utilization patterns by insurance type
3. **Social Determinants**: Relationship between SDOH and health outcomes
4. **Transportation Barriers**: Impact of transportation access on care
5. **Provider Capacity**: Wait times and capacity by specialty
6. **Disparities**: Access differences by race/ethnicity and income
7. **Preventable Hospitalizations**: Factors associated with avoidable admissions
8. **Access Index**: Composite multi-dimensional accessibility score

Results are saved to `analysis_results/` directory.

## Sample Analyses

### Example 1: Geographic Barriers

```sql
-- Find census tracts with limited provider access
SELECT
    census_tract,
    county,
    MIN(distance_miles) as nearest_provider_distance,
    population,
    health_professional_shortage_area
FROM travel_matrix tm
JOIN census_data cd ON tm.origin_census_tract = cd.census_tract
GROUP BY census_tract, county, population, health_professional_shortage_area
HAVING MIN(distance_miles) > 10
ORDER BY nearest_provider_distance DESC;
```

### Example 2: No-Show Analysis

```sql
-- Analyze appointment no-shows by patient barriers
SELECT
    p.has_transportation,
    p.insurance_type,
    COUNT(*) as total_appointments,
    SUM(CASE WHEN a.appointment_status = 'No-Show' THEN 1 ELSE 0 END) as no_shows,
    AVG(a.travel_distance_miles) as avg_distance
FROM appointments a
JOIN patients p ON a.patient_id = p.patient_id
GROUP BY p.has_transportation, p.insurance_type
ORDER BY no_shows DESC;
```

### Example 3: Health Outcome Disparities

```sql
-- Compare chronic disease control by census tract characteristics
SELECT
    CASE WHEN cd.poverty_rate > 20 THEN 'High Poverty' ELSE 'Low Poverty' END as poverty_level,
    cd.health_professional_shortage_area,
    AVG(CASE WHEN ho.is_controlled THEN 1 ELSE 0 END) as condition_control_rate,
    AVG(CASE WHEN ho.preventable_hospitalization THEN 1 ELSE 0 END) as preventable_hosp_rate
FROM health_outcomes ho
JOIN patients p ON ho.patient_id = p.patient_id
JOIN census_data cd ON p.census_tract = cd.census_tract
GROUP BY poverty_level, cd.health_professional_shortage_area;
```

## Data Dictionary

### Key Tables

**providers**: Healthcare facilities and practitioners
- `provider_id`: Unique identifier
- `specialty`: Medical specialty
- `accepts_medicaid`: Whether provider accepts Medicaid
- `latitude/longitude`: Geographic coordinates

**patients**: Patient demographics and characteristics
- `patient_id`: Unique identifier
- `insurance_type`: Medicare, Medicaid, Private, Uninsured
- `chronic_conditions`: Comma-separated list
- `has_transportation`: Boolean access indicator

**appointments**: Healthcare utilization events
- `appointment_status`: Scheduled, Completed, Cancelled, No-Show
- `travel_distance_miles`: Distance patient traveled
- `wait_time_minutes`: Time in waiting room

**health_outcomes**: Clinical outcomes and hospitalizations
- `outcome_type`: HbA1c, Blood Pressure, etc.
- `is_controlled`: Whether condition is well-managed
- `preventable_hospitalization`: Avoidable admission flag

**census_data**: Social determinants at tract level
- `median_income`: Census tract median household income
- `poverty_rate`: Percentage below poverty line
- `health_professional_shortage_area`: HPSA designation

### Views

**patient_accessibility_summary**: Pre-joined patient metrics
**provider_utilization_summary**: Provider usage statistics

## Research Questions Addressed

This example demonstrates how to answer common accessibility research questions:

1. **How does geographic distance affect healthcare utilization?**
   - Analysis 1: Geographic barriers
   - Uses: travel_matrix, appointments

2. **What role does insurance play in access?**
   - Analysis 2: Insurance and access
   - Uses: patients, appointments, providers

3. **How do social determinants impact health outcomes?**
   - Analysis 3: SDOH and outcomes
   - Uses: census_data, health_outcomes, patients

4. **What is the impact of transportation barriers?**
   - Analysis 4: Transportation analysis
   - Uses: patients.has_transportation, appointments

5. **Where are healthcare deserts?**
   - Analysis 8: Access index
   - Uses: Multiple tables, composite metrics

6. **Which populations face the greatest disparities?**
   - Analysis 6: Disparities
   - Uses: patients demographics, utilization patterns

## Data Quality Challenges Demonstrated

This project includes realistic data integration challenges:

### 1. Missing Data
- **Geographic coordinates**: 15% of patients, 10% of providers
- **Impact**: Cannot calculate travel distances
- **Solutions**: Geocoding, imputation, exclusion

### 2. Inconsistent Formats
- **Dates**: Multiple formats across sources
- **Phone numbers**: Varying formats
- **Solutions**: Standardization, validation

### 3. Referential Integrity
- **Orphaned records**: Appointments without valid patient IDs
- **Solutions**: Data validation, foreign key constraints

### 4. Temporal Misalignment
- **Update cycles**: Different sources update at different frequencies
- **Solutions**: Version tracking, temporal joins

### 5. Measurement Challenges
- **Distance calculations**: Euclidean vs. road network
- **Access definitions**: Multiple valid approaches
- **Solutions**: Multiple metrics, sensitivity analyses

## Extending the Example

### Adding New Data Sources

1. Create new CSV files in `sample_data/`
2. Add table definition to `schema.sql`
3. Add loading logic to `load_data.py`
4. Update `generate_sample_data.py` for synthetic data

### Creating Custom Analyses

```python
def analyze_custom_metric(conn):
    """Your custom analysis."""
    query = """
    -- Your SQL query here
    """
    df = run_query(conn, query, "Description")
    df.to_csv(OUTPUT_DIR / "custom_results.csv", index=False)
    return df
```

### Modifying Data Generation

Edit `generate_sample_data.py` to:
- Change sample sizes
- Adjust distributions
- Add new variables
- Modify data quality issue rates

## Common Issues and Troubleshooting

### Database Connection Errors
```
Error: FATAL: password authentication failed
```
**Solution**: Update DB_PARAMS with correct credentials

### Missing Dependencies
```
ModuleNotFoundError: No module named 'psycopg2'
```
**Solution**: `pip install -r requirements.txt`

### Schema Already Exists
```
Error: relation "providers" already exists
```
**Solution**: Drop and recreate database or use CASCADE

## Contributing

This is an educational example. To adapt for your research:

1. Replace synthetic data with real data sources
2. Modify schema to match your data model
3. Add domain-specific analyses
4. Implement additional data quality checks
5. Add visualization components

## License

This example project is provided for educational purposes.

## Citation

If you use this example in your work, please cite:

```
Healthcare Accessibility Research Example
https://github.com/[your-repo]
Accessed: [Date]
```

## Resources

### Healthcare Accessibility Research
- [HRSA Health Professional Shortage Areas](https://data.hrsa.gov/topics/health-workforce/shortage-areas)
- [CDC Social Determinants of Health](https://www.cdc.gov/about/priorities/healthy-housing-infrastructure/sdoh/index.html)
- [Spatial Accessibility Methods Review](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3920143/)

### Data Sources for Real Research
- CMS Provider of Services Files
- Census Bureau American Community Survey
- HRSA Data Warehouse
- State hospital associations
- EHR/claims data (with IRB approval)

### Technical Documentation
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [PostGIS for Spatial Analysis](https://postgis.net/)
- [Python Pandas](https://pandas.pydata.org/)

## Contact

For questions about this example project, please open an issue or contact [your contact information].

---

**Note**: All data in this project is synthetic and generated for demonstration purposes only. No real patient or provider information is included.
