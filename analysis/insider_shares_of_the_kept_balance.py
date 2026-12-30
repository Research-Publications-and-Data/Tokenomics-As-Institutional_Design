"""The insiders' share of the balance after exclusions, for the original cohort.

    python3 analysis/insider_shares_of_the_kept_balance.py [--write | --check]

data/processed/insider_analysis_results_v3.csv gives each protocol's insider_balance_frac and, made from it,
non_insider_hhi_approx. For eight protocols the share is that of the whole saved list, while the HHI beside it is that of the
list after exclusions, so the two do not belong together (Livepeer: 2.0 percent of the whole list, 47.1 percent of the kept
balance). This program finds which of a protocol's ten largest kept holders the file counts as insiders (their balances stand
in insider_classification.csv, and only one subset gives the two stored columns), and computes the share and the HHI without
them on the kept balance. It writes data/processed/insider_shares_of_the_kept_balance.csv. The published file stays as it is,
because the article's values come from it.

A protocol whose list has been replaced or extended since April 2026 cannot be resolved in this way and keeps its stored values; the
column `resolved` says so.
"""
import csv
import itertools
import os
import sys

import holder_hhi as H

DATA = os.path.join(H.ROOT, "data/processed")
OUT = os.path.join(DATA, "insider_shares_of_the_kept_balance.csv")
COLUMNS = ["token", "insider_count", "resolved", "stored_share_is_of", "insider_balance_frac_stored", "insider_balance_frac_kept", "non_insider_hhi_stored", "non_insider_hhi_kept"]


def hhi(b):
    s = sum(b)
    return sum((x / s) ** 2 for x in b)


def num(x):
    return float(x) if x not in ("", None) else None


def one(r, top, excluded):
    """The output row of one protocol."""
    t, n, full = r["token"], int(r["insider_count"]), float(r["full_hhi"])
    out = {"token": t, "insider_count": n, "resolved": "no", "stored_share_is_of": "", "insider_balance_frac_stored": r["insider_balance_frac"], "insider_balance_frac_kept": "",
           "non_insider_hhi_stored": r["non_insider_hhi_approx"], "non_insider_hhi_kept": ""}
    held = [(H.low(x["address"]), float(x["balance"])) for x in H.rows_of(os.path.join(H.LISTS, t + "_holders.csv")) if float(x["balance"] or 0) > 0]
    held.sort(key=lambda x: -x[1])
    out_of = [i for i, (a, _) in enumerate(held) if a in excluded]
    # the list that the stored full HHI belongs to: which of the excluded addresses were out of it in April
    kept = None
    for k in range(len(out_of) + 1):
        for sub in itertools.combinations(out_of, k) if len(out_of) <= 12 else [tuple(out_of[:k])]:
            b = [x for i, x in enumerate(held) if i not in set(sub)]
            if abs(hhi([v for _, v in b]) - full) < 6e-7:
                kept = b
                break
        if kept:
            break
    if kept is None:
        return out
    if n == 0:
        return dict(out, resolved="yes", stored_share_is_of="no insider", insider_balance_frac_kept="0", non_insider_hhi_kept="%.6f" % full)
    raw, base, frac, contribution = sum(v for _, v in held), sum(v for _, v in kept), float(r["insider_balance_frac"]), float(r["insider_hhi_contribution"])
    fits = []
    for s in itertools.combinations(top, n) if len(top) == 10 else ():
        d = sum(b for _, b in s) / frac
        if abs(sum(b * b for _, b in s) / d ** 2 - contribution) < 1e-10 and min(abs(d / raw - 1), abs(d / base - 1)) < 1e-9:
            fits.append((s, d))
    if len(fits) != 1:
        return out
    ins, d = {a for a, _ in fits[0][0]}, fits[0][1]
    rest = [v for a, v in kept if a not in ins]
    return dict(out, resolved="yes", stored_share_is_of="whole list" if abs(d / base - 1) > 1e-9 else "kept balance",
                insider_balance_frac_kept="%.6f" % (1 - sum(rest) / base), non_insider_hhi_kept="%.6f" % hhi(rest) if n < 10 or rest else "")


def table():
    ex, top = H.exclusions(), {}
    for r in H.rows_of(os.path.join(DATA, "insider_classification.csv")):
        top.setdefault(r["token"], []).append((H.low(r["address"]), float(r["balance"])))
    return [one(r, top.get(r["token"], []), ex.get(r["token"].upper(), set())) for r in H.rows_of(os.path.join(DATA, "insider_analysis_results_v3.csv"))]


def main(argv):
    rows = table()
    if "--write" in argv:
        with open(OUT, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, COLUMNS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    if "--check" in argv:
        same = [{k: str(v) for k, v in r.items()} for r in rows] == H.rows_of(OUT)
        print("insider_shares_of_the_kept_balance.csv:", "equal" if same else "DIFFERS")
        return 0 if same else 1
    for r in rows:
        if r["stored_share_is_of"] == "whole list":
            print("%-10s share %s of the whole list, %s of the kept balance; HHI without insiders %s, %s" % (r["token"], r["insider_balance_frac_stored"][:6], r["insider_balance_frac_kept"][:6], r["non_insider_hhi_stored"][:8] or "none", r["non_insider_hhi_kept"]))
    print("%d of %d protocols resolved" % (sum(r["resolved"] == "yes" for r in rows), len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
