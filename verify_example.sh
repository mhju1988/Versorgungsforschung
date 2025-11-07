#!/bin/bash
# Verification script for healthcare accessibility example

echo "=========================================="
echo "Project Verification"
echo "=========================================="
echo ""

# Check required files
echo "Checking project files..."
files=(
    "schema.sql"
    "generate_sample_data.py"
    "load_data.py"
    "analyze_accessibility.py"
    "check_data_quality.py"
    "explore_data_csv.py"
    "requirements.txt"
    "README.md"
    "QUICKSTART.md"
    "DATA_CHALLENGES.md"
)

all_present=true
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file (missing)"
        all_present=false
    fi
done

echo ""
echo "Checking sample data..."
if [ -d "sample_data" ] && [ "$(ls -A sample_data 2>/dev/null)" ]; then
    file_count=$(ls sample_data/*.csv 2>/dev/null | wc -l)
    echo "  ✓ sample_data/ directory exists with $file_count CSV files"
else
    echo "  ⚠ sample_data/ directory empty (run generate_sample_data.py)"
fi

echo ""
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    echo "  ✓ Python 3 found: $(python3 --version)"
else
    echo "  ✗ Python 3 not found"
    all_present=false
fi

echo ""
echo "Checking Python dependencies..."
deps=("pandas" "numpy" "psycopg2")
for dep in "${deps[@]}"; do
    if python3 -c "import $dep" 2>/dev/null; then
        echo "  ✓ $dep installed"
    else
        echo "  ⚠ $dep not installed (run: pip install -r requirements.txt)"
    fi
done

echo ""
echo "=========================================="
if [ "$all_present" = true ]; then
    echo "✓ Project structure verified!"
else
    echo "⚠ Some files missing"
fi
echo "=========================================="
echo ""
echo "Quick start:"
echo "  1. Generate data:  python3 generate_sample_data.py"
echo "  2. Explore data:   python3 explore_data_csv.py"
echo "  3. Read docs:      cat README.md"
