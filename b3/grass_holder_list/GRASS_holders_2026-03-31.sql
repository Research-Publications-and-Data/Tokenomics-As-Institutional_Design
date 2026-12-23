-- GRASS: owner balances as of end of day 2026-03-31; latest row per token account, positive, summed by owner
WITH latest AS (
  SELECT address, token_balance_owner, token_balance, row_number() OVER (PARTITION BY address ORDER BY day DESC) AS rn
  FROM solana_utils.daily_balances
  WHERE token_mint_address = 'Grass7B4RdKfBCjTKgSqnXkqjwiGvQyFbuSCUJr3XXjs' AND day <= TIMESTAMP '2026-03-31 00:00:00 UTC' AND month >= DATE '2024-08-01' AND month <= DATE '2026-03-31'
), o AS (
  SELECT token_balance_owner AS owner, sum(token_balance) AS balance, count(*) AS accounts FROM latest WHERE rn = 1 AND token_balance > 0 GROUP BY 1
), r AS (
  SELECT owner, balance, row_number() OVER (ORDER BY balance DESC, owner) AS rnk, count(*) OVER () AS owners, sum(balance) OVER () AS total FROM o
)
SELECT max(owners) AS owners, max(total) AS total, array_join(array_agg(owner || ':' || CAST(balance AS varchar) ORDER BY rnk), ';') AS top FROM r WHERE rnk <= 1500
