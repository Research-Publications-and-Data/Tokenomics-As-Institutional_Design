"""The post-exclusion holding measures of every protocol, computed from the committed raw holder lists and exclusion sets.

reproduce.py and 01_compute_hhi.py both use this module, so they cannot differ.

A list is one row per owner: rows of the same owner are added up first. The addresses that are left out are the union of the
three committed exclusion files (EXCLUSIONS) and, for Polkadot, of the file beside its holder snapshot. No live call, no
/tmp, no path outside the repository.

Two of the 52 published values do not come from a list in this package, and value() says so:
  ALGO  the holder snapshot was not kept; data/processed/ALGO_holding_hhi_2026-04-30.json holds its result
  HYPE  the published dataset has the value of a rebuilt ledger at the close of March 31, 2026; the committed list is an
        earlier one from a holder page (b2/paper/analysis_n52_2026-05-29/package_note_hyperliquid_hhi_values.md)
"""
import csv
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADIR = os.path.join(ROOT, "b2/paper/analysis_n52_2026-05-29")
LISTS = os.path.join(ROOT, "data/raw/holder_lists")
DOT = os.path.join(ROOT, "b2/paper/exhibits/dot_holder_hhi")
FRAME = os.path.join(ROOT, "data/processed/regression_data_april2026.csv")
EXCLUSIONS = [os.path.join(ROOT, "data/processed/exclusions_log.csv"),
              os.path.join(ADIR, "new12_unified_exclusions_2026-05-29.csv"),
              os.path.join(ADIR, "b2_pca_exclusions_consolidated_2026-05-29.csv")]
NOT_FROM_A_LIST = {"ALGO": "data/processed/ALGO_holding_hhi_2026-04-30.json",
                   "HYPE": "b2/paper/analysis_n52_2026-05-29/package_note_hyperliquid_hhi_values.md"}
OTHER_LIST = {"DOT": os.path.join(DOT, "dot_assethub_holders_2026-05-27.csv")}


def low(a):
    return (a or "").strip().lower()


def rows_of(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def exclusions():
    """{token: set of addresses in lower case}"""
    out = defaultdict(set)
    for path in EXCLUSIONS:
        for r in rows_of(path):
            if (r.get("token") or "").strip() and low(r.get("address")):
                out[r["token"].strip().upper()].add(low(r["address"]))
    out["DOT"] |= {low(r["address"]) for r in rows_of(os.path.join(DOT, "dot_pca_exclusions_2026-05-27.csv"))}
    return out


def holder_list(token):
    """{owner: balance} of the committed list, or None. Rows of one owner are added up."""
    path = OTHER_LIST.get(token, os.path.join(LISTS, token + "_holders.csv"))
    if not os.path.exists(path):
        return None
    out = defaultdict(float)
    for r in rows_of(path):
        if float(r["balance"] or 0) > 0:
            out[r["address"].strip()] += float(r["balance"])
    return dict(out)


def measures(balances):
    """HHI and Gini (0 to 1), the shares of the largest 1, 5 and 10 holders in percent, and the number of holders."""
    b = sorted(balances, reverse=True)
    n, total = len(b), sum(b)
    if not total:
        raise ValueError("no balance left")
    s = [x / total for x in b]
    gini = (n + 1) / n - 2 * sum((i + 1) * x for i, x in enumerate(s)) / n          # s falls, so the ranks count from the largest
    return {"hhi": sum(x * x for x in s), "gini": gini, "top1_pct": 100 * s[0], "top5_pct": 100 * sum(s[:5]), "top10_pct": 100 * sum(s[:10]), "n_holders": n}


def from_list(token, excluded):
    """The measures after exclusions, with the number of excluded addresses that the list holds; None without a list."""
    held = holder_list(token)
    if held is None:
        return None
    kept = {a: b for a, b in held.items() if low(a) not in excluded.get(token.upper(), ())}
    return dict(measures(kept.values()), n_listed=len(held), n_excluded=len(held) - len(kept))


def all_protocols():
    """One entry for each row of the published dataset: {token: {hhi, published, source, ...}}. `source` is "list" or the
    file that holds the value of a protocol without its list."""
    ex, out = exclusions(), {}
    for r in rows_of(FRAME):
        t = r["token"]
        if t in NOT_FROM_A_LIST:
            hhi = float(json.load(open(os.path.join(ROOT, NOT_FROM_A_LIST[t])))["hhi_post_pca"]) if t == "ALGO" else float(r["hhi"])
            out[t] = {"hhi": hhi, "source": NOT_FROM_A_LIST[t]}
        else:
            m = from_list(t, ex)
            if m is None:
                raise SystemExit("no holder list for %s, and holder_hhi.NOT_FROM_A_LIST does not name it" % t)
            out[t] = dict(m, source="list")
        out[t].update(protocol=r["protocol"], published=float(r["hhi"]))
    return out
