#!/usr/bin/env python3
"""Rebuild Table B1 of "Who Burns the Tokens?", Helium's monthly series, from the daily HNT burn and mint events.

  python3 make_table_b1.py            write helium_monthly_series.csv and print the table as the paper prints it
  python3 make_table_b1.py --check    rebuild it in memory, compare it with the committed CSV, and test each value the text quotes

Standard library only. README.md beside this file describes the columns and where they come from.
"""
import collections
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "helium_monthly_series.csv"
NAMES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

months = collections.OrderedDict()
with open(HERE / "helium_daily_events.csv", newline="", encoding="utf-8") as f:
    for d in csv.DictReader(f):
        m = months.setdefault(d["date"][:7], dict(burn=0.0, mint=0.0, value=0.0, credits=0.0, table=0.0, prices=[]))
        burn, price = float(d["hnt_burned"]), float(d["hnt_price_usd"])
        m["burn"] += burn
        m["mint"] += float(d["hnt_minted"])
        m["value"] += burn * price                      # each day's burn at that day's average price
        m["credits"] += float(d["credits_created_usd"])
        m["table"] += float(d["hnt_burned_foundation_table"])
        m["prices"].append(price)
keys = list(months)


def s2r(month, window=1, burned="burn"):
    """HNT burned over HNT minted, summed over the window that ends in this month."""
    end = keys.index(month) + 1
    part = keys[max(0, end - window):end]
    return sum(months[k][burned] for k in part) / sum(months[k]["mint"] for k in part)


def total(name, part):
    return sum(months[k][name] for k in part)


mean = lambda month: sum(months[month]["prices"]) / len(months[month]["prices"])
buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(["month", "hnt_burned", "hnt_minted", "s2r", "hnt_price_usd", "value_burned_usd", "credits_created_usd", "hnt_burned_foundation_table"])
for k, m in months.items():
    w.writerow([k, "%.4f" % m["burn"], "%.4f" % m["mint"], "%.6f" % (m["burn"] / m["mint"]), "%.6f" % mean(k), "%.2f" % m["value"], "%.2f" % m["credits"], "%.4f" % m["table"]])
table = buf.getvalue()

if "--check" in sys.argv:
    q4, q4_before = ["2025-10", "2025-11", "2025-12"], ["2024-10", "2024-11", "2024-12"]
    program = 2.92 / 5.2    # the discretionary program's part of that quarter's Data Credit burns, in million dollars (reference 33 of the paper)
    with open(HERE / "burn_signer_monthly_top5.csv", newline="", encoding="utf-8") as f:
        top = {r["month"]: float(r["top1_share_pct"]) / 100 for r in csv.DictReader(f)}
    r2 = lambda v: round(v, 2)
    tests = [
        ("the committed helium_monthly_series.csv is this table", OUT.read_text(encoding="utf-8") == table),
        ("34 months, May 2023 to February 2026", len(keys) == 34 and keys[0] == "2023-05" and keys[-1] == "2026-02"),
        ("0.013 in May 2023, 1.81 in February 2026 (the highest), 0.004 in December 2024 (the lowest)",
         round(s2r("2023-05"), 3) == .013 and r2(max(map(s2r, keys))) == 1.81 == r2(s2r("2026-02")) and min(keys, key=s2r) == "2024-12" and round(s2r("2024-12"), 3) == .004),
        ("below 0.15 to May 2025", all(s2r(k) < .15 for k in keys[:25])),
        ("June to September 2025: 0.43, 0.07, 0.76, 0.62", [r2(s2r(k)) for k in keys[25:29]] == [.43, .07, .76, .62]),
        ("Table 3a: monthly, 3, 6 and 12 months", [[r2(s2r(k, n)) for n in (1, 3, 6, 12)] for k in keys[29:]] ==
         [[1.48, .95, .40, .19], [.82, .98, .55, .22], [1.6, 1.31, .73, .33], [1.09, 1.17, 1.06, .40], [1.81, 1.49, 1.23, .52]]),
        ("the 3-month window first passes 1.0 in December 2025, the 6-month window in January 2026",
         next(k for k in keys[2:] if s2r(k, 3) > 1) == "2025-12" and next(k for k in keys[5:] if s2r(k, 6) > 1) == "2026-01"),
        ("issuance falls 58% in August 2025", round(100 * (1 - months["2025-08"]["mint"] / months["2025-07"]["mint"])) == 58),
        ("fourth quarter of 2025: $5.5M burned, $22.0M a year", round(total("value", q4) / 1e6, 1) == 5.5 and round(4 * total("value", q4) / 1e6) == 22),
        ("4.0 times the same quarter of 2024", 3.95 <= total("value", q4) / total("value", q4_before) < 4.1),
        ("without the discretionary program: near 0.6 for the quarter, about 1.8 times the year before",
         round(s2r("2025-12", 3) * (1 - program), 1) == .6 and round(total("credits", q4) * (1 - program) / total("credits", q4_before), 1) == 1.8),
        ("September 2025 at a yearly rate: $10M in credits, $12M in HNT burned", round(12 * months["2025-09"]["credits"] / 1e6) == 10 and round(12 * months["2025-09"]["value"] / 1e6) == 12),
        ("without the largest signer of February 2026: about 0.61", r2(s2r("2026-02") * (1 - top["2026-02"])) == .61),
        ("HNT price: $1.14 in February 2026, and 78% lower in December 2025 than a year before", r2(mean("2026-02")) == 1.14 and .765 < 1 - mean("2025-12") / mean("2024-12") < .785),
        ("the Helium Foundation's table agrees within 2% in 19 of the 34 months and gives 0.46 for the twelve months to February 2026",
         sum(abs(m["burn"] / m["table"] - 1) <= .02 for m in months.values()) == 19 and r2(s2r("2026-02", 12, "table")) == .46),
    ]
    for name, ok in tests:
        print("ok  " if ok else "FAIL", name)
    sys.exit(0 if all(ok for _, ok in tests) else 1)

OUT.write_text(table, encoding="utf-8")
kilo = lambda v: "{:,.1f}".format(v / 1000)
print("| Month | HNT burned | HNT minted | S2R | Price, USD | Value burned, USD | Credits created, USD |")
print("|---|---:|---:|---:|---:|---:|---:|")
for k, m in months.items():
    print("| %s %s | %s | %s | %.3f | %.2f | %s | %s |" % (NAMES[int(k[5:]) - 1], k[:4], kilo(m["burn"]), kilo(m["mint"]), m["burn"] / m["mint"], mean(k), kilo(m["value"]), kilo(m["credits"])))
