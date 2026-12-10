# Data dictionary

Codebook for the integrated table and the cleaned per-source tables. All files are UTF-8 CSV with a header row.
Missing values are empty cells. `state` is the full state name in title case (50 states; DC and territories excluded).

## `data/processed/merged_state_year.csv`

One row per state and year, 2010–2024. 750 rows. Primary key: (`state`, `year`).

| Column | Type | Unit / values | Description | Source |
| --- | --- | --- | --- | --- |
| `state` | string | 50 state names | State name | all sources, standardized by `scripts/state_codes.py` |
| `state_abbr` | string | 2 letters | USPS state code | EIA, FRED |
| `year` | integer | 2010–2024 | Calendar year (ACS: survey year) | all sources |
| `price_cents_kwh` | float | cents per kWh, nominal | Average retail price of electricity to residential customers (revenue ÷ sales) | EIA |
| `price_source` | string | `eia_api`, `eia_browser_export_2026-10-11` | Where the price came from; the export fills the one value missing from the API (Alaska 2016) | derived |
| `real_price_cents_kwh` | float | cents per kWh, `dollar_base_year` dollars | `price_cents_kwh × CPI(dollar_base_year) / CPI(year)` with the C-CPI-U | derived (EIA, BLS) |
| `dollar_base_year` | integer | 2025 | Dollar year of real price and real income | derived |
| `real_median_income` | integer | 2025 C-CPI-U dollars | Real median household income | Census CPS ASEC via FRED |
| `total_units` | integer | housing units | Occupied housing units (`B25040_001E`) | ACS |
| `total_units_moe` | integer | housing units | 90% margin of error of `total_units` | ACS |
| `units_electric_heat` | integer | housing units | Occupied units whose primary heating fuel is electricity (`B25040_004E`) | ACS |
| `units_electric_heat_moe` | integer | housing units | 90% margin of error of `units_electric_heat` | ACS |
| `share_electric_heat` | float | proportion 0–1 | `units_electric_heat / total_units` | derived (ACS) |
| `share_electric_heat_moe` | float | proportion 0–1 | 90% margin of error of the share (Census formula for a proportion) | derived (ACS) |
| `estimate_type` | string | `acs1`, `acs5` | ACS product: 1-year estimate, or 5-year estimate (2020 only) | ACS |

## Cleaned per-source tables (`data/interim/`)

| File | Rows | Columns (same definitions as above) |
| --- | --- | --- |
| `eia_clean.csv` | 800 (50 states × 2010–2025) | `state, state_abbr, year, price_cents_kwh, price_source` |
| `fred_clean.csv` | 800 (50 states × 2010–2025) | `state, state_abbr, year, real_median_income` |
| `acs_clean.csv` | 750 (50 states × 2010–2024) | `state, year, total_units, total_units_moe, units_electric_heat, units_electric_heat_moe, share_electric_heat, share_electric_heat_moe, estimate_type` |
| `cpi_clean.csv` | 16 (2010–2025) | `year`, `cpi_index` (C-CPI-U `SUUR0000SA0`, annual average, Dec 1999 = 100; 2025 averages 11 months) |

## Quality and audit files (`results/quality/`)

| File | Description |
| --- | --- |
| `checksum_report.txt` | SHA-256 verification result for every file in `data/raw/` |
| `pre_integration.md` | Quality assessment of the raw files (accuracy, completeness, timeliness, consistency) |
| `post_integration.md` | Quality assessment of the integrated table; the workflow stops if any check fails |
| `unmatched_rows.csv` | `source, state, year, reason`: every source row not carried into the merged table |

## Analysis outputs (`results/analysis/`)

Shares are expressed in **percent** (0–100) in these files. pp = percentage points.

| File | Description |
| --- | --- |
| `summary.md` | Text summary of all analysis results |
| `rq1_yearly_summary.csv` | Per year: mean, min and max of real price, real income and share across states |
| `rq1_state_summary.csv` | Per state: first- and last-year values and changes (price and income in %, share in pp) |
| `rq1_between_vs_within_sd.csv` | Standard deviation between state means vs. average within-state standard deviation |
| `rq2_cross_section_by_year.csv` | Per year: Spearman correlations and OLS of share on log price and log income (HC1 errors) |
| `rq3_models.csv` | Pooled, fixed-effects, first-difference and sensitivity models; `pp_per_10pct_increase` is the change in share (pp) for a 10% higher price or income; standard errors clustered by state |
| `share_relative_moe_by_state.csv` | Mean relative margin of error of the share, by state |
