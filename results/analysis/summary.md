# Analysis summary

750 rows, 50 states, 2010-2024. Share is the percent of occupied housing units heated by electricity. All results are associations, not causal effects.

## RQ1: variation

Mean real price: 16.82 cents/kWh in 2010, 17.47 in 2024. Mean share: 31.4% to 37.2%.

| variable | between_state_sd (state means) | within_state_sd (avg over states) |
| --- | --- | --- |
| price | 5.540 | 1.044 |
| income | 12005.815 | 6923.044 |
| share_pct | 20.158 | 2.043 |

## RQ2: within-year (cross-state) relationships

Per-year OLS of share on log price and log income, plus Spearman correlations: `rq2_cross_section_by_year.csv`. Years with price coefficient p<0.05: 7 of 15; income: 10 of 15.

Mean relative margin of error of the share: 0.03.

## RQ3: changes and sensitivity

Effect columns are percentage points of share associated with a 10% higher price (or income). Standard errors are clustered by state.

| model | sample | term | pp_per_10pct | p_value | n |
| --- | --- | --- | --- | --- | --- |
| pooled | all years | log_price | -2.6879 | 0.0116 | 750 |
| pooled | all years | log_income | -2.4992 | 0.0336 | 750 |
| year fixed effects | all years | log_price | -2.3488 | 0.0375 | 750 |
| year fixed effects | all years | log_income | -3.7884 | 0.0136 | 750 |
| state + year fixed effects | all years | log_price | 0.1861 | 0.1509 | 750 |
| state + year fixed effects | all years | log_income | -0.0164 | 0.9096 | 750 |
| first differences + year effects | consecutive years | log_price | 0.1533 | 0.0066 | 700 |
| first differences + year effects | consecutive years | log_income | -0.0802 | 0.2804 | 700 |
| sensitivity: state + year FE | excluding 2020 (5-year ACS) | log_price | 0.2013 | 0.1176 | 700 |
| sensitivity: state + year FE | excluding 2020 (5-year ACS) | log_income | -0.0069 | 0.9637 | 700 |
| sensitivity: state + year FE | 2017 onward (CPS method change) | log_price | 0.5957 | 0.0409 | 400 |
| sensitivity: state + year FE | 2017 onward (CPS method change) | log_income | -0.1080 | 0.5808 | 400 |
| sensitivity: state + year FE | nominal price instead of real | log_price | 0.1858 | 0.1513 | 750 |
| sensitivity: state + year FE | nominal price instead of real | log_income | -0.0164 | 0.9097 | 750 |
| sensitivity: state + year FE | excluding 10 states with noisiest share | log_price | 0.2017 | 0.1435 | 600 |
| sensitivity: state + year FE | excluding 10 states with noisiest share | log_income | -0.2403 | 0.0672 | 600 |

