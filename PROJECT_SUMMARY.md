# Healthcare Accessibility Research - Project Summary

## Overview

This is a comprehensive, working example demonstrating data modeling and integration challenges in healthcare accessibility research. It provides researchers, data scientists, and students with a realistic framework for understanding and addressing common issues in health services research.

## What's Included

### 1. Database Schema (schema.sql)
- 12 interconnected tables modeling healthcare ecosystem
- Provider, patient, appointment, and outcome data
- Social determinants of health (SDOH) variables
- Geographic and transportation data
- Data quality tracking infrastructure

### 2. Sample Data Generation (generate_sample_data.py)
- Realistic synthetic data for 500 patients and 50 providers
- 2,000 appointments with utilization patterns
- 1,500+ health outcome records
- Intentional data quality issues mirroring real-world problems
- North Carolina geographic focus

### 3. Data Integration Tools

**load_data.py**
- PostgreSQL data loading with error handling
- Missing value management
- Referential integrity enforcement
- Derived metric calculation (distance matrices)

**explore_data_csv.py**
- Database-free exploration using pandas
- Quick start option for users without PostgreSQL
- Summary statistics and data quality checks

### 4. Analysis Suite (analyze_accessibility.py)

Eight comprehensive analyses:

1. **Geographic Barriers**: Distance to nearest provider by census tract
2. **Insurance Access**: Utilization patterns by coverage type
3. **Social Determinants**: SDOH impact on health outcomes
4. **Transportation Barriers**: Effect of transportation access
5. **Provider Capacity**: Wait times and availability by specialty
6. **Access Disparities**: Differences by race/ethnicity and income
7. **Preventable Hospitalizations**: Risk factor analysis
8. **Access Index**: Composite multi-dimensional metric

### 5. Data Quality Tools (check_data_quality.py)

Automated quality checks for:
- Completeness (missing values)
- Referential integrity (orphaned records)
- Data ranges (outliers, impossible values)
- Duplicates
- Logical consistency
- Temporal alignment

### 6. Documentation

- **README.md**: Complete documentation (4,000+ words)
- **QUICKSTART.md**: 5-minute setup guide
- **DATA_CHALLENGES.md**: Deep dive into 10 data integration challenges
- **Code comments**: Extensive inline documentation

## Key Features

### Realistic Data Modeling

✓ Multi-table relational structure
✓ Complex many-to-many relationships
✓ Geographic data (coordinates, census tracts)
✓ Temporal data (appointments, outcomes over time)
✓ Categorical and continuous variables
✓ Derived metrics (distances, travel times)

### Intentional Data Quality Issues

✓ Missing coordinates (14-15% of records)
✓ Missing census tract identifiers (8.4%)
✓ Missing phone numbers (2%)
✓ Variable no-show rates by barriers (10-25%)
✓ Incomplete outcome data
✓ Realistic distributions based on demographics

### Research-Ready Analytics

✓ Spatial accessibility metrics
✓ Disparity analyses
✓ Outcome measurement
✓ Multi-dimensional access indices
✓ Social determinants integration
✓ Transportation barrier modeling

### Extensibility

✓ Modular design for easy modification
✓ Template files for configuration
✓ Clear extension points in code
✓ Multiple output formats (CSV, database views)
✓ Reusable query patterns

## Technical Stack

- **Database**: PostgreSQL 12+ (with optional PostGIS for advanced spatial)
- **Languages**: Python 3.8+, SQL
- **Libraries**: pandas, numpy, matplotlib, seaborn, psycopg2
- **Data Format**: CSV for interchange
- **Documentation**: Markdown

## Use Cases

### 1. Education

- Teaching healthcare data science
- Demonstrating data integration challenges
- SQL and Python skill development
- Research methods training

### 2. Research

- Prototyping accessibility studies
- Testing analytical approaches
- Developing composite metrics
- Validating methodology

### 3. Development

- Building healthcare dashboards
- Designing data pipelines
- Testing GIS applications
- Benchmarking performance

### 4. Policy

- Understanding access measurement
- Evaluating intervention impacts
- Identifying underserved areas
- Informing resource allocation

## File Summary

| File | Lines | Purpose |
|------|-------|---------|
| schema.sql | 300+ | Database schema definition |
| generate_sample_data.py | 650+ | Synthetic data generation |
| load_data.py | 280+ | Database ETL pipeline |
| analyze_accessibility.py | 550+ | Analysis suite |
| check_data_quality.py | 350+ | Quality validation |
| explore_data_csv.py | 400+ | CSV-based exploration |
| README.md | 750+ | Complete documentation |
| QUICKSTART.md | 350+ | Quick start guide |
| DATA_CHALLENGES.md | 750+ | Data challenge documentation |

**Total**: ~4,500 lines of code and documentation

## Data Summary

| Dataset | Records | Fields | Size |
|---------|---------|--------|------|
| Providers | 50 | 19 | 12 KB |
| Patients | 500 | 19 | 90 KB |
| Appointments | 2,000 | 15 | 205 KB |
| Health Outcomes | 1,500 | 11 | 120 KB |
| Census Data | 10 | 17 | 2.5 KB |
| Provider Services | 169 | 7 | 9.5 KB |
| Transit Stops | 100 | 8 | 9.5 KB |
| Quality Issues | 77 | 9 | 8.7 KB |

**Total**: ~450 KB of sample data

## Key Metrics Demonstrated

### Access Barriers
- 17.6% of patients lack transportation
- 15.8% lack internet access
- 14.4% are uninsured
- Average travel: 153 miles (demonstrates challenge!)
- No-show rate: 17.6%

### Provider Capacity
- 62% accept Medicaid
- 86% wheelchair accessible
- Average wait: 47.6 minutes
- 50 providers across 8 cities
- 12 specialties represented

### Health Outcomes
- 38% condition control rate
- 6.9% hospitalization rate
- 3.3% preventable hospitalization rate
- 1,086 outcome records

### Social Determinants
- Poverty rate: 17.1% average
- Uninsured: 13.2% average
- No vehicle: 12.8% average
- 10% of tracts are HPSAs
- 20% are food deserts

## Research Questions Answered

1. How does geographic distance affect healthcare utilization?
2. What role does insurance play in access?
3. How do social determinants impact health outcomes?
4. What is the effect of transportation barriers?
5. Where are healthcare deserts located?
6. Which populations face the greatest disparities?
7. What factors predict preventable hospitalizations?
8. How can we measure accessibility comprehensively?

## Comparison to Real Studies

This example mirrors methodologies from:
- Two-step floating catchment area (2SFCA) studies
- Health professional shortage area (HPSA) analyses
- Social determinants of health research
- Healthcare utilization disparities studies
- Preventable hospitalization research

Key differences:
- Synthetic data (vs. real patient data)
- Simplified geography (10 tracts vs. hundreds)
- Limited time period (2 years vs. 5-10 years)
- Fewer conditions tracked
- Simplified distance calculations

## Future Enhancements

Potential additions:
1. **Advanced spatial**: PostGIS integration, network routing
2. **Temporal**: Time series analyses, seasonal patterns
3. **Visualization**: Interactive maps, dashboards
4. **Machine learning**: Predictive models for no-shows, outcomes
5. **Simulation**: What-if scenarios for interventions
6. **Real data**: Integration guides for actual data sources
7. **Privacy**: De-identification techniques, differential privacy
8. **Performance**: Optimization for larger datasets

## Learning Objectives

After working through this example, users will understand:

✓ Healthcare data modeling principles
✓ Common data quality issues and solutions
✓ Spatial accessibility measurement
✓ Social determinants integration
✓ Disparity analysis methods
✓ Database design for research
✓ ETL pipeline development
✓ Research reproducibility practices

## Acknowledgments

This example synthesizes best practices from:
- Health services research literature
- Public health data standards
- Healthcare data science community
- Open source geospatial projects

## License & Usage

Educational and research use encouraged. All data is synthetic.

For questions or contributions, please see repository documentation.

---

**Version**: 1.0
**Created**: November 2024
**Data**: Synthetic, North Carolina-based example
**Purpose**: Educational demonstration of healthcare accessibility research methods
