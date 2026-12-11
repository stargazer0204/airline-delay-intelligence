# ✈️ Airline Operational Intelligence & Flight Delay Prediction

Predicting flight delays and surfacing the operational drivers behind them (carrier, airport, route, time of day, aircraft rotation) using U.S. Bureau of Transportation Statistics (BTS) on-time performance data.

## Why this project
On-time performance is a core metric for any airline — IndiGo built its brand on it. Delays cascade: one late aircraft disrupts every later rotation it flies that day. This project builds the analysis an airline ops team would use to:
- spot **which routes, airports and time slots** are most delay-prone
- trace **delay propagation** — how one late aircraft (followed by its tail number) makes its next flights late
- **predict** whether a scheduled flight will be delayed 15+ minutes

> **Why U.S. data?** India's DGCA publishes only aggregate on-time figures. BTS releases flight-by-flight records (~600k flights/month), which makes them the standard open dataset for delay modelling. The methods transfer directly to Indian operations.

## Key findings (July 2022, 605,705 completed U.S. flights)

**1. Delay propagation is the main engine.** When an aircraft's previous leg arrives 15+ min late, its next departure is late **75.5%** of the time vs **14.3%** after an on-time arrival (**5.3×**). For typical 30–59 min delays, the turnaround absorbs essentially **zero** minutes.

![Delay propagation](reports/figures/q4_delay_propagation.png)

**2. Lateness snowballs through the day** — from **7.4%** at 5 AM to **36.5%** at 8 PM, rising ~5 points with every leg an aircraft flies.

![Late rate by hour](reports/figures/q1_late_rate_by_hour.png)

**3. Short turnarounds pass delays on.** Southwest schedules a median **45-min** turnaround vs **60 min** for other airlines and passes on a late inbound **91%** vs **70%** of the time. At the same airports, it departs late **15–26 points** more often.

![Late rate by airline](reports/figures/q2_late_rate_by_airline.png)

**4. Routes into leisure hubs (Orlando, Las Vegas) are the most delay-prone;** all five best routes end in Seattle.

*Full analysis: [`notebooks/02_eda.ipynb`](notebooks/02_eda.ipynb)*

## Data
- **Origin:** U.S. Bureau of Transportation Statistics (BTS) — *Reporting Carrier On-Time Performance* data
- **Mirror used:** Kaggle — [Flight Status Prediction (robikscube)](https://www.kaggle.com/datasets/robikscube/flight-delay-dataset-20182022). The BTS site (transtats.bts.gov) was unreachable from India, so this BTS-derived mirror is used.
- **File:** `Combined_Flights_2022.parquet` — covers **Jan–Jul 2022** (4,078,318 flights, 61 columns)
- **Analysis month:** **July 2022** (618,790 flights) — peak summer travel, the largest month in the file
- **Limitation:** this mirror has **no delay-cause columns** (carrier / weather / NAS / security / late-aircraft minutes)
- **To reproduce:** from the Kaggle *Data* tab, download only `Combined_Flights_2022.parquet` and `Airlines.csv` into `data/raw/`
- Raw data is **not** committed (too large). See `docs/data_dictionary.md` for the columns used.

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
```powershell
git clone https://github.com/stargazer0204/airline-delay-intelligence.git
cd airline-delay-intelligence
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
Then download the data (see **Data** above) and run `notebooks/01_data_cleaning.ipynb`._

## Roadmap
- [x] Phase 1a — Repo scaffold
- [x] Phase 1b — Data download, data dictionary, cleaning notebook
- [x] Phase 2 — Exploratory analysis (timing, airports, airlines, routes, delay propagation)
- [ ] Phase 3 — Delay prediction model
- [ ] Phase 4 — Insights write-up & ops dashboard

## Tech
Python · pandas · Jupyter · scikit-learn · matplotlib/seaborn