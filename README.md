# Electricity Prices, Household Income, and Residential Electric Heating in U.S. States, 2010–2024

## Contributors

- **Nishaan Chavla**: data integration lead (cleaning, integration, post-integration quality assessment, Snakemake workflow, metadata, licenses, releases)
- **Noah Eischen**: data acquisition lead (acquisition scripts, SHA-256 integrity checks, pre-integration quality assessment, data profile)
- **Noah Cha-Price**: data analysis lead (research questions, analysis and figures, findings, data dictionary)

Each member's work is visible in the [commit history](https://github.com/Nishaan134/NRG-IS477/commits/main): work was done on
role branches (`noah-e/acquisition`, `nishaan/integration`, `interim-project-report`) and merged into `main`, and each
member committed their own sections of this report.

## Summary

Electrifying home heating is central to U.S. decarbonization plans, but households tend to choose heating fuels under real economic constraints. This project analyzes how two of those main constraints, the price of electricity and household income, relate to how many homes in each state are heated by electricity. This topic matters because heat pumps and other electric heating are expected to carry much of the modern shift away from gas, oil and propane, but we still know relatively little about whether cheaper electricity or higher incomes are what separate high-electrification states from lower ones. To address this, we built a curated and reproducible state-year panel for all 50 states from 2010 to 2024 that links three independent federal sources: residential electricity prices from the U.S. Energy Information Administration (EIA), real median household income from the Census Bureau (distributed by FRED), and the share of occupied housing units whose primary heating fuel is electricity from the American Community Survey (ACS table B25040). A fourth source, the chained CPI-U from the Bureau of Labor Statistics, puts prices into the same constant dollars as income.

Our research questions are:

1. How do residential electricity prices, real median household income and the electric-heating share vary across states and over 2010–2024?
2. Within a given year, what relationships exist between price, income and the electric-heating share across states?
3. Are changes in price and income within a state associated with changes in its electric-heating share?

The project is mostly a data curation exercise. Every source is acquired by a script and verified with SHA-256 checksums. Each raw file is checked for accuracy, completeness, timeliness and consistency before cleaning, and the cleaning rules respond to the specific issues that profiling found. The cleaned tables are joined on (state, year), and the integrated table is profiled again with checks that stop the workflow if the join loses or distorts data. A Snakemake workflow runs every step from acquisition to figures. The final table has all 750 state-years (50 states × 15 years) with no missing values; one price (Alaska in 2016) that the EIA API no longer returns was restored from an archived EIA export after we verified the export matches the API for all of the other 749 state-years.

Between 2010 and 2024, the average state's electric-heating share rose from 31.4% to 37.2% of occupied homes, and it rose in 49 of 50 states. Real income grew by about a fifth while real prices were practically flat. Across states, these relationships are strong: every year, states with higher prices and higher incomes have lower electric-heating shares (Spearman correlations with price of −0.48 to −0.67). However, within given states over time, this association nearly disappears: once persistent state differences and national trends get removed, a 10% higher price is associated with only about +0.2 percentage points of share, which is statistically insignificant, while income shows no association. The cross-state pattern therefore reflects stable differences between states, such as climate and natural gas availability, more than it does for responses to price or income changes. All results are associations, not causal effects, with more details in [Findings](#findings).

## Data profile

All source files are in [`data/raw/`](data/raw/) and are committed to the repository (about 234 KB in total, including the archived originals in `data/raw/legacy/`). Each is listed with its SHA-256 hash in [`checksums.sha256`](checksums.sha256). They are acquired by [`scripts/acquire_eia.py`](scripts/acquire_eia.py), [`scripts/acquire_fred.py`](scripts/acquire_fred.py), [`scripts/acquire_acs.py`](scripts/acquire_acs.py) and [`scripts/acquire_cpi.py`](scripts/acquire_cpi.py) (data retrieved November 16, 2026).

### 1. EIA average residential electricity price

The file is [`data/raw/eia_residential_price.csv`](data/raw/eia_residential_price.csv), with 992 rows and 7 columns (`period, stateid, stateDescription, sectorid, sectorName, price, price-units`). It comes from the EIA Open Data API v2, route `electricity/retail-sales`, residential sector (`sectorid = RES`), annual, 2010–2025, all geographies.

It reports the average retail price of electricity to residential customers in nominal cents per kilowatt-hour, which is total residential revenue divided by kWh sold. It reflects the overall cost of electricity but not rate structures, fixed charges or time-of-use pricing. The data is in long format with one row per geography-year. The 62 geographies listed are the 50 states plus DC, the U.S. total and 10 census-division aggregates, so non-state rows required filtering out. This is the price variable in RQ1 to RQ3.

The original manual download from the EIA Electricity Data Browser (October 11, 2026) is archived at [`data/raw/legacy/EIA_Average_retail_price_of_electricity.csv`](data/raw/legacy/EIA_Average_retail_price_of_electricity.csv). We kept it as a cross-check and as the source of the one value the API is missing (Alaska in 2016).

### 2. FRED real median household income

The file is [`data/raw/fred_median_household_income.csv`](data/raw/fred_median_household_income.csv), with 16 rows and 51 columns (`observation_date` and one column per state), which gives 800 state-year values. The values are U.S. Census Bureau estimates from the Current Population Survey Annual Social and Economic Supplement (CPS ASEC), distributed by FRED as one series per state, `MEHOINUS<ST>A672N`, and downloaded with FRED's public CSV endpoint (no key needed).

They represent real median household income in constant dollars. FRED's series notes say values from 2000 onward are deflated with the chained CPI-U (C-CPI-U), expressed in dollars of the latest year (2025). The data is in wide format and the state appears only inside the series id. DC is unavailable. This is the income variable in RQ1 to RQ3.

### 3. ACS B25040 house heating fuel

The file is [`data/raw/acs_b25040.csv`](data/raw/acs_b25040.csv), with 780 rows and 25 columns (52 geographies by 15 years). It comes from the Census Data API, American Community Survey table B25040 "House Heating Fuel", `group(B25040)` for all states. It uses 1-year estimates for every year except 2020, which uses the 2016–2020 5-year estimates because the Census Bureau did not release standard 2020 1-year estimates due to the COVID-19 Pandemic.

The table holds counts of occupied housing units by primary heating fuel, with a 90% margin of error for each estimate. We use `B25040_001` (total occupied units) and `B25040_004` (units heated by electricity). We added the columns `year` and `estimate_type` (`acs1` or `acs5`). There is one row per geography-year, with states identified by full name and FIPS code. DC and Puerto Rico are included and are removed during cleaning.

This is the outcome variable, the share of homes heated by electricity. It measures electric-heating adoption, but not electricity consumption. The re-acquired counts match the original file [`data/raw/legacy/ACS_states_annual_electricity_demand.csv`](data/raw/legacy/ACS_states_annual_electricity_demand.csv) for all 750 state-years, which confirms the provenance of the original download.

### 4. Price index (C-CPI-U)

The file is [`data/raw/cpi.csv`](data/raw/cpi.csv), with 16 rows (`observation_date, SUUR0000SA0, months_used`). It is the BLS Chained Consumer Price Index for All Urban Consumers, all items (`SUUR0000SA0`), monthly, retrieved from FRED and averaged to annual values by the acquisition script. One month of 2025 was never published, so the 2025 value averages the 11 available months (`months_used = 11`).

The index deflates EIA prices into the same 2025 C-CPI-U dollars as the income series so that real price and real income can be compared.

### Ethical and legal constraints

All four sources are U.S. federal government works in the public domain. We redistribute them here unchanged with attribution. EIA asks to be cited as the source. The Census Data API terms require the notice "This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau". FRED's terms of use ask users to cite both the original source as well as FRED. Details are in [`DATA_LICENSE.md`](DATA_LICENSE.md). Our code is MIT-licensed ([`LICENSE`](LICENSE)) and derived data are CC0.

The EIA and Census APIs require free personal keys. Keys are read from the environment variables `EIA_API_KEY` and `CENSUS_API_KEY`, are never written to files or logs, and `.env` is git-ignored.

All data are published aggregates at the state level, and no individual or household records are used. Because of that, results describe states, not households, and should not be read as statements about individual households' behavior.

## Data lifecycle, storage and organization

The project follows the **DataONE data lifecycle**: *Plan* ([`ProjectPlan.md`](ProjectPlan.md)), *Collect*
(acquisition scripts), *Assure* (SHA-256 checks and the pre- and post-integration quality reports), *Describe* (this
README, [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md), [`metadata.json`](metadata.json)), *Preserve*
(versioned GitHub releases with raw data committed), *Integrate* ([`scripts/integrate.py`](scripts/integrate.py)) and
*Analyze* ([`scripts/analyze.py`](scripts/analyze.py)). The Snakemake workflow makes the Collect → Analyze path
repeatable.

All data are stored as **tabular CSV files** in a layered folder structure. Each layer is only written by the scripts
of the stage that owns it, and nothing is edited by hand:

| Folder | Contents | Written by |
| --- | --- | --- |
| [`data/raw/`](data/raw/) | Files exactly as acquired, plus [`legacy/`](data/raw/legacy/) original manual downloads | `scripts/acquire_*.py` |
| [`data/interim/`](data/interim/) | One cleaned, tidy table per source (one row per state-year) | `scripts/clean_*.py` |
| [`data/processed/`](data/processed/) | The integrated table [`merged_state_year.csv`](data/processed/merged_state_year.csv) | `scripts/integrate.py` |
| [`results/quality/`](results/quality/) | Checksum report, pre- and post-integration quality reports, unmatched-row log | quality scripts |
| [`results/analysis/`](results/analysis/), [`results/figures/`](results/figures/) | Analysis tables and figures | `scripts/analyze.py`, `scripts/plot_figures.py` |
| [`scripts/`](scripts/) | One single-purpose script per step | — |

Tables follow a relational model: every cleaned and integrated table has the primary key `(state, year)`, and the
price index has the key `year`. File names describe their content and stage (`<source>_clean.csv`,
`merged_state_year.csv`), and column names include units (`price_cents_kwh`, `real_median_income`).

## Data quality

Quality was assessed twice: on the raw files before cleaning
([`results/quality/pre_integration.md`](results/quality/pre_integration.md), by
[`scripts/profile_raw.py`](scripts/profile_raw.py)) and on the integrated table
([`results/quality/post_integration.md`](results/quality/post_integration.md), by
[`scripts/profile_integrated.py`](scripts/profile_integrated.py)). Raw-file integrity is verified first by
[`scripts/verify_checksums.py`](scripts/verify_checksums.py)
([`results/quality/checksum_report.txt`](results/quality/checksum_report.txt): all 7 files verified).

**Accuracy -** Raw values are in reasonable ranges: prices 7.87–43.03 cents/kWh, income $43,250–$118,700 and electric
share 4.2%–92.7%, with no case of electric-heated units exceeding total units. Year-over-year changes above 25% (3
price and 6 share state-years, e.g. Maine, Hawaii and Vermont in 2021) seemed unusual and were flagged for review. Most coincide with
known events (the 2022 New England price spike) or with the switch both to and from the 2020 5-year estimate, with none
being necessarily impossible, so all were kept. Two independent cross-checks supported accuracy: the re-acquired ACS counts match the original file for all 750
state-years, and the EIA API matches the archived browser export for all 749 state-years from 2010–2024 which both datasets
contain. After integration, every value is identical to its cleaned source, the share recomputes from
its counts, and every real price recomputes from the price index.

**Completeness -** FRED (800/800) and ACS (750/750) are complete. EIA has 799 of 800 state-years: the API returns no
price for **Alaska 2016**, although the archived export lists 20.30 cents/kWh. ACS margins of error are present for every
estimate, and the 2025 price index is built from 11 of 12 months. The integrated table has all 750 state-years with no
missing values, and [`results/quality/unmatched_rows.csv`](results/quality/unmatched_rows.csv) shows that the only
source rows left out are the 100 EIA and FRED rows for 2025, which fall outside the study window.

**Timeliness -** EIA and FRED run through 2025 and ACS through 2024, so the study window is 2010–2024. The most recent
year is the least stable: EIA revised 39 states' 2025 prices between our October export and the November API pull
because its October values were preliminary, and FRED's dollar base year moves forward with each Census release. Both
issues are outside of our window or handled by deflating to the same base year, but they require our results to be tied to
their acquisition date of November 16, 2026, which we recorded in the checksums.

**Consistency -** The sources represent the same entities differently: EIA and FRED use two-letter codes
while ACS uses full names; EIA is long, FRED is wide; EIA prices are nominal, while income is real.
EIA and ACS include geographies that FRED lacks (DC, Puerto Rico, regional aggregates). The 2020 ACS value is a 5-year
estimate and thus isn't strictly comparable with other years; these rows are kept but flagged in `estimate_type`,
and the analysis repeats its main models without them. Income also comes from a different survey (CPS ASEC) than the
housing counts (ACS) does, so the two are linked by state and year rather than by respondent.

**Why integration worked -** All differences above are differences in representation that can
be resolved deterministically, and all three sources share the `(state, year)` key format over 2010–2024. After integration,
all 17 checks in the post-integration report pass: 750 unique state-years, all 50 states with all 15 years, no lost
in-window rows, values unchanged by the join, with consistent state codes and a single dollar base year.

## Data cleaning

Each cleaning step is a separate script that reads one raw file and writes one tidy table to
[`data/interim/`](data/interim/). Every operation addresses an issue from the quality assessment:

| Operation | Script | Issue addressed |
| --- | --- | --- |
| Keep residential rows for the 50 states; drop U.S. total, census divisions and DC | [`clean_eia.py`](scripts/clean_eia.py) | Consistency: non-state geographies in EIA |
| Drop DC and Puerto Rico | [`clean_acs.py`](scripts/clean_acs.py) | Consistency: geographies with no FRED counterpart |
| Map two-letter codes to full names with one shared lookup ([`state_codes.py`](scripts/state_codes.py)) | `clean_eia.py`, `clean_fred.py` | Consistency: codes vs. full names across sources |
| Reshape wide → long and parse `MEHOINUS<ST>A672N` to get the state | [`clean_fred.py`](scripts/clean_fred.py) | Consistency: state only encoded in column names |
| Convert text to numbers; treat FRED `.` and Census negative sentinel codes as missing | all cleaning scripts | Accuracy: non-numeric placeholders |
| Verify a single unit (cents/kWh) and reject conflicting duplicate state-years | `clean_eia.py` | Accuracy and consistency |
| Cross-check the API against the archived export for 2010–2024 and **fill Alaska 2016** from the export, recording it in `price_source` | `clean_eia.py` | Completeness: one missing price |
| Compute `share_electric_heat` and its margin of error with the Census formula for proportions; check electric ≤ total units | `clean_acs.py` | Accuracy: carry survey uncertainty forward |
| Keep `estimate_type` so 2020 (5-year) stays visible | `clean_acs.py` | Consistency: different ACS product in 2020 |
| Reduce the price index to one value per year | [`clean_cpi.py`](scripts/clean_cpi.py) | Consistency: monthly vs. annual |

We chose to **fill** the Alaska value rather than drop the state-year because the fill comes from EIA itself, not from
a model. The fill is safe because the export and the API agree to the cent on every other 2010–2024 value. The filled
row stays identifiable through `price_source = eia_browser_export_2026-10-11`, so an analysis can exclude it. Large
year-over-year changes were **not** treated as errors or removed, because they are plausible and most match a real
event or the 2020 estimate change.

## Data integration

[`scripts/integrate.py`](scripts/integrate.py) builds
[`data/processed/merged_state_year.csv`](data/processed/merged_state_year.csv) (750 rows × 15 columns):

```text
eia_clean (state, year) ─┐
fred_clean (state, year) ─┼─ inner join on (state, year), 2010–2024, one-to-one ─┐
acs_clean (state, year) ─┘                                                       ├─ merged_state_year
cpi_clean (year) ──────────────────── many-to-one join on year ──────────────────┘
```

- **Key:** `(state, year)`, with full state names made identical by the shared lookup; EIA and FRED codes must agree.
- **Join:** an inner join of the three state sources restricted to the common window 2010–2024. Pandas `validate`
  enforces one-to-one joins, so a duplicate key stops the workflow.
- **Derived field:** `real_price_cents_kwh = price_cents_kwh × CPI(2025) / CPI(year)`, which puts prices in the same
  2025 C-CPI-U dollars as income (`dollar_base_year` records the base).
- **Audit trail:** every source row that does not reach the merged table is written to
  [`results/quality/unmatched_rows.csv`](results/quality/unmatched_rows.csv) with a reason.

Column definitions are in the data dictionary, [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md).

## Findings

Results are produced by [`scripts/analyze.py`](scripts/analyze.py) (summary in [`results/analysis/summary.md`](results/analysis/summary.md)) and [`scripts/plot_figures.py`](scripts/plot_figures.py). Prices are in 2025 US dollars.

**RQ1: Variation by state and time.** The average state's electric-heating share rose from 31.4% in 2010 to 37.2% in 2024, and the share rose in 49 of 50 states (largest increase in Hawaii by +12.9 points; only Florida fell at −2.6 points from a very high 92%). Mean real income rose from about $71,000 to $85,800, while mean real price was nearly flat (16.8 to 17.5 cents/kWh). Differences between states are significantly larger than changes within them ([`rq1_between_vs_within_sd.csv`](results/analysis/rq1_between_vs_within_sd.csv)): the standard deviation of the share across state averages is 20.2 points, against 2.0 points within a typical state over 15 years, and the same pattern holds for price (5.5 vs. 1.0 cents).

![Trends in real price, real income and electric-heating share](results/figures/rq1_trends.png)

**RQ2: Relationships within a year.** For every year, states with higher prices and higher incomes have lower electric-heating shares. Spearman correlations of share with price range from −0.48 to −0.67 and with income from −0.44 to −0.55 ([`rq2_cross_section_by_year.csv`](results/analysis/rq2_cross_section_by_year.csv)). In 2024, the highest shares were in Southern states with lower costs (Florida at 90%, South Carolina at 70%, Alabama at 67%) and the lowest in Northern states with higher costs (Vermont and New Hampshire about 12%). Price and income are also positively correlated (~+0.3 to +0.56), and in regressions with both, the price coefficient is significant at 5% in 7/15 years and income in 10/15.

![Electric-heating share against price and income across states, 2024](results/figures/rq2_cross_section.png)

**RQ3: Changes over time.** Pooled across all years, a 10% higher real price is associated with a share about 2.7 points lower (p = 0.01) as seen in [`rq3_models.csv`](results/analysis/rq3_models.csv). Once state-fixed effects remove the stable differences between states and year effects remove national trends, the association becomes small and positive (+0.19 points per 10% higher price, p = 0.15) and income shows really no association at all (−0.02, p = 0.91). First differences give a similar small positive price association (+0.15, p = 0.007). The fixed effects price estimate stays small and positive when 2020 is excluded, when nominal prices are used and when the 10 noisiest states are dropped; it is larger and significant only in the 2017-onward sample (+0.60, p = 0.04). With year effects, nominal and real prices give the same estimate, because the deflator is common to all states.

![Changes within each state, 2010 to 2024](results/figures/rq3_changes.png)

**Interpretation.** The strongly negative cross-state relationships reflect persistent differences between states: while warmer Southern states have cheap electricity, lower incomes, and long-standing electric heating, colder Northern states have higher prices and rely on gas, oil and propane. Within a given state, the share rises steadily almost everywhere regardless of how price or income move. This is consistent with heating-system turnover and heat-pump adoption driven by factors we do not measure. These show associations from 50 aggregated units, not causal effects.

## Future work

**Lessons learned.** The most valuable step in the project was profiling before cleaning. The missing Alaska 2016 price, the 2020 5-year estimate, and the change of deflator from CPI-U-RS to C-CPI-U were all discovered by profiling and would've silently distorted results. Writing explicit file contracts across stages let us three build acquisition, integration, and analysis in parallel. Quality checks that stop the workflow rather than just reporting caught the Alaska gap the first time the pipeline ran on real data. We also learned that cross-checking an API against an archived export is a cheap way to verify accuracy, and that it can surface revisions of preliminary data.

**What we would change.** We would run the complete workflow on real data much earlier, because the most serious problems (mismatched file locations between stages, an acquisition rule that could overwrite committed raw data) appeared only when the stages were joined. We would also agree on the deflator and the year range before acquisition, since the CPI-U-RS deflator named in our plan turned out not to match the income series, and we would write the quality checks for each source before downloading it so that every issue has a documented decision from the start.

**Better measures.** B25040 measures main heating fuel, not electricity use figures or heat-pump adoption rates. The ACS heating-fuel microdata (PUMS), EIA's Residential Energy Consumption Survey, or utility heat-pump program data would measure these more directly. Replacing CPS-based state income with ACS median household income (table B19013) would also put income and housing on the same survey.

**Confounders.** The most important missing variables are climate (heating degree days from NOAA), natural gas prices and availability (EIA), housing age and type (ACS B25034, B25024) and state policy (e.g. heat-pump incentives from the DSIRE database). Adding them would be feasible because all are published by state and year and would join on our existing key.

**Stronger analysis.** Because the within-state association is weak, a next step could be a design that separates price effects from trends, such as comparing states around utility rate cases or policy changes, or adding lags so that heating-system choices can respond to prices over time. Things like a longer panel or adding ACS years before 2010 would also give the fixed-effects models more within-state variation to work with.

**Finer geography and uncertainty.** County or PUMA data would reduce the ecological-inference problem and increase our sample. The analysis could propagate ACS margins of error - for example, by simulation or by weighting observations by their precision instead of only in a sensitivity check. Additionally, a reader-facing dashboard of the state-year panel could let others explore the data without running the entire workflow.

**Curation improvements.** The workflow could record the API responses' retrieval timestamps in a machine-readable provenance (e.g. W3C PROV), run in a pinned container for full environment reproducibility, and automate reacquisition on a schedule while reporting on revised values, the same way that we found the 2025 EIA revisions.

## Challenges

- **Changing APIs + Keys (Noah Eischen) -** The Census Data API began rejecting requests without a key during the earlier parts of the
  project, so acquisition requires both an EIA and a Census key. We read keys just from environment variables, kept them
  out of the repository and logs, and committed the raw data so graders can run the workflow without also needing keys.
- **Missing/Incomplete Source Values (Noah Eischen).** The EIA API is missing an Alaska 2016 price, and one month of 2025
  C-CPI-U was never published. We documented both in our pre-integration report and made the 11-month 2025 average
  designated with a `months_used` column.
- **Provenance (Noah Eischen) -** The original ACS file was produced by a script that never got committed.
  Reacquiring it from the Census API and comparing all 750 state-years restored a documented and reproducible source.

- **Reconciling sources (Nishaan Chavla) -** Our sources used different format across geographies, identifiers, layouts and
  dollar bases. Features like a single state lookup, one-to-one join validation, and an unmatched-row log made our integration
  transparent. Deflating with the same index FRED uses (C-CPI-U) also kept price and income comparable.
- **Handling the Alaska gap without hiding it (Nishaan Chavla) -** Dropping the row would unbalance our panel, while a
  model-based estimate would be invented data. As a solution, we filled it from EIA's own archived export after verifying that
  the export matches the API exactly for every other final year, and we kept the fill flagged in `price_source`.
- **Coordinating parallel work (Nishaan Chavla) -** Defining file formats between stages early allowed parallel work,
  but our branches drifted apart at times. Running the full workflow on real data before the final merge exposed this.
- **Making reproduction safe (Nishaan Chavla) -** Our first fresh-copy test showed that Snakemake re-ran the acquisition
  rules and deleted a raw file before failing because no API key was set. To solve this, we moved acquisition behind an
  explicit switch so the reproduce command can never overwrite committed raw data, ensuring outputs regenerated identically.

- **Small, dependent panel (Noah Cha-Price) -** With 50 states and 15 years, observations within a state aren't independent and power is limited. We used state and year fixed effects, first differences and state-clustered standard errors while treating results as exploratory.
- **Uneven measurements (Noah Cha-Price) -** The 2020 ACS 5-year estimate, CPS method changes, and margins of error in surveys could all have driven results, so each became a sensitivity check.

## Reproducing

Requirements: Python 3.12 (tested with 3.12.7), Git and about 100 MB of disk space. The raw data are in the
repository, so **no API keys are needed** to reproduce the results.

```bash
# 1. Get the code and data
git clone https://github.com/Nishaan134/NRG-IS477.git
cd NRG-IS477
git checkout final-project

# 2. Create an environment and install pinned dependencies
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt      # exact versions used: requirements-freeze.txt

# 3. Run the whole workflow (checksums → quality → cleaning → integration → quality → analysis)
snakemake --cores 1 --forceall
```

`--forceall` re-runs every step except acquisition, regenerating all files in `data/interim/`, `data/processed/` and
`results/`. Acquisition rules are only enabled with `--config acquire=1`, so the committed raw data can never be
overwritten by accident. The steps run in this order (see the [`Snakefile`](Snakefile)):

1. [`verify_checksums.py`](scripts/verify_checksums.py): verify `data/raw/` against [`checksums.sha256`](checksums.sha256)
2. [`profile_raw.py`](scripts/profile_raw.py): pre-integration quality report
3. [`clean_eia.py`](scripts/clean_eia.py), [`clean_fred.py`](scripts/clean_fred.py), [`clean_acs.py`](scripts/clean_acs.py), [`clean_cpi.py`](scripts/clean_cpi.py): cleaning
4. [`integrate.py`](scripts/integrate.py): integration
5. [`profile_integrated.py`](scripts/profile_integrated.py): post-integration quality report (stops the run if a check fails)
6. [`analyze.py`](scripts/analyze.py) and [`plot_figures.py`](scripts/plot_figures.py): analysis tables and figures

**Re-acquiring the raw data (optional).** Downloading it again needs two free API keys: an EIA key (<https://www.eia.gov/opendata/register.php>) and a Census key (<https://api.census.gov/data/key_signup.html>, activated with the link in the confirmation email).

```bash
export EIA_API_KEY=your_eia_key
export CENSUS_API_KEY=your_census_key
snakemake --cores 1 --config acquire=1 --forcerun acquire_eia acquire_fred acquire_acs acquire_cpi
```

Sources revise their data (for example EIA's preliminary 2025 values), so freshly downloaded files may no longer match `checksums.sha256` and the run will stop at the checksum step, which is intentional. To accept the new data, run `python scripts/verify_checksums.py --write` to record new hashes, then run the workflow again. Results may differ slightly from ours.

## References

**Data**

- U.S. Energy Information Administration. (2026). *Electricity retail sales: Average price, residential sector, annual, 2010–2025* [Data set]. EIA Open Data API v2, `electricity/retail-sales`. https://api.eia.gov/v2/electricity/retail-sales/data/ (accessed November 16, 2026).
- U.S. Energy Information Administration. (2026). *Average retail price of electricity* [Data set]. Electricity Data Browser. https://www.eia.gov/electricity/data/browser/ (accessed October 11, 2026).
- U.S. Census Bureau. (2011–2025). *American Community Survey 1-year estimates (2010–2019, 2021–2024) and 2016–2020 5-year estimates, Table B25040: House Heating Fuel* [Data set]. Census Data API. https://api.census.gov/data.html (accessed November 16, 2026). This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau.
- U.S. Census Bureau. (2026). *Real Median Household Income in [State]* (`MEHOINUS<ST>A672N`, 50 series) [Data set]. Retrieved from FRED, Federal Reserve Bank of St. Louis. https://fred.stlouisfed.org/series/MEHOINUSILA672N (accessed November 16, 2026).
- U.S. Bureau of Labor Statistics. (2026). *Chained Consumer Price Index for All Urban Consumers: All Items in U.S. City Average* (`SUUR0000SA0`) [Data set]. Retrieved from FRED, Federal Reserve Bank of St. Louis. https://fred.stlouisfed.org/series/SUUR0000SA0 (accessed November 16, 2026).

**Software**

- Python Software Foundation. (2024). *Python* (Version 3.12.7). https://www.python.org/
- Mölder, F., Jablonski, K. P., Letcher, B., et al. (2021). Sustainable data analysis with Snakemake. *F1000Research,
  10*, 33. https://doi.org/10.12688/f1000research.29032.2 (Snakemake 8.25.5)
- The pandas development team. (2024). *pandas* (Version 2.2.3). Zenodo. https://doi.org/10.5281/zenodo.3509134
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*,
  357–362. https://doi.org/10.1038/s41586-020-2649-2
- Reitz, K., et al. *Requests* (Version 2.32.3). https://requests.readthedocs.io/
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), 90–95. https://doi.org/10.1109/MCSE.2007.55 (Version 3.9.2)
- Seabold, S., & Perktold, J. (2010). statsmodels: Econometric and statistical modeling with Python. Proceedings of the 9th Python in Science Conference, 92–96. https://doi.org/10.25080/Majora-92bf1922-011 (Version 0.15.0)
- Michener, W. K., Allard, S., Budden, A., et al. (2012). Participatory design of DataONE: Enabling cyberinfrastructure for the biological and environmental sciences. Ecological Informatics, 11, 5–15. https://doi.org/10.1016/j.ecoinf.2011.08.007
