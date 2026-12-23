# Grass: the holder list behind the paper's index

Up to release v1.0.7, `data/raw/holder_lists/GRASS_holders.csv` in this repository was not Grass's holder list. It belonged to another Solana token, the GME memecoin (mint `8wXtPeU6557ETkp9WHFY1n1EcU6NxDvbAggHGsMYiHsB`): its 1,000 rows add up to 6,066.7 million tokens, and Grass has a supply of 1,000 million. That list is where an index of 0.035 for Grass came from.

This folder holds the correct one:

- `GRASS_holders_2026-03-31.csv`: the 1,000 largest holders of Grass (mint `Grass7B4RdKfBCjTKgSqnXkqjwiGvQyFbuSCUJr3XXjs`) at the end of March 31, 2026, out of 327,735.
- `GRASS_exclusions_2026-03-31.csv`: the 64 addresses that the paper removes, with their class.
- `GRASS_holders_2026-03-31.sql`: the Dune query. It takes the latest balance of every token account and adds them up by owner.
- `recompute_index.py`: computes the index before and after the exclusions, 0.103 and 0.023. With `--check` it compares them with the paper.
