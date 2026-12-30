"""B2 Romano-Wolf stepdown with one permutation of the protocols for all four tests in each draw.

romano_wolf_stepdown.py (variant A) and romano_wolf_stepdown_sector_mw.py (variant B) draw one set of random keys per draw
and sort it inside the sample of each test. The keys are shared, but the samples are not: a protocol that is in several
tests receives the value of a different protocol in each of them, so a draw does not keep a protocol together. This driver
does: every draw permutes the rows of the master frame once, and each row receives the whole outcome of another row (its
regression HHI, its retention-frame HHI and its pass-through HHI). Samples, covariates and statistics are those of the two
drivers, and so is the step-down.

A row without a retention-frame HHI or a pass-through HHI (protocols outside the 39-protocol cohort or the balanced 30)
brings its regression HHI into those tests.

One million draws, in blocks of 20,000. With 20,000 draws the adjusted p-values move in the third digit and more from seed
to seed, which is too much for the subsidy member of variant B: it lies at 0.05. The file also holds a run with a second
seed; the two must agree to 0.002.

Run from exhibits/:  python3 romano_wolf_whole_rows.py          writes romano_wolf_results_whole_rows.json (about ten minutes)
                     python3 romano_wolf_whole_rows.py --check  compares with that file, exit 1 on a difference
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as ss

import romano_wolf_stepdown_sector_mw as B_
from romano_wolf_stepdown import bonferroni, corr_p, holm, minp_stepdown, right_tail_p

HERE = Path(__file__).resolve().parent
OUT = HERE / "romano_wolf_results_whole_rows.json"
SEED, SECOND_SEED, DRAWS, BLOCK = 2026, 1, 1_000_000, 20_000
THREE = ("DeFi", "DePIN", "L1_L2_Infra")


def members(m, variant):
    al = m[m["hhi"].notna() & m["insider_pct"].notna() & m["category"].isin(THREE)]
    re = m[m["full_hhi"].notna() & m["insider_count_frac"].notna()]
    su = m[m["hhi"].notna() & m["_sub"].notna()]
    if variant == "B":
        se = m[m["hhi_passthrough"].notna() & m["sector_bin"].isin(("DePIN", "DeFi"))]
        sector = ("mw", "hhi_passthrough", se.index.to_numpy(), (se["sector_bin"] == "DePIN").to_numpy())
    else:
        se = m[m["hhi"].notna() & m["category"].isin(THREE)]
        sector = ("kw", "hhi", se.index.to_numpy(), [(se["category"] == c).to_numpy() for c in THREE])
    return {"allocation": ("pearson", "hhi", al.index.to_numpy(), al["insider_pct"].to_numpy(float)),
            "retention": ("spearman", "full_hhi", re.index.to_numpy(), ss.rankdata(re["insider_count_frac"])),
            "subsidy": ("pearson", "hhi", su.index.to_numpy(), su["_sub"].to_numpy(float)), "sector": sector}


def ranks(y):
    """Ranks inside each row of y. No outcome column has equal values (checked in run), so there are no ties to share out."""
    return np.argsort(np.argsort(y, axis=1), axis=1) + 1.0


def extremity(kind, y, x):
    """How extreme is each row of y? The absolute correlation, the distance of Mann-Whitney's U from its mean, or Kruskal-Wallis's H."""
    if kind == "pearson":
        a, b = y - y.mean(axis=1, keepdims=True), x - x.mean()
        return np.abs(a @ b) / np.sqrt((a * a).sum(axis=1) * (b @ b))
    k, n = ranks(y), y.shape[1]
    if kind == "spearman":
        return extremity("pearson", k, x)
    if kind == "mw":
        n1 = int(x.sum())
        return np.abs(k[:, x].sum(axis=1) - n1 * (n1 + 1) / 2 - n1 * (n - n1) / 2)
    return 12 / (n * (n + 1)) * sum(k[:, g].sum(axis=1) ** 2 / g.sum() for g in x) - 3 * (n + 1)


def run(variant, draws=DRAWS, seed=SEED):
    m = B_.build_master().reset_index(drop=True)
    Y = {"hhi": m["hhi"].to_numpy(float)}
    for c in ("full_hhi", "hhi_passthrough"):
        Y[c] = m[c].fillna(m["hhi"]).to_numpy(float)
    keep = np.flatnonzero(~np.isnan(Y["hhi"]) & ~np.isnan(Y["full_hhi"]))          # rows that can lend an outcome to every test
    M = members(m, variant)
    names = list(M)
    assert all(np.isin(M[k][2], keep).all() for k in names), "a sample holds a row without an HHI"
    pos = {i: j for j, i in enumerate(keep)}
    at = {k: np.array([pos[i] for i in M[k][2]]) for k in names}
    assert all(len(np.unique(Y[c][keep])) == len(keep) for c in {M[k][1] for k in names if M[k][0] != "pearson"}), "equal values in an outcome that is ranked"

    def stat(p):          # p: rows of the master frame, one permutation per line; every test reads its outcome from it
        return np.column_stack([extremity(M[k][0], Y[M[k][1]][p[:, at[k]]], M[k][3]) for k in names])

    ob = stat(keep[None, :])[0]
    rng = np.random.default_rng(seed)
    D = np.vstack([stat(keep[rng.permuted(np.tile(np.arange(len(keep)), (min(BLOCK, draws - i), 1)), axis=1)]) for i in range(0, draws, BLOCK)])
    D, ob = np.round(D, 10), np.round(ob, 10)
    raw = np.array([right_tail_p(D[:, j], np.array([ob[j]]))[0] for j in range(len(names))])
    adj = minp_stepdown(raw, np.column_stack([right_tail_p(D[:, j], D[:, j]) for j in range(len(names))]))
    hl, bf = holm(raw), bonferroni(raw)
    return {k: {"n": int(len(at[k])), "p_perm_calibrated": round(float(raw[j]), 4), "p_bonferroni": round(float(bf[j]), 4), "p_holm": round(float(hl[j]), 4),
                "p_romano_wolf_minP": round(float(adj[j]), 4), "survives_fwer_0.05": bool(adj[j] < 0.05)} for j, k in enumerate(names)}


def main():
    out = {"meta": {"B": DRAWS, "seed": SEED, "permutation": "one permutation of the rows per draw, shared by the four tests"}, "variant_A": run("A"), "variant_B": run("B")}
    out["second_seed"] = {"seed": SECOND_SEED, **{v: {k: r["p_romano_wolf_minP"] for k, r in run(v[-1], seed=SECOND_SEED).items()} for v in ("variant_A", "variant_B")}}
    assert max(abs(out[v][k]["p_romano_wolf_minP"] - p) for v in ("variant_A", "variant_B") for k, p in out["second_seed"][v].items()) <= 0.002, out["second_seed"]
    for v in ("variant_A", "variant_B"):
        ref = json.load(open(HERE / ("romano_wolf_results.json" if v == "variant_A" else "romano_wolf_results_sector_mw.json")))["members"]
        for k, r in out[v].items():
            assert r["n"] == ref[k]["n"], (v, k)
            print("%s %-10s N %d  step-down p %.4f (keys sorted in each sample: %.4f)" % (v, k, r["n"], r["p_romano_wolf_minP"], ref[k]["p_romano_wolf_minP"]))
    if "--check" in sys.argv:
        same = json.load(open(OUT)) == out
        print("whole-row results:", "equal" if same else "DIFFER from", OUT.name)
        return 0 if same else 1
    json.dump(out, open(OUT, "w"), indent=1)
    print("written", OUT.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
