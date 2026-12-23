#!/usr/bin/env python3
"""Grass's holding index, before and after exclusions, from the two tables in this folder. Run: python3 recompute_index.py [--check]"""
import csv, sys
from pathlib import Path
H = Path(__file__).resolve().parent
rows = [(r["address"], float(r["balance"])) for r in csv.DictReader(open(H / "GRASS_holders_2026-03-31.csv", encoding="utf-8"))]
out = {r["address"] for r in csv.DictReader(open(H / "GRASS_exclusions_2026-03-31.csv", encoding="utf-8"))}


def hhi(v):
    s = sum(v)
    return sum((x / s) ** 2 for x in v)


before, after = hhi([b for _, b in rows]), hhi([b for a, b in rows if a not in out])
total, removed = sum(b for _, b in rows), sum(b for a, b in rows if a in out)
print("holders %d, %.1f million GRASS of a supply of 1,000 million" % (len(rows), total / 1e6))
print("HHI before exclusions %.4f" % before)
print("HHI after removing %d addresses (%.0f%% of these balances) %.4f" % (len(out), 100 * removed / total, after))
if "--check" in sys.argv:
    ok = len(rows) == 1000 and total < 1e9 and "%.3f %.3f" % (before, after) == "0.103 0.023" and len(out) == 64
    print("ok   matches the paper: 0.103 and 0.023" if ok else "FAIL does not match the paper"); sys.exit(0 if ok else 1)
