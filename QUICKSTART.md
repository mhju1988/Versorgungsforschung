# Quick Start Guide

## Healthcare Accessibility Research Example

This guide will get you up and running with the healthcare accessibility research example in 5 minutes.

## Prerequisites

- Python 3.8+ installed
- PostgreSQL 12+ installed (optional for initial exploration)

## 5-Minute Quick Start

### Option 1: CSV Exploration Only (No Database Required)

```bash
# 1. Install Python dependencies
pip install pandas numpy matplotlib seaborn

# 2. Generate sample data
python3 generate_sample_data.py

# 3. Explore the data
python3 explore_data_csv.py
```

That's it! You now have sample data and can explore it without a database.

### Option 2: Full Setup with Database

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Create PostgreSQL database
createdb healthcare_accessibility

# 3. Run the complete workflow
./run_example.sh
```

Or step by step:

```bash
# Generate sample data
python3 generate_sample_data.py

# Load into database (update DB credentials in load_data.py first!)
python3 load_data.py

# Run analyses
python3 analyze_accessibility.py

# Check data quality
python3 check_data_quality.py
```

## What You Get

### Generated Data Files (sample_data/)

- `providers.csv` - 50 healthcare providers
- `patients.csv` - 500 patients with demographics
- `appointments.csv` - 2,000 appointments
- `health_outcomes.csv` - 1,500+ outcome records
- `census_data.csv` - 10 census tracts with SDOH data
- Plus 4 more supporting datasets

### Analysis Results (analysis_results/)

After running analyses, you'll get 8+ CSV files with:

1. Geographic access barriers
2. Insurance and utilization patterns
3. Social determinants impact
4. Transportation barriers
5. Provider capacity metrics
6. Access disparities
7. Preventable hospitalizations
8. Composite access index

## Common Commands

```bash
# Generate new sample data
python3 generate_sample_data.py

# Quick CSV exploration
python3 explore_data_csv.py

# Load data to database
python3 load_data.py

# Run all analyses
python3 analyze_accessibility.py

# Check data quality
python3 check_data_quality.py

# Run everything
./run_example.sh
```

## Database Configuration

Edit these files to update database credentials:

- `load_data.py` - Line 20-26
- `analyze_accessibility.py` - Line 16-22
- `check_data_quality.py` - Line 15-21

Or create `config.py` from `config_template.py`:

```bash
cp config_template.py config.py
# Edit config.py with your database credentials
```

## Project Structure

```
.
├── schema.sql                    # Database schema
├── generate_sample_data.py       # Generate synthetic data
├── load_data.py                  # Load data to database
├── analyze_accessibility.py      # Run analyses
├── check_data_quality.py         # Quality checks
├── explore_data_csv.py           # CSV-based exploration
├── sample_data/                  # Generated CSV files
└── analysis_results/             # Analysis outputs
```

## Example Queries

Once data is loaded, try these SQL queries:

### Find nearest provider for each census tract

```sql
SELECT
    census_tract,
    MIN(distance_miles) as nearest_provider_distance
FROM travel_matrix
GROUP BY census_tract
ORDER BY nearest_provider_distance DESC;
```

### Analyze no-show patterns

```sql
SELECT
    p.insurance_type,
    p.has_transportation,
    COUNT(*) as appointments,
    AVG(CASE WHEN a.appointment_status = 'No-Show' THEN 1 ELSE 0 END) as no_show_rate
FROM appointments a
JOIN patients p ON a.patient_id = p.patient_id
GROUP BY p.insurance_type, p.has_transportation
ORDER BY no_show_rate DESC;
```

### Health outcomes by poverty level

```sql
SELECT
    CASE WHEN cd.poverty_rate > 20 THEN 'High' ELSE 'Low' END as poverty,
    AVG(CASE WHEN ho.is_controlled THEN 1 ELSE 0 END) as control_rate,
    AVG(CASE WHEN ho.preventable_hospitalization THEN 1 ELSE 0 END) as prev_hosp_rate
FROM health_outcomes ho
JOIN patients p ON ho.patient_id = p.patient_id
JOIN census_data cd ON p.census_tract = cd.census_tract
GROUP BY poverty;
```

## Customization

### Change sample sizes

Edit `generate_sample_data.py`:

```python
providers = generate_providers(n=100)  # Default: 50
patients = generate_patients(n=1000)   # Default: 500
appointments = generate_appointments(patients, providers, n=5000)  # Default: 2000
```

### Add custom analysis

Edit `analyze_accessibility.py`:

```python
def my_custom_analysis(conn):
    """Your custom analysis."""
    query = """
    -- Your SQL here
    """
    df = run_query(conn, query, "Description")
    df.to_csv(OUTPUT_DIR / "my_results.csv", index=False)
    return df

# Add to main():
my_custom_analysis(conn)
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'pandas'"

```bash
pip install -r requirements.txt
```

### "FATAL: database does not exist"

```bash
createdb healthcare_accessibility
```

### "FATAL: password authentication failed"

Update database credentials in the Python scripts (see Database Configuration above).

### "Permission denied" when running scripts

```bash
chmod +x *.py *.sh
```

## Next Steps

1. ✓ Generate sample data
2. ✓ Explore data with CSV tools or database
3. → Read full README.md for detailed documentation
4. → Modify analyses for your research questions
5. → Replace synthetic data with real data sources
6. → Extend schema for additional variables
7. → Add visualization components

## Need Help?

- Read the full [README.md](README.md)
- Check the [schema.sql](schema.sql) for database structure
- Review sample queries in analysis scripts
- Examine the generated CSV files

## Key Features Demonstrated

✓ Realistic data modeling with multiple related tables
✓ Intentional data quality issues (missing data, inconsistencies)
✓ Geographic distance calculations
✓ Social determinants of health integration
✓ Healthcare utilization patterns
✓ Access disparity analysis
✓ Multi-dimensional accessibility metrics
✓ Data quality tracking and reporting

---

**Remember**: All data is synthetic and for demonstration purposes only!
