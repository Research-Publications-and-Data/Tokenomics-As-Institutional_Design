#!/usr/bin/env python3
"""
B2 governance-concentration: ONE-COMMAND REPRODUCTION of the headline regression results.

    python reproduce.py

Regenerates, from persisted raw + re-fetched + documented inputs (no /tmp dependency,
no live-API calls), the paper's HEADLINE numbers:

  - post-exclusion holder-HHI per protocol (raw top-1000 holder lists + the committed
    exclusion sets, analysis/holder_hhi.py): 50 of the 52 rows from their lists, ALGO and HYPE
    from the files that hold their values. Every later stage that needs a protocol's HHI takes
    the computed one
  - the RETENTION-spec powered model (the elected PRIMARY): log-HHI ~ sector +
    insider-retention + revenue-intensity (N=50, HC3 robust SE), and the same model under the
    five other insider vectors of the package
  - the MATURITY-spec powered model (the robustness anchor / documented fallback):
    log-HHI ~ sector + revenue-intensity + maturity (N=50, HC3 robust SE)
  - the insider-retention de-tautology (original sample), reporting BOTH the Spearman rho
    and the OLS p, from the committed table insider_analysis_results_v3.csv
  - the control null-sweep (revenue-intensity / maturity / retention all n.s.)
  - the sector HHI distribution and the of-record DePIN-vs-DeFi contrast (DEC-209): the
    voter-inclusive staking pass-through headline (Cohen's d = 0.65, Mann-Whitney p = 0.028),
    the uniform-exclusion robustness check (d = 0.75), and the inflated complete-CEX d = 1.05.
    The complete-CEX treatment uses the computed HHIs. The other two read the committed vectors,
    because the addresses that they leave out rest on a provider's labels that this package may
    not carry (sector_contrast_hhi_vectors_2026-06-02.csv)

Compares every result with b2/paper/analysis_n52_2026-05-29/reference_values.json, the one file
that holds the reference values and their tolerances, writes reproduce_results_2026-05-29.json,
and ends with exit code 1 when a value differs. The closing sentences are made from the computed
values.

INPUTS (all persisted; none in /tmp):
  data/raw/holder_lists/<TOK>_holders.csv                 raw top-1000 holder lists
  data/processed/exclusions_log.csv                       exclusion sets, see analysis/holder_hhi.py
  b2/paper/analysis_n52_2026-05-29/
      new12_unified_exclusions_2026-05-29.csv
      b2_pca_exclusions_consolidated_2026-05-29.csv
      new12_retention_vector_2026-05-29.csv               re-fetched new-12 insider retention
      nansen_reclass_2026-05-29/insider_retention_vector_v4_*.csv   the later insider vectors
      sector_contrast_hhi_vectors_2026-06-02.csv          the three staking treatments
      reference_values.json                               the reference values
  data/processed/regression_data_april2026.csv            documented frame (HHI + covariates)
  data/processed/insider_analysis_results_v3.csv          original-sample retention + de-tautology

CODEBOOK NOTES (re-use hazards documented so a replicator does not hit them):
  * De-tautology column: use `non_insider_hhi_approx` (NOT `non_insider_hhi_top10`). The
    `_top10` column in insider_analysis_results_v3.csv is buggy for insider_count=0 rows
    (it does not equal full_hhi though it must, e.g. BAL/IO/ARB); using it gives a spurious
    rho ~ 0.27. The `_approx` column is correct (insider=0 -> equals full_hhi).
  * Covariates (revenue / FDV / maturity) are SOURCED documented inputs (Token Terminal /
    DefiLlama / on-chain), read as-is; the script does not re-call live APIs.
"""
import csv, json, math, os, sys
import numpy as np
import scipy.stats as ss

A = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(A, "analysis"))
import holder_hhi
ADIR = os.path.join(A, "b2/paper/analysis_n52_2026-05-29")
VDIR = os.path.join(ADIR, "nansen_reclass_2026-05-29")  # A1: v4_traced insider vector of record
REFERENCE = os.path.join(ADIR, "reference_values.json")

SEC = {"DePIN": "DePIN", "DeFi": "DeFi", "L1_L2_Infra": "L1"}
results = {}


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ============================================================== STAGE 1-3
# The post-exclusion HHI of every protocol from the raw holder lists and the exclusion sets, beside the published dataset.
def stage_hhi():
    print("=" * 70)
    print("STAGE 1-3: post-exclusion HHI recomputed from raw holder lists + committed exclusion sets")
    print("=" * 70)
    print(f"  {'token':10}{'recomputed_HHI':>16}{'documented_HHI':>16}{'match':>8}")
    rows = holder_hhi.all_protocols()
    out = {}
    for tok, m in rows.items():
        match = abs(m["hhi"] - m["published"]) < 1e-4
        out[tok] = {"recomputed": round(m["hhi"], 6), "documented": m["published"], "match": match, "source": m["source"]}
        if m["source"] == "list":
            out[tok].update(n_excluded=m["n_excluded"], n_survivors=m["n_holders"])
        print(f"  {tok:10}{m['hhi']:>16.6f}{m['published']:>16.6f}{('OK' if match else 'DIFF'):>8}"
              + ("" if m["source"] == "list" else f"   not from a list: {m['source']}"))
    from_list = [t for t in out if out[t]["source"] == "list"]
    n_match = sum(out[t]["match"] for t in from_list)
    print(f"  --> {n_match} of {len(from_list)} HHIs with a committed list reproduce to 1e-4; {len(out) - len(from_list)} of {len(out)} rows have no such list")
    results["stage_hhi"] = out
    results["hhi_from_lists"] = {"rows": len(out), "from_a_list": len(from_list), "matching": n_match}
    return {t: m["hhi"] for t, m in rows.items()}


# ============================================================== retention assembly + models
def load_frame_and_retention(computed):
    v3 = {r["token"]: f(r.get("insider_count_frac")) for r in csv.DictReader(open(os.path.join(A, "data/processed/insider_analysis_results_v3.csv")))}
    v3 = {k: v for k, v in v3.items() if v is not None}
    new12 = {r["token"]: f(r["insider_count_frac"]) for r in csv.DictReader(open(os.path.join(ADIR, "new12_retention_vector_2026-05-29.csv")))}
    # A1 (ratified 2026-05-30): the insider classification OF RECORD is v4_traced (Nansen
    # entity labels + Blockscout / Safe-deployer evidence; the "team-confirmed multisig" rule,
    # not "any multisig = insider"). ret = v4_traced where available, else the cohort baseline
    # (new12 then v3); off-Nansen frame tokens keep the baseline. This matches the 6-vector
    # headline harness "trc" composition, so the primary retention-spec reproduces v4_traced.
    v4trc = {r["token"]: f(r["insider_count_frac"]) for r in csv.DictReader(open(os.path.join(VDIR, "insider_retention_vector_v4_traced_2026-05-30.csv")))}
    frame = []
    for r in csv.DictReader(open(os.path.join(A, "data/processed/regression_data_april2026.csv"))):
        if r.get("category") not in SEC:
            continue
        hhi = computed[r["token"]]; rev = f(r.get("revenue_annual_usd"))
        fdv = f(r.get("fdv_usd")) or f(r.get("market_cap_usd")); mat = f(r.get("maturity_years"))
        if None in (hhi, rev, fdv, mat) or fdv <= 0:
            continue
        d = {"tok": r["token"], "sec": SEC[r["category"]], "hhi": hhi, "y": math.log(hhi),
             "ri": math.log10(rev / fdv + 1e-7), "mat": mat}
        base = new12.get(r["token"], v3.get(r["token"]))
        d["ret"] = v4trc.get(r["token"], base)  # v4_traced of record; None -> drops in retention-spec
        d["base"] = base
        frame.append(d)
    return frame, v3, new12


def ols_hc3(D, cols, dv="y"):
    n = len(D)
    y = np.array([d[dv] for d in D])
    X = np.column_stack([np.ones(n)] + [
        np.array([(1.0 if d["sec"] == c[1] else 0.0) if isinstance(c, tuple) else d[c] for d in D]) for c in cols])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    k = X.shape[1]
    XtXi = np.linalg.inv(X.T @ X)
    h = np.diag(X @ XtXi @ X.T)
    cov = XtXi @ (X.T @ np.diag((e ** 2) / ((1 - h) ** 2)) @ X) @ XtXi  # HC3
    se = np.sqrt(np.diag(cov))
    t = b / se
    p = [2 * (1 - ss.t.cdf(abs(tt), n - k)) for tt in t]
    r2 = 1 - (e @ e) / (((y - y.mean()) ** 2).sum())
    return b, se, p, r2


def stage_models(frame):
    print("\n" + "=" * 70)
    print("STAGE 5-7: powered explanatory models (HC3 robust SE; DeFi = reference sector)")
    print("=" * 70)
    # maturity-spec (robustness anchor / documented fallback), N=50
    Dm = frame
    bm, sem, pm, r2m = ols_hc3(Dm, [("sec", "DePIN"), ("sec", "L1"), "ri", "mat"])
    print(f"\n  MATURITY-spec (robustness anchor)  N={len(Dm)}  obs/pred={len(Dm)/4:.1f}")
    print(f"    DePIN  b={bm[1]:+.4f}  p={pm[1]:.4f}{'  *' if pm[1] < 0.05 else ''}")
    print(f"    L1     b={bm[2]:+.4f}  p={pm[2]:.4f}")
    print(f"    log(rev/FDV) p={pm[3]:.4f}   maturity p={pm[4]:.4f}")
    results["maturity_spec"] = {"N": len(Dm), "depin_b": round(bm[1], 4), "depin_p": round(pm[1], 4),
                                "revint_p": round(pm[3], 4), "maturity_p": round(pm[4], 4), "obs_per_pred": round(len(Dm) / 4, 1)}
    # retention-spec (elected PRIMARY), N=50 under v4_traced (A1: HONEY now has a v4_traced
    # retention value, so it no longer drops; this is A7 riding on A1)
    Dr = [d for d in frame if d["ret"] is not None]
    br, ser, pr, r2r = ols_hc3(Dr, [("sec", "DePIN"), ("sec", "L1"), "ri", "ret"])
    secs = {s: sum(1 for d in Dr if d["sec"] == s) for s in ("DePIN", "DeFi", "L1")}
    dropped = [d["tok"] for d in frame if d["ret"] is None]
    print(f"\n  RETENTION-spec (elected PRIMARY)   N={len(Dr)}  obs/pred={len(Dr)/4:.1f}  sectors={secs}")
    print(f"    dropped for missing retention vector: {dropped}")
    print(f"    DePIN          b={br[1]:+.4f}  p={pr[1]:.4f}{'  *' if pr[1] < 0.05 else ''}")
    print(f"    L1             b={br[2]:+.4f}  p={pr[2]:.4f}")
    print(f"    log(rev/FDV)   p={pr[3]:.4f}")
    print(f"    insider-RETENTION  b={br[4]:+.4f}  p={pr[4]:.4f}{'  *' if pr[4] < 0.05 else '  (n.s.; channel-shift)'}")
    results["retention_spec"] = {"N": len(Dr), "depin_b": round(br[1], 4), "depin_p": round(pr[1], 4),
                                 "L1_p": round(pr[2], 4), "revint_p": round(pr[3], 4),
                                 "retention_b": round(br[4], 4), "retention_p": round(pr[4], 4),
                                 "obs_per_pred": round(len(Dr) / 4, 1), "sectors": secs, "dropped": dropped}


def stage_insider_vectors(frame):
    """The retention-spec model under every insider vector of the package. "reviewed, reliable matches only" keeps the
    baseline value where fewer than seven of a token's ten holders were found under the later labels."""
    def vec(name):
        return {r["token"]: r for r in csv.DictReader(open(os.path.join(VDIR, name)))}
    kw = vec("insider_retention_vector_v4_nansen_2026-05-29.csv")
    rev = vec("insider_retention_vector_v4_reviewed_2026-05-29.csv")
    vectors = {
        "baseline (v3 and new12)": {},
        "v4 keyword rule": kw,
        "v4 reviewed": rev,
        "v4 reviewed, reliable matches only": {t: r for t, r in rev.items() if int(kw[t]["n_matched_in_nansen"] if t in kw else 10) >= 7},
        "v4 resolved": vec("insider_retention_vector_v4_resolved_2026-05-30.csv"),
        "v4 traced (of record)": vec("insider_retention_vector_v4_traced_2026-05-30.csv"),
    }
    print("\n  DePIN coefficient of the retention-spec under each insider vector:")
    out = {}
    for name, v in vectors.items():
        D = [dict(d, ret=f(v[d["tok"]]["insider_count_frac"]) if d["tok"] in v else d["base"]) for d in frame]
        D = [d for d in D if d["ret"] is not None]
        b, _, p, _ = ols_hc3(D, [("sec", "DePIN"), ("sec", "L1"), "ri", "ret"])
        out[name] = {"N": len(D), "depin_b": round(b[1], 4), "depin_p": round(p[1], 4), "retention_p": round(p[4], 4)}
        print(f"    {name:36} N={len(D)}  b={b[1]:+.4f}  p={p[1]:.4f}   insider-retention p={p[4]:.4f}")
    results["insider_vectors"] = out
    results["insider_vectors_summary"] = {"n": len(out), "smallest_depin_b": min(x["depin_b"] for x in out.values()),
                                          "largest_depin_p": max(x["depin_p"] for x in out.values())}


# ============================================================== de-tautology
def stage_detautology():
    print("\n" + "=" * 70)
    print("STAGE 8: insider-retention de-tautology (original sample; column-bug-fixed)")
    print("=" * 70)
    v3 = list(csv.DictReader(open(os.path.join(A, "data/processed/insider_analysis_results_v3.csv"))))
    rec = []
    for r in v3:
        frac = f(r.get("insider_count_frac"))
        full = f(r.get("full_hhi"))
        nih = f(r.get("non_insider_hhi_approx"))  # CODEBOOK: NOT non_insider_hhi_top10 (buggy)
        if frac is not None and full is not None:
            rec.append({"frac": frac, "full": full, "nih": nih})
    fr = np.array([r["frac"] for r in rec]); fu = np.array([r["full"] for r in rec])
    rho_full, p_full = ss.spearmanr(fr, fu)
    print(f"  retention vs FULL-HHI (the original rho~0.48 check):  Spearman rho={rho_full:.3f} p={p_full:.4f} N={len(rec)}")
    rn = [r for r in rec if r["nih"] is not None]
    frn = np.array([r["frac"] for r in rn]); nih = np.array([r["nih"] for r in rn])
    rho_de, p_de = ss.spearmanr(frn, nih)
    X = np.column_stack([np.ones(len(rn)), frn])
    b, _, _, _ = np.linalg.lstsq(X, nih, rcond=None)
    e = nih - X @ b; n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X); h = np.diag(X @ XtXi @ X.T)
    cov = XtXi @ (X.T @ np.diag((e ** 2) / ((1 - h) ** 2)) @ X) @ XtXi
    se = np.sqrt(np.diag(cov)); p_ols = 2 * (1 - ss.t.cdf(abs(b[1] / se[1]), n - k))
    print(f"  retention vs NON-INSIDER-HHI (de-tautology, non_insider_hhi_approx):")
    print(f"    Spearman rho={rho_de:.3f} p={p_de:.4f} N={len(rn)}   |   OLS beta={b[1]:+.4f} p={p_ols:.4f}")
    p_plain = ss.pearsonr(frn, nih)[1]
    print(f"    OLS with plain errors p={p_plain:.4f}")
    print("    => the association " + ("stays without the insiders' own balances (rho positive, p below 0.05)" if rho_de > 0 and p_de < 0.05 else "does NOT stay without the insiders' own balances"))
    results["de_tautology"] = {"full_hhi_rho": round(rho_full, 3), "full_hhi_p": round(p_full, 4), "full_N": len(rec),
                               "deTautology_spearman_rho": round(rho_de, 3), "deTautology_spearman_p": round(p_de, 4),
                               "deTautology_ols_beta": round(b[1], 4), "deTautology_ols_p": round(p_ols, 4),
                               "deTautology_ols_p_plain_errors": round(float(p_plain), 4), "deTautology_N": len(rn)}

    # the same two checks with shares of the kept balance. For eight protocols the stored share is one of the whole saved list
    # (analysis/insider_shares_of_the_kept_balance.py), which changes both the share and the HHI without the insiders
    kept = {r["token"]: r for r in csv.DictReader(open(os.path.join(A, "data/processed/insider_shares_of_the_kept_balance.csv")))}
    s = [r for r in v3 if f(r.get("insider_count_frac")) is not None and f(r.get("non_insider_hhi_approx")) is not None]
    pick = lambda r, stored, own: f(kept[r["token"]][own]) if kept[r["token"]]["stored_share_is_of"] == "whole list" else f(r[stored])
    count = [f(r["insider_count_frac"]) for r in s]
    out = {}
    for name, share, rest in (("stored", [f(r["insider_balance_frac"]) for r in s], [f(r["non_insider_hhi_approx"]) for r in s]),
                              ("kept_balance", [pick(r, "insider_balance_frac", "insider_balance_frac_kept") for r in s], [pick(r, "non_insider_hhi_approx", "non_insider_hhi_kept") for r in s])):
        a, b2 = ss.spearmanr(count, rest), ss.spearmanr(share, rest)
        out[name] = {"count_rho": round(float(a[0]), 3), "count_p": round(float(a[1]), 4), "balance_rho": round(float(b2[0]), 3), "balance_p": round(float(b2[1]), 4), "N": len(s)}
        print(f"    {'stored shares' if name == 'stored' else 'shares of the kept balance'}: by count rho={a[0]:.3f} p={a[1]:.4f}, by balance rho={b2[0]:.3f} p={b2[1]:.4f}, N={len(s)}")
    results["de_tautology_by_share_basis"] = out


# ============================================================== distribution + sector contrast
def stage_distribution(frame, computed):
    print("\n" + "=" * 70)
    print("STAGE 9: sector HHI distribution + DePIN-vs-DeFi contrast")
    print("=" * 70)
    bysec = {s: [d["hhi"] for d in frame if d["sec"] == s] for s in ("DePIN", "DeFi", "L1")}
    dist = {}
    for s, vals in bysec.items():
        dist[s] = {"n": len(vals), "mean": round(float(np.mean(vals)), 4), "median": round(float(np.median(vals)), 4)}
        print(f"  {s:6} N={len(vals):2}  mean={np.mean(vals):.4f}  median={np.median(vals):.4f}")
    results["distribution"] = dist

    # OF-RECORD sector contrast (DEC-209): balanced 15-DePIN / 15-DeFi governance-token
    # sample under three staking treatments, reproduced from the committed per-protocol
    # HHI vectors. The HEADLINE is the voter-inclusive staking pass-through (d=0.65); the
    # uniform-exclusion d=0.75 is the robustness check; the complete-CEX d=1.05 is reframed
    # as inflated by inconsistent cross-sector staking treatment, NOT the headline.
    # (LOO 30/30 + permutation + bootstrap for the full triple: companion script
    # b2_sector_contrast_reproduce_2026-06-02.py.)
    vec_csv = os.path.join(ADIR, "sector_contrast_hhi_vectors_2026-06-02.csv")
    rows = {"DePIN": {}, "DeFi": {}}
    for r in csv.DictReader(open(vec_csv)):
        # the complete-CEX treatment is the HHI after the committed exclusions: computed above. HYPE is the one row that
        # the vector carries from another rebuild (package_note_hyperliquid_hhi_values.md)
        if r["token"] not in holder_hhi.NOT_FROM_A_LIST:
            if abs(float(r["hhi_inflated_completecex"]) - computed[r["token"]]) >= 1e-4:
                print(f"    DIFF {r['token']}: vector {r['hhi_inflated_completecex']}, computed {computed[r['token']]:.6f}")
                input_differences.append(f"{r['token']}: the committed vector and the holder list disagree")
            r["hhi_inflated_completecex"] = computed[r["token"]]
        rows[r["sector"]][r["token"]] = r
    treatments = [
        ("hhi_passthrough", "HEADLINE  voter-inclusive staking pass-through"),
        ("hhi_uniform_exclusion", "ROBUSTNESS uniform staking-aggregation exclusion"),
        ("hhi_inflated_completecex", "INFLATED  complete-CEX (reframed, NOT the headline)"),
    ]
    print(f"\n  DePIN-vs-DeFi sector contrast of record (balanced {len(rows['DePIN'])} DePIN / {len(rows['DeFi'])} DeFi; DEC-209):")
    contrast = {}
    for col, label in treatments:
        AA = [float(x[col]) for x in rows["DePIN"].values()]
        BB = [float(x[col]) for x in rows["DeFi"].values()]
        mw = ss.mannwhitneyu(AA, BB, alternative="two-sided")
        psd = math.sqrt(((len(AA) - 1) * np.var(AA, ddof=1) + (len(BB) - 1) * np.var(BB, ddof=1)) / (len(AA) + len(BB) - 2))
        d = (np.mean(AA) - np.mean(BB)) / psd
        print(f"    {label:50}  Mann-Whitney p={mw.pvalue:.4f}  Cohen's d={d:+.3f}")
        contrast[col] = {"mann_whitney_p": round(float(mw.pvalue), 4), "cohens_d": round(float(d), 3)}
    results["sector_contrast_of_record"] = contrast
    results["headline_sector_contrast"] = {
        "treatment": "voter_inclusive_staking_pass_through",
        "cohens_d": contrast["hhi_passthrough"]["cohens_d"],
        "mann_whitney_p": contrast["hhi_passthrough"]["mann_whitney_p"],
        "robustness_uniform_exclusion_cohens_d": contrast["hhi_uniform_exclusion"]["cohens_d"],
        "inflated_completecex_cohens_d": contrast["hhi_inflated_completecex"]["cohens_d"],
    }

    # raw-frame contrast retained as a distribution DIAGNOSTIC only (NOT the of-record;
    # this is the complete-CEX inflated treatment over the full unbalanced frame).
    dep, defi = bysec["DePIN"], bysec["DeFi"]
    mw = ss.mannwhitneyu(dep, defi, alternative="two-sided")
    psd = math.sqrt(((len(dep) - 1) * np.var(dep, ddof=1) + (len(defi) - 1) * np.var(defi, ddof=1)) / (len(dep) + len(defi) - 2))
    d = (np.mean(dep) - np.mean(defi)) / psd
    print(f"\n  [diagnostic only] full-frame raw-HHI contrast (N={len(dep)}/{len(defi)}, complete-CEX staking): Mann-Whitney p={mw.pvalue:.4f}  Cohen's d={d:+.3f}")
    results["depin_defi_contrast_fullframe_diagnostic"] = {"p": round(float(mw.pvalue), 4), "cohens_d": round(float(d), 3),
                                                           "n_depin": len(dep), "n_defi": len(defi)}


input_differences = []          # committed inputs that contradict each other; each one is a difference for the exit code


# ============================================================== comparison with the reference values
def reconcile(reference=REFERENCE):
    """Compare the results with the reference file. Returns the number of values that differ."""
    ref = json.load(open(reference))
    print("\n" + "=" * 70)
    print("COMPARISON with " + os.path.relpath(reference, A))
    print("=" * 70)
    print(f"  {'quantity':52}{'computed':>12}{'reference':>14}   note")
    off = 0
    for c in ref["values"]:
        x = results
        for k in c["path"]:
            x = x[k]
        ok = math.isfinite(x) and (x > c["above"] if "above" in c else abs(x - c["reference"]) <= c["tolerance"] + 1e-12)
        off += not ok
        shown = f"above {c['above']}" if "above" in c else str(c["reference"])
        print(f"  {c['quantity']:52}{x:>12}{shown:>14}   {'OK' if ok else 'DIFFERS'}")
    ms, rs, sc, iv = results["maturity_spec"], results["retention_spec"], results["sector_contrast_of_record"], results["insider_vectors_summary"]
    both = ms["depin_b"] > 0 and rs["depin_b"] > 0 and max(ms["depin_p"], rs["depin_p"]) < 0.05
    print(f"\n  DePIN coefficient: maturity-spec {ms['depin_b']:+.4f} (p={ms['depin_p']:.4f}), retention-spec {rs['depin_b']:+.4f} (p={rs['depin_p']:.4f}): "
          + ("positive and below 0.05 in both" if both else "NOT positive and below 0.05 in both"))
    print(f"  Under the {iv['n']} insider vectors: smallest coefficient {iv['smallest_depin_b']:+.4f}, largest p {iv['largest_depin_p']:.4f}")
    print(f"  Insider-retention in the powered model: p={rs['retention_p']:.4f} ({'not significant' if rs['retention_p'] >= 0.05 else 'SIGNIFICANT'} at 0.05)")
    h = sc["hhi_passthrough"]
    print(f"  Sector contrast, headline treatment: Cohen's d={h['cohens_d']:+.3f}, Mann-Whitney p={h['mann_whitney_p']:.4f} ({'below' if h['mann_whitney_p'] < 0.05 else 'NOT below'} 0.05)")
    return off


def main():
    print("\nB2 governance-concentration reproduction pipeline (2026-05-29)\n")
    input_differences.clear()
    computed = stage_hhi()
    frame, v3, new12 = load_frame_and_retention(computed)
    stage_models(frame)
    stage_insider_vectors(frame)
    stage_detautology()
    stage_distribution(frame, computed)
    off = reconcile() + len(input_differences)
    for d in input_differences:
        print("  DIFFERS " + d)
    out = os.path.join(ADIR, "reproduce_results_2026-05-29.json")
    json.dump(results, open(out, "w"), indent=1)
    print(f"\n[written] {os.path.relpath(out, A)}")
    print(f"[done] {off} value(s) differ from the reference file\n" if off else "[done] every value of the reference file comes back, and the committed vector of the sector contrast equals the holder lists; no /tmp dependency, no live-API calls. These are the values of the first publication\n")
    return 1 if off else 0


if __name__ == "__main__":
    raise SystemExit(main())
