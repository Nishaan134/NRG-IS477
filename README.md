# Electricity Prices, Household Income, and Residential Electric Heating in U.S. States, 2010–2024

## Contributors

- **Nishaan Chavla**: data integration lead (cleaning, integration, post-integration quality assessment, Snakemake workflow, metadata, licenses, releases)
- **Noah Eischen**: data acquisition lead (acquisition scripts, SHA-256 integrity checks, pre-integration quality assessment, data profile)
- **Noah Cha-Price**: data analysis lead (research questions, analysis and figures, findings, data dictionary)

Each member's work is visible in the [commit history](https://github.com/Nishaan134/NRG-IS477/commits/main): work was done on
role branches (`noah-e/acquisition`, `nishaan/integration`, `interim-project-report`) and merged into `main`, and each
member committed their own sections of this report.

## Summary

> TODO(Noah Cha-Price): Summary

## Data profile

> TODO(Noah Eischen): Data profile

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

**Accuracy.** Raw values are in plausible ranges: prices 7.87–43.03 cents/kWh, income $43,250–$118,700 and electric
share 4.2%–92.7%, with no case of electric-heated units exceeding total units. Year-over-year changes above 25% (3
price and 6 share state-years, e.g. Maine, Hawaii and Vermont in 2021) were flagged for review. Most coincide with
known events (the 2022 New England price spike) or with the switch to and from the 2020 5-year estimate, and none
is impossible, so all were kept. Two independent cross-checks support accuracy: the re-acquired ACS counts match the original file for all 750
state-years, and the EIA API matches the archived browser export for all 749 state-years from 2010–2024 that both
contain. After integration, every value is identical to its cleaned source (0 differences), the share recomputes from
its counts, and every real price recomputes from the price index.

**Completeness.** FRED (800/800) and ACS (750/750) are complete. EIA has 799 of 800 state-years: the API returns no
price for **Alaska 2016**, although the archived export has 20.30 cents/kWh. ACS margins of error are present for every
estimate, and the 2025 price index is built from 11 of 12 months. The integrated table has all 750 state-years with no
missing values, and [`results/quality/unmatched_rows.csv`](results/quality/unmatched_rows.csv) shows that the only
source rows left out are the 100 EIA and FRED rows for 2025, which fall outside the study window.

**Timeliness.** EIA and FRED run through 2025 and ACS through 2024, so the study window is 2010–2024. The most recent
year is the least stable: EIA revised 39 states' 2025 prices between our October export and the November API pull
because the October values were preliminary, and FRED's dollar base year moves forward with each Census release. Both
issues are outside our window or handled by deflating to the same base year, but they mean results must be tied to
the acquisition date (November 16, 2026), which the checksums record.

**Consistency.** The sources represent the same entities differently: EIA and FRED use two-letter codes (FRED only
inside series ids) and ACS uses full names; EIA is long, FRED is wide; EIA prices are nominal while income is real.
EIA and ACS include geographies FRED lacks (DC, Puerto Rico, regional aggregates). The 2020 ACS value is a 5-year
estimate and so is not strictly comparable with the other years; those rows are kept but flagged in `estimate_type`,
and the analysis repeats its main models without them. Income also comes from a different survey (CPS ASEC) than the
housing counts (ACS), so the two are linked by state and year, not by respondent.

**Why integration is feasible and was successful.** All differences above are differences in representation that can
be resolved deterministically, and all three sources share the `(state, year)` key over 2010–2024. After integration,
all 17 checks in the post-integration report pass: 750 unique state-years, all 50 states with all 15 years, no lost
in-window rows, values unchanged by the join, consistent state codes and a single dollar base year.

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

> TODO(Noah Cha-Price): Findings

## Future work

> TODO(Noah Cha-Price): Future work

## Challenges

> TODO(Noah Eischen): Challenges (their items)

- **Reconciling sources (Nishaan Chavla).** The three sources used different geographies, identifiers, layouts and
  dollar bases. A single state lookup, one-to-one join validation and an unmatched-row log made the integration
  transparent, and deflating with the same index FRED uses (C-CPI-U, not the CPI-U-RS named in our plan) kept price
  and income comparable.
- **Handling the Alaska gap without hiding it (Nishaan Chavla).** Dropping the row would unbalance the panel, while a
  model-based estimate would be invented data. We filled it from EIA's own archived export only after verifying that
  the export matches the API exactly for every other final year, and we kept the fill flagged in `price_source`.
- **Coordinating parallel work (Nishaan Chavla).** Defining file formats between stages early allowed parallel work,
  but branches drifted (for example, the analysis step's file locations and outputs no longer matched what the
  workflow expected). Running the full workflow on real data before the final merge exposed
  these problems.
- **Making reproduction safe (Nishaan Chavla).** Our first fresh-copy test showed that Snakemake's `--forceall`
  re-ran the acquisition rules and deleted a committed raw file before failing for lack of an API key. We moved
  acquisition behind an explicit `--config acquire=1` switch, so the reproduce command can never overwrite the
  committed raw data, and re-tested until every output regenerated identically.

> TODO(Noah Cha-Price): Challenges (their items)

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

> TODO(Noah Eischen): Reproducing (acquisition)

## References

> TODO(Noah Eischen): References (data references)

**Software**

- Python Software Foundation. (2024). *Python* (Version 3.12.7). https://www.python.org/
- Mölder, F., Jablonski, K. P., Letcher, B., et al. (2021). Sustainable data analysis with Snakemake. *F1000Research,
  10*, 33. https://doi.org/10.12688/f1000research.29032.2 (Snakemake 8.25.5)
- The pandas development team. (2024). *pandas* (Version 2.2.3). Zenodo. https://doi.org/10.5281/zenodo.3509134
- Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*,
  357–362. https://doi.org/10.1038/s41586-020-2649-2
- Reitz, K., et al. *Requests* (Version 2.32.3). https://requests.readthedocs.io/
> TODO(Noah Cha-Price): References (software)
