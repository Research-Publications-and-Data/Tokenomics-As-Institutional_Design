# Analysis Scripts

## Pipeline Overview

The numbered scripts correspond to the analysis pipeline for B2. Run them in order
from the repo root. They work on the committed 52-protocol data, change no committed
table, and steps 01, 04, and 05_09 end with exit code 1 when a result differs from the
committed one.

| Script | What it does | Input | Compared with |
|--------|-------------|-------|--------|
| `holder_hhi.py` | Module: the measures of a protocol from its raw list and the exclusion files. `reproduce.py` uses it too | `data/raw/holder_lists/`, the three exclusion files | |
| `01_compute_hhi.py` | HHI, Gini, Top-N of every protocol from the raw holder lists | the same | HHI in `data/processed/regression_data_april2026.csv` |
| `03_insider_classification.py` | List of each protocol's ten largest kept holders, for coding by hand; writes `outputs/top10_for_coding.csv` | the same | |
| `04_assemble_dataset.py` | The computed columns of the dataset (HHI, top shares, insider share, logarithms, subsidy ratios) from their inputs | `data/processed/regression_data_april2026.csv`, the lists | the stored columns; values that were entered in another way are listed in the program |
| `05_09_regressions.py` | Tests the dataset, then the sector comparison, the allocation null, the subsidy correlation, and HHI against Gini | `data/processed/regression_data_april2026.csv` | `reference_values.json`, section `bivariate` |
| `insider_shares_of_the_kept_balance.py` | The insiders' share of the balance after exclusions, for the original cohort (`--check`) | `insider_classification.csv`, `insider_analysis_results_v3.csv`, the lists | `data/processed/insider_shares_of_the_kept_balance.csv` |
| `10_delegation_analysis.py` | Voting vs holding HHI. Asks Tally and Snapshot, so it is not part of the offline run | live services | |

The programs of April 2026 for 40 protocols stand in release v1.0.7 and before.
Note: Script `02_apply_exclusions.py` is not a standalone script; the exclusions are applied
in `holder_hhi.py`.
Scripts `06_subsidy_regression.py`, `07_tautology_check.py`, `08_leave_one_out.py`,
and `09_robustness_metrics.py` are sections within `05_09_regressions.py`.

## R Replication

Both scripts are kept as a record of April 2026 and do not run from this package: they change to a
folder of the author's computer.

- `full_regression.R`: OLS regressions using base R. It also reads `full_merged_dataset.csv` and
  `governance_participation.csv`, which are not in this package, and it needs fixest, modelsummary, ggplot2, dplyr,
  tidyr, and ggrepel. It prints the plain errors of `lm`; the article prints HC3 errors.
- `oaxaca.R`: Oaxaca-Blinder decomposition of DePIN vs DeFi concentration gap (package oaxaca).

## utils/

Data collection utilities. These were used to build the dataset and are included for
transparency. They are NOT needed to reproduce the paper statistics from the processed
data files.

| Script | Description |
|--------|-------------|
| `run_dune_queries.py` | Submit and monitor Dune queries (requires `DUNE_API_KEY`) |
| `fetch_dune_results.py` | Download Dune execution results to `data/raw/holder_lists/` |
| `update_holder_lists.py` | Update holder lists for a new snapshot date |
| `refresh_market_data.py` | Refresh CoinGecko market data |
| `tokenterminal_collect.py` | Collect Token Terminal revenue/emissions data |
| `defillama_fallback.py` | DefiLlama fallback for missing Token Terminal data |
| `filfox_richlist.py` | Scrape Filecoin rich list from Filfox |
| `poktscan_richlist.py` | Scrape POKT balance data from POKTscan |
| `collect_fil_pokt.py` | Orchestrate FIL + POKT collection |
| `merge_multichain.py` | Merge multi-chain holder data (RENDER: ETH + SOL) |
| `build_fdv_supplement.py` | Build FDV supplement table |
| `generate_figure3.py` | Generate Figure 3 (governance HHI distribution) |

## Requirements

```
pandas>=2.0
scipy>=1.11
numpy>=1.24
matplotlib>=3.7
requests>=2.28
python-docx>=0.8.11  # only for apply_paper_patches.py utility
```
