"""
features.py
Feature engineering for the delay model.
"""
import pandas as pd


def add_inbound_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    For each flight, attach information about the SAME aircraft's previous leg.

    A previous leg only counts if it is the same day AND it landed where this flight departs
    (continuity check). Otherwise the inbound columns are NaN.

    Adds:
      has_inbound        1 if a valid previous leg exists, else 0
      inbound_arr_delay  previous leg's arrival delay (min)  -> known only when it lands (day-of-ops)
      sched_turn_min     scheduled ground time before this flight (min) -> known from schedule
      leg_of_day         1st, 2nd, 3rd... flight of this aircraft today -> known from schedule
    """
    out = df.sort_values(["Tail_Number", "ScheduledDeparture"]).copy()
    g = out.groupby("Tail_Number")

    prev_dest = g["Dest"].shift(1).astype(str)
    prev_date = g["FlightDate"].shift(1)
    linked = (prev_date == out["FlightDate"]) & (prev_dest == out["Origin"].astype(str))

    out["has_inbound"] = linked.astype(int)
    out["inbound_arr_delay"] = g["ArrDelay"].shift(1).where(linked)
    out["sched_turn_min"] = (out["CRSDepMinutes"] - g["CRSArrMinutes"].shift(1)).where(linked)
    out["leg_of_day"] = out.groupby(["Tail_Number", "FlightDate"]).cumcount() + 1

    return out.sort_index()