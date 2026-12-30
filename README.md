# Governance Concentration Beyond Token Allocation: Replication Materials

**Paper:** "Governance Concentration Beyond Token Allocation: A Protocol-Address-Corrected Cross-Sectional Audit of 52 DePIN and DeFi Protocols"

**Author:** Zach Zukowski, Tokenization Systems

**Contact:** zach@tokenization.systems | ORCID: [0009-0006-3642-2450](https://orcid.org/0009-0006-3642-2450)

**Status:** Under review at *Frontiers in Blockchain*, Blockchain Economics section (R2 revision submitted May 2026)

**SSRN:** [https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6599278](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6599278)

---

## Which version of the paper this package computes

**The numbers below are those of the first publication: Frontiers in Blockchain 9:1853465, August 5, 2026, one row for each of 52 protocols.** `reproduce.py` and the tests check them. The author found errors in that version's holder lists, insider shares, and voting data in December 2026. A corrected version has 53 rows (Render on each of its two chains), and some of its conclusions differ. Its data, exclusions, treatment vectors, and expected values will come in a release of their own after v1.0.7, beside the ones here.

| Result | First publication (this package) | Corrected version (data to follow) |
|---|---|---|
| Sector contrast, headline treatment | d = 0.65, p = 0.028: significant | not significant |
| Sector contrast, uniform exclusion | d = 0.75, p = 0.020: significant | not significant |
| Insider presence and HHI | significant | not significant |
| Subsidy and HHI, with Livepeer | r = 0.62, p = 0.002: significant | not significant (Livepeer's treasury had been taken for a staking pool, and DIMO's revenue was almost all the project paying itself) |
| Launch allocation and HHI | not significant | not significant |
| Voting above holding concentration | 13 of 18 protocols | 15 of 18 |
| The quarterly panel (S7, S23) | reported | withdrawn |

A program that ends with "every value of the reference file comes back" says that the first publication's numbers follow from the first publication's data. It does not say that these data were right.

## Summary (first publication)

A 52-protocol cross-section documents that initial token allocation design does not predict post-distribution governance concentration (insider allocation Pearson r = 0.09, p = 0.55, N = 50). Protocols with generous community distributions exhibit concentration patterns similar to those with heavy insider allocations.

**Supporting findings:**

- **Sector contrast.** DePIN protocols are more concentrated than DeFi protocols, a directionally robust, medium effect (Cohen's d positive across every protocol-controlled-address exclusion specification and all thirty leave-one-out folds). Under the headline voter-inclusive staking pass-through treatment the contrast is medium and rank-significant (Cohen's d = 0.65, Mann-Whitney p = 0.028), with marginal mean-based significance (label-permutation p approximately 0.08) that is the heavy-tail signature of a single concentrated DeFi-side vote-escrow bloc; a uniform staking-aggregation exclusion gives a comparable effect significant on every test (Cohen's d = 0.75, Mann-Whitney p = 0.020, permutation p = 0.009; the article as published prints p = 0.018), while an earlier inconsistent-treatment specification (Cohen's d = 1.05) is reported as inflated rather than as the headline. The powered multivariate model keeps the DePIN coefficient positive and significant (+0.73, p = 0.011, N = 50, `reproduce.py`). On the 44 rows of governance tokens the committed data give +0.98 (p = 0.003), and +0.89 (p = 0.013) under the uniform exclusion; the article as published prints +0.87 (p = 0.02) for these 44.
- **Insider retention.** Protocols with more insider wallets in their top-holder sets exhibit higher concentration among non-insider holders (Spearman rho = 0.54, p = 0.001, N = 34), indicating insider-heavy protocols develop concentrated governance ecosystems, not merely concentrated insider positions.
- **Subsidy disconnect.** The subsidy ratio (Token Terminal's, and the on-chain one where that is empty or zero) correlates with concentration in levels (r = 0.62, p = 0.002, N = 23) but entirely through Livepeer (88.5x subsidy); excluding Livepeer, the correlation collapses to a null (r = 0.07, p = 0.76, N = 22). DIMO's revenue in this dataset (510,045 US dollars, ratio 5.04) is almost all the project paying itself. With payments from outside the project alone (7,368 dollars) its ratio is 349, and r falls to 0.08 (p = 0.71) with Livepeer in the sample (`b2_subsidy_n35_reproduce_2026-06-02.py` prints it).
- **Delegation amplification.** Voting-power HHI exceeds holding HHI by factors of 2.4x to 25.9x across thirteen of eighteen protocols sampled (mean approximately 6.9x, median 4.5x), with five structural exceptions showing dispersion (ENS 0.48x, GMX 0.87x, HNT 0.26x to 0.39x, JUP 0.12x, and LPT 0.27x), reflecting mature delegate programs where holders systematically delegate to broad community-delegate sets. Three vote-escrowed protocols (Curve, Balancer, Frax) form a distinct class showing extreme amplification (18x, 21x, and 11.4x respectively) under ve-token lock-duration weighting.
- **Inequality versus concentration.** Token inequality is severe in every protocol (Gini 0.65 to 0.98) while governance concentration varies across two orders of magnitude (HHI 0.005 to 0.199); the moderate correlation between them (Pearson r = 0.51, N = 48, printed as 0.52 in the article) indicates inequality metrics cannot substitute for direct concentration measurement.

**Methodology contribution.** The exclusion methodology applies 231 logged address exclusions on 44 protocols (207 different addresses; 11 recur across protocols, among them the Binance 8 hot wallet on six; counted in `data/processed/exclusions_log.csv` on December 29, 2026; the article as published counts 133 on 38) controlled by protocols themselves (staking contracts, exchange custodians, vesting locks, and treasuries) that appear on holder lists but cannot vote. The HHI of a saved raw list is 3.2 times the HHI after exclusions at the median and 42 times at most (Hyperliquid, whose HHI after exclusions is the published 0.0052 from a rebuilt ledger; on the saved list alone, before and after the five exclusions, the factor is 47.5; next Render with 21, where Wormhole Token Bridge custody dominated the naive top-1000 holdings) over the 49 lists with an exclusion (`b2/paper/supplements/hhi_factors_from_raw_lists.py`). The article as published prints 2.3 and 18 over 32 protocols, from values of the exclusions log that for seven protocols start from a partly cleaned list (`b2/paper/supplements/hhi_inflation_factors_2026-05-19.md`). Prior studies computing token HHI without this correction measured protocol architecture, not governance concentration.

## Companion paper: Who Burns the Tokens? (B3)

**Payment architecture determines what a burn record can show about who pays.** A 34-month analysis of Helium finds a monthly S2R (HNT burned over HNT minted) that rose from 0.013 to a peak of 1.81 in February 2026 and stood above 1.0 in four of the five months from October 2025, with help from a temporary burn program; over twelve months it was 0.52. Burn and fee records name many payers only for Helium (five addresses sign about 90% of burns, burn-signer HHI 0.27) and Livepeer (fee-payer HHI 0.31), and in both the payers are highly concentrated. A payer need not be the customer: a June 2026 governance proposal attributes most recent Helium burns to the company behind the network. In buy-and-burn (GEODNET, S2R 0.219) and single-relayer (Hivemapper) designs a treasury or a relayer stands in the record. DIMO's on-chain burn series is almost entirely bridge transfers (99.987 percent of volume), so B3 reports no DIMO S2R; the classification is in `b3/dimo_burn_classification/`. (Prior revisions reported GEODNET HHI 0.055, a four-to-five-times cross-model comparison and a DIMO S2R of 4.24; all three are retired. See CHANGELOG 1.6.0 and 1.8.0. Versions up to 19 gave Helium's peak as 1.84, on a series of weeks; see `b3/helium_monthly_series/`.)

- Manuscript: `b3/paper/B3_GeoDePIN_Final_v21.pdf` (and `.docx`), frozen at tag `b3-v1.9.0-v21-one-basis`
- Helium's monthly series (Table B1): `b3/helium_monthly_series/`, with `make_table_b1.py --check`
- Grass's holder list and index: `b3/grass_holder_list/`, with `recompute_index.py --check`
- SSRN: [https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6483619](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6483619)

## Repository Structure

```
├── b2/                             # B2 manuscript + supplements
│   └── paper/
│       ├── B2_Governance_Concentration_Frontiers_Submission.docx
│       └── supplements/                    # Supplementary Files S0-S26
├── b3/                             # B3 manuscript + data
│   ├── dimo_burn_classification/   # DIMO null-address transfers, classified (v18)
│   ├── figures/                    # Figures 1 to 4 with their producers
│   ├── helium_monthly_series/      # daily HNT burns and mints, and Table B1 (v20)
│   ├── grass_holder_list/          # Grass's 1,000 largest holders and its index (v20)
│   └── paper/
│       └── B3_GeoDePIN_Final_v21.pdf  # and .docx; v10 and v12 to v18 retained
├── data/
│   ├── processed/                  # Master datasets
│   │   ├── regression_data_april2026.csv    # 52 protocols, 39 variables
│   │   ├── table6_ols_output.json           # three OLS models of April 2026 (N = 38, 36, 35): Table 8 of the first publication, Table 6 of the manuscript
│   │   ├── exclusions_log.csv               # 231 address exclusions on 44 protocols (207 different addresses)
│   │   ├── insider_classification.csv       # April 2026 list for coding by hand (380 rows, 38 protocols)
│   │   ├── insider_shares_of_the_kept_balance.csv  # insiders' share of the balance after exclusions
│   │   └── scoring_sheet.csv                # scores of 14 protocols
│   ├── raw/                        # Source data
│   │   ├── holder_lists/                    # Per-protocol top-1000 holders
│   │   ├── helium_s2r_cleaned.csv           # S2R by weeks, used up to B3 v19
│   │   └── [burn/emission data per protocol]
│   └── dune_queries/               # DuneSQL templates + saved query IDs
├── exhibits/                       # Figures as they were drawn in spring 2026 (their numbers are not those of the article; see "Figures")
│   ├── fig1_conceptual_model.png
│   ├── fig2_framework_architecture.png
│   └── updated/fig3-fig8_*.png              # Data-driven figures
├── analysis/                       # Replication scripts (see analysis/README.md)
│   ├── holder_hhi.py                        # every HHI from its raw list; reproduce.py uses it too
│   ├── [numbered Python pipeline scripts]   # 01, 03, 04, 05_09 run on the committed data, 10 asks live services
│   └── full_regression.R, oaxaca.R          # record of April 2026; an input is missing
├── tests/                          # every check that once passed on wrong data gets wrong data
├── outputs/                        # Computed results (JSON)
└── CODEBOOK.md                     # Variable definitions
```

## Data Sources

| Source | Used for |
|--------|----------|
| Dune Analytics | Token holders, DC burns, governance data |
| Helius DAS API | Solana token holders (5 protocols) |
| Blockscout | Contract verification, exclusion methodology |
| Token Terminal | Revenue, incentives, subsidy ratios |
| Tally / Snapshot | Delegation and voting power |
| Blockworks | GEODNET + Helium financial validation |

## Key Statistics

| Finding | Statistic | Sample |
|---|---|---|
| Allocation null (insider allocation Pearson) | r = 0.09, p = 0.55 (Spearman rho = 0.19, p = 0.18); TOST-equivalent to zero within \|r\| = 0.38 (p = 0.02) | N = 50 |
| DePIN-DeFi sector gap (d-triple) | Pass-through headline Cohen's d = 0.65, Mann-Whitney p = 0.028, 30/30 LOO, permutation approximately 0.08; uniform-exclusion robustness d = 0.75, p = 0.020, permutation 0.009; complete-CEX d = 1.05 (inflated, not the headline) | DePIN = 15, DeFi = 15 |
| Insider retention (non-insider HHI correlation) | Spearman rho = 0.54, p = 0.001 | N = 34 |
| Subsidy correlation (Livepeer-driven) | r = 0.62, p = 0.002 (full) / r = 0.07, p = 0.76 (ex-Livepeer; null) | N = 23 / N = 22 |
| Gini inequality range | 0.65 to 0.98 | N = 50 |
| HHI concentration range | 0.005 to 0.199 | N = 52 |
| Delegation amplification (universal, non-ve-token) | 2.4x to 25.9x; mean approximately 6.9x, median 4.5x | N = 18 (13 amplify; 5 dispersers: ENS 0.48x, GMX 0.87x, HNT 0.26x-0.39x, JUP 0.12x, LPT 0.27x) |
| Helium S2R (companion B3) | 1.81 (Feb 2026); 0.52 over twelve months | 34 calendar months |

## Reproduction

### One-command reproduction of the headline regression results

To regenerate the paper's headline numbers from persisted raw, re-fetched, and documented inputs (no `/tmp` dependency, no live-API calls):

```
python reproduce.py
```

`reproduce.py` (repository root) computes the headline numbers, compares each with `b2/paper/analysis_n52_2026-05-29/reference_values.json`, and ends with exit code 1 when one differs. (`b2_explanatory_model_VERIFIED_NUMBERS_2026-05-29.md` beside that file is the record of how the model values came about.) It regenerates:

1. **Post-exclusion holder-HHI from raw** for every protocol whose holder list is committed, 50 of 52: the raw top-1000 lists in `data/raw/holder_lists/` minus the committed exclusion sets (`analysis/holder_hhi.py`) reproduce the documented HHIs to within 1e-4. Algorand's list was not kept, and Hyperliquid's published value comes from a rebuilt ledger; for these two the script names the file that holds the value. The models and the complete-CEX sector contrast below use the computed HHIs.
2. **Retention-spec powered model (elected primary):** log-HHI ~ sector + insider-retention + revenue-intensity, N = 50, HC3 robust SE. The insider-retention vector takes the first of three files that has a protocol: `nansen_reclass_2026-05-29/insider_retention_vector_v4_traced_2026-05-30.csv` (the classification of record, 35 protocols), `new12_retention_vector_2026-05-29.csv`, and the original-sample retention in `insider_analysis_results_v3.csv`. (`new12_retention_provenance_2026-05-29.json` gives the origin of the second file as of May 29; the exclusions of May 30, `a3_pca_tighten_apply_2026-05-30.py`, then took insiders of World Liberty Financial and Ethena off the lists, from 7 to 3 and from 5 to 2.) The script also runs the model under the package's five other insider vectors. With every Safe among the ten largest holders judged by its signers (`nansen_reclass_2026-05-29/safe_signers_2026-12-29/`, S22) the classification of record gives p = 0.0083 for the sector and 0.38 for the regressor. The covariate-complete sample is N = 50; no protocol drops for a missing insider-retention vector. The DePIN sector coefficient is positive and significant (p = 0.005); the insider-retention regressor itself is not significant (the composition-shift result, so the sector channel carries the contrast).
3. **Maturity-spec powered model (robustness anchor):** log-HHI ~ sector + revenue-intensity + maturity, N = 50, HC3 robust SE.
4. **Insider-retention de-tautology** (original sample, from the committed insider table), reporting both the Spearman rho and the OLS p: the de-tautology (non-insider HHI) Spearman rho = 0.54, N = 34, and the original-sample full-HHI check rho = 0.44, N = 39, both confirming the insider-retention association is more than an arithmetic artifact.
5. **Control null-sweep** and the **sector HHI distribution** plus the DePIN-vs-DeFi contrast. The pass-through and the uniform-exclusion treatment read the committed per-protocol values, because the addresses that they leave out rest on a provider's labels.

CODEBOOK hazards a replicator should know (documented so they are not re-hit):

- **De-tautology column:** use `non_insider_hhi_approx`, NOT `non_insider_hhi_top10`. The `_top10` column in `insider_analysis_results_v3.csv` is buggy for insider-count = 0 rows (it does not equal `full_hhi` though it must, for example BAL, IO, ARB); using it yields a spurious rho near 0.27. The `_approx` column is the one that the article uses.
- **Basis of the insiders' balance share:** (a partial repair: of the 34 protocols of this check 23 are resolved, 12 of them shares of the kept balance, 7 of the whole list, which are replaced, and 4 without an insider; the other 11 are not resolved and keep the stored value; DIMO is left out as in the article, because its stored outcome is empty) for eight protocols (DIMO, ENS, GMX, LPT, MPL_SYRUP, POL, RPL, WXM) `insider_balance_frac` is a share of the whole saved list and not of the balance after exclusions, and `non_insider_hhi_approx` is made from it. `data/processed/insider_shares_of_the_kept_balance.csv` has both on the kept balance. With them the de-tautology is rho = 0.53 (p = 0.001) by count and 0.47 (p = 0.006) by balance; with the stored columns 0.54 (p = 0.001) and 0.33 (p = 0.060).
- **Retention-spec DePIN p:** reproduces at approximately 0.005 (significant) under the evidence-traced insider classification of record, below the earlier pre-audit 0.014 to 0.016 lock. The finding holds in both the retention-spec (DePIN p approximately 0.005) and the maturity-spec (DePIN p approximately 0.011); insider-retention is not significant in either (the composition-shift result).
- **Insider definition (new-12 retention):** matches the original sample (`analysis/03_insider_classification.py`): among post-exclusion top-10 survivors, insider = team / founder / investor (VC/fund) / Investment Recipient / foundation / treasury / attributed multisig / vesting; not insider = CEX / market-maker / staking-pool or vault aggregation / proxy contract / retail whale. This reclassifies survivor labels only; the published HHIs and the PCA-exclusion methodology are unchanged.
- **Covariates** (revenue, FDV, maturity) are sourced documented inputs read as-is; the pipeline does not re-call live APIs, which would not be stable for a replicator.

### Robustness additions (R2 strengthening)

The R2 revision adds a zero-new-data robustness layer, reproducible from committed inputs with no `/tmp` and no live-API dependency:

```
python b2/paper/analysis_n52_2026-05-29/b2_sector_contrast_reproduce_2026-06-02.py
python b2/paper/analysis_n52_2026-05-29/b2_strengthen_compute_2026-06-02.py
```

- **Sector-contrast d-triple** (`b2_sector_contrast_reproduce_2026-06-02.py`, reading `sector_contrast_hhi_vectors_2026-06-02.csv`): the headline voter-inclusive pass-through (Cohen's d = 0.65, Mann-Whitney p = 0.028, 30/30 leave-one-out, mean-based permutation approximately 0.08), the uniform staking-aggregation exclusion robustness check (d = 0.75, p = 0.020; the program prints a permutation p of 0.0096 and a bootstrap interval on d of [0.40, 1.48]; the article's 0.009 and [0.40, 1.52] come from another draw, `b2_balanced30_robustness_2026-05-31.py`), and the inflated complete-CEX treatment (d = 1.05, p = 0.011) all reproduce from the committed per-protocol holding-HHI vectors.
- **Bounded allocation null** (`b2_strengthen_compute_2026-06-02.py`): the allocation null is statistically equivalent to zero within the powered envelope (TOST p = 0.02 within \|r\| = 0.38), and the launch-design block (team, investor, maturity) is jointly uninformative (omnibus F(3,41) = 0.60, p = 0.62, R-squared 4.2 percent).
- **Withdrawn: the temporal endpoint (NE-1).** The program still prints the correlation of launch insider allocation with the 24-month endpoint of the quarterly panel (Pearson r = -0.14, N = 13). It corroborates nothing. The panel (S7, S23) left out tokens that were moved before a token's launch date, and which of its series fall depends on which contracts count as holders.
- **Insider-retention triple:** the de-tautology Spearman rho = 0.54, N = 34 carries a bootstrap 95 percent interval [0.21, 0.80], a permutation p = 0.001, all 34 leave-one-out folds positive, and a sector-partial rank correlation of 0.47 (p = 0.007, with 29 degrees of freedom; 0.005 was printed until December 30, 2026 with 32, which left out the three sector indicators).
- **Model 4 influence:** all 50 leave-one-out refits of the powered specification keep the DePIN coefficient significant (worst-case p = 0.022 in the maturity spec, p = 0.013 in the retention spec), so the sector contrast does not hinge on any single protocol.
- **Retain-CEX robustness:** retaining exchange-deposit wallets in the holding distribution attenuates the contrast toward the margin of conventional significance (Cohen's d approximately 0.62, Mann-Whitney p approximately 0.04 to 0.06), still a medium effect (`b2_s10_ofrecord_recompute_2026-06-01.py --check`).

### Figures

`exhibits/` and `exhibits/updated/` hold the drawings of spring 2026 under their old numbers. `b2/paper/figures/regenerate_b2_figures.py` draws them from typed values and from a snapshot that is not in this package. It stops at the sector plot when that snapshot is missing, and it should: the plot was made for 15 and 15 rows. `b2/paper/figures/gen_sector_3class_n52.py` draws the three-class figure from the committed data. The figures of the corrected version and their programs will come with its data. Two values of the participation figure (Optimism and Aave, 100 voters per proposal) were typed and not measured (`S5_pipeline_specification.md`).

### Voting data

`data/raw/voting_hhi.csv` has the published voting values as summaries: every proposal of a twelve-month window for the Snapshot rows, the 1,000 largest delegates for the Tally rows. The single votes in `snapshot_votes.csv` (at most five proposals for each space) and the 100 delegates in `tally_delegates.csv` belong to an earlier and smaller collection. They give other values and cannot stand in for the summaries: Compound has 114 voters and an HHI of 0.053 there, 138 and 0.089 in the summary.

### Prerequisites

- **Python** (>= 3.10): `pip install pandas scipy numpy matplotlib statsmodels adjustText` (and `requests` for `analysis/10_delegation_analysis.py`)
- **Dune Analytics** account (free tier sufficient)

### Steps

1. **Cross-sectional analysis:** `data/processed/regression_data_april2026.csv` is the analysis-ready dataset (52 protocols, 39 variables).
2. **OLS regression (Table 8 of the first publication, Table 6 of the manuscript):** the output of April 2026 on 38, 36, and 35 rows is in `data/processed/table6_ols_output.json`. The corrected version fits the same models on more rows, and its values are not here. The R scripts of April 2026 (`analysis/full_regression.R`, `analysis/oaxaca.R`) are kept as a record and do not run from this package (`analysis/README.md` says what they lack); the first prints the plain errors of `lm`, while the article prints HC3 errors.
3. **Python pipeline:** `python3 analysis/01_compute_hhi.py`, `03_insider_classification.py`, `04_assemble_dataset.py`, and `05_09_regressions.py`, in this order. Steps 01, 04, and 05_09 compare their results with the committed data and end with exit code 1 on a difference; none of the steps changes a committed table. `10_delegation_analysis.py` asks Tally and Snapshot and is not part of the offline run. All five end with exit code 0 in a clean copy; in release v1.0.7 only step 03 did.
4. **Tests:** `python3 tests/test_checks_refuse_wrong_data.py`.
5. **Dune queries:** Templates in `data/dune_queries/`. See `saved_query_ids.md` for pre-saved query IDs.
6. **Supplementary materials:** S0-S26 in `b2/paper/supplements/`. May 2026 revision additions: `burn_rule_audit_findings.csv`, `burn_rule_audit_summary.csv`, `top10_post_exclusion_all20.csv`, `uni_burn_cascade.csv`, `sample_coverage_table.md`.

### Reproducibility notes

- **Self-contained core.** `reproduce.py` regenerates the headline numbers from data committed in this repository, with no external dependency. No Python program names a folder of a particular computer. The programs that exchange files through `/tmp` are named in the next two points and are kept as a record.
- **Investigation artifacts.** The Polkadot validator-attribution scripts in `data/raw/b2_phase4_minibatch_2026-05-27/expansion_artifacts/` form a chained pipeline that exchanges intermediate outputs through `/tmp`; they are provided as investigation artifacts and are not intended for bare-clone execution. The cited Polkadot concentration values are reproduced by `dot_pca_refined.py`, `dot_cluster_sensitivity.py`, and `b2_n52_merge.py` from committed data, and the share of the validators that can be named by `pw_full_attribution.py`.
- **Programs of May 2026 kept as a record.** These read or write `/tmp` and do not run from a bare clone; their results are committed: `analysis/b2_tally_refresh.py`, `analysis/b2_voting_hhi_refresh.py`, `b2/paper/analysis_n52_2026-05-29/b2_io_helius_repull_2026-05-31.py`, `b2/paper/exhibits/dot_holder_hhi/dot_assethub_top_holders.py`, `b2/paper/exhibits/dot_holder_hhi/dot_cex_cluster_detection.py`, `b2/paper/supplements/phase4_evm_minibatch_2026-05-27.py`, `b2/paper/supplements/phase4_evm_minibatch_v2_audited_2026-05-27.py`, `b2/paper/supplements/power_indices_solana_quorum_variation_2026-05-27.py`, and the programs directly in `data/raw/b2_phase4_minibatch_2026-05-27/`.
- **Archive.** `B2_Replication_Package.zip` is a dated copy. Its README names three commands for its root, but the programs lie in `scripts/reproduction`, and two of them need inputs that the archive does not hold. Use this repository.
- **Exploratory artifact (not cited).** `b2/paper/analysis_n52_2026-05-29/b2_incentive_value_timeseries_2026-05-29.py` is exploratory; its CoinGecko price inputs are not committed and it produces no value cited in the paper or supplements. It is included for transparency only.
- **Optional re-pull.** `b2/paper/supplements/power_indices_solana_quorum_variation_2026-05-27.py` reads a JUP voter snapshot regenerable via the Dune query documented in its header; the cited power-index values are also persisted in `power_indices_n14_full_2026-05-27.csv`, so the re-pull is optional for verification.
- **Polkadot Table 3 top-10 share.** The first publication printed 21.0 percent, a share from an older list (relay chain, July 2025). The list behind its HHI of 0.0052 gives 12.9 percent, which the corrected version prints. The dataset column has 13.00, a share of another total.

## Round 1 revision (May 2026): methodology updates

Four methodological refinements landed in response to Reviewer 1 and Reviewer 2 comments (reviewer responses archived alongside the manuscript):

- **Universal burn-rule exclusion.** Canonical-burn addresses (0x000...000, 0x000...dead, plus chain-specific burn patterns) are now excluded universally from HHI computation. UNI's 0x000...dead address held 102.46M UNI (11.27% of the balance of the 1,000 listed holders) and was the only previously-unexcluded canonical-burn destination in the 20-protocol audit. After also excluding the UNI Timelock (governance treasury, included in the pre-burn-rule baseline), UNI's HHI drops from 0.032 (Timelock-excluded only) to 0.010 (Timelock-and-burn excluded). The recomputed DeFi sector mean drops from 0.043 to 0.041.
- **Holder-list cutoff correction (F1).** Three protocols (MOR, AXL, ZRO) had Dune holder-list queries inadvertently capped at top-100 rather than top-1000. Re-pulling at top-1000 cutoff yields revised values: MOR HHI 0.013 to 0.031, AXL 0.004 to 0.028, ZRO 0.010 to 0.015. Combined with the burn-rule cascade above, this correction fed into the DePIN-vs-DeFi sector contrast; the contrast was subsequently re-characterized under the consistent staking-treatment analysis introduced in the Round 2 cycle and is now reported under the voter-inclusive pass-through headline summarized above (Cohen's d = 0.65, with the uniform staking-aggregation exclusion at Cohen's d = 0.75), superseding the intermediate R1-cycle effect sizes.
- **Top-N reporting consistency.** For five protocols (AAVE, UNI, ARB, GRT, OP) whose top holders included protocol-controlled addresses, the Top-1% and Top-10% columns in Table 4 are now recomputed using the same exclusion methodology as the HHI column. Pre-exclusion vs post-exclusion values for all 20 protocols with protocol-controlled addresses are provided in `b2/paper/supplements/top10_post_exclusion_all20.csv`.
- **Voting-HHI source labels for Compound and Arbitrum.** Table 7 source labels were corrected from Tally to Snapshot. The published numerical values (Compound 0.053, Arbitrum 0.052) were always Snapshot-derived; only the labels were mislabeled. Snapshot was the chosen source because its active-voter pool (n = 114 unique voters for Compound; n = 5,241 for Arbitrum) exceeded Tally's top-100-delegate sampling.
- **stkAAVE pass-through delegation acknowledgment.** AAVE's stkAAVE staking contract is excluded from the holding HHI per the protocol-controlled-address rule, but stakers retain pass-through voting power. A methodological note added at the manuscript's Section 3.4 acknowledges that the reported AAVE holding HHI (0.020) therefore understates effective governance concentration; reconstructing the staker distribution is deferred to follow-up work.

**Note on `outputs/` directory.** Pre-computed regression outputs in `outputs/` reflect pre-revision pipeline state. The post-revision values are reflected in `data/processed/regression_data_april2026.csv` and `data/processed/governance_concentration_april2026.csv` (manual revisions; see notes columns). The current manuscript is authoritative for reported statistics.

## Round 2 revision (May 2026): scope and substantive changes

The R2 cycle responded to Reviewer 1's R2 round (Reviewer 2 endorsed publication after R1). Five substantive changes landed:

- **Universal delegation amplification thesis (Section 3.5; abstract finding 4).** With post-exclusion holding HHIs applied consistently across Table 4 and Table 7, 9 of 10 protocols in the voting-layer subsample amplify holding concentration in their voting layer (range 1.2x to 11.4x; mean 5.3x), with one structural exception (ENS at 0.39x, a mature delegate program where holders systematically delegate to a broad community-delegate set). Replaces the R1 framing where UNI (0.84x) and OP (0.79x) appeared as delegation-mediated dispersion cases. The flip is driven by methodology consistency: applying the canonical exclusion list (including 0x000...000dead for UNI, the regression-dataset post-exclusion baseline for OP) brings Table 7's holding-side denominators in line with Table 4 and the regression CSV. Subsequent R2-cycle audit waves (Lido recompute under universal top-1000 methodology; deep protocol-controlled-address audit, now 133 address exclusions across 38 protocols, codifying a five-class PCA typology) refined Table 7 holdings further, yielding the final range and mean cited above.
- **Manuscript-vs-data drift remediation (Reviewer 1 Issue 1).** Table 7 holding HHIs recomputed under the full R2-cycle audit chain: UNI 0.032 to 0.010; OP 0.042 to 0.009; LDO 0.018 to 0.008 (post-Lido-recompute + post-Bybit/Binance Class 5 exclusion); Compound 0.028 to 0.009; Aave 0.020 to 0.013; DIMO 0.038 to 0.025; ENS 0.135 to 0.071. Aethir holding HHI 0.171 to 0.209 in Table 4 (R2 direct Dune pull, May 2026 top-1000 under the universal ATH Top-N% convention).
- **PCA-symmetric robustness check (Section 3.7).** Applying protocol-controlled-address exclusion symmetrically at the voting layer confirms universal amplification across all 5 Tally-sourced protocols (using post-deep-audit holding HHIs): Compound 5.8x, Aave 3.5x, Uniswap 2.8x, Optimism 3.6x, Arbitrum 4.4x. The Compound number is load-bearing: the top COMP Tally delegate (~21.5% of delegated voting power) is Compound Foundation itself, and excluding it shifts voting HHI from 0.078 to 0.052.
- **Table 4 expansion.** Hivemapper, io.net, and Aethir added as full rows during the R2 cycle; the cross-section subsequently reached its final 52-protocol frame (Table 3), with the HHI-Gini comparable cohort at N = 48.
- **Table 5 N corrections and multiple-comparisons note.** HHI-Gini correlation reconciled to the final post-exclusion comparable cohort (Pearson r = 0.51, N = 48; printed as 0.52); the Token-Terminal-expanded subsidy robustness check uses N = 20. Benjamini-Hochberg FDR correction at q = 0.05 applied to the 14 tests reported in Table 5; three of four significant findings survive.

Three Phase 0 findings surfaced during R2 data collection and are deferred to a follow-up cycle (Compound Foundation as PCA at voting layer; ENS delegation-dispersion at 0.46x ratio; Balancer veBAL extreme amplification at 20.9x ratio).

See `CODEBOOK.md` for variable definitions.

## Citation

```bibtex
@article{zukowski2026governance,
  title={Governance Concentration Beyond Token Allocation: A Protocol-Address-Corrected
         Cross-Sectional Audit of 52 DePIN and DeFi Protocols},
  author={Zukowski, Zach},
  year={2026},
  institution={Tokenization Systems},
  note={Under review at Frontiers in Blockchain (Round 2 revision May 2026)}
}

@article{zukowski2026geodnet,
  title={Who Burns the Tokens? Fiscal Sustainability and Demand
         Concentration in GeoDePIN Networks},
  author={Zukowski, Zach},
  year={2026},
  institution={Tokenization Systems}
}
```

Code: MIT. Data and paper: CC-BY-4.0.

zach@tokenization.systems | ORCID: 0009-0006-3642-2450
