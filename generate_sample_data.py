#!/usr/bin/env python3
"""
Generate realistic sample data for healthcare accessibility research.
Includes intentional data quality issues to demonstrate real-world challenges.
"""

import csv
import random
import datetime
from datetime import timedelta
from pathlib import Path
import json

# Set random seed for reproducibility
random.seed(42)

# Create data directory
DATA_DIR = Path("sample_data")
DATA_DIR.mkdir(exist_ok=True)

# ============================================================================
# CONFIGURATION AND REFERENCE DATA
# ============================================================================

# North Carolina geographic areas (sample region)
NC_REGIONS = [
    {"city": "Charlotte", "zip": "28202", "lat": 35.2271, "lng": -80.8431, "tract": "37119006800", "urban": True},
    {"city": "Raleigh", "zip": "27601", "lat": 35.7796, "lng": -78.6382, "tract": "37183050100", "urban": True},
    {"city": "Durham", "zip": "27701", "lat": 35.9940, "lng": -78.8986, "tract": "37063001600", "urban": True},
    {"city": "Asheville", "zip": "28801", "lat": 35.5951, "lng": -82.5515, "tract": "37021010300", "urban": False},
    {"city": "Wilmington", "zip": "28401", "lat": 34.2257, "lng": -77.9447, "tract": "37129000600", "urban": True},
    {"city": "Winston-Salem", "zip": "27101", "lat": 36.0999, "lng": -80.2442, "tract": "37067003800", "urban": True},
    {"city": "Fayetteville", "zip": "28301", "lat": 35.0527, "lng": -78.8784, "tract": "37051020500", "urban": False},
    {"city": "Greensboro", "zip": "27401", "lat": 36.0726, "lng": -79.7920, "tract": "37081001100", "urban": True},
    {"city": "Murphy", "zip": "28906", "lat": 35.0875, "lng": -84.0349, "tract": "37039960100", "urban": False},
    {"city": "Boone", "zip": "28607", "lat": 36.2168, "lng": -81.6746, "tract": "37189950100", "urban": False},
]

SPECIALTIES = [
    "Primary Care", "Family Medicine", "Internal Medicine", "Pediatrics",
    "Cardiology", "Endocrinology", "Orthopedics", "Dermatology",
    "Psychiatry", "Neurology", "Oncology", "Emergency Medicine"
]

PROVIDER_TYPES = ["Hospital", "Clinic", "Specialist Office", "Community Health Center", "Urgent Care"]

INSURANCE_TYPES = ["Medicare", "Medicaid", "Private", "Uninsured", "Dual Eligible"]

CHRONIC_CONDITIONS = [
    "Diabetes Type 2", "Hypertension", "COPD", "Asthma", "Heart Disease",
    "Depression", "Arthritis", "Chronic Kidney Disease", "Cancer"
]

LANGUAGES = ["English", "Spanish", "Vietnamese", "Chinese", "Arabic"]

# ============================================================================
# DATA GENERATION FUNCTIONS
# ============================================================================

def generate_providers(n=50):
    """Generate provider data with realistic distributions and some data quality issues."""
    providers = []

    for i in range(n):
        region = random.choice(NC_REGIONS)
        provider_type = random.choice(PROVIDER_TYPES)

        # Add some geographic jitter
        lat = region["lat"] + random.uniform(-0.1, 0.1)
        lng = region["lng"] + random.uniform(-0.1, 0.1)

        # Realistic provider distribution - more primary care
        if random.random() < 0.4:
            specialty = random.choice(["Primary Care", "Family Medicine"])
        else:
            specialty = random.choice(SPECIALTIES)

        # Data quality issue: 5% missing phone numbers
        phone = f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}" \
                if random.random() > 0.05 else ""

        # Data quality issue: 10% missing coordinates
        if random.random() < 0.1:
            lat, lng = None, None

        # Specialists less likely to accept Medicaid
        accepts_medicaid = random.random() > 0.3 if specialty in ["Primary Care", "Family Medicine"] \
                          else random.random() > 0.6

        providers.append({
            "provider_id": f"PRV{i+1:05d}",
            "provider_name": f"{random.choice(['Mercy', 'Saint', 'Community', 'Regional', 'University'])} "
                           f"{region['city']} {provider_type}",
            "provider_type": provider_type,
            "specialty": specialty,
            "latitude": lat,
            "longitude": lng,
            "address": f"{random.randint(100, 9999)} {random.choice(['Main', 'Oak', 'Elm', 'Medical'])} St",
            "city": region["city"],
            "state": "NC",
            "zip_code": region["zip"],
            "phone": phone,
            "accepts_medicare": True,  # Most accept Medicare
            "accepts_medicaid": accepts_medicaid,
            "capacity_beds": random.randint(50, 500) if provider_type == "Hospital" else None,
            "operating_hours": "8am-5pm" if random.random() > 0.2 else "24/7",
            "languages_spoken": ",".join(random.sample(LANGUAGES, random.randint(1, 3))),
            "wheelchair_accessible": random.random() > 0.2,
            "created_date": datetime.datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1000)),
            "last_updated": datetime.datetime(2024, 1, 1) + timedelta(days=random.randint(0, 300)),
        })

    return providers


def generate_provider_services(providers):
    """Generate services offered by providers."""
    services = []
    service_id = 1

    for provider in providers:
        # Each provider offers 1-5 services
        n_services = random.randint(1, 5)

        for _ in range(n_services):
            services.append({
                "service_id": service_id,
                "provider_id": provider["provider_id"],
                "service_name": random.choice([
                    "Annual Physical", "Vaccination", "Chronic Disease Management",
                    "Mental Health Counseling", "Laboratory Services", "Imaging",
                    "Surgery", "Emergency Care", "Preventive Screening"
                ]),
                "service_category": provider["specialty"],
                "average_wait_days": random.randint(1, 60),
                "accepts_new_patients": random.random() > 0.3,
                "requires_referral": random.random() > 0.7,
            })
            service_id += 1

    return services


def generate_patients(n=500):
    """Generate patient data with realistic demographics and barriers."""
    patients = []

    for i in range(n):
        region = random.choice(NC_REGIONS)

        # Add geographic jitter for patient locations
        lat = region["lat"] + random.uniform(-0.2, 0.2)
        lng = region["lng"] + random.uniform(-0.2, 0.2)

        # Age distribution skewed towards older adults
        birth_year = random.choices(
            range(1930, 2020),
            weights=[3 if y < 1960 else 2 if y < 1980 else 1 for y in range(1930, 2020)]
        )[0]

        # Insurance based on age
        age = 2024 - birth_year
        if age >= 65:
            insurance = random.choice(["Medicare", "Dual Eligible"])
        else:
            insurance = random.choices(
                INSURANCE_TYPES,
                weights=[0.05, 0.15, 0.5, 0.3, 0]
            )[0]

        # Income correlated with insurance
        if insurance == "Medicaid":
            income = random.choice(["<20k", "20-40k"])
        elif insurance == "Uninsured":
            income = random.choice(["<20k", "20-40k", "40-60k"])
        else:
            income = random.choice(["20-40k", "40-60k", "60-100k", ">100k"])

        # Transportation barriers more common in rural areas and low income
        has_transportation = random.random() > (0.3 if not region["urban"] or income == "<20k" else 0.1)

        # Chronic conditions increase with age
        n_conditions = 0 if age < 40 else random.randint(0, 3) if age < 65 else random.randint(1, 4)
        conditions = random.sample(CHRONIC_CONDITIONS, n_conditions) if n_conditions > 0 else []

        # Data quality issue: 15% missing coordinates
        if random.random() < 0.15:
            lat, lng = None, None

        # Data quality issue: 8% missing census tract
        census_tract = region["tract"] if random.random() > 0.08 else None

        patients.append({
            "patient_id": f"PAT{i+1:06d}",
            "birth_year": birth_year,
            "gender": random.choice(["Male", "Female", "Other"]),
            "race_ethnicity": random.choices(
                ["White", "Black", "Hispanic", "Asian", "Other"],
                weights=[0.4, 0.25, 0.15, 0.1, 0.1]
            )[0],
            "latitude": lat,
            "longitude": lng,
            "zip_code": region["zip"],
            "census_tract": census_tract,
            "insurance_type": insurance,
            "income_bracket": income,
            "education_level": random.choice(["Less than HS", "High School", "Some College", "Bachelor's", "Graduate"]),
            "employment_status": random.choice(["Employed", "Unemployed", "Retired", "Disabled"]),
            "household_size": random.randint(1, 5),
            "has_transportation": has_transportation,
            "has_internet_access": random.random() > 0.15,
            "primary_language": random.choices(LANGUAGES, weights=[0.8, 0.1, 0.03, 0.04, 0.03])[0],
            "chronic_conditions": ",".join(conditions),
            "disability_status": random.choice(["None", "Mobility", "Vision", "Hearing", "Cognitive"]) \
                                if random.random() > 0.7 else "None",
            "created_date": datetime.datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1200)),
        })

    return patients


def generate_appointments(patients, providers, n=2000):
    """Generate appointment data with realistic patterns and no-shows."""
    appointments = []

    start_date = datetime.date(2023, 1, 1)
    end_date = datetime.date(2024, 10, 31)
    date_range = (end_date - start_date).days

    for i in range(n):
        patient = random.choice(patients)
        provider = random.choice(providers)

        # Appointment date
        appt_date = start_date + timedelta(days=random.randint(0, date_range))
        appt_time = datetime.time(random.randint(8, 16), random.choice([0, 15, 30, 45]))

        # Scheduled date is before appointment
        scheduled_date = appt_date - timedelta(days=random.randint(1, 60))

        # Visit type distribution
        visit_type = random.choices(
            ["Preventive", "Urgent", "Follow-up", "Emergency"],
            weights=[0.3, 0.2, 0.4, 0.1]
        )[0]

        # Status - higher no-show rate for certain groups
        no_show_risk = 0.15  # Base rate
        if patient["has_transportation"] == False:
            no_show_risk += 0.1
        if patient["insurance_type"] == "Uninsured":
            no_show_risk += 0.08

        if random.random() < no_show_risk:
            status = "No-Show"
            cancellation_reason = random.choice([
                "Transportation issue", "Forgot appointment", "Couldn't get time off work",
                "Childcare issue", "Feeling better"
            ])
        elif random.random() < 0.05:
            status = "Cancelled"
            cancellation_reason = "Patient cancelled"
        else:
            status = random.choice(["Scheduled", "Completed"]) if appt_date > datetime.date(2024, 10, 1) \
                    else "Completed"
            cancellation_reason = None

        # Calculate travel distance (simplified Euclidean distance)
        if patient["latitude"] and provider["latitude"]:
            lat_diff = patient["latitude"] - provider["latitude"]
            lng_diff = patient["longitude"] - provider["longitude"]
            distance = ((lat_diff ** 2 + lng_diff ** 2) ** 0.5) * 69  # Rough miles conversion
            travel_time = distance * random.uniform(1.5, 2.5)  # Minutes per mile
        else:
            # Data quality issue: missing distance data
            distance = None
            travel_time = None

        # Wait times and visit duration only for completed appointments
        wait_time = random.randint(5, 90) if status == "Completed" else None
        visit_duration = random.randint(10, 60) if status == "Completed" else None

        # Telehealth more common during 2023
        telehealth = random.random() < 0.15 if appt_date.year == 2023 else random.random() < 0.08

        appointments.append({
            "appointment_id": i + 1,
            "patient_id": patient["patient_id"],
            "provider_id": provider["provider_id"],
            "appointment_date": appt_date,
            "appointment_time": appt_time,
            "visit_type": visit_type,
            "appointment_status": status,
            "cancellation_reason": cancellation_reason,
            "scheduled_date": scheduled_date,
            "travel_distance_miles": round(distance, 2) if distance else None,
            "travel_time_minutes": int(travel_time) if travel_time else None,
            "wait_time_minutes": wait_time,
            "visit_duration_minutes": visit_duration,
            "telehealth": telehealth,
            "same_day": (scheduled_date == appt_date),
        })

    return appointments


def generate_health_outcomes(patients, n=1500):
    """Generate health outcome data."""
    outcomes = []

    for i in range(n):
        patient = random.choice(patients)

        # Only generate outcomes for patients with chronic conditions
        if not patient["chronic_conditions"]:
            continue

        conditions = patient["chronic_conditions"].split(",")
        condition = random.choice(conditions)

        outcome_date = datetime.date(2023, 1, 1) + timedelta(days=random.randint(0, 660))

        # Different outcome types based on condition
        if "Diabetes" in condition:
            outcome_type = "HbA1c"
            outcome_value = random.uniform(5.5, 11.0)
            outcome_unit = "percent"
            is_controlled = outcome_value < 7.0
        elif "Hypertension" in condition:
            outcome_type = random.choice(["Systolic BP", "Diastolic BP"])
            if outcome_type == "Systolic BP":
                outcome_value = random.uniform(110, 180)
                is_controlled = outcome_value < 140
            else:
                outcome_value = random.uniform(60, 110)
                is_controlled = outcome_value < 90
            outcome_unit = "mmHg"
        else:
            outcome_type = "Generic Health Score"
            outcome_value = random.uniform(0, 100)
            outcome_unit = "score"
            is_controlled = outcome_value > 60

        # Hospitalization and ER visits
        hospitalization = random.random() < 0.08
        er_visit = random.random() < 0.12
        preventable_hosp = hospitalization and (random.random() < 0.4)

        outcomes.append({
            "outcome_id": i + 1,
            "patient_id": patient["patient_id"],
            "outcome_date": outcome_date,
            "outcome_type": outcome_type,
            "outcome_value": round(outcome_value, 2),
            "outcome_unit": outcome_unit,
            "is_controlled": is_controlled,
            "hospitalization": hospitalization,
            "er_visit": er_visit,
            "preventable_hospitalization": preventable_hosp,
            "notes": f"Routine monitoring of {condition}" if not hospitalization else "Hospital admission",
        })

    return outcomes


def generate_census_data():
    """Generate census tract level data."""
    census_records = []

    for region in NC_REGIONS:
        # Urban areas have better outcomes generally
        urban = region["urban"]

        census_records.append({
            "census_tract": region["tract"],
            "state": "NC",
            "county": region["city"] + " County",
            "population": random.randint(2000, 8000) if urban else random.randint(500, 3000),
            "median_income": random.uniform(35000, 75000) if urban else random.uniform(25000, 50000),
            "poverty_rate": random.uniform(8, 18) if urban else random.uniform(15, 30),
            "unemployment_rate": random.uniform(3, 8) if urban else random.uniform(5, 12),
            "no_vehicle_rate": random.uniform(5, 15) if urban else random.uniform(8, 25),
            "broadband_access_rate": random.uniform(80, 95) if urban else random.uniform(50, 75),
            "uninsured_rate": random.uniform(8, 15) if urban else random.uniform(12, 22),
            "college_educated_rate": random.uniform(25, 45) if urban else random.uniform(10, 25),
            "median_age": random.uniform(32, 48),
            "minority_population_rate": random.uniform(20, 60),
            "rural_urban_code": random.choice([1, 2, 3]) if urban else random.choice([6, 7, 8, 9]),
            "food_desert": not urban and random.random() > 0.6,
            "health_professional_shortage_area": not urban and random.random() > 0.5,
            "data_year": 2020,
        })

    return census_records


def generate_transit_stops(n=100):
    """Generate public transit stops."""
    stops = []

    for i in range(n):
        # Transit mainly in urban areas
        region = random.choice([r for r in NC_REGIONS if r["urban"]])

        lat = region["lat"] + random.uniform(-0.15, 0.15)
        lng = region["lng"] + random.uniform(-0.15, 0.15)

        stops.append({
            "stop_id": f"STOP{i+1:04d}",
            "stop_name": f"{random.choice(['Main', 'Oak', 'Market', 'Trade'])} St & "
                        f"{random.choice(['1st', '2nd', '5th', '10th'])} Ave",
            "latitude": lat,
            "longitude": lng,
            "transit_type": random.choice(["Bus", "Light Rail", "Train"]),
            "routes": ",".join([f"{random.randint(1,99)}" for _ in range(random.randint(1, 4))]),
            "wheelchair_accessible": random.random() > 0.3,
            "operating_hours": "5am-11pm",
        })

    return stops


def generate_data_quality_issues(patients, providers):
    """Generate log of data quality issues."""
    issues = []
    issue_id = 1

    # Check for missing coordinates
    for patient in patients:
        if not patient["latitude"]:
            issues.append({
                "issue_id": issue_id,
                "table_name": "patients",
                "record_id": patient["patient_id"],
                "issue_type": "Missing data",
                "issue_description": "Missing latitude/longitude coordinates",
                "detected_date": datetime.datetime.now() - timedelta(days=random.randint(1, 100)),
                "resolved": False,
                "resolution_date": None,
                "resolution_notes": None,
            })
            issue_id += 1

    for provider in providers:
        if not provider["phone"]:
            issues.append({
                "issue_id": issue_id,
                "table_name": "providers",
                "record_id": provider["provider_id"],
                "issue_type": "Missing data",
                "issue_description": "Missing phone number",
                "detected_date": datetime.datetime.now() - timedelta(days=random.randint(1, 100)),
                "resolved": random.random() > 0.5,
                "resolution_date": datetime.datetime.now() - timedelta(days=random.randint(1, 30)) \
                                  if random.random() > 0.5 else None,
                "resolution_notes": "Phone number added from website" if random.random() > 0.5 else None,
            })
            issue_id += 1

    # Add some duplicate detection issues
    for _ in range(5):
        issues.append({
            "issue_id": issue_id,
            "table_name": "appointments",
            "record_id": f"APT{random.randint(1, 2000)}",
            "issue_type": "Duplicate",
            "issue_description": "Potential duplicate appointment record",
            "detected_date": datetime.datetime.now() - timedelta(days=random.randint(1, 50)),
            "resolved": True,
            "resolution_date": datetime.datetime.now() - timedelta(days=random.randint(1, 20)),
            "resolution_notes": "Confirmed duplicate and removed",
        })
        issue_id += 1

    return issues


def generate_data_sources():
    """Generate data sources metadata."""
    return [
        {
            "source_id": 1,
            "source_name": "State Hospital Association Provider Directory",
            "source_type": "Public Dataset",
            "data_tables": "providers,provider_services",
            "last_update_date": datetime.date(2024, 9, 1),
            "update_frequency": "Quarterly",
            "data_quality_score": 0.85,
            "completeness_rate": 0.90,
            "known_issues": "Some missing phone numbers, geocoding accuracy varies",
            "contact_info": "data@statehealth.org",
        },
        {
            "source_id": 2,
            "source_name": "Electronic Health Records System",
            "source_type": "EHR",
            "data_tables": "patients,appointments,health_outcomes",
            "last_update_date": datetime.date(2024, 10, 31),
            "update_frequency": "Daily",
            "data_quality_score": 0.78,
            "completeness_rate": 0.75,
            "known_issues": "Patient addresses may be outdated, some missing demographics",
            "contact_info": "ehr-support@hospital.org",
        },
        {
            "source_id": 3,
            "source_name": "US Census Bureau American Community Survey",
            "source_type": "Public Dataset",
            "data_tables": "census_data",
            "last_update_date": datetime.date(2020, 12, 31),
            "update_frequency": "Annual",
            "data_quality_score": 0.95,
            "completeness_rate": 0.98,
            "known_issues": "5-year estimates have margins of error",
            "contact_info": "https://data.census.gov",
        },
        {
            "source_id": 4,
            "source_name": "Public Transit Authority",
            "source_type": "Public Dataset",
            "data_tables": "public_transit_stops",
            "last_update_date": datetime.date(2024, 6, 1),
            "update_frequency": "Semi-annual",
            "data_quality_score": 0.88,
            "completeness_rate": 0.92,
            "known_issues": "Route changes not always updated promptly",
            "contact_info": "data@transit.gov",
        },
    ]


# ============================================================================
# CSV EXPORT FUNCTIONS
# ============================================================================

def write_csv(filename, data, fieldnames):
    """Write data to CSV file."""
    filepath = DATA_DIR / filename
    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"✓ Generated {filename} ({len(data)} records)")


def main():
    """Generate all sample datasets."""
    print("Generating healthcare accessibility sample data...")
    print("=" * 70)

    # Generate all datasets
    print("\n1. Generating provider data...")
    providers = generate_providers(n=50)
    write_csv("providers.csv", providers, [
        "provider_id", "provider_name", "provider_type", "specialty",
        "latitude", "longitude", "address", "city", "state", "zip_code",
        "phone", "accepts_medicare", "accepts_medicaid", "capacity_beds",
        "operating_hours", "languages_spoken", "wheelchair_accessible",
        "created_date", "last_updated"
    ])

    print("\n2. Generating provider services...")
    services = generate_provider_services(providers)
    write_csv("provider_services.csv", services, [
        "service_id", "provider_id", "service_name", "service_category",
        "average_wait_days", "accepts_new_patients", "requires_referral"
    ])

    print("\n3. Generating patient data...")
    patients = generate_patients(n=500)
    write_csv("patients.csv", patients, [
        "patient_id", "birth_year", "gender", "race_ethnicity",
        "latitude", "longitude", "zip_code", "census_tract",
        "insurance_type", "income_bracket", "education_level",
        "employment_status", "household_size", "has_transportation",
        "has_internet_access", "primary_language", "chronic_conditions",
        "disability_status", "created_date"
    ])

    print("\n4. Generating appointment data...")
    appointments = generate_appointments(patients, providers, n=2000)
    write_csv("appointments.csv", appointments, [
        "appointment_id", "patient_id", "provider_id", "appointment_date",
        "appointment_time", "visit_type", "appointment_status",
        "cancellation_reason", "scheduled_date", "travel_distance_miles",
        "travel_time_minutes", "wait_time_minutes", "visit_duration_minutes",
        "telehealth", "same_day"
    ])

    print("\n5. Generating health outcomes...")
    outcomes = generate_health_outcomes(patients, n=1500)
    write_csv("health_outcomes.csv", outcomes, [
        "outcome_id", "patient_id", "outcome_date", "outcome_type",
        "outcome_value", "outcome_unit", "is_controlled",
        "hospitalization", "er_visit", "preventable_hospitalization", "notes"
    ])

    print("\n6. Generating census data...")
    census = generate_census_data()
    write_csv("census_data.csv", census, [
        "census_tract", "state", "county", "population", "median_income",
        "poverty_rate", "unemployment_rate", "no_vehicle_rate",
        "broadband_access_rate", "uninsured_rate", "college_educated_rate",
        "median_age", "minority_population_rate", "rural_urban_code",
        "food_desert", "health_professional_shortage_area", "data_year"
    ])

    print("\n7. Generating transit stops...")
    transit = generate_transit_stops(n=100)
    write_csv("public_transit_stops.csv", transit, [
        "stop_id", "stop_name", "latitude", "longitude", "transit_type",
        "routes", "wheelchair_accessible", "operating_hours"
    ])

    print("\n8. Generating data quality issues log...")
    issues = generate_data_quality_issues(patients, providers)
    write_csv("data_quality_issues.csv", issues, [
        "issue_id", "table_name", "record_id", "issue_type",
        "issue_description", "detected_date", "resolved",
        "resolution_date", "resolution_notes"
    ])

    print("\n9. Generating data sources metadata...")
    sources = generate_data_sources()
    write_csv("data_sources.csv", sources, [
        "source_id", "source_name", "source_type", "data_tables",
        "last_update_date", "update_frequency", "data_quality_score",
        "completeness_rate", "known_issues", "contact_info"
    ])

    # Generate summary statistics
    print("\n" + "=" * 70)
    print("DATA GENERATION SUMMARY")
    print("=" * 70)
    print(f"Providers: {len(providers)}")
    print(f"Provider Services: {len(services)}")
    print(f"Patients: {len(patients)}")
    print(f"Appointments: {len(appointments)}")
    print(f"Health Outcomes: {len(outcomes)}")
    print(f"Census Tracts: {len(census)}")
    print(f"Transit Stops: {len(transit)}")
    print(f"Data Quality Issues: {len(issues)}")
    print(f"Data Sources: {len(sources)}")

    # Calculate and display data quality statistics
    print("\n" + "=" * 70)
    print("DATA QUALITY ISSUES (Intentional)")
    print("=" * 70)
    missing_patient_coords = sum(1 for p in patients if not p["latitude"])
    missing_provider_coords = sum(1 for p in providers if not p["latitude"])
    missing_phones = sum(1 for p in providers if not p["phone"])
    missing_census = sum(1 for p in patients if not p["census_tract"])
    no_shows = sum(1 for a in appointments if a["appointment_status"] == "No-Show")

    print(f"Missing patient coordinates: {missing_patient_coords} ({missing_patient_coords/len(patients)*100:.1f}%)")
    print(f"Missing provider coordinates: {missing_provider_coords} ({missing_provider_coords/len(providers)*100:.1f}%)")
    print(f"Missing provider phones: {missing_phones} ({missing_phones/len(providers)*100:.1f}%)")
    print(f"Missing census tract: {missing_census} ({missing_census/len(patients)*100:.1f}%)")
    print(f"Appointment no-shows: {no_shows} ({no_shows/len(appointments)*100:.1f}%)")

    print("\n✓ Sample data generation complete!")
    print(f"  Files saved to: {DATA_DIR.absolute()}/")


if __name__ == "__main__":
    main()
