# CardX Decision Agent - Data Files Inventory
**Created:** October 29, 2025
**Status:** LOCKED FOR DEMO

## Data Files Manifest

### 1. customers.csv
- **Rows:** 94 customers
- **Size:** 6.1 KB
- **Columns:** customer_id, persona, occupation, province, tenure_m, credit_card_user, income_tier, avg_monthly_income, credit_limit
- **Personas:** SME, salaried, self-employed
- **Purpose:** Customer demographics and persona information

### 2. transactions.csv
- **Rows:** 64,296 transactions
- **Size:** 5.9 MB
- **Columns:** customer_id, date, amount, direction, type, category
- **Date Range:** Multiple months of transaction history
- **Purpose:** Transaction-level behavioral data for feature engineering

### 3. income_features.csv
- **Rows:** 94 customer records
- **Size:** 46 KB
- **Columns:** 29 features including:
  - customer_id, month, month_ts
  - BCI (Behavioral Credit Index)
  - LRR (Income - Liquidity Remaining Ratio)
  - SavingsRate, CashRunway, Affordability
  - income_comp, expense_comp, circularity_comp, afford_comp
  - Reciprocity metrics, 3-cycle participation
  - L2 engineered features
- **Purpose:** ML-ready feature matrix for credit scoring

### 4. circularity.csv
- **Rows:** 1,861 edges
- **Size:** 95 KB
- **Columns:** customer_id, counterparty_id, total_amount, tx_count, weight, counterparty
- **Purpose:** Customer-to-customer transaction network for graph features

### 5. feature_importance.csv
- **Rows:** 25 features
- **Size:** 1.5 KB
- **Columns:** feature, mean, std
- **Purpose:** Permutation importance from Random Forest model
- **Top Features:**
  1. Circularity-related features
  2. Transaction pattern features
  3. Income stability metrics

## Data Integrity Checksums

```bash
# Verify file sizes
ls -lh data/*.csv

# Expected output:
# -rw-r--r--  1 user  staff   6.1K  customers.csv
# -rw-r--r--  1 user  staff   5.9M  transactions.csv
# -rw-r--r--  1 user  staff    46K  income_features.csv
# -rw-r--r--  1 user  staff    95K  circularity.csv
# -rw-r--r--  1 user  staff   1.5K  feature_importance.csv
```

## Data Quality Checks

### Customers
```bash
wc -l data/customers.csv
# Expected: 95 (94 + header)

head -1 data/customers.csv
# Expected: customer_id,persona,occupation,province,tenure_m,credit_card_user,income_tier,avg_monthly_income,credit_limit
```

### Transactions
```bash
wc -l data/transactions.csv
# Expected: 64,297 (64,296 + header)
```

### Income Features
```bash
head -1 data/income_features.csv | tr ',' '\n' | wc -l
# Expected: 29 columns
```

### Circularity
```bash
wc -l data/circularity.csv
# Expected: 1,862 (1,861 + header)
```

## Backup Location

**Primary Backup:**
```
/Users/sushilkumar/Documents/CardX_Dashboard_FINAL_[timestamp].tar.gz
```

**Contents:**
- All data files (data/*.csv)
- Dashboard application (dashboard.py)
- Virtual environment (.venv/)
- Documentation (README.md, QUICKSTART.md, etc.)
- Configuration (requirements.txt)

## Recovery Instructions

If data files are corrupted or missing:

1. **Stop the dashboard** (Ctrl+C or kill process)

2. **Navigate to backup location:**
   ```bash
   cd /Users/sushilkumar/Documents
   ls -lh CardX_Dashboard_FINAL_*.tar.gz
   ```

3. **Restore from backup:**
   ```bash
   # Create recovery directory
   mkdir FinancialDashboard_RECOVERY
   
   # Extract backup (use most recent timestamp)
   tar -xzf CardX_Dashboard_FINAL_[timestamp].tar.gz -C FinancialDashboard_RECOVERY
   
   # Verify data files
   ls -lh FinancialDashboard_RECOVERY/data/
   ```

4. **Replace current data:**
   ```bash
   cd /Users/sushilkumar/Documents/FinancialDashboard
   cp -r ../FinancialDashboard_RECOVERY/data/* data/
   ```

5. **Restart dashboard:**
   ```bash
   ./START_DASHBOARD.sh
   ```

## Data Freshness

**Last Updated:** October 29, 2025
**Version:** v2 (Final Demo Version)
**Source:** Synthetic data generation scripts with realistic Thai banking patterns

## Important Notes

1. **Do NOT modify data files manually** - regeneration scripts are available if needed
2. **All monetary values are in Thai Baht (฿)**
3. **Customer IDs format:** CUST_XXXXX
4. **Merchant IDs format:** MERC_XXXXX (filtered out in most views)
5. **Date format:** YYYY-MM-DD
6. **No PII (Personally Identifiable Information)** - all data is synthetic

## Data Lineage

```
Original Generation
↓
customers_v2_20251029_030212.csv → customers.csv
transactions_daily_v2_20251029_030301.csv → transactions.csv
temporal_edges_v2_20251029_030306.csv → temporal_edges.csv
income_features_v5_v2_20251029_030349.csv → income_features.csv
↓
Derived Files
↓
circularity.csv (aggregated from temporal_edges.csv)
feature_importance.csv (computed from income_features.csv)
```

## File Dependencies

```
dashboard.py
├── data/customers.csv ..................... Demographics
├── data/transactions.csv ................. Transaction history
├── data/income_features.csv .............. ML features
├── data/circularity.csv .................. Network graph
└── data/feature_importance.csv ........... Feature rankings
```

**Critical:** All 5 CSV files must be present for dashboard to load successfully.

---

**Document Version:** 1.0 LOCKED
**Status:** ✅ DEMO READY
