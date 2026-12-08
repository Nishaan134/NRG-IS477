import io
import sys
from pathlib import Path

import pandas as pd

from state_codes import STATE_NAMES

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "eia_residential_price.csv"
LEGACY = ROOT / "data" / "raw" / "legacy" / "EIA_Average_retail_price_of_electricity.csv"
OUT = ROOT / "data" / "interim" / "eia_clean.csv"

REQUIRED = ["period", "stateid", "sectorid", "price", "price-units"]
FIRST_YEAR, LAST_YEAR = 2010, 2025
MAX_ABS_DIFF = 0.011  # cents/kWh; both files round to 2 decimals
LAST_FINAL_YEAR = 2024  # the archived export's 2025 values were preliminary and have since been revised


def load_legacy():
    """Archived EIA Electricity Data Browser export (Oct 11, 2026): wide table after 4 metadata lines."""
    lines = LEGACY.read_text().splitlines()
    header = next(i for i, line in enumerate(lines) if line.startswith('"description"'))
    wide = pd.read_csv(io.StringIO("\n".join(lines[header:])), dtype=str)
    wide = wide[wide["source key"].fillna("").str.match(r"^ELEC\.PRICE\.[A-Z]+-RES\.A$")]
    wide["stateid"] = wide["source key"].str.split(".").str[2].str.split("-").str[0]
    wide = wide[wide["stateid"].isin(STATE_NAMES)]
    years = [c for c in wide.columns if c.isdigit()]
    long = wide.melt(id_vars="stateid", value_vars=years, var_name="year", value_name="legacy_price")
    long["year"] = long["year"].astype(int)
    long["legacy_price"] = pd.to_numeric(long["legacy_price"].str.strip(), errors="coerce")
    return long.dropna(subset=["legacy_price"])


def main():
    if not RAW.exists():
        sys.exit(f"ERROR: missing input {RAW.relative_to(ROOT)} (run scripts/acquire_eia.py first)")
    df = pd.read_csv(RAW, dtype=str)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        sys.exit(f"ERROR: {RAW.name} is missing columns {missing}; found {list(df.columns)}")
    n_raw = len(df)

    df = df[df["sectorid"].str.strip() == "RES"]
    n_res = len(df)

    df["stateid"] = df["stateid"].str.strip().str.upper()
    dropped_geo = sorted(set(df["stateid"]) - set(STATE_NAMES))
    df = df[df["stateid"].isin(STATE_NAMES)]

    df["year"] = pd.to_numeric(df["period"].str.strip().str[:4], errors="coerce").astype("Int64")
    df["price_cents_kwh"] = pd.to_numeric(df["price"].str.replace(",", "").str.strip(), errors="coerce")
    n_null_price = int(df["price_cents_kwh"].isna().sum())
    df = df.dropna(subset=["year", "price_cents_kwh"])
    df = df[df["year"].between(FIRST_YEAR, LAST_YEAR)]

    units = df["price-units"].str.strip().str.lower().unique()
    if len(units) != 1 or "cent" not in units[0]:
        sys.exit(f"ERROR: expected one cents-per-kWh unit, found {list(units)}")

    n_before = len(df)
    df = df.drop_duplicates(subset=["stateid", "year", "price_cents_kwh"])
    n_exact_dupes = n_before - len(df)
    if df.duplicated(subset=["stateid", "year"]).any():
        bad = df[df.duplicated(subset=["stateid", "year"], keep=False)]
        sys.exit(f"ERROR: conflicting prices for the same state-year:\n{bad}")

    # Cross-check against the archived browser export, then fill state-years the API leaves blank.
    df["price_source"] = "eia_api"
    if not LEGACY.exists():
        sys.exit(f"ERROR: missing input {LEGACY.relative_to(ROOT)}")
    legacy = load_legacy()
    both = df.merge(legacy, on=["stateid", "year"])
    revised = both[both["year"] > LAST_FINAL_YEAR]
    n_revised = int(((revised["price_cents_kwh"] - revised["legacy_price"]).abs() > MAX_ABS_DIFF).sum())
    both = both[both["year"] <= LAST_FINAL_YEAR]
    diff = (both["price_cents_kwh"] - both["legacy_price"]).abs()
    if diff.max() > MAX_ABS_DIFF:
        bad = both.loc[diff > MAX_ABS_DIFF, ["stateid", "year", "price_cents_kwh", "legacy_price"]]
        sys.exit(f"ERROR: API and archived export disagree:\n{bad}")
    have = set(zip(df["stateid"], df["year"]))
    fill = legacy[[(a, y) not in have for a, y in zip(legacy["stateid"], legacy["year"])]]
    fill = fill[fill["year"].between(FIRST_YEAR, LAST_FINAL_YEAR)]
    df = pd.concat([df, pd.DataFrame({
        "stateid": fill["stateid"], "year": fill["year"],
        "price_cents_kwh": fill["legacy_price"], "price_source": "eia_browser_export_2026-10-11",
    })], ignore_index=True)

    out = pd.DataFrame({
        "state": df["stateid"].map(STATE_NAMES),
        "state_abbr": df["stateid"],
        "year": df["year"].astype(int),
        "price_cents_kwh": df["price_cents_kwh"].round(2),
        "price_source": df["price_source"],
    }).sort_values(["state", "year"])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"clean_eia: {n_raw} raw rows -> {n_res} residential -> {len(out)} state-years written")
    print(f"  dropped non-state geographies: {dropped_geo}")
    print(f"  rows with missing/non-numeric price dropped: {n_null_price}; exact duplicates removed: {n_exact_dupes}")
    print(f"  cross-check vs archived export ({FIRST_YEAR}-{LAST_FINAL_YEAR}): {len(both)} state-years compared, "
          f"max difference {diff.max():.3f}")
    print(f"  {LAST_FINAL_YEAR + 1} values revised by EIA since the export (preliminary data): {n_revised} states")
    filled = out[out["price_source"] != "eia_api"]
    print(f"  filled from archived export: {filled[['state', 'year', 'price_cents_kwh']].to_dict('records')}")
    print(f"  states: {out['state'].nunique()}, years: {out['year'].min()}-{out['year'].max()}")


if __name__ == "__main__":
    main()
