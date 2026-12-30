"""Steps 5 to 9: the bivariate results on the finished dataset (sector contrast, allocation, subsidy, HHI and Gini).

    python3 analysis/05_09_regressions.py [--write FILE]

Tests the dataset first (validate_dataset), computes the results, compares them with the section "bivariate" of
b2/paper/analysis_n52_2026-05-29/reference_values.json, and ends with exit code 1 when one differs. The multivariate models
are in reproduce.py. It changes no committed table: --write puts the results into a new file.

The subsidy ratio of a protocol is its subsidy_ratio (Token Terminal), and its subsidy_ratio_onchain where the first is empty
or zero, the rule of Supplementary File S8. The program of April 2026, for 40 protocols and the on-chain column alone, stands
in release v1.0.7 and before; its output is outputs/regression_results.json.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

import holder_hhi

REFERENCE = os.path.join(holder_hhi.ADIR, "reference_values.json")
CLASSES = {"DePIN": 15, "DeFi": 24, "L1_L2_Infra": 11, "Social_Dead": 2}
THREE = ["DePIN", "DeFi", "L1_L2_Infra"]


def validate_dataset(reg, measures=None):
    """Raise ValueError unless the dataset is whole: its rows, its classes, the range of every measure, and every HHI against
    the holder lists. A value inside the range can still be wrong, and only the lists can tell."""
    bad = []
    if len(reg) != sum(CLASSES.values()) or reg["token"].nunique() != len(reg) or reg["protocol"].nunique() != len(reg):
        bad.append("%d rows, %d tokens" % (len(reg), reg["token"].nunique()))
    n = reg["category"].value_counts().to_dict()
    if n != CLASSES:
        bad.append("classes %s, expected %s" % (n, CLASSES))
    for column, low, high in (("hhi", 0, 1), ("gini", 0, 1), ("top1_pct", 0, 100), ("top5_pct", 0, 100), ("top10_pct", 0, 100), ("insider_pct", 0, 100)):
        x = pd.to_numeric(reg[column], errors="coerce")
        out = reg["token"][x.notna() & ((x < low) | (x > high))].tolist()
        if out:
            bad.append("%s outside %d to %d: %s" % (column, low, high, ", ".join(out)))
    hhi = pd.to_numeric(reg["hhi"], errors="coerce")
    if not (hhi > 0).all():
        bad.append("HHI missing or zero: %s" % ", ".join(reg["token"][~(hhi > 0)]))
    top = reg[["top1_pct", "top5_pct", "top10_pct"]].apply(pd.to_numeric, errors="coerce").dropna()
    if not ((top["top1_pct"] <= top["top5_pct"]) & (top["top5_pct"] <= top["top10_pct"])).all():
        bad.append("top shares out of order")
    measures = holder_hhi.all_protocols() if measures is None else measures
    for t, h in zip(reg["token"], hhi):
        if t not in measures:
            bad.append("%s has no holder list" % t)
        elif not abs(h - measures[t]["hhi"]) < 1e-4:
            bad.append("%s: HHI %s, its list gives %.6f" % (t, h, measures[t]["hhi"]))
    if bad:
        raise ValueError("; ".join(bad))
    print("Dataset integrity: PASS (%d rows, classes, ranges, and every HHI against its list)" % len(reg))


def cohens_d(a, b):
    n1, n2 = len(a), len(b)
    return (np.mean(a) - np.mean(b)) / np.sqrt(((n1 - 1) * np.var(a, ddof=1) + (n2 - 1) * np.var(b, ddof=1)) / (n1 + n2 - 2))


def results(reg):
    df = reg.copy()
    df["subsidy"] = df["subsidy_ratio"].where(df["subsidy_ratio"].notna() & (df["subsidy_ratio"] != 0), df["subsidy_ratio_onchain"])
    df.loc[df["subsidy"] == 0, "subsidy"] = np.nan
    out = {}

    def corr(name, d, x):
        d = d[["hhi", x]].dropna()
        r, p = stats.pearsonr(d[x], d["hhi"])
        rho, rp = stats.spearmanr(d[x], d["hhi"])
        out[name] = {"N": len(d), "r": round(float(r), 4), "p": round(float(p), 4), "rho": round(float(rho), 4), "rho_p": round(float(rp), 4)}
    dep, defi = (df.loc[df["category"] == c, "hhi"].to_numpy() for c in ("DePIN", "DeFi"))
    welch = stats.ttest_ind(dep, defi, equal_var=False)
    out["sector"] = {"n_depin": len(dep), "n_defi": len(defi), "mean_depin": round(float(dep.mean()), 4), "mean_defi": round(float(defi.mean()), 4),
                     "mann_whitney_p": round(float(stats.mannwhitneyu(dep, defi, alternative="two-sided").pvalue), 4), "cohens_d": round(float(cohens_d(dep, defi)), 3), "welch_p": round(float(welch.pvalue), 4)}
    corr("allocation", df[df["category"].isin(THREE)], "insider_pct")
    corr("subsidy", df, "subsidy")
    corr("subsidy_without_livepeer", df[df["token"] != "LPT"], "subsidy")
    for c in ("DePIN", "DeFi"):
        corr("subsidy_within_" + c, df[df["category"] == c], "subsidy")
    corr("gini", df[df["category"].isin(THREE)], "gini")
    # The stored Gini of 30 protocols comes from the list before the exchange audit of May 31, 2026, and the HHI beside it from the list after it. Here both come from one list (Algorand and Hyperliquid have none and keep the stored value)
    m = holder_hhi.all_protocols()
    df["gini_same_list"] = [m[t]["gini"] if m[t]["source"] == "list" else g for t, g in zip(df["token"], df["gini"])]
    corr("gini_same_list", df[df["category"].isin(THREE) & df["gini"].notna()], "gini_same_list")
    return out


def main(argv):
    reg = pd.read_csv(holder_hhi.FRAME)
    validate_dataset(reg)
    out = results(reg)
    for k, v in out.items():
        print("%-26s %s" % (k, "  ".join("%s %s" % x for x in v.items())))
    off = 0
    for k, c in json.load(open(REFERENCE))["bivariate"].items():
        for q, (value, tolerance) in c.items():
            if not np.isfinite(out[k][q]) or abs(out[k][q] - value) > tolerance + 1e-12:
                off += 1
                print("  DIFFERS %s %s: computed %s, reference %s" % (k, q, out[k][q], value))
    if "--write" in argv:
        json.dump(out, open(argv[argv.index("--write") + 1], "x"), indent=1)
    print("%d value(s) differ from the reference file" % off if off else "every value equals the reference file")
    return 1 if off else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
