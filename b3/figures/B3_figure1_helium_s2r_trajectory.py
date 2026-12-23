#!/usr/bin/env python3
"""Figure 1 of "Who Burns the Tokens?": Helium's monthly Subsidy-to-Revenue ratio (burns only), May 2023 to February 2026.

Reads ../helium_monthly_series/helium_monthly_series.csv (HNT burn and mint events by calendar month). The labeled months are
two large burns (June 2025), the fall in issuance (August), the deployment of HIP-147 (September) and the first month above
1.0 (October).

Run: python3 B3_figure1_helium_s2r_trajectory.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SERIES = HERE.parent / "helium_monthly_series" / "helium_monthly_series.csv"
OUT = HERE / "B3_figure1_helium_s2r_trajectory.png"

rows = list(csv.DictReader(open(SERIES)))
months = [r["month"] for r in rows]
s2r = [float(r["hnt_burned"]) / float(r["hnt_minted"]) for r in rows]
x = list(range(len(months)))

# The series must be the 34 months that end at 1.81 in February 2026.
assert len(rows) == 34 and months[-1] == "2026-02" and abs(s2r[-1] - 1.8124) < 1e-4, f"unexpected series: {months[-1]}={s2r[-1]}"

def idx(m):
    return months.index(m)

i_trans = idx("2025-06")   # transitional onset (first sustained move into 0.1 to 1.0)
i_net = idx("2025-10")     # net-deflationary first monthly crossing of 1.0 (1.48)

RED = "#D94A4A"
fig, ax = plt.subplots(figsize=(7.4, 4.0))

# Regime bands
ax.axvspan(-0.5, i_trans - 0.5, color="#4C72B0", alpha=0.07)
ax.axvspan(i_trans - 0.5, i_net - 0.5, color="#DD8452", alpha=0.10)
ax.axvspan(i_net - 0.5, len(months) - 0.5, color="#55A868", alpha=0.12)
ax.text((i_trans - 0.5) / 2, 2.13, "Subsidy-dependent", ha="center", color="#4C72B0", style="italic", fontsize=9)
ax.text((i_trans + i_net - 1) / 2, 2.05, "Transi-\ntional", ha="center", color="#C26A2E", style="italic", fontsize=8, linespacing=1.0)
ax.text((i_net - 0.5 + len(months) - 0.5) / 2, 2.05, "Mostly above\nparity", ha="center", color="#3E7D53", style="italic", fontsize=8, linespacing=1.0)

# Fiscal-parity line
ax.axhline(1.0, ls="--", color="#888888", lw=1.0, gid="ref.parity")
ax.text(0.3, 1.04, "Fiscal parity (S2R = 1.0)", color="#555555", fontsize=8.5, gid="note.parity")

# Series
ax.fill_between(x, s2r, 0, color=RED, alpha=0.15)
ax.plot(x, s2r, color=RED, lw=1.6, marker="o", ms=3.5, mec="white", mew=0.6, gid="series.s2r")

# Event annotations: each arrow ends on the month it names
def event(key, month, text, tx, ty, ha):
    i = idx(month)
    ax.annotate(text, xy=(i, s2r[i]), xytext=(tx, ty), fontsize=7.6, color="#333333", ha=ha, va="center",
                gid=f"callout.{key}.s2r", linespacing=1.05,
                arrowprops=dict(arrowstyle="-", color="#777777", lw=0.7, shrinkA=1.5, shrinkB=1.5))

event("june", "2025-06", "Jun 2025: two burns\nof about 0.3M HNT", idx("2025-06") - 3.2, 0.50, "right")
event("halving", "2025-08", "Aug 2025: issuance falls 58%", idx("2025-06") - 1.6, 0.80, "right")
event("parity", "2025-10", "Oct 2025: first month\nabove 1.0", idx("2025-10") - 3.4, 1.57, "right")
event("hip147", "2025-09", "Sep 2025:\nHIP-147\ndeployed", idx("2025-10") + 1.9, 0.27, "center")
ax.text(0.1, 0.27, "Series starts after the April 2023 move to Solana", fontsize=7.6, color="#333333")

# Axes
xt = [i for i in x if i % 3 == 0]
mlabel = {"01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr", "05": "May", "06": "Jun",
          "07": "Jul", "08": "Aug", "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec"}
ax.set_xticks(xt)
ax.set_xticklabels([f"{mlabel[months[i][5:]]} {months[i][:4]}" for i in xt], rotation=0, fontsize=8)
ax.set_ylabel("Subsidy-to-Revenue Ratio (burns only)", fontsize=9.5)
ax.set_ylim(-0.05, 2.25)
ax.set_xlim(-0.7, len(months) - 0.3)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=8)

fig.tight_layout()
fig.savefig(OUT, dpi=300, bbox_inches="tight")
print(f"WROTE {OUT}")
