#!/bin/bash
# Quick start script for Healthcare Accessibility Research Example
# This script runs the complete workflow from data generation to analysis

set -e  # Exit on error

echo "========================================================================"
echo "Healthcare Accessibility Research - Example Workflow"
echo "========================================================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check PostgreSQL
if ! command -v psql &> /dev/null; then
    echo "⚠ Warning: PostgreSQL command-line tools not found."
    echo "  Make sure PostgreSQL is installed and running."
fi

# Install dependencies
echo ""
echo "Step 1: Installing Python dependencies..."
echo "------------------------------------------------------------------------"
pip install -r requirements.txt -q
echo "✓ Dependencies installed"

# Generate sample data
echo ""
echo "Step 2: Generating sample data..."
echo "------------------------------------------------------------------------"
python3 generate_sample_data.py

# Load data (requires PostgreSQL to be running)
echo ""
echo "Step 3: Loading data into database..."
echo "------------------------------------------------------------------------"
echo "Note: This requires PostgreSQL to be running with proper credentials."
echo "If this fails, update DB_PARAMS in load_data.py and try again."
echo ""

read -p "Do you want to load data into PostgreSQL? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 load_data.py
else
    echo "⊘ Skipping database load. You can run 'python3 load_data.py' later."
fi

# Run analyses
echo ""
echo "Step 4: Running accessibility analyses..."
echo "------------------------------------------------------------------------"
echo "Note: This requires the database to be loaded."
echo ""

read -p "Do you want to run the analyses? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 analyze_accessibility.py
else
    echo "⊘ Skipping analyses. You can run 'python3 analyze_accessibility.py' later."
fi

echo ""
echo "========================================================================"
echo "✓ Workflow complete!"
echo "========================================================================"
echo ""
echo "Generated files:"
echo "  - sample_data/*.csv (synthetic datasets)"
echo "  - analysis_results/*.csv (analysis outputs)"
echo ""
echo "Next steps:"
echo "  1. Explore the sample data in sample_data/"
echo "  2. Review analysis results in analysis_results/"
echo "  3. Query the database directly using psql or a SQL client"
echo "  4. Modify the analyses in analyze_accessibility.py"
echo "  5. Read README.md for detailed documentation"
echo ""
echo "To connect to the database:"
echo "  psql -d healthcare_accessibility -U postgres"
echo ""
