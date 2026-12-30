"""Step 4: the computed columns of the finished dataset, made again from their inputs.

    python3 analysis/04_assemble_dataset.py [--write FILE]

data/processed/regression_data_april2026.csv holds documented inputs (allocation shares, revenue, incentives, valuations, with
their sources) and columns that are computed: the HHI and the top shares from the holder lists (step 1), insider_pct from the
team and investor shares, the logarithms, and the two subsidy ratios. This program computes them and compares them with the
file. It ends with exit code 1 on a difference that is not in KNOWN, which lists the values that were entered in another way.
It changes no committed table: --write puts the dataset with the computed columns into a new file.

The program of April 2026, which built a file of 36 rows, stands in release v1.0.7 and before.
"""
import csv
import math
import sys

import holder_hhi

# token -> why its stored value does not follow from the inputs in the same row
KNOWN = {
    "insider_pct": {**{t: "no split into team and investors" for t in ("ALGO", "DOT")},
                    **{t: "no allocation to insiders on record: 0, without a split" for t in ("HNT", "META", "TAO")},
                    "PUMP": "stored as 66.0, twice the 33.0 of team and investors"},
    "log_revenue": {t: "not filled in when the row was added" for t in ("DIMO", "WXM", "RENDER", "BONK", "ALGO", "DOT")},
    "log_fdv": {t: "not filled in when the row was added" for t in ("META", "HONEY", "IO", "ALGO", "DOT", "TAO")},
    "log_treasury": {}, "log_incentives": {},
    "subsidy_ratio": {"LPT": "no revenue on record in this source", "WLFI": "0 for no incentives, and no revenue either", "FXS": "0 for no incentives, and no revenue either", "HYPE": "0.001 is a placeholder: no incentives are on record"},
    "subsidy_ratio_onchain": {**{t: "0 for no emissions" for t in ("WLFI", "BONK", "FXS")}, "HYPE": "0.001 is a placeholder: no emissions are on record"},
    "top5_pct": {**{t: "entered from S18; the list gives another share with the same HHI" for t in ("FXS", "SNX", "GNO")}, "DOT": "a share of another total, see README.md"},
    "top10_pct": {**{t: "entered from S18; the list gives another share with the same HHI" for t in ("FXS", "SNX", "GNO")}, "DOT": "a share of another total, see README.md"},
    "top1_pct": {"DOT": "a share of another total, see README.md"}, "hhi": {},
}


import json          # noqa: E402
import os          # noqa: E402
STORED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "known_exceptions.json"), encoding="utf-8"))          # the stored values of the exceptions above


def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def computed(r, m):
    """The computed columns of one row, None where an input is missing."""
    team, inv, rev, inc = (num(r[k]) for k in ("team_pct", "investor_pct", "revenue_annual_usd", "incentives_annual_usd"))
    rev_on, em_on = num(r["revenue_onchain_usd"]), num(r["emissions_onchain_usd"])

    def ln(x):
        return math.log(x) if x is not None and x > 0 else None

    def ratio(a, b):
        return a / b if a is not None and b else None
    out = {"insider_pct": None if team is None or inv is None else team + inv, "log_revenue": ln(rev), "log_fdv": ln(num(r["fdv_usd"])),
           "log_treasury": ln(num(r["treasury_usd"])), "log_incentives": ln(inc), "subsidy_ratio": ratio(inc, rev), "subsidy_ratio_onchain": ratio(em_on, rev_on)}
    out.update({k: m[k] if m["source"] == "list" else num(r[k]) for k in ("hhi", "top1_pct", "top5_pct", "top10_pct")})
    return out


TOLERANCE = {"hhi": 1e-4, "top1_pct": 0.02, "top5_pct": 0.02, "top10_pct": 0.02}          # absolute; the other columns within 2 percent of the stored value, or 0.0005 where the value is very small


def main(argv):
    rows = holder_hhi.rows_of(holder_hhi.FRAME)
    measures = holder_hhi.all_protocols()
    unknown, listed, out = [], 0, []
    for r in rows:
        c = computed(r, measures[r["token"]])
        out.append(dict(r, **{k: repr(v) for k, v in c.items() if v is not None}))
        for k, v in c.items():
            s = num(r[k])
            if v is None and s is None:
                continue
            same = v is not None and s is not None and abs(v - s) <= TOLERANCE.get(k, max(0.02 * abs(s), 5e-4))
            if not same and r["token"] in KNOWN[k]:
                want = STORED[k].get(r["token"])          # the stored value of a known exception is pinned, so that a change of it is a difference
                if (s is None) == (want is None) and (s is None or abs(s - want) <= 1e-9 * max(1, abs(want))):
                    listed += 1
                else:
                    unknown.append("%s %s: stored %s, but the known exception has %s" % (r["token"], k, r[k] or "nothing", want))
            elif not same:
                unknown.append("%s %s: stored %s, computed %s" % (r["token"], k, r[k] or "nothing", v))
    if len({r["token"] for r in rows}) != len(rows):
        unknown.append("a token stands twice in the dataset")
    if "--write" in argv:
        with open(argv[argv.index("--write") + 1], "x", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, list(rows[0]))
            w.writeheader()
            w.writerows(out)
    print("%d rows, %d computed columns: %d stored values were entered in another way (KNOWN), %d differ" % (len(rows), len(KNOWN), listed, len(unknown)))
    for u in unknown:
        print("  DIFFERS", u)
    return 1 if unknown else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
