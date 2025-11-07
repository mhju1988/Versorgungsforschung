#!/usr/bin/env python3
"""
Load sample data into PostgreSQL database.
Demonstrates data integration challenges including:
- Missing data handling
- Data type conversions
- Referential integrity
- Bulk loading strategies
"""

import psycopg2
import csv
from pathlib import Path
import sys
from datetime import datetime

# Database connection parameters
DB_PARAMS = {
    "dbname": "healthcare_accessibility",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": 5432
}

DATA_DIR = Path("sample_data")


def connect_db():
    """Connect to PostgreSQL database."""
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        print("✓ Connected to database")
        return conn
    except psycopg2.Error as e:
        print(f"✗ Error connecting to database: {e}")
        sys.exit(1)


def create_schema(conn):
    """Create database schema from SQL file."""
    try:
        with open("schema.sql", "r") as f:
            schema_sql = f.read()

        cur = conn.cursor()
        cur.execute(schema_sql)
        conn.commit()
        cur.close()
        print("✓ Database schema created")
    except Exception as e:
        print(f"✗ Error creating schema: {e}")
        conn.rollback()
        raise


def load_csv_to_table(conn, csv_file, table_name, column_mapping=None):
    """
    Load CSV data into database table.

    Args:
        conn: Database connection
        csv_file: Path to CSV file
        table_name: Target table name
        column_mapping: Optional dict mapping CSV columns to DB columns
    """
    filepath = DATA_DIR / csv_file

    if not filepath.exists():
        print(f"✗ File not found: {filepath}")
        return

    try:
        cur = conn.cursor()

        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if not rows:
            print(f"⚠ No data in {csv_file}")
            return

        # Get column names from first row
        columns = list(rows[0].keys())
        if column_mapping:
            columns = [column_mapping.get(col, col) for col in columns]

        # Prepare INSERT statement
        placeholders = ','.join(['%s'] * len(columns))
        columns_str = ','.join(columns)
        insert_sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"

        # Convert data and handle missing values
        data_to_insert = []
        for row in rows:
            values = []
            for col in rows[0].keys():
                value = row[col]

                # Handle empty strings as NULL
                if value == '' or value == 'None':
                    values.append(None)
                # Handle boolean values
                elif value in ('True', 'False'):
                    values.append(value == 'True')
                else:
                    values.append(value)

            data_to_insert.append(tuple(values))

        # Bulk insert
        cur.executemany(insert_sql, data_to_insert)
        conn.commit()
        cur.close()

        print(f"✓ Loaded {len(data_to_insert)} records into {table_name}")

    except Exception as e:
        print(f"✗ Error loading {csv_file} into {table_name}: {e}")
        conn.rollback()
        raise


def calculate_travel_matrix(conn):
    """
    Calculate travel distance matrix between census tracts and providers.
    This demonstrates a common data integration challenge: computing derived metrics.
    """
    print("\nCalculating travel distance matrix...")

    try:
        cur = conn.cursor()

        # Get all census tracts with coordinates
        cur.execute("""
            SELECT DISTINCT census_tract
            FROM patients
            WHERE census_tract IS NOT NULL
        """)
        census_tracts = [row[0] for row in cur.fetchall()]

        # Get all providers with coordinates
        cur.execute("""
            SELECT provider_id, latitude, longitude
            FROM providers
            WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        """)
        providers = cur.fetchall()

        # Calculate distances for each census tract to each provider
        matrix_records = []
        for tract in census_tracts:
            # Get average location of patients in this census tract
            cur.execute("""
                SELECT AVG(latitude), AVG(longitude)
                FROM patients
                WHERE census_tract = %s
                AND latitude IS NOT NULL
                AND longitude IS NOT NULL
            """, (tract,))

            result = cur.fetchone()
            if not result[0]:
                continue

            # Convert Decimal to float for mathematical operations
            tract_lat, tract_lng = float(result[0]), float(result[1])

            for provider_id, prov_lat, prov_lng in providers:
                # Convert Decimal to float for mathematical operations
                prov_lat_f, prov_lng_f = float(prov_lat), float(prov_lng)

                # Calculate Euclidean distance (simplified)
                lat_diff = tract_lat - prov_lat_f
                lng_diff = tract_lng - prov_lng_f
                distance_miles = ((lat_diff ** 2 + lng_diff ** 2) ** 0.5) * 69

                # Estimate drive time (assuming 30 mph average in urban, 45 in rural)
                drive_time = int(distance_miles * (2 if distance_miles < 10 else 1.5))

                # Estimate transit time (typically 2-3x longer than driving)
                transit_time = int(drive_time * 2.5)

                # Check if there's likely a transit route (simplified - within 15 miles in urban areas)
                has_transit = distance_miles < 15

                matrix_records.append((
                    tract,
                    provider_id,
                    round(distance_miles, 2),
                    drive_time,
                    transit_time,
                    has_transit,
                    datetime.now().date()
                ))

        # Bulk insert travel matrix
        insert_sql = """
            INSERT INTO travel_matrix
            (origin_census_tract, destination_provider_id, distance_miles,
             drive_time_minutes, transit_time_minutes, has_transit_route,
             calculation_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cur.executemany(insert_sql, matrix_records)
        conn.commit()
        cur.close()

        print(f"✓ Calculated {len(matrix_records)} travel matrix entries")

    except Exception as e:
        print(f"✗ Error calculating travel matrix: {e}")
        conn.rollback()
        raise


def generate_data_quality_report(conn):
    """Generate a report of data quality issues in the loaded data."""
    print("\n" + "=" * 70)
    print("DATA QUALITY REPORT")
    print("=" * 70)

    cur = conn.cursor()

    # Check for missing critical fields
    checks = [
        ("Patients without coordinates",
         "SELECT COUNT(*) FROM patients WHERE latitude IS NULL OR longitude IS NULL"),
        ("Patients without census tract",
         "SELECT COUNT(*) FROM patients WHERE census_tract IS NULL"),
        ("Providers without coordinates",
         "SELECT COUNT(*) FROM providers WHERE latitude IS NULL OR longitude IS NULL"),
        ("Providers without phone",
         "SELECT COUNT(*) FROM providers WHERE phone = '' OR phone IS NULL"),
        ("Appointments with no-show status",
         "SELECT COUNT(*) FROM appointments WHERE appointment_status = 'No-Show'"),
        ("Appointments missing travel distance",
         "SELECT COUNT(*) FROM appointments WHERE travel_distance_miles IS NULL"),
        ("Patients without insurance",
         "SELECT COUNT(*) FROM patients WHERE insurance_type = 'Uninsured'"),
        ("Patients without transportation",
         "SELECT COUNT(*) FROM patients WHERE has_transportation = FALSE"),
    ]

    for check_name, query in checks:
        cur.execute(query)
        count = cur.fetchone()[0]
        print(f"{check_name}: {count}")

    # Summary statistics
    print("\n" + "=" * 70)
    print("SUMMARY STATISTICS")
    print("=" * 70)

    stats = [
        ("Total Patients", "SELECT COUNT(*) FROM patients"),
        ("Total Providers", "SELECT COUNT(*) FROM providers"),
        ("Total Appointments", "SELECT COUNT(*) FROM appointments"),
        ("Completed Appointments", "SELECT COUNT(*) FROM appointments WHERE appointment_status = 'Completed'"),
        ("Health Outcomes Recorded", "SELECT COUNT(*) FROM health_outcomes"),
        ("Census Tracts Covered", "SELECT COUNT(*) FROM census_data"),
    ]

    for stat_name, query in stats:
        cur.execute(query)
        count = cur.fetchone()[0]
        print(f"{stat_name}: {count}")

    cur.close()


def main():
    """Main data loading workflow."""
    print("=" * 70)
    print("HEALTHCARE ACCESSIBILITY DATA LOADER")
    print("=" * 70)

    # Connect to database
    conn = connect_db()

    try:
        # Create schema
        print("\nCreating database schema...")
        create_schema(conn)

        # Load data in order (respecting foreign key constraints)
        print("\nLoading data files...")
        print("-" * 70)

        load_csv_to_table(conn, "data_sources.csv", "data_sources")
        load_csv_to_table(conn, "census_data.csv", "census_data")
        load_csv_to_table(conn, "providers.csv", "providers")
        load_csv_to_table(conn, "provider_services.csv", "provider_services")
        load_csv_to_table(conn, "patients.csv", "patients")
        load_csv_to_table(conn, "appointments.csv", "appointments")
        load_csv_to_table(conn, "health_outcomes.csv", "health_outcomes")
        load_csv_to_table(conn, "public_transit_stops.csv", "public_transit_stops")
        load_csv_to_table(conn, "data_quality_issues.csv", "data_quality_issues")

        # Calculate derived metrics
        calculate_travel_matrix(conn)

        # Generate data quality report
        generate_data_quality_report(conn)

        print("\n" + "=" * 70)
        print("✓ Data loading complete!")
        print("=" * 70)

    except Exception as e:
        print(f"\n✗ Data loading failed: {e}")
        sys.exit(1)

    finally:
        conn.close()


if __name__ == "__main__":
    main()
