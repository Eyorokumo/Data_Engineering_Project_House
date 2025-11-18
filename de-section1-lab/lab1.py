from pathlib import Path
import pandas as pd
import numpy as np
import duckdb
import pandera as pa
from pandera import Column, Check

BRONZE = Path("data/bronze")
SILVER = Path("data/silver")
GOLD = Path("data/gold")

for p in [BRONZE, SILVER, GOLD]:
    p.mkdir(parents=True, exist_ok=True)

RAW_URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"

def extract_to_bronze():
    """Download CSV and save raw copy to bronze layer."""
    df = pd.read_csv(RAW_URL)
    out_path = BRONZE / "tips_raw.csv"
    df.to_csv(out_path, index=False)
    print(f"[BRONZE] wrote {out_path} with {len(df)} rows")
    return out_path

def transform_to_silver(bronze_path: Path):
    """Read raw CSV, clean/derive columns, write parquet to silver."""
    df = pd.read_csv(bronze_path)
    # standardize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    # derived column: tip percentage
    df["tip_pct"] = (df["tip"] / df["total_bill"]).round(4)
    # synthetic timestamp (hourly sequence) for demo/time-based flows
    df["visit_datetime"] = pd.date_range("2024-01-01", periods=len(df), freq="H")
    # cast categorical columns to pandas 'category' dtype
    cat_cols = ["sex", "smoker", "day", "time"]
    for c in cat_cols:
        df[c] = df[c].astype("category")
    out_path = SILVER / "tips_clean.parquet"
    df.to_parquet(out_path, index=False)  # requires pyarrow
    print(f"[SILVER] wrote {out_path} with {len(df)} rows")
    return out_path

def aggregate_to_gold(silver_path: Path):
    """Aggregate silver table into a tidy analytics parquet for gold layer."""
    df = pd.read_parquet(silver_path)
    summary = (
        df.groupby(["sex", "smoker", "day"], as_index=False)
        .agg(
            avg_tip_pct=("tip_pct", "mean"),
            total_revenue=("total_bill", "sum"),
            rows=("tip_pct", "count"),
        )
    )
    out_path = GOLD / "tips_summary.parquet"
    summary.to_parquet(out_path, index=False)
    print(f"[GOLD] wrote {out_path} with {len(summary)} rows")
    return out_path

def query_examples():
    """Show SQL-on-lake queries using DuckDB."""
    con = duckdb.connect(database=":memory:")
    q1 = con.execute(
        """
        SELECT sex, smoker, AVG(tip_pct) AS avg_tip_pct, SUM(total_bill) AS revenue
        FROM read_parquet('data/silver/tips_clean.parquet')
        GROUP BY 1,2
        ORDER BY avg_tip_pct DESC
    """
    ).df()
    print("\n[SQL on Silver]\n", q1)

    q2 = con.execute(
        """
        SELECT day, AVG(avg_tip_pct) AS avg_tip_pct
        FROM read_parquet('data/gold/tips_summary.parquet')
        GROUP BY day
        ORDER BY avg_tip_pct DESC
    """
    ).df()
    print("\n[SQL on Gold]\n", q2)

def validate_silver(silver_path: Path):
    """Run simple data quality checks with Pandera on the silver table."""
    schema = pa.DataFrameSchema(
        {
            "total_bill": Column(float, Check.ge(0)),
            "tip": Column(float, Check.ge(0)),
            "tip_pct": Column(float, Check.in_range(0, 1), nullable=False),
            "size": Column(int, Check.ge(1)),
            "visit_datetime": Column(pa.DateTime),
        },
        coerce=True,
    )
    df = pd.read_parquet(silver_path)
    schema.validate(df, lazy=True)  # raises exception if violations found
    print("[QUALITY] Silver passed validation!")

if __name__ == "__main__":
    bronze_path = extract_to_bronze()
    silver_path = transform_to_silver(bronze_path)
    validate_silver(silver_path)
    gold_path = aggregate_to_gold(silver_path)
    query_examples()
