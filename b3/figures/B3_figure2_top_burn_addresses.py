#!/usr/bin/env python3
"""Figure 2 of "Who Burns the Tokens?": Helium's top burn-signing addresses by HNT burned, May 2023 to February 2026.

Reads the saved result of Dune query 6953229 (run July 16, 2026), in this folder. Ranks 1 to 5 are drawn one by one, and all
other signers form one bar. Shares are of HNT burned, by signing address. A signer is a payer, not always the customer.

Run: python3 B3_figure2_top_burn_addresses.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = str(HERE / "B3_figure2_top_burn_addresses.png")
SOURCE_JSON = str(HERE / "dune_6953229_top10_burn_signers_2026-07-16.json")

RED = "#D94A4A"
GOLD = "#D9A441"
GRAY = "#8C8C8C"

# The index sums every signer's squared share, so this top-10 file cannot give it. It is the same query's full result (0.2702).
BURN_SIGNER_HHI = 0.27

SIGNER_TAGS = {
    "Bi5JuJDjan77e6bDB7bENdi3RHEZUGru2AGRTT6ERo8g": "Bi5JuJD…",
    "tasky4vvRkVDT1vqsf37wb2auJ9aMyD4MaokZz94ZQ8": "tasky4vv…",
}
ORDINALS = ["top", "2nd", "3rd", "4th", "5th"]

try:
    with open(SOURCE_JSON) as f:
        payload = json.load(f)
except FileNotFoundError:
    raise FileNotFoundError(
        f"{SOURCE_JSON} not found. This figure needs the saved result of Dune query 6953229 at that path."
    ) from None
assert "result" in payload and "rows" in payload.get("result", {}), (
    f"{SOURCE_JSON} does not look like a completed Dune query result (expected "
    f"payload['result']['rows']); got top-level keys {list(payload.keys())}. This "
    "usually means that the saved file is an error response, not a completed run of the query."
)
rows = sorted(payload["result"]["rows"], key=lambda r: r["rank"])
assert len(rows) >= 5, (
    f"expected at least 5 signer rows in {SOURCE_JSON}, got {len(rows)}; this "
    "figure's ordinal labels and residual bucket both assume a top-5."
)
rows = rows[:5]

BARS = []
for i, r in enumerate(rows):
    tag = SIGNER_TAGS.get(r["tx_signer"], f"{r['tx_signer'][:8]}…")
    BARS.append((f"{tag}  ({ORDINALS[i]} signer)", r["share_pct"], RED if i < 2 else GOLD))

top5_cumulative = rows[-1]["cumulative_share_pct"]
BARS.append(("All other signers (34-month tail)", 100 - top5_cumulative, GRAY))

top2_cumulative = rows[1]["cumulative_share_pct"]
# The shares behind the figure: 70.1 percent for the top two, as the caption prints, and 89.60 for the top five. A changed
# result file stops the run instead of drawing a different figure.
if not (round(top2_cumulative, 1) == 70.1 and round(top5_cumulative, 2) == 89.60):
    raise SystemExit("Figure 2: top-2 %.2f or top-5 %.2f is not 70.1 and 89.60" % (top2_cumulative, top5_cumulative))

fig, ax = plt.subplots(figsize=(7.6, 4.8))

labels = [b[0] for b in BARS]
shares = [b[1] for b in BARS]
colors = [b[2] for b in BARS]
y_pos = range(len(BARS))

ax.barh(list(y_pos), shares, color=colors, edgecolor="white", height=0.64)
for i, share in enumerate(shares):
    ax.text(share + 1.0, i, f"{share:.1f}%", va="center", fontsize=10, fontweight="bold", color="#333333")

ax.set_yticks(list(y_pos))
ax.set_yticklabels(labels, fontsize=10.5)
ax.invert_yaxis()
ax.set_xlabel("Cumulative share of HNT burned, May 2023 to Feb 2026 (%)", fontsize=10)
ax.set_xlim(0, 52)
ax.set_title('Helium "Who Burns?": Top Burn-Signing Addresses by HNT Burned', fontsize=11.5, fontweight="bold", loc="right")

# Top-2 share and HHI, as in the caption
ax.axvline(0, color="#CCCCCC", lw=0.8)
ax.text(
    0.98, 0.04,
    f"Top-2 = {top2_cumulative:.1f}% of cumulative burns\nBurn-signer HHI = {BURN_SIGNER_HHI:.2f}",
    transform=ax.transAxes, ha="right", va="bottom", fontsize=9.5, color="#333333",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="#F7F0E8", edgecolor="#D9A441", linewidth=0.8),
)

for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="x", color="#E5E5E5", lw=0.6)
ax.set_axisbelow(True)

fig.text(
    0.01, -0.02,
    "Source: Dune Analytics (query 6953229, run July 16, 2026). Ranks 1 to 5 are shown individually; all other signers\n"
    "over the 34 months form one residual bar. Shares are of HNT burned, by signing address.",
    fontsize=8, style="italic", color="#555555", ha="left",
)

fig.tight_layout(rect=[0, 0.06, 1, 1])
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"WROTE {OUT}")
