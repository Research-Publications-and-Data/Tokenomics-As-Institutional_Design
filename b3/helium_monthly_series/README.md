# Helium's monthly series on one basis: Table B1 of "Who Burns the Tokens?" (B3)

Table B1 of B3 (the version of December 22, 2026) prints Helium's Subsidy-to-Revenue ratio (S2R, HNT burned over HNT minted) for 34 calendar months, May 2023 to February 2026. This folder holds the daily events behind it and the script that sums them.

## Run it

```bash
python3 make_table_b1.py            # writes helium_monthly_series.csv and prints Table B1
python3 make_table_b1.py --check    # recomputes it and tests each value the paper's text quotes
```

Python's standard library is enough. Figure 1 (`../figures/B3_figure1_helium_s2r_trajectory.py`) draws `helium_monthly_series.csv`.

## Files

| File | What it is |
|---|---|
| `helium_daily_events.csv` | one row a day, May 1, 2023 to February 28, 2026 |
| `helium_monthly_series.csv` | the 34 months, computed from it |
| `burn_signer_monthly_top5.csv` | the largest and the five largest burn signers' share of each month's HNT burned, October 2025 to February 2026 |
| `make_table_b1.py` | builds the monthly file, prints the table, runs the checks |

Columns of `helium_daily_events.csv`:

| Column | Description |
|---|---|
| `date` | the day (UTC) |
| `hnt_burned` | HNT burned: every burn event of the HNT token on Solana (Dune, `tokens_solana.transfers`, mint address `hntyVP6YFm1Hg25TN9WGLqM12b8TQmcknKrdu1oxWux`) |
| `hnt_minted` | HNT minted: every mint event of the same token |
| `hnt_price_usd` | the day's average HNT price |
| `credits_created_usd` | value of the Data Credits created that day, from the Helium Foundation's table on Dune |
| `hnt_burned_foundation_table` | HNT burned as that table records it, for comparison |

## Why it differs from earlier versions

Up to version 19 the paper used `data/raw/helium_s2r_cleaned.csv`. That file sums weeks that start on a Monday and assigns each week to its Monday's month, and its last month comes from the Foundation's table instead of from events. It gives a peak of 1.84 and 0.51 over twelve months. This series uses events by calendar month throughout and gives 1.81 and 0.52. No finding changes sign: four of the last five months are above 1.0 on both. The older file stays in the package as the record of those versions.

A burn signer is an address that pays. It is not always the customer: a Helium governance proposal of June 2026 (HIP-149) describes recent burns as mostly the company behind the network creating the credits that pay for carrier traffic.
