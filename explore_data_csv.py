#!/usr/bin/env python3
"""
Explore Healthcare Accessibility Data (CSV-based)

This script provides basic exploratory analysis directly from CSV files,
without requiring a database connection. Useful for quick data exploration.

Usage:
    python explore_data_csv.py
"""

import pandas as pd
from pathlib import Path
import sys

DATA_DIR = Path("sample_data")

def load_data():
    """Load all CSV files into pandas DataFrames."""
    print("Loading data files...")

    try:
        data = {
            'providers': pd.read_csv(DATA_DIR / "providers.csv"),
            'patients': pd.read_csv(DATA_DIR / "patients.csv"),
            'appointments': pd.read_csv(DATA_DIR / "appointments.csv"),
            'health_outcomes': pd.read_csv(DATA_DIR / "health_outcomes.csv"),
            'census_data': pd.read_csv(DATA_DIR / "census_data.csv"),
            'provider_services': pd.read_csv(DATA_DIR / "provider_services.csv"),
            'transit_stops': pd.read_csv(DATA_DIR / "public_transit_stops.csv"),
            'data_sources': pd.read_csv(DATA_DIR / "data_sources.csv"),
            'data_quality_issues': pd.read_csv(DATA_DIR / "data_quality_issues.csv"),
        }

        print(f"✓ Loaded {len(data)} data files\n")
        return data

    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        print("Please run 'python generate_sample_data.py' first to create sample data.")
        sys.exit(1)


def print_section(title):
    """Print formatted section header."""
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def dataset_overview(data):
    """Print overview of all datasets."""
    print_section("DATASET OVERVIEW")

    for name, df in data.items():
        print(f"\n{name.upper()}")
        print(f"  Records: {len(df):,}")
        print(f"  Columns: {len(df.columns)}")
        print(f"  Memory: {df.memory_usage(deep=True).sum() / 1024:.1f} KB")


def data_quality_summary(data):
    """Summarize data quality issues."""
    print_section("DATA QUALITY SUMMARY")

    # Missing coordinates
    missing_patient_coords = data['patients'][['latitude', 'longitude']].isna().any(axis=1).sum()
    missing_provider_coords = data['providers'][['latitude', 'longitude']].isna().any(axis=1).sum()

    print(f"\nMissing Data:")
    print(f"  Patient coordinates: {missing_patient_coords} ({missing_patient_coords/len(data['patients'])*100:.1f}%)")
    print(f"  Provider coordinates: {missing_provider_coords} ({missing_provider_coords/len(data['providers'])*100:.1f}%)")
    print(f"  Patient census tract: {data['patients']['census_tract'].isna().sum()}")
    print(f"  Provider phone: {data['providers']['phone'].isna().sum()}")

    # Appointment patterns
    appts = data['appointments']
    print(f"\nAppointment Status:")
    print(appts['appointment_status'].value_counts().to_string())


def provider_analysis(data):
    """Analyze provider distribution."""
    print_section("PROVIDER ANALYSIS")

    providers = data['providers']

    print("\nBy Specialty:")
    print(providers['specialty'].value_counts().head(10).to_string())

    print("\n\nBy Type:")
    print(providers['provider_type'].value_counts().to_string())

    print("\n\nBy City:")
    print(providers['city'].value_counts().to_string())

    print(f"\n\nAccepts Medicaid: {providers['accepts_medicaid'].sum()} ({providers['accepts_medicaid'].sum()/len(providers)*100:.1f}%)")
    print(f"Wheelchair Accessible: {providers['wheelchair_accessible'].sum()} ({providers['wheelchair_accessible'].sum()/len(providers)*100:.1f}%)")


def patient_demographics(data):
    """Analyze patient demographics."""
    print_section("PATIENT DEMOGRAPHICS")

    patients = data['patients']

    # Age distribution
    current_year = 2024
    patients['age'] = current_year - patients['birth_year']

    print("\nAge Distribution:")
    print(f"  Mean: {patients['age'].mean():.1f} years")
    print(f"  Median: {patients['age'].median():.1f} years")
    print(f"  Range: {patients['age'].min()}-{patients['age'].max()} years")

    print("\n\nInsurance Type:")
    print(patients['insurance_type'].value_counts().to_string())

    print("\n\nRace/Ethnicity:")
    print(patients['race_ethnicity'].value_counts().to_string())

    print("\n\nIncome Bracket:")
    print(patients['income_bracket'].value_counts().to_string())

    print(f"\n\nHas Transportation: {patients['has_transportation'].sum()} ({patients['has_transportation'].sum()/len(patients)*100:.1f}%)")
    print(f"Has Internet Access: {patients['has_internet_access'].sum()} ({patients['has_internet_access'].sum()/len(patients)*100:.1f}%)")

    # Chronic conditions
    patients_with_conditions = (patients['chronic_conditions'].str.len() > 0).sum()
    print(f"Patients with Chronic Conditions: {patients_with_conditions} ({patients_with_conditions/len(patients)*100:.1f}%)")


def utilization_analysis(data):
    """Analyze healthcare utilization patterns."""
    print_section("HEALTHCARE UTILIZATION")

    appts = data['appointments']
    patients = data['patients']

    # Merge with patient data
    appts_with_patients = appts.merge(patients[['patient_id', 'insurance_type', 'has_transportation']],
                                      on='patient_id', how='left')

    print("\nAppointments by Insurance Type:")
    insurance_util = appts_with_patients.groupby('insurance_type').agg({
        'appointment_id': 'count',
        'travel_distance_miles': 'mean',
        'wait_time_minutes': 'mean'
    }).round(2)
    insurance_util.columns = ['Total Appointments', 'Avg Distance (mi)', 'Avg Wait (min)']
    print(insurance_util.to_string())

    print("\n\nNo-Show Analysis:")
    no_show_by_transport = pd.crosstab(
        appts_with_patients['has_transportation'],
        appts_with_patients['appointment_status'],
        normalize='index'
    ) * 100
    print(no_show_by_transport.round(1).to_string())

    print("\n\nVisit Type Distribution:")
    print(appts['visit_type'].value_counts().to_string())

    print(f"\n\nTelehealth Visits: {appts['telehealth'].sum()} ({appts['telehealth'].sum()/len(appts)*100:.1f}%)")


def health_outcomes_analysis(data):
    """Analyze health outcomes."""
    print_section("HEALTH OUTCOMES")

    outcomes = data['health_outcomes']

    print("\nOutcome Types:")
    print(outcomes['outcome_type'].value_counts().to_string())

    print(f"\n\nCondition Control Rate: {outcomes['is_controlled'].sum()/len(outcomes)*100:.1f}%")
    print(f"Hospitalization Rate: {outcomes['hospitalization'].sum()/len(outcomes)*100:.1f}%")
    print(f"ER Visit Rate: {outcomes['er_visit'].sum()/len(outcomes)*100:.1f}%")
    print(f"Preventable Hospitalization Rate: {outcomes['preventable_hospitalization'].sum()/len(outcomes)*100:.1f}%")


def social_determinants_analysis(data):
    """Analyze social determinants."""
    print_section("SOCIAL DETERMINANTS OF HEALTH")

    census = data['census_data']

    print("\nCensus Tract Summary:")
    print(f"  Total Population: {census['population'].sum():,}")
    print(f"  Median Income (avg): ${census['median_income'].mean():,.0f}")
    print(f"  Poverty Rate (avg): {census['poverty_rate'].mean():.1f}%")
    print(f"  Uninsured Rate (avg): {census['uninsured_rate'].mean():.1f}%")
    print(f"  No Vehicle Rate (avg): {census['no_vehicle_rate'].mean():.1f}%")
    print(f"  Broadband Access (avg): {census['broadband_access_rate'].mean():.1f}%")

    print("\n\nHealth Professional Shortage Areas:")
    hpsa_count = census['health_professional_shortage_area'].sum()
    print(f"  HPSA Tracts: {hpsa_count} of {len(census)} ({hpsa_count/len(census)*100:.1f}%)")

    print("\n\nFood Deserts:")
    food_desert_count = census['food_desert'].sum()
    print(f"  Food Desert Tracts: {food_desert_count} of {len(census)} ({food_desert_count/len(census)*100:.1f}%)")


def quick_insights(data):
    """Generate quick actionable insights."""
    print_section("KEY INSIGHTS")

    appts = data['appointments']
    patients = data['patients']
    providers = data['providers']
    census = data['census_data']

    # Merge data for analysis
    appts_full = appts.merge(
        patients[['patient_id', 'insurance_type', 'has_transportation', 'census_tract']],
        on='patient_id'
    )

    print("\n1. ACCESS BARRIERS")
    no_transport = patients['has_transportation'] == False
    print(f"   - {no_transport.sum()} patients ({no_transport.sum()/len(patients)*100:.1f}%) lack transportation")

    no_internet = patients['has_internet_access'] == False
    print(f"   - {no_internet.sum()} patients ({no_internet.sum()/len(patients)*100:.1f}%) lack internet access")

    uninsured = patients['insurance_type'] == 'Uninsured'
    print(f"   - {uninsured.sum()} patients ({uninsured.sum()/len(patients)*100:.1f}%) are uninsured")

    print("\n2. UTILIZATION PATTERNS")
    no_show_rate = (appts['appointment_status'] == 'No-Show').sum() / len(appts) * 100
    print(f"   - Overall no-show rate: {no_show_rate:.1f}%")

    completed_appts = appts[appts['appointment_status'] == 'Completed']
    if len(completed_appts) > 0:
        avg_distance = completed_appts['travel_distance_miles'].mean()
        avg_wait = completed_appts['wait_time_minutes'].mean()
        print(f"   - Average travel distance: {avg_distance:.1f} miles")
        print(f"   - Average wait time: {avg_wait:.1f} minutes")

    print("\n3. PROVIDER CAPACITY")
    medicaid_providers = providers['accepts_medicaid'].sum()
    print(f"   - {medicaid_providers} of {len(providers)} providers accept Medicaid ({medicaid_providers/len(providers)*100:.1f}%)")

    print("\n4. HEALTH OUTCOMES")
    outcomes = data['health_outcomes']
    if len(outcomes) > 0:
        controlled_rate = outcomes['is_controlled'].sum() / len(outcomes) * 100
        prev_hosp_rate = outcomes['preventable_hospitalization'].sum() / len(outcomes) * 100
        print(f"   - Chronic condition control rate: {controlled_rate:.1f}%")
        print(f"   - Preventable hospitalization rate: {prev_hosp_rate:.1f}%")


def main():
    """Run exploratory analysis."""
    print("=" * 80)
    print("HEALTHCARE ACCESSIBILITY DATA EXPLORATION (CSV-based)")
    print("=" * 80)

    # Load data
    data = load_data()

    # Run analyses
    dataset_overview(data)
    data_quality_summary(data)
    provider_analysis(data)
    patient_demographics(data)
    utilization_analysis(data)
    health_outcomes_analysis(data)
    social_determinants_analysis(data)
    quick_insights(data)

    print("\n" + "=" * 80)
    print("✓ Exploration complete!")
    print("=" * 80)
    print("\nNext steps:")
    print("  1. Load data into PostgreSQL: python load_data.py")
    print("  2. Run full analyses: python analyze_accessibility.py")
    print("  3. Check data quality: python check_data_quality.py")
    print("  4. Read README.md for detailed documentation")


if __name__ == "__main__":
    main()
