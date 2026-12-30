"""By how much does a raw holder list overstate the HHI? Each saved raw list's HHI over the protocol's HHI after exclusions.

    python3 b2/paper/supplements/hhi_factors_from_raw_lists.py [--write | --check]

hhi_inflation_factors_2026-05-19.csv takes the value before the exclusions from the exclusions log. For seven protocols with
several logged steps (UNI, AXL, OP, IOTX, ENS, ZRO, MOR) that is the value before the last step, on a list that was partly cleaned
already, and six protocols without logged values are left out (LDO, CRV, COMP, BAL, HYPE, IO). Here the value before is always the
HHI of the raw list in data/raw/holder_lists/, and every list with an exclusion counts. The HHI after is the published one
(data/processed/regression_data_april2026.csv).

Render's saved list lacks its bridge, so its raw list is the 1,000 largest of both chains (RNDR_ETH and RENDER_SOL). On 17 lists the
first query had left out well-known exchange wallets, so their factors are a little too low. Writes hhi_factors_from_raw_lists.csv.
"""
import csv
import os
import statistics
import sys

ROOT = os.path.abspath(__file__)
while not os.path.exists(os.path.join(ROOT, "reproduce.py")):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import holder_hhi as H  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hhi_factors_from_raw_lists.csv")
BRIDGE = "0x3ee18b2214aff97000d974cf647e7c347e8fa585"          # Wormhole Token Bridge on Ethereum


def table():
    ex, out = H.exclusions(), []
    ex["RENDER"].add(BRIDGE)
    for r in H.rows_of(H.FRAME):
        t = r["token"]
        if t == "RENDER":
            both = [*H.holder_list("RNDR_ETH").items(), *H.holder_list("RENDER_SOL").items()]
            raw = dict(sorted(both, key=lambda x: -x[1])[:1000])
        else:
            raw = H.holder_list(t)
        n = sum(H.low(a) in ex.get(t, ()) for a in raw or ())
        if n:
            before = H.measures(raw.values())["hhi"]
            out.append({"token": t, "excluded_addresses": str(n), "hhi_raw_list": "%.6f" % before, "hhi_published": "%.6f" % float(r["hhi"]), "factor": "%.2f" % (before / float(r["hhi"]))})
    return sorted(out, key=lambda x: -float(x["factor"]))


def main(argv):
    rows = table()
    f = [float(r["factor"]) for r in rows]
    print("%d lists with an exclusion: median %.1f, maximum %.0f (%s), then %s" % (len(f), statistics.median(f), f[0], rows[0]["token"], ", ".join("%s %s" % (r["token"], r["factor"]) for r in rows[1:4])))
    print("below 1:", ", ".join("%s %s" % (r["token"], r["factor"]) for r in rows if float(r["factor"]) < 1) or "none")
    if "--write" in argv:
        with open(OUT, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    if "--check" in argv:
        same = rows == H.rows_of(OUT)
        print("hhi_factors_from_raw_lists.csv:", "equal" if same else "DIFFERS")
        return 0 if same else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
