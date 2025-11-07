#!/usr/bin/env python3
"""
Data Quality Checker for Healthcare Accessibility Research

This script performs comprehensive data quality checks on the loaded data
and generates a detailed report of issues found.

Usage:
    python check_data_quality.py
"""

import psycopg2
import pandas as pd
from datetime import datetime
from pathlib import Path

DB_PARAMS = {
    "dbname": "healthcare_accessibility",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": 5432
}

OUTPUT_DIR = Path("analysis_results")
OUTPUT_DIR.mkdir(exist_ok=True)


def connect_db():
    """Connect to database."""
    try:
        return psycopg2.connect(**DB_PARAMS)
    except psycopg2.Error as e:
        print(f"✗ Error connecting to database: {e}")
        return None


class DataQualityChecker:
    """Performs comprehensive data quality checks."""

    def __init__(self, conn):
        self.conn = conn
        self.issues = []

    def check_completeness(self, table, column, description):
        """Check for missing values in a column."""
        query = f"""
        SELECT
            COUNT(*) as total_records,
            COUNT({column}) as non_null_records,
            COUNT(*) - COUNT({column}) as null_records,
            ROUND(100.0 * (COUNT(*) - COUNT({column})) / COUNT(*), 2) as null_percentage
        FROM {table}
        """
        df = pd.read_sql_query(query, self.conn)

        null_pct = df['null_percentage'].iloc[0]
        if null_pct > 0:
            self.issues.append({
                'category': 'Completeness',
                'table': table,
                'column': column,
                'description': description,
                'issue': f'{null_pct}% missing values',
                'severity': 'High' if null_pct > 20 else 'Medium' if null_pct > 5 else 'Low'
            })

        return df

    def check_referential_integrity(self, child_table, child_col, parent_table, parent_col):
        """Check for orphaned records."""
        query = f"""
        SELECT COUNT(*) as orphaned_records
        FROM {child_table}
        WHERE {child_col} NOT IN (SELECT {parent_col} FROM {parent_table})
        AND {child_col} IS NOT NULL
        """
        df = pd.read_sql_query(query, self.conn)

        orphaned = df['orphaned_records'].iloc[0]
        if orphaned > 0:
            self.issues.append({
                'category': 'Referential Integrity',
                'table': child_table,
                'column': child_col,
                'description': f'Foreign key to {parent_table}.{parent_col}',
                'issue': f'{orphaned} orphaned records',
                'severity': 'High'
            })

        return orphaned

    def check_data_range(self, table, column, min_val, max_val, description):
        """Check for values outside expected range."""
        query = f"""
        SELECT COUNT(*) as out_of_range
        FROM {table}
        WHERE {column} IS NOT NULL
        AND ({column} < {min_val} OR {column} > {max_val})
        """
        df = pd.read_sql_query(query, self.conn)

        out_of_range = df['out_of_range'].iloc[0]
        if out_of_range > 0:
            self.issues.append({
                'category': 'Data Range',
                'table': table,
                'column': column,
                'description': description,
                'issue': f'{out_of_range} values outside range [{min_val}, {max_val}]',
                'severity': 'Medium'
            })

        return out_of_range

    def check_duplicates(self, table, columns, description):
        """Check for duplicate records."""
        cols_str = ', '.join(columns)
        query = f"""
        SELECT COUNT(*) as duplicate_count
        FROM (
            SELECT {cols_str}, COUNT(*) as cnt
            FROM {table}
            GROUP BY {cols_str}
            HAVING COUNT(*) > 1
        ) duplicates
        """
        df = pd.read_sql_query(query, self.conn)

        duplicates = df['duplicate_count'].iloc[0]
        if duplicates > 0:
            self.issues.append({
                'category': 'Duplicates',
                'table': table,
                'column': cols_str,
                'description': description,
                'issue': f'{duplicates} duplicate records',
                'severity': 'Medium'
            })

        return duplicates

    def check_logical_consistency(self):
        """Check for logically inconsistent data."""
        # Check for appointments before patient creation
        query = """
        SELECT COUNT(*) as inconsistent_count
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE a.appointment_date < p.created_date::date
        """
        df = pd.read_sql_query(query, self.conn)
        if df['inconsistent_count'].iloc[0] > 0:
            self.issues.append({
                'category': 'Logical Consistency',
                'table': 'appointments',
                'column': 'appointment_date',
                'description': 'Appointment before patient creation',
                'issue': f'{df["inconsistent_count"].iloc[0]} inconsistent records',
                'severity': 'Medium'
            })

        # Check for negative travel distances
        query = """
        SELECT COUNT(*) as negative_count
        FROM appointments
        WHERE travel_distance_miles < 0
        """
        df = pd.read_sql_query(query, self.conn)
        if df['negative_count'].iloc[0] > 0:
            self.issues.append({
                'category': 'Logical Consistency',
                'table': 'appointments',
                'column': 'travel_distance_miles',
                'description': 'Negative travel distance',
                'issue': f'{df["negative_count"].iloc[0]} negative values',
                'severity': 'High'
            })

    def generate_report(self):
        """Generate comprehensive data quality report."""
        print("=" * 80)
        print("DATA QUALITY REPORT")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

        # Run all checks
        print("\nRunning data quality checks...")

        # Completeness checks
        print("\n1. Checking completeness...")
        self.check_completeness('providers', 'latitude', 'Provider geographic coordinates')
        self.check_completeness('providers', 'phone', 'Provider phone number')
        self.check_completeness('patients', 'latitude', 'Patient geographic coordinates')
        self.check_completeness('patients', 'census_tract', 'Patient census tract')
        self.check_completeness('appointments', 'travel_distance_miles', 'Appointment travel distance')

        # Referential integrity checks
        print("2. Checking referential integrity...")
        self.check_referential_integrity('appointments', 'patient_id', 'patients', 'patient_id')
        self.check_referential_integrity('appointments', 'provider_id', 'providers', 'provider_id')
        self.check_referential_integrity('health_outcomes', 'patient_id', 'patients', 'patient_id')

        # Range checks
        print("3. Checking data ranges...")
        self.check_data_range('patients', 'birth_year', 1900, 2024, 'Patient birth year')
        self.check_data_range('providers', 'latitude', 33.0, 37.0, 'Provider latitude (NC bounds)')
        self.check_data_range('providers', 'longitude', -85.0, -75.0, 'Provider longitude (NC bounds)')
        self.check_data_range('appointments', 'wait_time_minutes', 0, 300, 'Wait time in minutes')

        # Duplicate checks
        print("4. Checking for duplicates...")
        self.check_duplicates('providers', ['provider_name', 'address'], 'Provider name and address')

        # Logical consistency
        print("5. Checking logical consistency...")
        self.check_logical_consistency()

        # Display results
        print("\n" + "=" * 80)
        print("ISSUES FOUND")
        print("=" * 80)

        if not self.issues:
            print("\n✓ No data quality issues detected!")
        else:
            issues_df = pd.DataFrame(self.issues)

            # Summary by severity
            print(f"\nTotal issues: {len(self.issues)}")
            print("\nBy Severity:")
            print(issues_df['severity'].value_counts().to_string())

            print("\nBy Category:")
            print(issues_df['category'].value_counts().to_string())

            # Detailed issues
            print("\n" + "-" * 80)
            print("DETAILED ISSUES")
            print("-" * 80)

            for idx, issue in enumerate(self.issues, 1):
                print(f"\n{idx}. [{issue['severity']}] {issue['category']}")
                print(f"   Table: {issue['table']}")
                print(f"   Column: {issue['column']}")
                print(f"   Description: {issue['description']}")
                print(f"   Issue: {issue['issue']}")

            # Export to CSV
            issues_df.to_csv(OUTPUT_DIR / "data_quality_report.csv", index=False)
            print(f"\n✓ Detailed report saved to {OUTPUT_DIR / 'data_quality_report.csv'}")

        # Database statistics
        print("\n" + "=" * 80)
        print("DATABASE STATISTICS")
        print("=" * 80)

        stats_queries = {
            'Providers': 'SELECT COUNT(*) FROM providers',
            'Patients': 'SELECT COUNT(*) FROM patients',
            'Appointments': 'SELECT COUNT(*) FROM appointments',
            'Health Outcomes': 'SELECT COUNT(*) FROM health_outcomes',
            'Census Tracts': 'SELECT COUNT(*) FROM census_data',
            'Transit Stops': 'SELECT COUNT(*) FROM public_transit_stops',
            'Travel Matrix Entries': 'SELECT COUNT(*) FROM travel_matrix',
        }

        for stat_name, query in stats_queries.items():
            df = pd.read_sql_query(query, self.conn)
            print(f"{stat_name:.<30} {df.iloc[0, 0]:>10,}")

        # Utilization statistics
        print("\n" + "=" * 80)
        print("UTILIZATION STATISTICS")
        print("=" * 80)

        utilization_queries = {
            'Completed Appointments': "SELECT COUNT(*) FROM appointments WHERE appointment_status = 'Completed'",
            'No-Shows': "SELECT COUNT(*) FROM appointments WHERE appointment_status = 'No-Show'",
            'Cancelled': "SELECT COUNT(*) FROM appointments WHERE appointment_status = 'Cancelled'",
            'Patients with Chronic Conditions': "SELECT COUNT(*) FROM patients WHERE chronic_conditions != ''",
            'Preventable Hospitalizations': "SELECT COUNT(*) FROM health_outcomes WHERE preventable_hospitalization = TRUE",
        }

        for stat_name, query in utilization_queries.items():
            df = pd.read_sql_query(query, self.conn)
            print(f"{stat_name:.<40} {df.iloc[0, 0]:>10,}")

        print("\n" + "=" * 80)


def main():
    """Run data quality checks."""
    conn = connect_db()
    if not conn:
        return

    try:
        checker = DataQualityChecker(conn)
        checker.generate_report()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
