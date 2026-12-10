# Data Dictionary

**Dataset:** `Combined_Flights_2022.parquet` — BTS Reporting Carrier On-Time Performance, via Kaggle mirror (robikscube)
**Coverage:** Jan–Jul 2022 · 4,078,318 flights · 62 columns (61 real + 1 leftover index)
**Analysis subset:** July 2022 · 618,790 flights
**Grain:** one row = one scheduled domestic U.S. flight leg

## Conventions
- **Times** (`CRSDepTime`, `DepTime`, `WheelsOff`, …) are **local time at that airport**, stored as `hhmm` numbers — e.g. `1435` = 2:35 PM, `5` = 12:05 AM. `2400` can appear for midnight.
- **Delays** are in **minutes**. Negative = early.
- **CRS** = Computer Reservation System = the **scheduled** time (what's on the ticket).
- **Distance** is in **miles** (1 mile ≈ 1.61 km).
- **Known before departure?** — ✅ = available when the flight is scheduled (safe for prediction) · ❌ = only known after the flight happens (outcome / leakage risk).

---

## Columns we KEEP (41)

### When
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| FlightDate | timestamp | Date of the flight | ✅ |
| Month | int | 1–12 (used to filter to July) | ✅ |
| DayofMonth | int | 1–31 | ✅ |
| DayOfWeek | int | 1 = Monday … 7 = Sunday | ✅ |

### Who (airline & aircraft)
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| Airline | string | Airline name (operating carrier) | ✅ |
| Marketing_Airline_Network | string | Code of the airline that **sold** the ticket (e.g. `DL`) | ✅ |
| Operating_Airline | string | Code of the airline that actually **flew** it (e.g. a regional partner) | ✅ |
| Tail_Number | string | Aircraft registration — identifies one physical plane; used to track delay propagation | ✅ (assigned before departure) |
| Flight_Number_Operating_Airline | int | Flight number used by the operating airline | ✅ |

### Where (route)
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| Origin | string | Departure airport code (IATA, e.g. `ATL`) | ✅ |
| OriginCityName | string | e.g. `Atlanta, GA` | ✅ |
| OriginState | string | 2-letter state code | ✅ |
| Dest | string | Arrival airport code | ✅ |
| DestCityName | string | e.g. `Chicago, IL` | ✅ |
| DestState | string | 2-letter state code | ✅ |
| Distance | float | Route distance (miles) | ✅ |
| DistanceGroup | int | Distance in 250-mile bands (1 = <250 mi, 2 = 250–499, …) | ✅ |

### Schedule (the plan)
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| CRSDepTime | int | Scheduled departure (`hhmm`, local) | ✅ |
| CRSArrTime | int | Scheduled arrival (`hhmm`, local) | ✅ |
| DepTimeBlk | string | Scheduled departure hour block, e.g. `0600-0659` | ✅ |
| ArrTimeBlk | string | Scheduled arrival hour block | ✅ |
| CRSElapsedTime | float | Scheduled gate-to-gate duration (min) | ✅ |

### What actually happened — departure side
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| DepTime | float | Actual gate departure (`hhmm`, local) | ❌ |
| DepDelay | float | Actual − scheduled departure (min); negative = early | ❌ |
| DepDelayMinutes | float | Same, but early departures set to 0 | ❌ |
| DepDel15 | float | 1 if departure delay ≥ 15 min, else 0 | ❌ |
| DepartureDelayGroups | float | Departure delay in 15-min bands (−1 = early, 0 = 0–14, 1 = 15–29, …) | ❌ |
| TaxiOut | float | Gate → takeoff time (min) — congestion signal | ❌ |
| WheelsOff | float | Takeoff time (`hhmm`, local) | ❌ |

### What actually happened — arrival side
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| WheelsOn | float | Landing time (`hhmm`, local) | ❌ |
| TaxiIn | float | Landing → gate time (min) | ❌ |
| ArrTime | float | Actual gate arrival (`hhmm`, local) | ❌ |
| ArrDelay | float | Actual − scheduled arrival (min); negative = early | ❌ |
| ArrDelayMinutes | float | Same, early set to 0 | ❌ |
| **ArrDel15** | float | **1 if arrival delay ≥ 15 min — our prediction TARGET** (the official U.S. "late" definition) | ❌ |
| ArrivalDelayGroups | float | Arrival delay in 15-min bands | ❌ |
| AirTime | float | Wheels-off → wheels-on (min) | ❌ |
| ActualElapsedTime | float | Actual gate-to-gate duration (min) | ❌ |

### Disruptions
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| Cancelled | bool | True if the flight was cancelled | ❌ |
| Diverted | bool | True if it landed somewhere other than `Dest` | ❌ |
| DivAirportLandings | int | Number of diversion landings | ❌ |

---

## Columns we DROP (21)

| Column(s) | Reason |
|---|---|
| `__index_level_0__` | Leftover pandas row index from when the file was saved — not data |
| `Year`, `Quarter` | Constant within our subset (2022, Q3) — carry no information |
| `Operated_or_Branded_Code_Share_Partners` | Redundant with `Marketing_Airline_Network` + `Operating_Airline` |
| `DOT_ID_Marketing_Airline`, `IATA_Code_Marketing_Airline`, `Flight_Number_Marketing_Airline` | Duplicate airline identifiers / marketing flight numbers |
| `DOT_ID_Operating_Airline`, `IATA_Code_Operating_Airline` | Duplicate operating-airline identifiers |
| `OriginAirportID`, `OriginAirportSeqID`, `OriginCityMarketID`, `OriginStateFips`, `OriginStateName`, `OriginWac` | Numeric/alternate IDs for the origin — `Origin` + `OriginCityName` + `OriginState` already cover it |
| `DestAirportID`, `DestAirportSeqID`, `DestCityMarketID`, `DestStateFips`, `DestStateName`, `DestWac` | Same, for destination |

## Known limitations
- **No delay-cause columns** (carrier / weather / NAS / security / late-aircraft minutes) in this mirror.
- **Cancelled flights have no actual times** — `DepTime`, `ArrTime`, `ArrDelay` etc. are empty (NaN) for them. Diverted flights have no arrival-side outcomes. Handled in cleaning with a `FlightStatus` label (not imputed).
- **Times are local**, so flights crossing time zones can't be compared by subtracting `hhmm` values directly. Use the `*Delay` and `*ElapsedTime` columns, which are already in minutes.
- **Coverage:** the 2022 file contains **January–July only**.
- Source definitions: `data/raw/readme.md` (from the Kaggle download) and BTS field descriptions.

---

## Derived columns (created in `01_data_cleaning.ipynb`)
| Column | Type | Meaning | Known before departure? |
|---|---|---|---|
| FlightStatus | category | Completed / Cancelled / Diverted | ❌ |
| CRSDepMinutes | int | Scheduled departure, minutes after local midnight (e.g. 1435 → 875) | ✅ |
| CRSArrMinutes | int | Scheduled arrival, minutes after local midnight | ✅ |
| DepHour | int | Scheduled departure hour, 0–23 | ✅ |
| ScheduledDeparture | datetime | FlightDate + scheduled departure time (local) — used to order each aircraft's flights | ✅ |
