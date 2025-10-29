# Financial Behavior Dashboard

A clean, fresh implementation of a financial behavior analytics dashboard with circularity analysis.

## Project Structure
```
FinancialDashboard/
├── data/              # Data files
├── src/               # Source code
├── exports/           # Output visualizations
├── requirements.txt   # Python dependencies
├── dashboard.py       # Main dashboard application
└── README.md         # This file
```

## Setup Instructions

1. **Create virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate demo data**
   ```bash
   python src/generate_data.py
   ```

4. **Run dashboard**
   ```bash
   streamlit run dashboard.py
   ```

## Features
- Customer behavioral features (25+ metrics)
- Circularity analysis (reciprocity + 3-cycle detection)
- Feature importance rankings
- Interactive visualizations
- Behavioral Credit Index (BCI)

## Data
- 94 demo customers
- ~64K transactions
- ~1.8K circularity edges
- 29 L2 behavioral features
