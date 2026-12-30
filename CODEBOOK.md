# Codebook: B2 Governance Concentration Dataset

**Version:** April 2026 snapshot (52-protocol universe; R2 revision 2026-06-02)
**Paper:** "Governance Concentration Beyond Token Allocation: A Protocol-Address-Corrected Cross-Sectional Audit of 52 DePIN and DeFi Protocols"

### Reproduction scripts (R2 revision)

- `reproduce.py` (repository root): post-exclusion holder HHIs from raw, the powered Model 4 specifications, and the insider-retention de-tautology.
- `b2/paper/analysis_n52_2026-05-29/b2_sector_contrast_reproduce_2026-06-02.py`: the sector-contrast staking-treatment triple (pass-through Cohen's d = 0.65; uniform-exclusion d = 0.75; complete-CEX d = 1.05) reproduced from the committed per-protocol holding-HHI vectors `sector_contrast_hhi_vectors_2026-06-02.csv`.
- `b2/paper/analysis_n52_2026-05-29/b2_strengthen_compute_2026-06-02.py`: the allocation null (r = 0.09, N = 50), TOST equivalence, the launch-design omnibus, the temporal-endpoint null, Model 4 influence diagnostics, and the insider-retention triple.

All three run from in-repo data with no `/tmp` and no external dependency.

**Romano-Wolf family-wise-correction robustness exhibit (v1.0.2, 2026-06-15).** `exhibits/romano_wolf_stepdown.py` applies a step-down Romano-Wolf (Westfall-Young minP) family-wise correction across the four-test bivariate battery (allocation, insider retention, subsidy, sector), each calibrated against its own permutation null with random keys that the tests share (B = 20,000); run from `exhibits/`. `exhibits/romano_wolf_whole_rows.py` gives the same family with one permutation of whole rows per draw (Supplementary File S26, Part 2). It reads `exhibits/romano_wolf_frames/insider_analysis_results_v3.csv` (the N = 39 insider-retention cohort; the retention member correlates `insider_count_frac` against this frame's `full_hhi`) and `exhibits/price_performance_audit/b2_price_performance_dataset.csv` (the 52-protocol frame supplying the allocation, the N = 23 Livepeer-inclusive subsidy subsample, and the sector members), and writes `exhibits/romano_wolf_results.json` (acceptance gate ALL_PASS; byte-identical on re-run). The discoveries survive at FWER 0.05 (retention and sector Romano-Wolf p = 0.018; subsidy p = 0.034; allocation null unaffected at p = 0.54); no discovery flips across its threshold under the correction.

**Sector-member variant B (v1.0.3, 2026-07-01).** `exhibits/romano_wolf_stepdown_sector_mw.py` re-runs the same family-wise correction with the sector member set to the paper's headline balanced DePIN-versus-DeFi Mann-Whitney on the pass-through HHI (Cohen's d = 0.65, p = 0.028, N = 15 and 15; reads `../b2/paper/analysis_n52_2026-05-29/sector_contrast_hhi_vectors_2026-06-02.csv`), and writes `exhibits/romano_wolf_results_sector_mw.json`. It imports the variant-A core so the two cannot drift. Under variant B the sector contrast sits just above the family-wise threshold (Romano-Wolf p approximately 0.05; HALT-2 flags it as crossing 0.05 under correction, by design), insider retention carries the correction cleanly (p = 0.019), and the Livepeer-inclusive subsidy is at the boundary (p = 0.049). Variant A (the omnibus Kruskal-Wallis above) and variant B together support the of-record reading: insider retention survives a joint four-test family-wise correction under either sector specification; the sector contrast is a marginal, specification-dependent medium effect.

---

## regression_data_april2026.csv
**Location:** `data/processed/regression_data_april2026.csv`
**Rows:** 52 (one per protocol)
**Unit of observation:** Protocol × token × April 2026 snapshot

| Column | Type | Description | Source |
|--------|------|-------------|--------|
| protocol | str | Protocol full name (e.g., "Aave", "Helium") | Manual |
| token | str | Governance token ticker (e.g., "AAVE", "HNT") | Manual |
| category | str | Sector: DePIN / DeFi / L1_L2_Infra | Manual |
| chain | str | Primary blockchain for holder data | Manual |
| measurement_type | str | governance_token (46 rows) or holder (WLFI, ENA, PUMP, JTO, BONK, KMNO, which stay out of the balanced sector contrast) | Derived |
| hhi | float | Post-exclusion HHI (top-1000 holders, rescaled to total supply) | Computed |
| gini | float | Post-exclusion Gini coefficient (corrected: `−query_gini − 1/n`) | Computed |
| top1_pct | float | Post-exclusion top-1 holder share, in percent (0 to 100) | Computed |
| top5_pct | float | Post-exclusion top-5 holder share, in percent (0 to 100) | Computed |
| top10_pct | float | Post-exclusion top-10 holder share, in percent (0 to 100) | Computed |
| n_holders | int | Number of holders indexed in the snapshot | Dune/Helius |
| total_balance_top1000 | float | Sum of top-1000 holder balances (raw token units) | Dune/Helius |
| source | str | Data source identifier | Derived |
| query_id | str | Dune query ID used for this token (if applicable) | Dune |
| notes | str | Methodological notes (e.g., veCRV caveat, chain selection) | Manual |
| team_pct | float | Team allocation at genesis (0–100) | Project docs / Tokenomist |
| investor_pct | float | Investor allocation at genesis (0–100) | Project docs / Tokenomist |
| community_pct | float | Community/ecosystem allocation (0–100) | Project docs / Tokenomist |
| treasury_pct | float | Foundation/treasury allocation (0–100) | Project docs / Tokenomist |
| other_pct | float | Other allocation (0–100) | Project docs / Tokenomist |
| insider_pct | float | team_pct + investor_pct (total insider allocation) | Derived |
| revenue_annual_usd | float | Annualized protocol revenue (trailing 30d × 12, USD) | Token Terminal |
| revenue_source | str | Revenue data source identifier. It is "missing" or empty although a revenue stands beside it for DIMO (300,000), WXM (50,000), RENDER (2,700,000), ALGO (6,072), and DOT (95,381): no source of these five is on record. If each is wrong by any factor up to ten, the p-value of the DePIN coefficient of Model 4 stays between 0.08 and 0.10 on the corrected data | Derived |
| fdv_usd | float | Fully diluted valuation (USD) | CoinGecko |
| market_cap_usd | float | Market capitalization (USD) | CoinGecko |
| incentives_annual_usd | float | Annualized token emissions (trailing 30d × 12, USD) | Token Terminal |
| subsidy_ratio | float | incentives_annual_usd / revenue_annual_usd. The paper uses it where it is positive (17 protocols). `revenue_source` names the source of each row: not all are Token Terminal. Two stored values are not the quotient: HYPE has 0.001, a placeholder (no incentives on record, revenue 780 million), and HONEY has 5.46, the on-chain ratio (its dollar columns give 5.37). WLFI and FXS have 0, although their revenue is 0 as well | Computed, with the exceptions named |
| treasury_usd | float | Treasury AUM (USD); NaN for DePIN protocols | DeepDAO / project docs |
| active_devices | int | Active hardware devices (DePIN only); NaN otherwise | DePINScan |
| maturity_years | float | Years since token launch (as of April 2026) | Manual |
| log_revenue | float | natural logarithm of revenue_annual_usd where it is positive; empty where it is zero or missing | Derived |
| log_fdv | float | log(fdv_usd) | Derived |
| log_treasury | float | natural logarithm of treasury_usd where it is positive; empty where it is zero or missing | Derived |
| log_incentives | float | natural logarithm of incentives_annual_usd where it is positive; empty where it is zero or missing | Derived |
| regression_ready | bool | True if all required covariates are non-null | Derived |
| subsidy_ratio_onchain | float | emissions_onchain_usd / revenue_onchain_usd (HYPE has the placeholder 0.001 here, too). The paper uses it where subsidy_ratio is empty or zero (DIMO, LPT, HNT, GEOD, RENDER, MOR) | Computed |
| revenue_onchain_usd | float | On-chain revenue (Dune / Token Terminal verified), annualized. It counts every payment, whoever pays. For DIMO 98.7 percent of the 510,045 came from three wallets tied to the project; others paid 7,368 (read in December 2026). For HNT and GEOD a few accounts burn for the customers, and what these paid is not on the chain. MOR is the yield on deposited stETH and no payment by a customer. The payers of LPT and RENDER were not identified | Dune / TT |
| emissions_onchain_usd | float | On-chain token emissions (USD), annualized | Dune / TT |
| revenue_source_onchain | str | Source for onchain revenue (dune_onchain / token_terminal / etc.) | Derived |

> **The revenue term of Model 4** is built in `reproduce.py` and is no column here: log10(revenue_annual_usd / fdv_usd + 0.0000001), with market_cap_usd
> where fdv_usd is empty. A revenue of zero gives -7. Six rows of this dataset have a revenue of zero: GRASS, ANYONE, and TAO, for which none is on record;
> WLFI, whose income does not go to the token; and LPT and FXS, whose revenue the corrected version fills in (838,701 and 917,221 US dollars).
> A row without a record is not a row without revenue. The corrected version gives its result without these rows, too.

> **The subsidy ratio of the paper (N = 23)** is `subsidy_ratio` where it is positive, and
> `subsidy_ratio_onchain` where the first is empty or zero and the second is positive
> (Supplementary File S8; `analysis/05_09_regressions.py`). It gives r = 0.62 with the HHI, and 0.07
> without Livepeer. `subsidy_ratio_onchain` alone gives 0.55 and -0.05.

---

## governance_concentration_april2026.csv
**Location:** `data/processed/governance_concentration_april2026.csv`
**Rows:** 40 (one per protocol)

Contains concentration metrics only (HHI, Gini, Top-N), without financial and
allocation covariates. Same columns as the concentration portion of
`regression_data_april2026.csv`: protocol, token, category, chain,
measurement_type, hhi, gini, top1_pct, top5_pct, top10_pct, n_holders,
total_balance_top1000, source, query_id, notes.

---

## exclusions_log.csv
**Location:** `data/processed/exclusions_log.csv`
**Rows:** 231 (one per token and excluded address)

| Column | Type | Description |
|--------|------|-------------|
| token | str | Token ticker |
| address | str | Excluded address (0x... for EVM; base58 for Solana) |
| identity | str | Identified entity (e.g., "Aave: Safety Module", "Binance Hot Wallet") |
| exclusion_reason | str | Category: treasury / staking_contract / cex / bridge / vesting_lock / team_multisig |
| chain | str | Blockchain |
| hhi_before | float | HHI before excluding this address (cumulative from top) |
| hhi_after | float | HHI after excluding this address |
| source | str | Evidence source: CONFIRMED_DOCS / CONFIRMED_PATTERN / HIGH_ALLOCATION_MATH / tier2_blockscout / tier1_eoa |

**Coverage:** 231 exclusions on 44 protocols, 207 different addresses (counted on December 29, 2026).
The other two exclusion files are named in `analysis/holder_hhi.py`.
`data/processed/exclusion_crossvalidation.csv` holds a cross-check of April 2026 (12 rows).

---

## insider_classification.csv
**Location:** `data/processed/insider_classification.csv`
**Rows:** 380 (10 top-holders × 38 tokens). This is the list of April 2026 for coding by hand; 10 rows have a
class. The classification of record is `b2_nansen_insider_classification_v4_TRACED_2026-05-30.csv` in
`b2/paper/analysis_n52_2026-05-29/nansen_reclass_2026-05-29/` (350 rows, 35 protocols).
Its folder `safe_signers_2026-12-29/` holds the signers of every Safe among the ten largest holders and of the
projects' own Safes, read from the chains at May 29, 2026, 03:00 UTC (`safe_signers.json`), the program that read them
and draws the verdicts (`safe_signers.py`, with `--check` offline), and the insiders of ten by protocol that follow
(`insider_retention_vector_by_signers_2026-12-29.csv`). S22 has the rule. Seven protocols differ from the vector of
May 30, 2026.

| Column | Type | Description |
|--------|------|-------------|
| token | str | Token ticker |
| chain | str | Blockchain |
| address | str | Holder address |
| balance | float | Token balance at April 2026 snapshot |
| share | float | Share of the balance of the whole saved list (0 to 1), not of the balance after exclusions |
| post_exclusion_rank | int | Rank among non-excluded holders (1 = largest) |
| tier1_label | str | Label from Tier 1 (Blockscout tags / well-known labels) |
| tier2_label | str | Label from Tier 2 (secondary cross-reference) |
| tier3_label | str | Label from Tier 3 (manual EOA heuristics) |
| final_classification | str | insider / exchange / contract / dao_treasury / unknown |
| classification_source | str | tier1_blockscout / tier2_blockscout / tier1_eoa / manual |
| confidence | str | high / medium / low |
| vesting_status | str | locked / unlocked / unknown |
| notes | str | Free-text notes on classification rationale |

**Three-tier methodology:**
- Tier 1: Known smart contract addresses (staking pools, bridges, exchanges); labeled via Blockscout and Etherscan tags
- Tier 2: Cross-reference with Nansen whale labels and protocol GitHub documentation
- Tier 3: EOA heuristics — dormant addresses, round-number balances, allocation-math matching

---

## delegation_adjusted_hhi.csv
**Location:** `data/processed/delegation_adjusted_hhi.csv`
**Rows:** 8 protocols with both on-chain token HHI and voting power HHI

| Column | Type | Description |
|--------|------|-------------|
| protocol | str | Protocol name |
| symbol | str | Token ticker |
| raw_hhi | float | Token holding HHI (post-exclusion) |
| delegated_hhi | float | Voting power HHI (from Tally / Snapshot) |
| hhi_change_pct | float | (delegated_hhi − raw_hhi) / raw_hhi × 100 |
| raw_gini | float | Token holding Gini |
| delegated_gini | float | Voting power Gini |
| raw_nakamoto | int | Nakamoto coefficient (holding) |
| delegated_nakamoto | int | Nakamoto coefficient (voting power) |
| n_delegates | int | Number of active delegates |
| top1_delegate_share | float | Top-1 delegate share of total votes |
| source | str | tally_onchain / snapshot_offchain |

---

## holder_lists/
**Location:** `data/raw/holder_lists/`
**Naming convention:** `TOKEN_holders.csv` (processed exports) or `TOKEN_helius_raw.csv` (raw Helius API)

### TOKEN_holders.csv (standard format — Dune, Filfox, POKTscan exports)
| Column | Type | Description |
|--------|------|-------------|
| address | str | Holder address |
| balance | float | Token balance (raw token units, not USD) |
| rank | int | Rank by balance (1 = largest) |
| share | float | Share of total indexed supply (0–1) |
| token | str | Token ticker |

### TOKEN_helius_raw.csv (Helius DAS API format)
| Column | Type | Description |
|--------|------|-------------|
| owner | str | Solana wallet address |
| balance | float | Token balance (raw lamports — divide by 10^decimals) |

**Special files:**
- `HYPE_holders.csv` — sourced from Hypurrscan (Hyperliquid-native block explorer)
- `DRIFT_helius_raw.csv`, `GRASS_helius_raw.csv`, `META_helius_raw.csv`, `W_helius_raw.csv` — raw Helius DAS API responses
- `BAL_holders.csv` — raw BAL token (NOT veBAL). Paper notes veBAL caveat.
- `BAL_raw_holders.csv` — unfiltered Dune export before address deduplication
- `total_supply_corrections.json` — manual supply overrides where Dune's indexed supply deviates from on-chain circulating supply by >5%

**HONEY note:** No holder list file saved locally. HHI computed from Dune's
`solana_utils.latest_balances` top-100; result in `outputs/honey_requery_result.json`.

---

## outputs/regression_results.json
**Location:** `outputs/regression_results.json`

JSON object with the regression statistics of the April 2026 40-protocol frame, a dated record superseded by S0. Key fields:

| Field | Value | Description |
|-------|-------|-------------|
| n_concentration | 40 | Total protocols in concentration universe |
| n_total | 40 | Total protocols |
| n_subsidy | ~20 | Protocols with onchain subsidy data |
| sector_mw_p | 0.031 | DePIN vs DeFi Mann-Whitney p-value |
| sector_cohens_d | 1.00 | DePIN vs DeFi effect size |
| insider_pearson_r | 0.19 | Allocation vs HHI Pearson r |
| insider_pearson_p | 0.25 | Allocation vs HHI p-value |
| insider_n | 37 | N for allocation regression |
| cross_pearson_r | 0.58 | Subsidy vs HHI cross-sector Pearson r |
| cross_pearson_p | 0.007 | Subsidy vs HHI p-value |
| hhi_gini_r | 0.54 | HHI-Gini robustness correlation |
| _timestamp | "2026-04-01" | Computation date |

Produced by `analysis/05_09_regressions.py`.

---

## scoring_sheet.csv
**Location:** `data/processed/scoring_sheet.csv`
**Rows:** 112 (14 protocols × 8 normative lenses)
**Unit of observation:** Protocol × lens

Primary research data. Contains the scored normative judgments used in the paper's
institutional design framework (Part I). **Not derivable from any other file.**

| Column | Type | Description |
|--------|------|-------------|
| protocol_id | str | Protocol identifier (snake_case, matches protocol_codebook.csv) |
| lens_id | str | Normative lens identifier (see scoring_rubric.csv for definitions) |
| score | int | Score 0–3 (0=absent, 1=minimal, 2=partial, 3=exemplary) |
| evidence_link | str | URL to primary evidence used for scoring |
| scorer_initials | str | Scorer identifier (ZZ = Zach Zukowski) |
| date | date | Date of scoring (YYYY-MM-DD) |
| notes | str | Rationale and evidence summary |

**Protocols scored (14 DePIN protocols):** anyone, cudis, dimo, filecoin, geodnet,
grass, helium, hivemapper, iotex, livepeer, render, uprock, wayru, weatherxm

**Lenses (8):**
| lens_id | Tradition | What it measures |
|---------|-----------|-----------------|
| kantian_publicity | Kant | Transparency and public justification of governance rules |
| rawlsian_fairness | Rawls | Floor-raising mechanisms for disadvantaged participants |
| pettit_contestation | Pettit | Formal mechanisms to challenge and appeal decisions |
| ostrom_polycentricity | Ostrom | Nested, polycentric governance structure |
| hayek_knowledge | Hayek | Price signals and distributed knowledge mechanisms |
| nussbaum_capability | Nussbaum | Participant capability development and support |
| floridi_integrity | Floridi | Information-flow governance and data integrity |
| appiah_cosmopolitan | Appiah | Cross-cultural accessibility and participation |

See `paper/supplements/scoring_rubric.csv` for full 0–3 anchors per lens.

---

## protocol_codebook.csv
**Location:** `data/processed/protocol_codebook.csv`
**Rows:** 14 (DePIN protocols only)

Comprehensive protocol metadata with 50+ columns covering emission mechanics,
governance structure, DePIN-specific hardware/verification parameters, and
S2R data sources. Superset of `regression_data_april2026.csv` for DePIN protocols —
includes fields not in the regression dataset (hardware_cost_usd, coverage_verification_method,
s2r_period, operator_type, etc.).

Key column groups:
- **Identity:** protocol_id, name, chain, category, subcategory, launch_date, token_ticker
- **Emission design:** emission_model, max_supply, inflation_rate_annual_pct, decay_rule, halving_schedule
- **Token allocation:** team_allocation_pct, investor_allocation_pct, community_allocation_pct, treasury_allocation_pct
- **Governance structure:** governance_type, on_chain_voting, delegation_enabled, proposal_threshold, quorum_pct, timelock_hours
- **Concentration metrics:** holding_hhi, holding_gini, top_1_share, top_5_share, top_10_share
- **DePIN-specific:** operator_type, deployment_unit, hardware_cost_usd, coverage_verification_method, reward_basis, geodata_required, location_verification_method
- **S2R fields:** s2r_burns_only, s2r_burns_plus_locks, s2r_period, s2r_data_source

---

## b3/helium_monthly_series/ (B3 version 21)

Helium's S2R from HNT burn and mint events by calendar month. The columns are described in the README of that folder. It replaces `helium_s2r_cleaned.csv` as the paper's series; the older file stays as the record of versions up to 19.

---

## helium_s2r_cleaned.csv / geodnet_monthly_burns.csv / geodnet_monthly_emissions.csv
**Location:** `data/raw/`

Time series data for DePIN protocol economic analyses.

### helium_s2r_cleaned.csv (34 rows, monthly, May 2023–Feb 2026)
| Column | Description |
|--------|-------------|
| period | Month end date (UTC) |
| hnt_burned | HNT burned as Data Credits that month |
| hnt_issued | HNT issued (staking rewards) that month |
| s2r_burns_only | Simple S2R = hnt_burned / hnt_issued |
| migration_excluded | True if Solana migration artifacts excluded |
| s2r_clean | Cleaned S2R (migration artifacts removed) |
| s2r_3m_rolling | 3-month rolling median of s2r_clean |
| spike_flag | True if > 2× trailing median (spike detection) |
| s2r_median_5m | 5-month rolling median |

### geodnet_monthly_burns.csv (21 rows, monthly, Sep 2024 to May 2026)
Construct-correct GEODNET Foundation buy-and-burn (Polygon dead address; Dune 7541498 v2). Re-sourced in v1.6.0 from the prior Solana SPL burn series (which measured Wormhole NTT bridge outflow, not the buy-and-burn); the old burn_tx_count and unique_signers columns are retired.
| Column | Description |
|--------|-------------|
| month | Month start date (YYYY-MM-DD) |
| geod_burned | GEOD tokens burned via the Foundation buy-and-burn to the Polygon dead address |
| burn_flow | Provenance tag (polygon_buy_and_burn_to_dead_0xdEaD) |

### geodnet_net_issuance.csv (18 rows, monthly, Sep 2024 to Feb 2026)
The B3 S2R denominator: net miner issuance (Console net-flow methodology, Dune 7542071). S2R = geodnet_monthly_burns.geod_burned / geodnet_net_issuance.geod_net_issuance. Feb 2026: 1,305,000 / 5,948,674 = 0.219. Note: this is NOT geodnet_monthly_emissions.geod_emitted (that is the Solana SPL gross mint).
| Column | Description |
|--------|-------------|
| month | Month (YYYY-MM) |
| geod_net_issuance | Net GEOD issued to miners (gross outbound minus inbound cross-wallet funding) |
| methodology | Provenance tag (console_net_flow_dune_7542071) |

### geodnet_monthly_emissions.csv (19 rows, monthly, Sep 2024–present)
| Column | Description |
|--------|-------------|
| month | Month start date (YYYY-MM format) |
| mint_tx_count | Number of mint transactions |
| geod_emitted | GEOD tokens emitted |

---

## Gini Correction Note

The Dune ERC-20 concentration query ranks holders from largest to smallest
(rank = 1 for the largest holder). Standard Gini requires ascending order
(poorest first). The sign is therefore reversed, requiring an end-correction:

```
corrected_gini = -raw_gini - (1 / n_holders)
```

This correction is applied in `analysis/01_compute_hhi.py`. HHI values are
order-invariant and unaffected.
