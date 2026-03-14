# Bank Data ETL Project

## Overview
ETL pipeline for largest banks market cap data from Wikipedia.

### Technologies
- Python, pandas, numpy, requests, BeautifulSoup, sqlite3

### Files
- `bank_data.py`: Full ETL (extract/transform/load/query)
- `exchange_rate.csv`: Rates for GBP/EUR/INR conversion
- `Largest_banks_data.csv`: Output CSV
- `Banks.db`: SQLite DB
- Logs: `bank_data_log.txt`

### How to Run
```bash
cd bank_data-ETL/
python bank_data.py
```

### Outputs
- CSV/DB with MC in USD/GBP/EUR/INR billions
- Queries: All data, avg GBP MC, top 5 USD MC

## Run
Expect logs and prints on completion.
