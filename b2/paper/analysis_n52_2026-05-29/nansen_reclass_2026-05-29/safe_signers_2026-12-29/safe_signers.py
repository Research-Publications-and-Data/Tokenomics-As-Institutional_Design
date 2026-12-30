#!/usr/bin/env python3
"""Who signs for the Safes among the ten largest holders? Read from the chains, and one rule for all of them.

    python3 safe_signers.py <package dir> <out.json>            asks public nodes (no key needed) and writes the file
    python3 safe_signers.py <package dir> <out.json> --check    asks nobody: takes the chain's answers out of the file and draws every conclusion again
Both paths can be left out here: the package is found from this folder, and the file is safe_signers.json beside this program. --vector=<csv> also writes the insiders of ten by protocol, in the form of insider_retention_vector_v4_traced_2026-05-30.csv (with --check it compares).

THE RULE. The paper counts a Safe as an insider only when its deployer or its signers lead to the project's team, its founder, or a named investor (Section 3.4).
By signers this means here: the signers that a Safe shares with ONE Safe of the project are enough to move one of the two. The Safes of the project are
  - the Safes that the package's exclusions log gives to the project,
  - the Safes that answer owner() of a contract that the log gives to the project, and
  - for Aave, ENS, Livepeer and Gitcoin, which have a Safe to be judged and few or none in the log, what Nansen's labels of June 2026 give to the project by name (LABELED).
An exchange's wallet, a burn address and Morpho's contract stand in the log too. They are not the project's. Taking every Safe that a public label gives to a project by name, for all protocols, changes no verdict (checked on December 29,
2026). It would only tie the reward Safes of Anyone and Rocket Pool to their projects, and those are distributors by name, so they are not insiders. Polygon has no Safe on record to compare with.
What a public label or the deployer trace of May 30, 2026 had shown stays as it was. A Safe that was counted "by default" and has no such signers is no longer counted.

THE LISTS. "may": the ten largest holders on the lists of March 30 to April 1, 2026, labeled on May 29, 2026, on which the classification of record was made (survivors_2026-05-29.json, the 35
protocols of the traced table). "april": the ten largest holders of April 2026, on which the three-tier coding was made (insider_classification.csv). Chains: Ethereum, Arbitrum, Optimism, Polygon.
THE BLOCK. The last block of each chain at or before May 29, 2026, 03:00:00 UTC, the day of the entity labels. Signers change: Livepeer's 0x2be5a5ce has another first signer today. So the program asks a
second time, at the block of each list (LIST_BLOCK: the block at which the list equals its chain), and compares the verdicts. They are the same.

Why it was written (December 29, 2026): five Safes were counted by default because nobody had traced them, and eleven were called independent because no signer had a label. The
second reader of the paper found that WeatherXM's treasury contract belongs to a Safe whose signers also sign for five of WeatherXM's ten largest holders. Asked of every list, the
same question showed it for DIMO, GEODNET, Morpheus AI and Maple Finance too."""
import collections, csv, datetime, json, re, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent; given = [a for a in sys.argv[1:] if not a.startswith("--")]; CHECK = "--check" in sys.argv; VECTOR = next((Path(a[9:]) for a in sys.argv if a.startswith("--vector=")), None)
PKG, OUT = map(Path, given) if given else (next(d for d in HERE.parents if (d / "reproduce.py").exists()), HERE / "safe_signers.json")
RE = PKG / "b2/paper/analysis_n52_2026-05-29/nansen_reclass_2026-05-29"
MOMENT = 1780023600          # 2026-05-29T03:00:00Z
NODES = {"ethereum": ["https://gateway.tenderly.co/public/mainnet", "https://eth-pokt.nodies.app", "https://eth-mainnet.public.blastapi.io"],
         "arbitrum": ["https://arbitrum-one.public.blastapi.io", "https://1rpc.io/arb", "https://arb-pokt.nodies.app"],
         "optimism": ["https://gateway.tenderly.co/public/optimism", "https://mainnet.optimism.io", "https://op-pokt.nodies.app"],
         "polygon": ["https://gateway.tenderly.co/public/polygon", "https://polygon.drpc.org"]}
HEAD = {"Content-Type": "application/json", "User-Agent": "cz-evidence/1.0 (source acquisition)"}
MULTICALL = "0xca11bde05977b3631167028862be2a173976ca11"; GET_OWNERS, GET_THRESHOLD, OWNER = "a0e67e2b", "e75235b8", "8da5cb5b"
NOT_THE_PROJECTS = re.compile(r"class 5|cex|exchange|kucoin|burn|^morpho$", re.I)
LIST_BLOCK = {"AAVE": ("2026-03-30", 24773860), "ANYONE": ("2026-03-30", 24773860), "COMP": ("2026-03-30", 24773860), "DIMO": ("2026-04-01", 84983981), "ENS": ("2026-03-30", 24773860), "ETHFI": ("2026-03-30", 24773860), "GEOD": ("2026-03-30", 84897581), "GMX": ("2026-03-30", 447391705), "GRT": ("2026-03-30", 24773860), "LDO": ("2026-03-31", 24781026), "LPT": ("2026-03-30", 447391705), "MOR": ("2026-03-31", 447736930), "MPL_SYRUP": ("2026-03-30", 24773860), "POL": ("2026-03-30", 24773860), "RPL": ("2026-03-30", 24773860), "WXM": ("2026-03-30", 447391705), "ZRO": ("2026-04-01", 24788192)}
LABELED = {"GTC": {"0x6eede31a2a15340342b4bcb3039447d457ac7c4b": "labeled Gitcoin O80"}, "ENS": {"0x91c32893216de3ea0a55abb9851f581d4503d39b": "labeled ENS DAO: MetaGov Multisig"}, "LPT": {"0xcfe1ed2d133fbb488929edc15eee5812f5dc8877": "labeled Livepeer: LPT Multisig"},
           "AAVE": {a: "labeled AAVE Multisig" for a in ("0xc9480602f77769c7a1e67011edea533bc8ac9fbe", "0x6a4db4b375592a1fa59af7579d8aba8a46513402", "0xf2dc1f50951f9b34674da3bb101eb48cce6be213")}}          # Nansen's labels in the review of June 2026
NO_NAME = re.compile(r"^\s*(multisig|safeproxy|gnosis ?safe ?proxy|token vault)?\s*(\[0x[0-9a-f]+\])?\s*$", re.I)          # a label that names nobody
NEW_LIST = {"GRASS", "HNT", "JUP", "W", "MKR", "TEC"}          # their lists of April and May 2026 were not the token's largest holders. They are coded on their corrected lists (insider_coding.json), which have no Safe
low = str.lower; evm = lambda a: a.startswith("0x") and len(a) == 42


# ---------------------------------------------------------------- the chain
def rpc(chain, method, params, turns=4):
    last = None
    for k in range(turns):
        for u in NODES[chain]:
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(), headers=HEAD), timeout=40))
                if r.get("result") is not None: return r["result"]
                last = "%s: %s" % (u, str(r.get("error"))[:120])
            except Exception as e: last = "%s: %s" % (u, str(e)[:120])
        time.sleep(1 + 2 * k)
    raise RuntimeError("%s %s" % (chain, last))


def block_at(chain, moment):
    stamp = lambda b: int(rpc(chain, "eth_getBlockByNumber", [hex(b), False])["timestamp"], 16)
    hi = int(rpc(chain, "eth_blockNumber", []), 16); step = 1000; lo = hi - step
    while stamp(lo) > moment: hi = lo; step *= 4; lo = max(1, lo - step)
    while hi - lo > 1:
        mid = (hi + lo) // 2; lo, hi = (mid, hi) if stamp(mid) <= moment else (lo, mid)
    return lo, stamp(lo)


def ask(chain, addresses, selector, block):
    """The raw answer of each address to one function without arguments, through Multicall3. b"" when the address does not know the function."""
    word = lambda n: format(n, "064x")
    if len(addresses) > 25: return ask(chain, addresses[:25], selector, block) + ask(chain, addresses[25:], selector, block)
    if not addresses: return []
    calls = [word(int(a, 16)) + word(1) + word(96) + word(4) + selector.ljust(64, "0") for a in addresses]; heads = "".join(word(32 * len(calls) + sum(len(c) // 2 for c in calls[:i])) for i in range(len(calls)))
    try: h = rpc(chain, "eth_call", [{"to": MULTICALL, "data": "0x82ad56cb" + word(32) + word(len(calls)) + heads + "".join(calls)}, hex(block)], 2)
    except RuntimeError:          # one contract that burns all gas spoils the bundle: halve it until it stands alone
        if len(addresses) == 1: return [b""]
        m = len(addresses) // 2; return ask(chain, addresses[:m], selector, block) + ask(chain, addresses[m:], selector, block)
    b = bytes.fromhex(h[2:]); at = lambda o: int.from_bytes(b[o:o + 32], "big"); base = at(0) + 32; out = []
    for i in range(len(addresses)):
        t = base + at(base + 32 * i); d = t + at(t + 32); out.append(b[d + 32:d + 32 + at(d)] if at(t) else b"")
    return out


def owners(b):
    n = int.from_bytes(b[32:64], "big")
    return ["0x" + b[64 + 32 * i + 12:96 + 32 * i].hex() for i in range(n)] if len(b) >= 96 and int.from_bytes(b[:32], "big") == 32 and 0 < n <= 60 and len(b) >= 64 + 32 * n else []


number = lambda b: int.from_bytes(b, "big") if len(b) == 32 else None
address = lambda b: "0x" + b[12:].hex() if len(b) == 32 and b[:12] == b"\0" * 12 and any(b[12:]) else None


def read(chain, addresses, block):
    o, t, w = (ask(chain, addresses, s, block) for s in (GET_OWNERS, GET_THRESHOLD, OWNER))
    return {a: {"owners": owners(x), "threshold": number(y)} if owners(x) else {"owner()": address(z)} for a, x, y, z in zip(addresses, o, t, w)}


# ---------------------------------------------------------------- the lists, the log and the traced table
LOG = collections.defaultdict(dict)
for r in csv.DictReader(open(PKG / "data/processed/exclusions_log.csv", encoding="utf-8")):
    if evm(r["address"]): LOG[r["token"].upper()][low(r["address"])] = r["identity"]
TABLE = {}
for r in csv.DictReader(open(RE / "b2_nansen_insider_classification_v4_TRACED_2026-05-30.csv", encoding="utf-8")): TABLE.setdefault(r["frame_token"], {})[int(r["rank"])] = r
VERDICT = json.load(open(RE / "b2_followon_c_safe_verdicts_2026-05-30.json"))
SURV = json.load(open(RE / "survivors_2026-05-29.json")); LISTS = collections.defaultdict(dict)
for t in TABLE: LISTS[t]["may"] = (SURV[t]["chain"], [(int(x["rank"]), x["address_lc"], float(x["share"])) for x in SURV[t]["survivors"]])
for r in csv.DictReader(open(PKG / "data/processed/insider_classification.csv", encoding="utf-8")):
    LISTS[r["token"]].setdefault("april", (r["chain"], []))[1].append((int(r["post_exclusion_rank"]), low(r["address"]), float(r["share"])))
CHAIN = {t: next(c for c, _ in v.values()) for t, v in LISTS.items()}; TOKENS = sorted(t for t in LISTS if CHAIN[t] in NODES)
CONTRACTS = {t: {a: "exclusions log: " + i for a, i in LOG[t].items() if not NOT_THE_PROJECTS.search(i)} | {a: l + " by Nansen (June 2026)" for a, l in LABELED.get(t, {}).items()} for t in TOKENS}

if CHECK:
    OLD = json.load(open(OUT)); BLOCKS, RAW, WHEN, THEN = OLD["blocks"], OLD["chain_answers"], OLD["asked_at"], OLD["chain_answers_on_the_days_of_the_lists"]
else:
    WHEN = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"); BLOCKS, RAW = {}, {c: {} for c in NODES}
    for c in NODES: b, s = block_at(c, MOMENT); BLOCKS[c] = {"number": b, "time": datetime.datetime.fromtimestamp(s, datetime.timezone.utc).isoformat()}
    for c in NODES:
        want = sorted({a for t in TOKENS if CHAIN[t] == c for _, L in LISTS[t].values() for _, a, _ in L if evm(a)} | {a for t in TOKENS if CHAIN[t] == c for a in CONTRACTS[t]}); got = read(c, want, BLOCKS[c]["number"])
        more = sorted({x["owner()"] for x in got.values() if x.get("owner()")} - set(want)); got.update(read(c, more, BLOCKS[c]["number"])); RAW[c] = {a: x for a, x in sorted(got.items()) if any(x.values())}
        print("%-9s block %d (%s): %d addresses asked, %d Safes" % (c, BLOCKS[c]["number"], BLOCKS[c]["time"], len(got), sum("owners" in x for x in got.values())), flush=True)
    THEN = {}          # the same questions at the block of each list: its Safes, the contracts of the project and their owners
    for t, (_, b) in LIST_BLOCK.items():
        c = CHAIN[t]; want = sorted({a for _, a, _ in LISTS[t]["may"][1] if "owners" in RAW[c].get(a, {})} | {a for a in CONTRACTS[t] if a in RAW[c]}); got = read(c, want, b); got.update(read(c, sorted({x["owner()"] for x in got.values() if x.get("owner()")} - set(want)), b))
        THEN[t] = {a: x for a, x in sorted(got.items()) if any(x.values())}

# ---------------------------------------------------------------- the conclusions
def by_signers(t, A):
    """{Safe among the ten largest: do its signers lead to a Safe of the project?} by the answers A."""
    own = {a for a in CONTRACTS[t] if "owners" in A.get(a, {})} | {h for a in CONTRACTS[t] if (h := A.get(a, {}).get("owner()")) and "owners" in A.get(h, {})}
    return {a: a in own or any(len(set(A[a]["owners"]) & set(A[p]["owners"])) >= min(A[a]["threshold"], A[p]["threshold"]) for p in own if p != a) for _, a, _ in LISTS[t]["may"][1] if "owners" in A.get(a, {})}


DAYS = {"safes": 0, "same_verdict": 0, "other_verdict": {}, "other_signers_or_threshold": {}}
for t in LIST_BLOCK:
    now, then = by_signers(t, RAW[CHAIN[t]]), by_signers(t, THEN[t])
    for a, v in now.items():
        DAYS["safes"] += 1; x, y = RAW[CHAIN[t]][a], THEN[t].get(a, {}); DAYS["same_verdict"] += v == then.get(a)
        if v != then.get(a): DAYS["other_verdict"].setdefault(t, []).append(a)
        if (set(x["owners"]), x["threshold"]) != (set(y.get("owners", [])), y.get("threshold")): DAYS["other_signers_or_threshold"].setdefault(t, []).append(a)
PROJECT, SAFES, COUNTS = {}, [], {}
for t in TOKENS:
    A = RAW[CHAIN[t]]; own = {}
    for a, why in CONTRACTS[t].items():
        x = A.get(a, {}); h = x.get("owner()")
        if "owners" in x: own[a] = why
        elif h and "owners" in A.get(h, {}): own.setdefault(h, "owner() of %s, %s" % (a, why))
    PROJECT[t] = {a: {"why": w, "signers": A[a]["owners"], "needed": A[a]["threshold"]} for a, w in own.items()}; seen = {}
    for name, (_, L) in LISTS[t].items():
        for rank, a, share in L:
            if "owners" in A.get(a, {}): seen.setdefault(a, {}).update({"rank_" + name: rank, "share_" + name: share})
    for a, s in seen.items():
        x = A[a]; row = TABLE.get(t, {}).get(s.get("rank_may"), {}); label = re.sub(r"[^\x20-\x7e]", "", row.get("nansen_label") or "").strip(); by = row.get("traced_source")
        shared = [{"with": p, "signers": n, "needed_there": q["needed"], "needed_here": x["threshold"]} for p, q in PROJECT[t].items() if p != a and (n := len(set(x["owners"]) & set(q["signers"])))]
        tie = a in own or any(z["signers"] >= min(z["needed_there"], z["needed_here"]) for z in shared); named = bool(label) and not NO_NAME.match(label); before = row.get("insider_traced") == "True"
        if before and not named and by != "trace_team_confirmed": by = "nobody traced it, counted by default"          # five Safes; the release after v1.0.7 names them so in the table too
        how = "the exclusions log" if a in LOG[t] else "signers" if tie else "a public label" if named else "deployer or first funder" if by == "trace_team_confirmed" else None
        e = {"token": t, "address": a, **s, "signers": x["owners"], "needed": x["threshold"], "shared_with_the_projects_safes": shared, "public_label": label or None, "names_somebody": named, "leads_to_the_project_by": how}
        if "rank_may" in s: e.update({"counted_on_may_30": before, "source_on_may_30": by, "verdict_of_the_deployer_trace": VERDICT.get("%s#%d" % (t, s["rank_may"]), {}).get("verdict"), "insider": tie or (before and by != "nobody traced it, counted by default")})
        SAFES.append(e)
    if t in TABLE and t not in NEW_LIST:
        mine = {e["rank_may"]: e for e in SAFES if e["token"] == t and "rank_may" in e}; was = {k for k, r in TABLE[t].items() if r["insider_traced"] == "True"}; now = {k for k in TABLE[t] if (mine[k]["insider"] if k in mine else k in was)}
        if now != was: COUNTS[t] = {"before": len(was), "after": len(now), "in": [TABLE[t][k].get("address") or mine[k]["address"] for k in sorted(now - was)], "out": [mine[k]["address"] for k in sorted(was - now)]}
bare = [e for e in SAFES if "rank_may" in e and not e["names_somebody"] and e["token"] not in NEW_LIST]; no = [e for e in SAFES if not e["leads_to_the_project_by"] and e["token"] not in NEW_LIST]
per = lambda L: dict(sorted(collections.Counter(e["token"] for e in L).items()))
SUM = {"safes_without_a_public_name": len(bare), "of_them_the_projects_by_signers": per([e for e in bare if e["leads_to_the_project_by"] == "signers"]), "of_them_the_projects_by_deployer_or_first_funder": per([e for e in bare if e["leads_to_the_project_by"] == "deployer or first funder"]),
       "of_them_without_a_tie": per([e for e in bare if not e["leads_to_the_project_by"]]), "called_independent_on_may_30": sum(e.get("verdict_of_the_deployer_trace") == "independent" for e in SAFES),
       "of_these_the_projects_by_signers": per([e for e in SAFES if e.get("verdict_of_the_deployer_trace") == "independent" and e["leads_to_the_project_by"] == "signers"]), "addresses_without_a_tie_on_either_list": {t: sorted(e["address"] for e in no if e["token"] == t) for t in per(no)}}
COS = {}          # one signer in several Safes without a tie: how many Safes on the whole list have it, and who signs beside it? (a lock-up with a co-signer looks like this)
for t in sorted({e["token"] for e in no}):
    for z, n in collections.Counter(x for e in no if e["token"] == t for x in e["signers"]).items():
        if n < 2: continue
        L = [(low(r["address"]), float(r["balance"])) for r in csv.DictReader(open(PKG / ("data/raw/holder_lists/%s_holders.csv" % t), encoding="utf-8"))]; total = sum(b for _, b in L); bal = dict(L)
        if CHECK: got = OLD["one_signer_in_many_safes"][t]["answers"]
        else: a = [x for x, _ in L if evm(x)]; got = {x: {"owners": owners(o), "threshold": number(h)} for x, o, h in zip(a, ask(CHAIN[t], a, GET_OWNERS, BLOCKS[CHAIN[t]]["number"]), ask(CHAIN[t], a, GET_THRESHOLD, BLOCKS[CHAIN[t]]["number"])) if z in owners(o)}
        beside = {x: [p for p, q in PROJECT[t].items() if set(v["owners"]) - {z} & set(q["signers"])] for x, v in got.items()}
        COS[t] = {"signer": z, "safes": len(got), "percent_of_the_listed_balance": round(100 * sum(bal[x] for x in got) / total, 2), "two_of_two": sum((v["threshold"], len(v["owners"])) == (2, 2) for v in got.values()), "beside_a_signer_of_a_safe_of_the_project": {x: p for x, p in beside.items() if p}, "answers": got}
RES = {"what": "The signers of every Safe among the ten largest holders, and of the projects' own Safes, read from the chains (safe_signers.py). The rule stands in the head of the program.", "asked_at": WHEN, "blocks": BLOCKS, "days_and_blocks_of_the_lists": {t: {"day": d, "block": b} for t, (d, b) in LIST_BLOCK.items()}, "summary": SUM, "verdicts_on_the_days_of_the_lists": DAYS,
       "insiders_of_ten_in_the_classification_of_record": COUNTS, "the_projects_safes": {t: v for t, v in PROJECT.items() if v}, "safes": SAFES, "one_signer_in_many_safes": COS, "chain_answers": RAW, "chain_answers_on_the_days_of_the_lists": THEN}
print("Safes without a public name among the ten largest holders on the lists of March 30 to April 1, 2026, labeled on May 29, 2026: %d. The project's by their signers %s, by deployer or first funder %s, without a tie %s" % (len(bare), SUM["of_them_the_projects_by_signers"], SUM["of_them_the_projects_by_deployer_or_first_funder"], SUM["of_them_without_a_tie"]))
print("of the %d called independent on May 30, 2026, the signers lead to the project for %s" % (SUM["called_independent_on_may_30"], SUM["of_these_the_projects_by_signers"])); print("insiders of ten in the classification of record:", {t: "%d -> %d" % (v["before"], v["after"]) for t, v in COUNTS.items()})
for t, c in COS.items(): print("%s: signer %s stands in %d Safes on the list (%d of them two of two), %.2f percent of its balance; beside a signer of the project's in %s" % (t, c["signer"][:10], c["safes"], c["two_of_two"], c["percent_of_the_listed_balance"], {x[:10]: [q[:10] for q in p] for x, p in c["beside_a_signer_of_a_safe_of_the_project"].items()}))
print("on the days of the lists (March 30 to April 1, 2026) the signers give the same verdict for %d of %d Safes among the ten largest holders; other signers or another threshold then: %s" % (DAYS["same_verdict"], DAYS["safes"], {t: [a[:10] for a in v] for t, v in DAYS["other_signers_or_threshold"].items()}))
INS = {t: {k: r["insider_traced"] == "True" for k, r in v.items()} for t, v in TABLE.items()}
def vector(ins): return ["token,insider_count,n_top10,insider_count_frac,insider_balance_frac"] + ["%s,%d,%d,%s,%s" % (t, sum(v.values()), len(v), round(sum(v.values()) / len(v), 4), round(sum(float(TABLE[t][k]["share"]) for k in v if v[k]) / sum(float(TABLE[t][k]["share"]) for k in v), 4)) for t, v in sorted(ins.items())]
known = open(RE / "insider_retention_vector_v4_traced_2026-05-30.csv", encoding="utf-8").read().split(); assert vector(INS) == known, "the vector of May 30, 2026 does not come back from the traced table"          # the control
for e in SAFES:
    if "rank_may" in e and e["token"] not in NEW_LIST: INS[e["token"]][e["rank_may"]] = e["insider"]
lines = "\n".join(vector(INS)) + "\n"
if CHECK:
    same = json.loads(json.dumps(RES)) == OLD; print("the file again from the chain's stored answers:", "EQUAL" if same else "DIFFERENT")
    if VECTOR: v = open(VECTOR, encoding="utf-8").read() == lines; print("the vector:", "EQUAL" if v else "DIFFERENT"); same = same and v
    sys.exit(0 if same and DAYS["same_verdict"] == DAYS["safes"] else 1)
json.dump(RES, open(OUT, "w"), indent=1)
if VECTOR: open(VECTOR, "w", encoding="utf-8").write(lines)
