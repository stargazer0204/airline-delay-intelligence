# ✈️ Airline Operational Intelligence & Flight Delay Prediction

Predicting flight delays and surfacing the operational drivers behind them (carrier, airport, time of day, delay cause) using U.S. Bureau of Transportation Statistics (BTS) on-time performance data.

## Why this project
On-time performance is a core metric for any airline — IndiGo built its brand on it. Delays cascade: one late aircraft disrupts every later rotation it flies that day. This project builds the analysis an airline ops team would use to:
- spot **which routes, airports and time slots** are most delay-prone
- break delays down by **cause** (carrier, weather, air-traffic system, security, late-arriving aircraft)
- **predict** whether a scheduled flight will be delayed 15+ minutes

> **Why U.S. data?** India's DGCA publishes only aggregate on-time figures. BTS releases flight-by-flight records (~600k flights/month), which makes them the standard open dataset for delay modelling. The methods transfer directly to Indian operations.

## Data
- **Source:** BTS TranStats → *Airline On-Time Performance Data* → *Reporting Carrier On-Time Performance (1987–present)*
- **Link:** https://transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EFD
- **How to download:** click **Download**, choose Year + Month, tick **Prezipped File**, download, and extract into `data/raw/`
- Raw data is **not** committed to this repo (files are 250 MB+). See `docs/data_dictionary.md` for the columns used.

## Project structure
```
airline-delay-intelligence/
├── data/
│   ├── raw/          # BTS files as downloaded (never edited)
│   ├── interim/      # cleaned data
│   └── processed/    # model-ready features
├── docs/             # data dictionary & notes
├── notebooks/        # step-by-step analysis notebooks
├── src/              # reusable Python functions
├── reports/figures/  # saved charts
├── requirements.txt  # Python packages
└── README.md
```

## Setup
_Coming in the next step (virtual environment + requirements)._

## Roadmap
- [x] Phase 1a — Repo scaffold
- [ ] Phase 1b — Data download, data dictionary, cleaning notebook
- [ ] Phase 2 — Exploratory analysis & ops dashboards
- [ ] Phase 3 — Delay prediction model
- [ ] Phase 4 — Insights write-up

## Tech
Python · pandas · Jupyter · scikit-learn · matplotlib/seaborn