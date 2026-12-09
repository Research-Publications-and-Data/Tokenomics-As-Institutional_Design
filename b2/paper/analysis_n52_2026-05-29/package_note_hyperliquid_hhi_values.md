# Package note: the Hyperliquid (HYPE) holding HHI

This note ships with the release that regenerates the HYPE row of `sector_contrast_hhi_vectors_2026-06-02.csv`. It
gives every value of Hyperliquid's holding HHI that the article and this package carry, and what each sector-contrast
test returns with each.

## The values

| Where | Holding HHI | Holders |
|---|---|---|
| Article, Table 3, row "Hyperliquid HYPE DeFi" | 0.0066 | 763 |
| Article, Sections 4.2 and 4.4 and the Table 4 caption | 0.007 (0.0066 rounded) | |
| This package before this release, `sector_contrast_hhi_vectors_2026-06-02.csv`, columns `hhi_passthrough` and `hhi_uniform_exclusion` | 0.004555 | |
| Same file, column `hhi_inflated_completecex` | 0.004526 | |
| The regression dataset behind Table 6 | 0.005158 | 1,000 |
| Rebuilt, 2026-04-01 close, the article's five-address exclusion | 0.005282 (0.0053) | 958 |

The article's 0.0066 comes from the Hyperliquid native ledger under the article's five-address exclusion. Two gaps in
the data behind it were found after publication. The ledger endpoint returned truncated answers for 19 of the 1,000
holders, and with complete ledgers the same method gives 0.0063, still over 763 holders. Spot purchases, TWAP orders
among them, and staking rewards were not counted. With both counted, and staked HYPE counted as held as the article's
method has it, the value at the 2026-04-01 close is 0.005282 over 958 holders. Hypurrscan's dated holder snapshots
allow a separate measurement only at closes they serve in full. At 2026-05-01, the nearest, that measurement gives
0.0055, as the rebuilt panel does there.

The 0.004526 matches, to six places, the row of a retired aggregator (Hypurrscan) that the native ledger replaced. No
separate uniform-exclusion or complete-CEX value was ever derived for HYPE (`b2/paper/supplements/hhi_inflation_factors_2026-05-19.csv`
records none), so this release writes the one rebuilt value in all three columns.

## What this release changes

`b2/paper/analysis_n52_2026-05-29/sector_contrast_hhi_vectors_2026-06-02.csv`: the HYPE row is 0.005282 in all three
columns. The sector-contrast battery (`b2_sector_contrast_reproduce_2026-06-02.py`), Figure 9 and the balanced-30
robustness procedure (`b2_balanced30_robustness_2026-05-31.py`) over the earlier and the regenerated row:

| Figure | As published | Earlier row | Regenerated row |
|---|---|---|---|
| Pass-through (headline): Mann-Whitney p, Cohen's d | 0.028, 0.65 | 0.0279, 0.654 | 0.0279, 0.653 |
| Uniform exclusion (robustness): Mann-Whitney p (U) | 0.018 (U = 174) | 0.0181 (U = 170) | 0.0202 (U = 169) |
| Uniform exclusion: Cohen's d | 0.75 | 0.749 | 0.748 |
| Uniform exclusion: leave-one-out p range | 0.006 to 0.031 | 0.0056 to 0.0307 | 0.0056 to 0.0343 |
| Uniform exclusion: label-permutation p | 0.009 | 0.0091 balanced-30, 0.0095 script | 0.0091 balanced-30, 0.0096 script |
| Uniform exclusion: bootstrap 95% interval on the mean difference, HHI points | [0.010, 0.081] | [0.010, 0.081] balanced-30 | [0.010, 0.081] balanced-30 |
| Uniform exclusion: bootstrap 95% interval on d | [0.40, 1.52] | [0.40, 1.52] balanced-30, [0.40, 1.49] script, [0.40, 1.50] Figure 9 | [0.40, 1.52] balanced-30, [0.40, 1.48] script, [0.40, 1.50] Figure 9 |
| Complete-CEX (inflated): Mann-Whitney p, Cohen's d | 0.011, 1.05 | 0.0114, 1.049 | 0.0114, 1.048 |

Figure 9 (`b2/paper/figures/fig9_loo_forest`, the article's leave-one-out forest plot) is redrawn from the regenerated
file, and 28 of its 30 per-fold p labels change in the third decimal. Section 4 of
`b2/paper/supplements/S0_canonical_statistics_ledger.md`, the docstring of the reproduction script, three lines of
`README.md` and the summary `reproduce.py` prints state the regenerated values, and
`b2/paper/analysis_n52_2026-05-29/reproduce_results_2026-05-29.json` holds them as `reproduce.py` writes them.

The family-wise correction's variant B (`exhibits/romano_wolf_stepdown_sector_mw.py`) also reads this file. Over the
regenerated row every one of its p-values is unchanged to four decimals (sector member: permutation p 0.026,
Romano-Wolf p 0.0513), because Hyperliquid's rank among the 30 pass-through values does not change. Only the sector
member's reported Cohen's d moves, from 0.6541 to 0.653, and `exhibits/romano_wolf_results_sector_mw.json` now
carries it, so the file still matches a re-run byte for byte. Variant A, Figure 3 and Figure 4's boxes read the
regression dataset, which this release does not change.

One printed figure differs from the package under either row. U = 174 is the complete-CEX treatment's U, printed
beside the uniform treatment's p. The label-permutation p 0.009 and the two bootstrap intervals, [0.010, 0.081] HHI
points on the mean difference and [0.40, 1.52] on Cohen's d, are what the balanced-30 robustness procedure
(`b2_balanced30_robustness_2026-05-31.py`: numpy's legacy generator seeded 42, 100,000 label shuffles, then 10,000
resamples) prints when its `hh()` reads the uniform-exclusion column of `sector_contrast_hhi_vectors_2026-06-02.csv`
instead of the regression dataset's `hhi` column. It prints the same three over the regenerated row, so none of them
changes. The reproduction script and Figure 9's code draw their own resamples with numpy's default generator, so they
print slightly different values (the table above), as they did before this release.

No conclusion in the article depends on which Hyperliquid value is used. Hyperliquid ranks lowest in its sector under
every value, so the headline rank test does not move, and the robustness check stays significant on every test.
