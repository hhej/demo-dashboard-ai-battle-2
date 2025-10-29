#!/bin/bash
# Quick Pre-Demo Test Script
# Run this 5 minutes before your demo to ensure everything works

echo "=================================================="
echo "CardX Dashboard - Pre-Demo Quick Test"
echo "=================================================="
echo ""

# Test 1: Check project directory
echo "✓ Test 1: Verifying project location..."
if [ -d "/Users/sushilkumar/Documents/FinancialDashboard" ]; then
    echo "  ✅ Project directory found"
else
    echo "  ❌ FAIL: Project directory not found!"
    exit 1
fi

# Test 2: Check data files
echo ""
echo "✓ Test 2: Verifying data files..."
cd /Users/sushilkumar/Documents/FinancialDashboard
DATA_FILES=("data/customers.csv" "data/transactions.csv" "data/income_features.csv" "data/circularity.csv" "data/feature_importance.csv")
for file in "${DATA_FILES[@]}"; do
    if [ -f "$file" ]; then
        SIZE=$(ls -lh "$file" | awk '{print $5}')
        echo "  ✅ $file ($SIZE)"
    else
        echo "  ❌ FAIL: $file missing!"
        exit 1
    fi
done

# Test 3: Check virtual environment
echo ""
echo "✓ Test 3: Verifying virtual environment..."
if [ -d ".venv" ]; then
    echo "  ✅ Virtual environment exists"
else
    echo "  ❌ FAIL: Virtual environment missing!"
    exit 1
fi

# Test 4: Check Python packages
echo ""
echo "✓ Test 4: Verifying required packages..."
.venv/bin/python -c "import streamlit, pandas, plotly, sklearn" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "  ✅ All required packages installed"
else
    echo "  ❌ FAIL: Missing packages!"
    exit 1
fi

# Test 5: Check dashboard.py
echo ""
echo "✓ Test 5: Verifying dashboard application..."
if [ -f "dashboard.py" ]; then
    SIZE=$(wc -l dashboard.py | awk '{print $1}')
    echo "  ✅ dashboard.py found ($SIZE lines)"
else
    echo "  ❌ FAIL: dashboard.py missing!"
    exit 1
fi

# Test 6: Check backup exists
echo ""
echo "✓ Test 6: Verifying backup..."
BACKUP_COUNT=$(ls -1 /Users/sushilkumar/Documents/CardX_Dashboard_FINAL_*.tar.gz 2>/dev/null | wc -l)
if [ $BACKUP_COUNT -gt 0 ]; then
    LATEST_BACKUP=$(ls -t /Users/sushilkumar/Documents/CardX_Dashboard_FINAL_*.tar.gz | head -1)
    BACKUP_SIZE=$(ls -lh "$LATEST_BACKUP" | awk '{print $5}')
    echo "  ✅ Backup available: $BACKUP_SIZE"
else
    echo "  ⚠️  WARNING: No backup found (not critical)"
fi

# Test 7: Port availability
echo ""
echo "✓ Test 7: Checking port 8501..."
if lsof -Pi :8501 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "  ⚠️  Port 8501 in use (dashboard already running?)"
    echo "     URL: http://localhost:8501"
else
    echo "  ✅ Port 8501 available"
fi

echo ""
echo "=================================================="
echo "✅ ALL TESTS PASSED - DEMO READY!"
echo "=================================================="
echo ""
echo "To start dashboard:"
echo "  ./START_DASHBOARD.sh"
echo ""
echo "Or manual start:"
echo "  cd /Users/sushilkumar/Documents/FinancialDashboard"
echo "  .venv/bin/streamlit run dashboard.py --server.port=8501"
echo ""
echo "Dashboard will be at: http://localhost:8501"
echo "=================================================="
