# Supplementary File S9: Theil and Atkinson concentration-metric robustness

**Companion to:** B2 paper *Tokenomics as Applied Political Philosophy: Governance Concentration Beyond Token Allocation*, Section 4.6 (robustness) and the metric-choice discussion.

**Question.** Does the cross-protocol rank ordering of governance concentration depend on the choice of concentration measure? The main paper reports the Herfindahl-Hirschman Index (HHI). This supplement recomputes two alternative inequality-and-concentration measures, the Theil index and the Atkinson index (inequality-aversion parameter 0.5), on the same post-exclusion holder distributions, and tests whether the protocol rank ordering is preserved.

---

## Data and method

Every protocol whose holder list is in this package enters once: 50 of the 52 (Algorand's list was not kept, and Hyperliquid's published value comes from a rebuilt ledger). For each, the four measures (HHI, the Theil index, the Atkinson index at inequality-aversion parameter 0.5, and the Gini coefficient) are computed from the same balances: the list after the exclusions behind the published HHI. The program is `analysis/s9_measures_from_one_list.py`, and its values are in `s9_measures_from_one_list.csv`.

**What changed on December 30, 2026.** The first version of this file rested on `theil_atkinson_2026-05-17.csv`, which it called 45 protocols. That table has 45 rows and fewer protocols: Aethir stands in it twice (with 1,000 and with 15 holders), and Render and Maple Finance each stand there with a combined list and with both of its parts. Its lists also date from before the exchange audit of May 31, 2026. The table is kept as a record.

The Theil index is a generalized-entropy inequality measure (sensitive across the full distribution). The Atkinson index encodes explicit inequality aversion. HHI, by contrast, is dominated by top-share squared terms.

---

## Results

Cross-protocol correlation with HHI (N = 50, one row for each protocol):

| Measure vs HHI | Pearson r | Spearman rho |
|---|---:|---:|
| Theil index | 0.81 | 0.92 |
| Atkinson index (0.5) | 0.58 | 0.80 |
| Gini coefficient | 0.49 | 0.79 |

The first version gave 0.77 and 0.78 for the Theil index and 0.41 and 0.64 for the Atkinson index. On the old table with one row for each protocol they are 0.87 and 0.85, and 0.63 and 0.69 (40 rows).

The five largest values are not the same set under every measure:

- By HHI: Livepeer, WeatherXM, Aethir, Helium, Pocket Network.
- By Theil: Livepeer, Helium, IoTeX, WeatherXM, Pocket Network.
- By Atkinson (0.5): Helium, IoTeX, Jupiter, Pocket Network, Livepeer.

Livepeer, Helium, and Pocket Network are among the five under all three. The first version said that the most concentrated protocols are the same set regardless of the measure. That was not so.

These are the lists of the first publication. On the corrected lists of the article's next version the Theil index follows HHI with r = 0.85 and rho = 0.89 (47 rows).

---

## Interpretation

The Theil index tracks HHI strongly on both bases. The Atkinson index, which weights the lower tail of the distribution more heavily, tracks it less tightly on the linear basis. The measures weight the holder distribution differently, so each carries some information of its own. A correlation of ranks is no proof that a test on HHI gives the same result on another measure: in the article's corrected data the association of launch allocation is significant on the Gini coefficient and not on HHI. Inequality metrics do not substitute for direct concentration measurement.

---

## Voting-power Gini (within-axis robustness)

The HHI-Gini divergence documented above for holdings also appears, more sharply, on the voting-power axis. The table reports the voting-power Gini alongside the voting HHI for the protocols with sufficient governance data. Snapshot rows count every off-chain Snapshot voter over a twelve-month window, each with the largest voting power that he or she used (the column `n_sampled_top100` of the file is the count behind another measure, the power index); tally rows are on-chain top-1,000 delegates by delegated voting weight. Raw values are in `data/raw/voting_hhi.csv`.

| Protocol | Source | Voting HHI | Voting Gini | N voters/delegates |
|---|---|---:|---:|---:|
| UNI  | Snapshot | 0.074 | 0.986 | 1,034 |
| COMP | Snapshot | 0.089 | 0.851 | 138 |
| LDO  | Snapshot | 0.050 | 0.940 | 333 |
| DIMO | Snapshot | 0.228 | 0.595 | 10 |
| WXM  | Snapshot | 0.556 | 0.939 | 73 |
| ARB  | Snapshot | 0.037 | 0.996 | 7,252 |
| AAVE | Tally    | 0.062 | 0.921 | 1,000 |
| COMP | Tally    | 0.109 | 0.980 | 1,000 |
| UNI  | Tally    | 0.027 | 0.956 | 1,000 |
| ARB  | Tally    | 0.034 | 0.948 | 1,000 |
| OP   | Tally    | 0.033 | 0.928 | 1,000 |
| ENS  | Tally    | 0.023 | 0.876 | 1,000 |
| GMX  | Tally    | 0.056 | 0.883 | 1,000 |

Voting-power Gini is near-maximal (median 0.94; only the ten-voter DIMO sample falls below 0.85) and is not significantly correlated with voting HHI (Pearson r = -0.21, p = 0.49; Spearman rho = -0.15, p = 0.63; the 13 rows above), in contrast to the moderate holding-side HHI-Gini coupling (r = 0.52). A protocol can carry a low, dispersed voting HHI alongside a near-maximal Gini: ENS delegate voting HHI is 0.022 against a Gini of 0.876.

This near-maximal-and-decoupled pattern is expected by construction rather than a substantive finding. Two mechanisms pin the voting Gini high: token-weighted voting power is heavy-tailed, and the sample carries a long thin tail of one-vote participants that the Lorenz curve registers as near-maximal inequality while HHI (top-share squared) registers a non-dominated top. The voting Gini is therefore reported only as a within-axis robustness descriptor, not as a measure comparable across the holding and voting axes: the snapshot voters (all of the window), the tally delegates (top-1,000), and the holding Gini's post-exclusion holders (top-1,000) are three different populations at two different depths, and the depth sensitivity is real (the GMX top-100-versus-top-1,000 voting-HHI crossover in Section 4.5.1.1). The practical implication confirms the main-paper stance on a second axis: HHI, not an inequality coefficient, must be the primary voting-concentration measure, and the substitution failure is more severe for voting power than for holdings.

The voting metrics are regenerated by `analysis/b2_voting_hhi_refresh.py` (Snapshot, fixed twelve-month window) and `analysis/b2_tally_refresh.py` (Tally top-1,000 delegates); both compute HHI and Gini over the same share vector via the corrected positive-convention Gini formula.

---

## Cross-references

- Main paper Section 4.6 (robustness) and the concentration-metric discussion (HHI-Theil and HHI-Gini correlations).
- The post-exclusion holder distributions and the Section 3.8 exclusion methodology (the address-by-address exclusions log, `data/processed/exclusions_log.csv`).
