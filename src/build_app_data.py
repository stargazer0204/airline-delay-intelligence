"""
build_app_data.py
Builds small summary tables (counts, not rates) for the dashboard.
Run from the project root:   python src\build_app_data.py
"""
import pandas as pd

from load_data import PROJECT_ROOT
from features import add_inbound_features

IN_FILE = PROJECT_ROOT / "data" / "interim" / "flights_2022_07_clean.parquet"
OUT_DIR = PROJECT_ROOT / "data" / "app"

BINS = [-float("inf"), 0, 14, 29, 59, 119, float("inf")]
LABELS = ["≤0 (early/on time)", "1–14", "15–29", "30–59", "60–119", "120+"]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(IN_FILE)
    for col in ["Operating_Airline", "Airline", "Origin", "Dest", "FlightStatus"]:
        df[col] = df[col].astype(str)
    completed = df[df["FlightStatus"] == "Completed"].copy()

    # 1. Flight outcomes per airline (all flights, incl. cancelled/diverted)
    status = (
        df.assign(
            completed=df["FlightStatus"].eq("Completed"),
            cancelled=df["FlightStatus"].eq("Cancelled"),
            diverted=df["FlightStatus"].eq("Diverted"),
            arr_late=df["ArrDel15"].fillna(0).astype(int),
        )
        .groupby("Operating_Airline")
        .agg(airline_name=("Airline", "first"),
             flights=("FlightStatus", "size"),
             completed=("completed", "sum"),
             cancelled=("cancelled", "sum"),
             diverted=("diverted", "sum"),
             arr_late=("arr_late", "sum"))
        .reset_index()
    )

    # 2. Late arrivals by scheduled departure hour, per airline
    hourly = (
        completed.groupby(["Operating_Airline", "DepHour"])
        .agg(flights=("ArrDel15", "size"), arr_late=("ArrDel15", "sum"))
        .reset_index()
    )

    # 3. Departure punctuality by origin airport, per airline
    airports = (
        completed.groupby(["Origin", "Operating_Airline"])
        .agg(city=("OriginCityName", "first"),
             flights=("DepDel15", "size"),
             dep_late=("DepDel15", "sum"),
             taxi_out_sum=("TaxiOut", "sum"))
        .reset_index()
    )

    # 4. Delay propagation: next departure vs same aircraft's inbound delay, per airline
    feat = add_inbound_features(completed)
    linked = feat[feat["has_inbound"] == 1].copy()
    bucket = pd.cut(linked["inbound_arr_delay"], bins=BINS, labels=LABELS)
    linked["bucket_order"] = bucket.cat.codes
    linked["inbound_bucket"] = bucket.astype(str)
    propagation = (
        linked.groupby(["bucket_order", "inbound_bucket", "Operating_Airline"])
        .agg(flights=("DepDel15", "size"), dep_late=("DepDel15", "sum"))
        .reset_index()
    )

    tables = {"status": status, "hourly": hourly, "airports": airports, "propagation": propagation}
    for name, table in tables.items():
        path = OUT_DIR / f"{name}.csv"
        table.to_csv(path, index=False)
        print(f"{name:<12} {len(table):>6,} rows   {path.stat().st_size / 1024:>7.1f} KB")


if __name__ == "__main__":
    main()