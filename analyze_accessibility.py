#!/usr/bin/env python3
"""
Healthcare Accessibility Analysis Scripts
Demonstrates common research questions and analytical approaches.
"""

import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys
import warnings
warnings.filterwarnings('ignore')

# Database connection parameters
DB_PARAMS = {
    "dbname": "healthcare_accessibility",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": 5432
}

# Create output directory
OUTPUT_DIR = Path("analysis_results")
OUTPUT_DIR.mkdir(exist_ok=True)


def connect_db():
    """Connect to PostgreSQL database."""
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        return conn
    except psycopg2.Error as e:
        print(f"✗ Error connecting to database: {e}")
        sys.exit(1)


def run_query(conn, query, description=""):
    """Execute query and return results as pandas DataFrame."""
    if description:
        print(f"\n{description}")
        print("-" * 70)

    try:
        df = pd.read_sql_query(query, conn)
        return df
    except Exception as e:
        print(f"✗ Query error: {e}")
        return None


# ============================================================================
# ANALYSIS 1: Geographic Access Barriers
# ============================================================================

def analyze_geographic_barriers(conn):
    """Analyze geographic barriers to healthcare access."""
    print("\n" + "=" * 70)
    print("ANALYSIS 1: GEOGRAPHIC ACCESS BARRIERS")
    print("=" * 70)

    # Query: Average distance to nearest provider by census tract
    query = """
    WITH nearest_provider AS (
        SELECT
            origin_census_tract,
            MIN(distance_miles) as nearest_provider_distance
        FROM travel_matrix
        GROUP BY origin_census_tract
    )
    SELECT
        cd.census_tract,
        cd.county,
        cd.population,
        cd.rural_urban_code,
        CASE
            WHEN cd.rural_urban_code <= 3 THEN 'Urban'
            ELSE 'Rural'
        END as area_type,
        np.nearest_provider_distance,
        cd.no_vehicle_rate,
        cd.poverty_rate,
        cd.health_professional_shortage_area
    FROM census_data cd
    LEFT JOIN nearest_provider np ON cd.census_tract = np.origin_census_tract
    ORDER BY np.nearest_provider_distance DESC
    """

    df = run_query(conn, query, "Distance to nearest healthcare provider by census tract:")
    if df is not None:
        print(f"\nSummary Statistics:")
        print(df[['nearest_provider_distance', 'no_vehicle_rate', 'poverty_rate']].describe())

        # Compare urban vs rural
        print("\n\nUrban vs Rural Comparison:")
        comparison = df.groupby('area_type').agg({
            'nearest_provider_distance': 'mean',
            'no_vehicle_rate': 'mean',
            'poverty_rate': 'mean',
            'population': 'sum'
        })
        print(comparison)

        # Export results
        df.to_csv(OUTPUT_DIR / "geographic_barriers.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'geographic_barriers.csv'}")

    return df


# ============================================================================
# ANALYSIS 2: Insurance and Access
# ============================================================================

def analyze_insurance_access(conn):
    """Analyze relationship between insurance type and healthcare utilization."""
    print("\n" + "=" * 70)
    print("ANALYSIS 2: INSURANCE TYPE AND HEALTHCARE ACCESS")
    print("=" * 70)

    query = """
    SELECT
        p.insurance_type,
        COUNT(DISTINCT p.patient_id) as patient_count,
        COUNT(DISTINCT a.appointment_id) as total_appointments,
        COUNT(DISTINCT a.appointment_id)::FLOAT / COUNT(DISTINCT p.patient_id) as appts_per_patient,
        AVG(CASE WHEN a.appointment_status = 'Completed' THEN 1 ELSE 0 END) as completion_rate,
        AVG(CASE WHEN a.appointment_status = 'No-Show' THEN 1 ELSE 0 END) as no_show_rate,
        AVG(a.travel_distance_miles) as avg_travel_distance,
        AVG(a.wait_time_minutes) as avg_wait_time
    FROM patients p
    LEFT JOIN appointments a ON p.patient_id = a.patient_id
    WHERE p.insurance_type IS NOT NULL
    GROUP BY p.insurance_type
    ORDER BY appts_per_patient DESC
    """

    df = run_query(conn, query, "Healthcare utilization by insurance type:")
    if df is not None:
        print(df.to_string(index=False))

        # Export
        df.to_csv(OUTPUT_DIR / "insurance_access.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'insurance_access.csv'}")

    return df


# ============================================================================
# ANALYSIS 3: Social Determinants and Health Outcomes
# ============================================================================

def analyze_social_determinants_outcomes(conn):
    """Analyze relationship between social determinants and health outcomes."""
    print("\n" + "=" * 70)
    print("ANALYSIS 3: SOCIAL DETERMINANTS AND HEALTH OUTCOMES")
    print("=" * 70)

    query = """
    WITH patient_outcomes AS (
        SELECT
            p.patient_id,
            p.census_tract,
            p.insurance_type,
            p.income_bracket,
            p.has_transportation,
            COUNT(DISTINCT ho.outcome_id) as outcome_count,
            AVG(CASE WHEN ho.is_controlled THEN 1 ELSE 0 END) as condition_control_rate,
            MAX(CASE WHEN ho.hospitalization THEN 1 ELSE 0 END) as had_hospitalization,
            MAX(CASE WHEN ho.preventable_hospitalization THEN 1 ELSE 0 END) as had_preventable_hosp
        FROM patients p
        LEFT JOIN health_outcomes ho ON p.patient_id = ho.patient_id
        WHERE p.chronic_conditions != ''
        GROUP BY p.patient_id, p.census_tract, p.insurance_type, p.income_bracket, p.has_transportation
    )
    SELECT
        cd.census_tract,
        cd.county,
        cd.median_income,
        cd.poverty_rate,
        cd.uninsured_rate,
        cd.no_vehicle_rate,
        cd.health_professional_shortage_area,
        COUNT(DISTINCT po.patient_id) as patients_with_chronic_conditions,
        AVG(po.condition_control_rate) as avg_condition_control,
        AVG(po.had_hospitalization::INT) as hospitalization_rate,
        AVG(po.had_preventable_hosp::INT) as preventable_hosp_rate
    FROM census_data cd
    LEFT JOIN patient_outcomes po ON cd.census_tract = po.census_tract
    WHERE po.patient_id IS NOT NULL
    GROUP BY cd.census_tract, cd.county, cd.median_income, cd.poverty_rate,
             cd.uninsured_rate, cd.no_vehicle_rate, cd.health_professional_shortage_area
    ORDER BY cd.poverty_rate DESC
    """

    df = run_query(conn, query, "Social determinants and health outcomes by census tract:")
    if df is not None:
        print(f"\nSummary Statistics:")
        print(df[['poverty_rate', 'avg_condition_control', 'hospitalization_rate']].describe())

        # Correlation analysis
        print("\n\nCorrelation between social factors and health outcomes:")
        corr_cols = ['median_income', 'poverty_rate', 'uninsured_rate', 'no_vehicle_rate',
                     'avg_condition_control', 'hospitalization_rate', 'preventable_hosp_rate']
        correlation = df[corr_cols].corr()
        print(correlation)

        # Export
        df.to_csv(OUTPUT_DIR / "social_determinants_outcomes.csv", index=False)
        correlation.to_csv(OUTPUT_DIR / "sdoh_correlations.csv")
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'social_determinants_outcomes.csv'}")

    return df


# ============================================================================
# ANALYSIS 4: Transportation Barriers
# ============================================================================

def analyze_transportation_barriers(conn):
    """Analyze impact of transportation on healthcare access."""
    print("\n" + "=" * 70)
    print("ANALYSIS 4: TRANSPORTATION BARRIERS")
    print("=" * 70)

    query = """
    SELECT
        p.has_transportation,
        cd.rural_urban_code <= 3 as is_urban,
        COUNT(DISTINCT p.patient_id) as patient_count,
        COUNT(DISTINCT a.appointment_id) as total_appointments,
        AVG(CASE WHEN a.appointment_status = 'Completed' THEN 1 ELSE 0 END) as completion_rate,
        AVG(CASE WHEN a.appointment_status = 'No-Show' THEN 1 ELSE 0 END) as no_show_rate,
        AVG(CASE WHEN a.appointment_status = 'Cancelled' THEN 1 ELSE 0 END) as cancellation_rate,
        AVG(a.travel_distance_miles) as avg_travel_distance,
        AVG(a.travel_time_minutes) as avg_travel_time,
        SUM(CASE WHEN a.telehealth THEN 1 ELSE 0 END)::FLOAT / COUNT(a.appointment_id) as telehealth_rate
    FROM patients p
    LEFT JOIN appointments a ON p.patient_id = a.patient_id
    LEFT JOIN census_data cd ON p.census_tract = cd.census_tract
    WHERE p.has_transportation IS NOT NULL
    GROUP BY p.has_transportation, is_urban
    ORDER BY p.has_transportation DESC, is_urban DESC
    """

    df = run_query(conn, query, "Impact of transportation access on healthcare utilization:")
    if df is not None:
        print(df.to_string(index=False))

        # Export
        df.to_csv(OUTPUT_DIR / "transportation_barriers.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'transportation_barriers.csv'}")

    return df


# ============================================================================
# ANALYSIS 5: Provider Capacity and Wait Times
# ============================================================================

def analyze_provider_capacity(conn):
    """Analyze provider capacity and wait times."""
    print("\n" + "=" * 70)
    print("ANALYSIS 5: PROVIDER CAPACITY AND WAIT TIMES")
    print("=" * 70)

    query = """
    SELECT
        pr.specialty,
        COUNT(DISTINCT pr.provider_id) as provider_count,
        AVG(ps.average_wait_days) as avg_wait_days,
        AVG(CASE WHEN ps.accepts_new_patients THEN 1 ELSE 0 END) as pct_accepting_new,
        COUNT(DISTINCT a.appointment_id) as total_appointments,
        COUNT(DISTINCT a.patient_id) as unique_patients,
        AVG(a.wait_time_minutes) as avg_wait_time_minutes,
        AVG(a.travel_distance_miles) as avg_patient_travel
    FROM providers pr
    LEFT JOIN provider_services ps ON pr.provider_id = ps.provider_id
    LEFT JOIN appointments a ON pr.provider_id = a.provider_id AND a.appointment_status = 'Completed'
    WHERE pr.specialty IS NOT NULL
    GROUP BY pr.specialty
    ORDER BY total_appointments DESC
    """

    df = run_query(conn, query, "Provider capacity and wait times by specialty:")
    if df is not None:
        print(df.to_string(index=False))

        # Export
        df.to_csv(OUTPUT_DIR / "provider_capacity.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'provider_capacity.csv'}")

    return df


# ============================================================================
# ANALYSIS 6: Disparities Analysis
# ============================================================================

def analyze_disparities(conn):
    """Analyze healthcare access disparities across demographic groups."""
    print("\n" + "=" * 70)
    print("ANALYSIS 6: HEALTHCARE ACCESS DISPARITIES")
    print("=" * 70)

    query = """
    SELECT
        p.race_ethnicity,
        p.income_bracket,
        COUNT(DISTINCT p.patient_id) as patient_count,
        COUNT(DISTINCT a.appointment_id)::FLOAT / COUNT(DISTINCT p.patient_id) as appts_per_patient,
        AVG(CASE WHEN a.appointment_status = 'Completed' THEN 1 ELSE 0 END) as completion_rate,
        AVG(a.travel_distance_miles) as avg_travel_distance,
        AVG(CASE WHEN p.has_transportation = FALSE THEN 1 ELSE 0 END) as pct_no_transportation,
        AVG(CASE WHEN p.has_internet_access = FALSE THEN 1 ELSE 0 END) as pct_no_internet
    FROM patients p
    LEFT JOIN appointments a ON p.patient_id = a.patient_id
    WHERE p.race_ethnicity IS NOT NULL AND p.income_bracket IS NOT NULL
    GROUP BY p.race_ethnicity, p.income_bracket
    HAVING COUNT(DISTINCT p.patient_id) >= 5
    ORDER BY p.race_ethnicity, p.income_bracket
    """

    df = run_query(conn, query, "Healthcare access by race/ethnicity and income:")
    if df is not None:
        print(df.to_string(index=False))

        # Export
        df.to_csv(OUTPUT_DIR / "access_disparities.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'access_disparities.csv'}")

    return df


# ============================================================================
# ANALYSIS 7: Preventable Hospitalizations
# ============================================================================

def analyze_preventable_hospitalizations(conn):
    """Identify factors associated with preventable hospitalizations."""
    print("\n" + "=" * 70)
    print("ANALYSIS 7: PREVENTABLE HOSPITALIZATIONS")
    print("=" * 70)

    query = """
    WITH patient_summary AS (
        SELECT
            p.patient_id,
            p.census_tract,
            p.insurance_type,
            p.has_transportation,
            cd.health_professional_shortage_area,
            cd.poverty_rate,
            MIN(tm.distance_miles) as distance_to_nearest_provider,
            COUNT(DISTINCT CASE WHEN a.appointment_status = 'Completed' THEN a.appointment_id END) as completed_visits,
            MAX(CASE WHEN ho.preventable_hospitalization THEN 1 ELSE 0 END) as had_preventable_hosp
        FROM patients p
        LEFT JOIN census_data cd ON p.census_tract = cd.census_tract
        LEFT JOIN travel_matrix tm ON p.census_tract = tm.origin_census_tract
        LEFT JOIN appointments a ON p.patient_id = a.patient_id
        LEFT JOIN health_outcomes ho ON p.patient_id = ho.patient_id
        WHERE p.chronic_conditions != ''
        GROUP BY p.patient_id, p.census_tract, p.insurance_type, p.has_transportation,
                 cd.health_professional_shortage_area, cd.poverty_rate
    )
    SELECT
        insurance_type,
        has_transportation,
        health_professional_shortage_area as is_hpsa,
        COUNT(*) as patient_count,
        AVG(distance_to_nearest_provider) as avg_distance_to_provider,
        AVG(completed_visits) as avg_completed_visits,
        AVG(had_preventable_hosp) as preventable_hosp_rate,
        AVG(poverty_rate) as avg_poverty_rate
    FROM patient_summary
    GROUP BY insurance_type, has_transportation, health_professional_shortage_area
    ORDER BY preventable_hosp_rate DESC
    """

    df = run_query(conn, query, "Factors associated with preventable hospitalizations:")
    if df is not None:
        print(df.to_string(index=False))

        # Export
        df.to_csv(OUTPUT_DIR / "preventable_hospitalizations.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'preventable_hospitalizations.csv'}")

    return df


# ============================================================================
# ANALYSIS 8: Access Index Creation
# ============================================================================

def create_access_index(conn):
    """
    Create a composite healthcare access index for each census tract.
    Demonstrates multi-dimensional measurement of accessibility.
    """
    print("\n" + "=" * 70)
    print("ANALYSIS 8: COMPOSITE HEALTHCARE ACCESS INDEX")
    print("=" * 70)

    query = """
    WITH tract_metrics AS (
        SELECT
            cd.census_tract,
            cd.county,
            cd.population,
            -- Geographic access (0-100, higher is better)
            100 - LEAST(AVG(tm.distance_miles) * 5, 100) as geographic_access_score,
            -- Provider availability (based on provider-to-population ratio)
            (COUNT(DISTINCT pr.provider_id)::FLOAT / (cd.population / 1000.0)) * 20 as provider_availability_score,
            -- Transportation access (0-100)
            (100 - cd.no_vehicle_rate) as transportation_score,
            -- Insurance coverage (0-100)
            (100 - cd.uninsured_rate) as insurance_coverage_score,
            -- Socioeconomic factors (0-100)
            LEAST(cd.median_income / 1000.0, 100) as economic_score,
            -- Health professional shortage area penalty
            CASE WHEN cd.health_professional_shortage_area THEN 0 ELSE 20 END as hpsa_score
        FROM census_data cd
        LEFT JOIN travel_matrix tm ON cd.census_tract = tm.origin_census_tract
        LEFT JOIN providers pr ON tm.destination_provider_id = pr.provider_id
            AND tm.distance_miles <= 10
        GROUP BY cd.census_tract, cd.county, cd.population, cd.no_vehicle_rate,
                 cd.uninsured_rate, cd.median_income, cd.health_professional_shortage_area
    )
    SELECT
        census_tract,
        county,
        population,
        ROUND(geographic_access_score::NUMERIC, 1) as geographic_access,
        ROUND(provider_availability_score::NUMERIC, 1) as provider_availability,
        ROUND(transportation_score::NUMERIC, 1) as transportation_access,
        ROUND(insurance_coverage_score::NUMERIC, 1) as insurance_coverage,
        ROUND(economic_score::NUMERIC, 1) as economic_factors,
        hpsa_score,
        -- Composite index (weighted average)
        ROUND((
            geographic_access_score * 0.25 +
            provider_availability_score * 0.20 +
            transportation_score * 0.20 +
            insurance_coverage_score * 0.15 +
            economic_score * 0.10 +
            hpsa_score * 0.10
        )::NUMERIC, 1) as composite_access_index
    FROM tract_metrics
    ORDER BY composite_access_index DESC
    """

    df = run_query(conn, query, "Composite healthcare access index by census tract:")
    if df is not None:
        print(df.to_string(index=False))

        print("\n\nAccess Index Categories:")
        df['access_category'] = pd.cut(df['composite_access_index'],
                                       bins=[0, 40, 60, 80, 100],
                                       labels=['Low', 'Medium-Low', 'Medium-High', 'High'])
        print(df['access_category'].value_counts().sort_index())

        # Export
        df.to_csv(OUTPUT_DIR / "access_index.csv", index=False)
        print(f"\n✓ Results saved to {OUTPUT_DIR / 'access_index.csv'}")

    return df


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run all analyses."""
    print("=" * 70)
    print("HEALTHCARE ACCESSIBILITY RESEARCH ANALYSIS")
    print("=" * 70)

    conn = connect_db()

    try:
        # Run all analyses
        analyze_geographic_barriers(conn)
        analyze_insurance_access(conn)
        analyze_social_determinants_outcomes(conn)
        analyze_transportation_barriers(conn)
        analyze_provider_capacity(conn)
        analyze_disparities(conn)
        analyze_preventable_hospitalizations(conn)
        create_access_index(conn)

        print("\n" + "=" * 70)
        print("✓ All analyses complete!")
        print(f"  Results saved to: {OUTPUT_DIR.absolute()}/")
        print("=" * 70)

    except Exception as e:
        print(f"\n✗ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
