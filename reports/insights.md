# Insights & Recommendations — U.S. Flight Delays, July 2022

**Audience:** airline operations / network planning leadership
**Data:** 605,705 completed U.S. domestic flights (BTS on-time data, July 2022)
**Live dashboard:** https://airline-delay-intelligence.streamlit.app/

---

## Executive summary
1. **Most delay is passed on, not created.** When an aircraft's inbound leg arrives 15+ min late, its next departure is late **75.5%** of the time vs **14.3%** after an on-time arrival. For typical 30–59 min delays, turnarounds absorb **~0 minutes**.
2. **Delay snowballs through the day:** **13.9%** of first legs depart late, rising ~5 points with every leg to **39.0%** by the 6th leg (arrival lateness peaks at **36.5%** at 8 PM).
3. **Short scheduled turnarounds amplify it.** Southwest's median turnaround is **45 min vs 60 min** for other airlines; it passes on a late inbound **91% vs 70%** of the time and departs late **15–26 points** more often at the same airports.
4. **Delays are predictable on the day.** A day-of-operations model flags **12.4%** of departures with **89% precision** (test week, scored once).

---

## What we found
| Question | Finding |
|---|---|
| When? | Late-arrival rate rises from **7.4% (5 AM)** to **36.5% (8 PM)** |
| Who? | Airline matters more than airport: worst busy airports (MDW, BWI, DAL, HOU) are Southwest bases (74–96% of departures) |
| Where? | Most delay-prone routes cluster around **Orlando and Las Vegas** (peak leisure season); all 5 most punctual busy routes end in **Seattle** |
| Why? | **Propagation along aircraft rotations** — dose–response: next-departure late rate climbs from 11.8% to 89.5% as inbound delay grows |

---

## Recommendations
1. **Protect the first wave.** Leg-1 delays (13.9%) are the "original" delays every later leg inherits. Prioritise first-departure readiness — aircraft, crew and ground staff in place before the first bank.
2. **Add buffer where it pays, not everywhere.** Turnaround buffer is expensive (fewer flights per aircraft). Target it at **late-day legs (leg 4+)** and **routes into congested/leisure airports** (MCO, LAS, NYC), where propagation risk is highest. *Validate with a schedule simulation before rollout.*
3. **Run a day-of-operations alert.** Score each departure when its inbound lands; at threshold 0.8, ops acts on ~12% of flights and **9 in 10 alerts are real** — use them to pre-position spare crew/aircraft and warn connecting passengers.
4. **Set minimum turn times per station.** The 45 vs 60-min comparison quantifies the utilisation–punctuality trade-off: shorter turns increase daily flights per aircraft but pass on far more delay. Review minimum turns by station and time of day rather than one network-wide standard.
5. **Track propagated delay as a KPI.** Report the share of late departures that had a late inbound. It separates "we caused a delay" from "we inherited one" and shows whether buffers are working.

---

## Relevance to a high-utilisation low-cost carrier
Low-cost carriers maximise aircraft utilisation with quick turnarounds — the same model that makes Southwest vulnerable to propagation here. The lesson is not "slow down turns", but **targeted resilience**: protect the first wave, buffer the riskiest late-day rotations, and use day-of-operations prediction to intervene early.

---

## Limitations
- One month (July 2022, peak summer); U.S. domestic data only.
- No weather, ATC or delay-cause data in this dataset — some "airport" effects may be weather.
- Southwest comparisons are associations: Southwest also differs in boarding process, network and fleet.
- Model probabilities are uncalibrated; leg of day is approximated from completed flights.

## Next steps
- Add weather data (e.g. NOAA) and more months to test seasonality.
- Simulate buffer strategies on the schedule to estimate the trade-off in minutes and cost.
- Calibrate the day-of-ops model and evaluate it on a later month.