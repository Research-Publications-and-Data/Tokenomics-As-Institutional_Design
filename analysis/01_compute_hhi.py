"""Step 1: the post-exclusion holding measures of every protocol, from the committed holder lists and exclusion sets.

    python3 analysis/01_compute_hhi.py [--write FILE]

Prints HHI, Gini and the shares of the largest 1, 5 and 10 holders, and compares the HHI with the finished dataset
(data/processed/regression_data_april2026.csv). Ends with exit code 1 when an HHI differs by 1e-4 or more. It changes no
committed table: --write puts the measures into a new file.

The lists, the exclusion sets and the two protocols without a list are described in holder_hhi.py. In the finished dataset
the columns gini and n_holders are from before the exchange audit of May 31, 2026, which renewed the HHI and the top shares
only, so they differ from the ones printed here where that audit left out a wallet. The program of April 2026, for 40 protocols and
with its own list of exclusions, stands in release v1.0.7 and before.
"""
import csv
import sys

import holder_hhi

COLUMNS = ["protocol", "token", "hhi", "gini", "top1_pct", "top5_pct", "top10_pct", "n_holders", "n_listed", "n_excluded", "source"]


def main(argv):
    rows = holder_hhi.all_protocols()
    off = []
    print("%-10s %9s %9s %7s %6s %6s %6s %5s %5s" % ("token", "HHI", "dataset", "Gini", "top1", "top5", "top10", "kept", "out"))
    for t, m in rows.items():
        differs = abs(m["hhi"] - m["published"]) >= 1e-4
        if differs:
            off.append(t)
        tail = "%7.4f %6.2f %6.2f %6.2f %5d %5d" % tuple(m[k] for k in ("gini", "top1_pct", "top5_pct", "top10_pct", "n_holders", "n_excluded")) if m["source"] == "list" else "value from " + m["source"]
        print("%-10s %9.6f %9.6f %s%s" % (t, m["hhi"], m["published"], tail, "   DIFFERS" if differs else ""))
    if "--write" in argv:
        with open(argv[argv.index("--write") + 1], "x", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, COLUMNS, restval="", extrasaction="ignore")
            w.writeheader()
            w.writerows(dict(m, token=t) for t, m in rows.items())
    n = sum(m["source"] == "list" for m in rows.values())
    print("%d protocols, %d of them from a committed list; %s" % (len(rows), n, "HHI DIFFERS from the dataset: " + ", ".join(off) if off else "every HHI equals the dataset to 1e-4"))
    return 1 if off else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
