"""
Database Configuration Template

Copy this file to config.py and update with your database credentials.
config.py is in .gitignore to prevent committing sensitive information.

Usage:
    from config import DB_PARAMS
    conn = psycopg2.connect(**DB_PARAMS)
"""

# PostgreSQL connection parameters
DB_PARAMS = {
    "dbname": "healthcare_accessibility",  # Database name
    "user": "postgres",                     # Database user
    "password": "your_password_here",       # Database password
    "host": "localhost",                     # Database host
    "port": 5432                            # Database port
}

# Alternative: Use environment variables for better security
# import os
# DB_PARAMS = {
#     "dbname": os.getenv("DB_NAME", "healthcare_accessibility"),
#     "user": os.getenv("DB_USER", "postgres"),
#     "password": os.getenv("DB_PASSWORD"),
#     "host": os.getenv("DB_HOST", "localhost"),
#     "port": os.getenv("DB_PORT", 5432)
# }

# Data directories
DATA_DIR = "sample_data"
OUTPUT_DIR = "analysis_results"

# Random seed for reproducibility
RANDOM_SEED = 42

# Sample sizes (for data generation)
N_PROVIDERS = 50
N_PATIENTS = 500
N_APPOINTMENTS = 2000
N_HEALTH_OUTCOMES = 1500
N_TRANSIT_STOPS = 100
