#!/usr/bin/env python3
"""Figure 4 of "Who Burns the Tokens?": what burn and fee records show, against the Subsidy-to-Revenue ratio (S2R).

The HHI of paying addresses can be computed only where a record names many payers: Helium (burn signers, 0.27) and Livepeer
(fee payers, 0.31). Livepeer's fees are not burned, so its S2R is zero by construction. GEODNET (Foundation buy-and-burn) and
Hivemapper (one relayer signs about 96% of burns) stand in the shaded lane, placed by S2R only. DIMO is not plotted: its
null-address flow is almost entirely bridge transfers (../dimo_burn_classification/).

Run: python3 B3_figure4_regime_matrix.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent

plt.rcParams.update({
    "font.family": "serif", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
})
fig, ax = plt.subplots(figsize=(7.3, 5.12))

# The lane at left: the record names a treasury or a relayer
LANE_HI = 0.055
ax.axvspan(-0.02, LANE_HI, color="#eef0f2", zorder=0)
ax.axvspan(LANE_HI, 0.46, color="#fbf7ef", zorder=0)
ax.axhline(1.0, color="#888888", linestyle="--", linewidth=0.9, zorder=1)
ax.text(0.115, 1.04, "S2R = 1.0 (fiscal parity)", fontsize=7.5, style="italic", color="#666666")

ax.text(0.0175, 2.10, "Record names\na treasury\nor a relayer", color="#666666",
        fontsize=7.5, style="italic", ha="center")
ax.text(0.29, 2.24, "Record names many payers", color="#666666",
        fontsize=7.5, style="italic", ha="center")

blue, orange, grey = "#1f77b4", "#c64600", "#8a8a8a"

# Markers in the lane, placed by S2R only (their x has no meaning)
ax.scatter([0.030], [0.219], s=110, facecolors="none", edgecolors=blue, linewidths=1.6, zorder=5)  # GEODNET
ax.scatter([0.040], [0.183], s=120, color=grey, marker="x", zorder=5)                               # Hivemapper (S2R 0.183)

# Records that name many payers
ax.scatter([0.27], [1.81], s=130, color=orange, marker="D", zorder=5)                               # Helium (direct-burn)
ax.scatter([0.31], [0.0], s=120, color=orange, marker="s", zorder=5)                                # Livepeer (direct-fee; S2R ~0)

def label(x, y, tx, ty, text, edge):
    ax.annotate(text, xy=(x, y), xytext=(tx, ty), fontsize=7,
                bbox=dict(boxstyle="round,pad=0.32", facecolor="white", edgecolor=edge, linewidth=0.8),
                arrowprops=dict(arrowstyle="-", color="#555555", linewidth=0.6))

label(0.030, 0.219, 0.072, 1.25, "GEODNET\n(Foundation buy-and-burn;\nsigner is the treasury)", blue)
label(0.040, 0.183, 0.090, 0.62, "Hivemapper\n(single credit-purchase relayer;\nsigner is the relayer)", grey)
label(0.27, 1.81, 0.300, 1.33, "Helium\n(credit buyers burn HNT;\nHHI 0.27 over 34 months,\nS2R of February 2026)", orange)
label(0.31, 0.0, 0.330, 0.60, "Livepeer\n(fees paid in ETH; HHI 0.31;\nS2R is zero by construction)", orange)

handles = [
    Line2D([0], [0], marker="D", color="w", markerfacecolor=orange, markersize=8,
           label="Many burn signers"),
    Line2D([0], [0], marker="s", color="w", markerfacecolor=orange, markersize=8,
           label="Many fee payers"),
    Line2D([0], [0], marker="o", color="w", markerfacecolor="none", markeredgecolor=blue,
           markersize=9, label="Foundation buy-and-burn"),
    Line2D([0], [0], marker="x", color="w", markeredgecolor=grey, markerfacecolor=grey,
           markersize=9, label="Single-relayer burn"),
]
ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.26, 0.02),
          fontsize=7, framealpha=0.95)

ax.set_xlim(-0.02, 0.46)
ax.set_ylim(-0.25, 2.45)
ax.set_xlabel("HHI of paying addresses", fontsize=9)
ax.set_xticks([0.1, 0.2, 0.3, 0.4])
ax.set_ylabel("S2R (burns / emissions)", fontsize=9)
ax.tick_params(labelsize=8)

fig.text(
    0.5, 0.012,
    "The HHI of payers can be computed only where the burn or fee record names many of them. A payer need not be the customer.\n"
    "GEODNET and Hivemapper are placed by S2R only: their burn signers are a treasury and a relayer.\n"
    "DIMO is not plotted: its null-address flow is almost entirely bridge transfers.",
    ha="center", fontsize=6, style="italic", color="#666666",
)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(HERE / "B3_figure4_regime_matrix.png", dpi=160)
print("WROTE", HERE / "B3_figure4_regime_matrix.png")
