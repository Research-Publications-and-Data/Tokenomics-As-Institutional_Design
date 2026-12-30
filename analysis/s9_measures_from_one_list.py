#!/usr/bin/env python3
"""Supplementary File S9 on one list per protocol: HHI, the Theil index, the Atkinson index (0.5), and the Gini coefficient of the same kept balances.

    python3 analysis/s9_measures_from_one_list.py [--write]

The file of May 17, 2026 (b2/paper/supplements/theil_atkinson_2026-05-17.csv) has 45 rows that are not 45 protocols: Aethir stands in it twice (1,000 and 15 holders), and Render and Maple each stand there with their combined list
and with both parts. Its lists also come from before the exchange audit of May 31. Here every protocol whose list is in the package enters once (50 of 52), after the exclusions behind the published HHI (holder_hhi.py).
--write stores the values in b2/paper/supplements/s9_measures_from_one_list.csv; without it the program compares them with that file and ends with exit code 1 on a difference. December 30, 2026.
"""
import csv
import os
import sys

import numpy as np
from scipy import stats

import holder_hhi

OUT = os.path.join(holder_hhi.ROOT, "b2/paper/supplements/s9_measures_from_one_list.csv")
FIELDS = ["token", "category", "holders_kept", "hhi", "theil", "atkinson_0.5", "gini"]


def measures(balances):
    x = np.array(sorted(balances), float)
    q = x / x.mean()
    n = len(x)
    s = x / x.sum()
    return {"holders_kept": n, "hhi": float((s ** 2).sum()), "theil": float(np.mean(q * np.log(q))), "atkinson_0.5": float(1 - np.mean(np.sqrt(q)) ** 2), "gini": float(2 * np.sum(np.arange(1, n + 1) * x) / (n * x.sum()) - (n + 1) / n)}


def rows():
    ex, out = holder_hhi.exclusions(), []
    for r in holder_hhi.rows_of(holder_hhi.FRAME):
        held = holder_hhi.holder_list(r["token"]) if r["token"] not in holder_hhi.NOT_FROM_A_LIST else None
        if held:
            out.append(dict(token=r["token"], category=r["category"], **measures([b for a, b in held.items() if holder_hhi.low(a) not in ex.get(r["token"].upper(), ())])))
    return out


def main(argv):
    v = rows()
    assert len({r["token"] for r in v}) == len(v) == 50, len(v)
    shown = [dict(r, **{k: "%.6f" % r[k] for k in FIELDS[3:]}) for r in v]
    if "--write" in argv:
        with open(OUT, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(shown)
    stored = holder_hhi.rows_of(OUT)
    off = [a["token"] for a, b in zip(shown, stored) if any(str(a[k]) != b[k] for k in FIELDS)] + (["the number of rows"] if len(stored) != len(shown) else [])
    for m in FIELDS[4:]:
        r, s = stats.pearsonr([x["hhi"] for x in v], [x[m] for x in v]), stats.spearmanr([x["hhi"] for x in v], [x[m] for x in v])
        print("%-13s with HHI, N %d: Pearson r %.2f (p %.1e), Spearman rho %.2f (p %.1e)" % (m, len(v), r[0], r[1], s[0], s[1]))
    top = {m: [x["token"] for x in sorted(v, key=lambda x: -x[m])[:5]] for m in FIELDS[3:6]}
    for m, t in top.items():
        print("five largest by %-13s %s" % (m, ", ".join(t)))
    print("in all three:", ", ".join(t for t in top["hhi"] if all(t in x for x in top.values())) or "none")
    print("DIFFERS from the stored file: %s" % ", ".join(off) if off else "every value equals the stored file")
    return 1 if off else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
