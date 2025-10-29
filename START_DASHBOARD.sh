#!/bin/bash
# CardX Decision Agent Dashboard Launcher
# One-click startup script

echo "=========================================="
echo "CardX Decision Agent - Dashboard Launcher"
echo "=========================================="
echo ""

# Navigate to project directory
cd /Users/sushilkumar/Documents/FinancialDashboard

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Error: Virtual environment not found!"
    echo "Please restore from backup or recreate environment"
    exit 1
fi

# Verify dashboard.py exists
if [ ! -f "dashboard.py" ]; then
    echo "❌ Error: dashboard.py not found!"
    echo "Please restore from backup"
    exit 1
fi

# Kill any existing Streamlit processes on port 8501
echo "🧹 Cleaning up existing processes..."
lsof -ti:8501 | xargs kill -9 2>/dev/null || true
sleep 1

# Verify data files
echo "📊 Verifying data files..."
if [ ! -f "data/customers.csv" ] || [ ! -f "data/transactions.csv" ]; then
    echo "❌ Error: Data files missing!"
    echo "Please restore from backup"
    exit 1
fi

echo "✅ All checks passed!"
echo ""
echo "🚀 Starting dashboard..."
echo ""
echo "Dashboard will be available at:"
echo "  • Local:   http://localhost:8501"
echo "  • Network: http://192.168.1.34:8501"
echo ""
echo "Press Ctrl+C to stop the dashboard"
echo "=========================================="
echo ""

# Start Streamlit
/Users/sushilkumar/Documents/FinancialDashboard/.venv/bin/streamlit run /Users/sushilkumar/Documents/FinancialDashboard/dashboard.py --server.port=8501
