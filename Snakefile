# End-to-end workflow: acquisition -> integrity check -> pre-integration quality ->
# cleaning -> integration -> post-integration quality -> analysis.
#
# Reproduce all results from the committed raw data (no API keys needed):
#     snakemake --cores 1 --forceall
#
# Re-download the raw data first (needs EIA_API_KEY and CENSUS_API_KEY):
#     snakemake --cores 1 --config acquire=1 --forcerun acquire_eia acquire_fred acquire_acs acquire_cpi
#
# The acquisition rules only exist when `acquire=1` is set. Otherwise the committed files in data/raw/
# are treated as source inputs, so no command (including --forceall) can delete or overwrite them.

RAW = {
    "eia": "data/raw/eia_residential_price.csv",
    "fred": "data/raw/fred_median_household_income.csv",
    "acs": "data/raw/acs_b25040.csv",
    "cpi": "data/raw/cpi.csv",
}
LEGACY_EIA = "data/raw/legacy/EIA_Average_retail_price_of_electricity.csv"
CHECKSUM_REPORT = "results/quality/checksum_report.txt"
ANALYSIS = expand("results/analysis/{f}", f=[
    "summary.md", "rq1_yearly_summary.csv", "rq1_state_summary.csv", "rq1_between_vs_within_sd.csv",
    "rq2_cross_section_by_year.csv", "rq3_models.csv", "share_relative_moe_by_state.csv",
])
FIGURES = expand("results/figures/{f}.png", f=[
    "rq1_trends", "rq2_cross_section", "rq2_correlation_by_year", "rq3_changes",
])


rule all:
    input:
        CHECKSUM_REPORT,
        "results/quality/pre_integration.md",
        "results/quality/post_integration.md",
        ANALYSIS,
        FIGURES,


# ---------------------------------------------------------------- acquisition (Noah Eischen)
if config.get("acquire", False):
    rule acquire_eia:
        output: RAW["eia"]
        shell: "python scripts/acquire_eia.py"

    rule acquire_fred:
        output: RAW["fred"]
        shell: "python scripts/acquire_fred.py"

    rule acquire_acs:
        output: RAW["acs"]
        shell: "python scripts/acquire_acs.py"

    rule acquire_cpi:
        output: RAW["cpi"]
        shell: "python scripts/acquire_cpi.py"

rule verify_checksums:
    input:
        raw=list(RAW.values()),
        sums="checksums.sha256",
        script="scripts/verify_checksums.py",
    output: CHECKSUM_REPORT
    shell: "python scripts/verify_checksums.py"

rule profile_raw:
    input:
        raw=list(RAW.values()),
        verified=CHECKSUM_REPORT,
        script="scripts/profile_raw.py",
    output: "results/quality/pre_integration.md"
    shell: "python scripts/profile_raw.py"


# ---------------------------------------------------------------- cleaning (Nishaan Chavla)
rule clean:
    wildcard_constraints: source="eia|fred|acs|cpi"
    input:
        raw=lambda wc: [RAW[wc.source]] + ([LEGACY_EIA] if wc.source == "eia" else []),
        verified=CHECKSUM_REPORT,
        script="scripts/clean_{source}.py",
        lookup="scripts/state_codes.py",
    output: "data/interim/{source}_clean.csv"
    shell: "python scripts/clean_{wildcards.source}.py"


# ---------------------------------------------------------------- integration (Nishaan Chavla)
rule integrate:
    input:
        expand("data/interim/{source}_clean.csv", source=["eia", "fred", "acs", "cpi"]),
        script="scripts/integrate.py",
    output:
        merged="data/processed/merged_state_year.csv",
        unmatched="results/quality/unmatched_rows.csv",
    shell: "python scripts/integrate.py"

rule profile_integrated:
    input:
        rules.integrate.output,
        script="scripts/profile_integrated.py",
        lookup="scripts/state_codes.py",
    output: "results/quality/post_integration.md"
    shell: "python scripts/profile_integrated.py"


# ---------------------------------------------------------------- analysis (Noah Cha-Price)
rule analyze:
    input:
        merged="data/processed/merged_state_year.csv",
        quality_ok="results/quality/post_integration.md",
        script="scripts/analyze.py",
    output: ANALYSIS
    shell: "python scripts/analyze.py"

rule plot_figures:
    input:
        merged="data/processed/merged_state_year.csv",
        quality_ok="results/quality/post_integration.md",
        script="scripts/plot_figures.py",
        helpers="scripts/analyze.py",
    output: FIGURES
    shell: "python scripts/plot_figures.py"
