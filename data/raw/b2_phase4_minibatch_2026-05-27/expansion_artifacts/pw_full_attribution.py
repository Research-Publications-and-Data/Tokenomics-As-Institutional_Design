#!/usr/bin/env python3
"""Polkawatch's validators by operator, and how many of Polkadot's 600 validators can be given a name.

    python3 pw_full_attribution.py [--fetch]

Uses the saved answers beside this file (pw_full_mapping.json) and asks Polkawatch again only with --fetch. A validator counts
when any of the five methods names it: the names on the chain, the registry of the validator programme, the funding accounts and
the display names (all in dot_final_synthesis.json, class best_class_v2), or Polkawatch's own list. Until December 29, 2026 the
list was joined to the names on the chain alone, which lost 28 validators that the funding accounts and the registry had named
(300 validators, 53.04 percent of the stake).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MAPPING = os.path.join(HERE, "pw_full_mapping.json")
CLIENT = "b2-replication/1.0 (pw_full_attribution.py)"
BASE = "https://polkadot-v2-api.polkawatch.app/ddp/operator"


def fetch():
    """One request for each operator of the saved overview; writes MAPPING."""
    overview = json.load(open(os.path.join(HERE, "pw_op_all_30.json")))
    operators = overview.get("operatorDistributionDetail", [])
    print(f"Total operators in Polkawatch overview: {len(operators)}", flush=True)
    all_mappings = {}  # validator address -> {"operator_id", "operator_name", ...}
    operator_validators = {}  # operator_id -> list of validator records
    for i, op in enumerate(operators, 1):
        op_id, op_name = op["Id"], op["ValidationGroup"]
        try:
            req = urllib.request.Request(f"{BASE}/{op_id}/all/30.json", headers={"User-Agent": CLIENT})
            with urllib.request.urlopen(req, timeout=20) as r:
                nodes = json.load(r).get("nodeDistributionDetail", [])
        except (urllib.error.URLError, OSError, ValueError) as e:
            print(f"  {i}/{len(operators)} no answer for {op_name}: {e}")
            continue
        operator_validators[op_id] = {"name": op_name, "n_polkawatch": op["Validators"], "validators": nodes}
        for n in nodes:
            all_mappings[n["Id"]] = {
                "operator_id": op_id,
                "operator_name": op_name,
                "validator_display": n.get("Validator", ""),
                "LastRegion": n.get("LastRegion", ""),
                "LastCountry": n.get("LastCountry", ""),
                "LastNetwork": n.get("LastNetwork", ""),
                "Nominators": n.get("Nominators", 0),
                "TokenRewards": n.get("TokenRewards", 0),
            }
        time.sleep(0.15)
    print(f"{len(all_mappings)} validators mapped to {len(operator_validators)} operators")
    with open(MAPPING, "w") as f:
        json.dump({
            "operators_total": len(operator_validators),
            "validators_mapped": len(all_mappings),
            "validator_to_operator": all_mappings,
            "operators_to_validators": {k: {"name": v["name"], "n_polkawatch": v["n_polkawatch"], "addresses": [n["Id"] for n in v["validators"]]}
                                        for k, v in operator_validators.items()},
        }, f, default=str, indent=2)


def main():
    if "--fetch" in sys.argv:
        fetch()
    listed = json.load(open(MAPPING))["validator_to_operator"]
    validators = json.load(open(os.path.join(HERE, "dot_final_synthesis.json")))["validators"]
    total = sum(v["bonded_total_dot"] for v in validators)
    sets = {
        "names on the chain": [v for v in validators if v["operator_class"] != "Unverified"],
        "the four earlier methods": [v for v in validators if v["best_class_v2"] != "Unverified"],
        "all five methods": [v for v in validators if v["best_class_v2"] != "Unverified" or v["address"] in listed],
    }
    print(f"Polkawatch's list: {len(listed)} validators, {sum(v['address'] in listed for v in validators)} of them among the {len(validators)}")
    for name, named in sets.items():
        print("  %-26s %3d validators, %.2f%% of the stake" % (name, len(named), 100 * sum(v["bonded_total_dot"] for v in named) / total))
    left = 100 - 100 * sum(v["bonded_total_dot"] for v in sets["all five methods"]) / total
    print("  %-26s %3d validators, %.2f%% of the stake" % ("without a name", len(validators) - len(sets["all five methods"]), left))


if __name__ == "__main__":
    main()
