"""Every check of this package that once passed on wrong data gets wrong data here, and has to refuse it.

    python3 tests/test_checks_refuse_wrong_data.py          (about two minutes; numpy, scipy, pandas, matplotlib)

Each case runs the real program in a copy of the package in which one file is changed. The copy is made of links, so nothing in
the package itself is written: the folders on the way to a changed or written file are real folders, and these files are real files.
"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
X = "b2/paper/analysis_n52_2026-05-29/"
FRAME = "data/processed/regression_data_april2026.csv"
LOG = "data/processed/exclusions_log.csv"
UNIFIED = X + "new12_unified_exclusions_2026-05-29.csv"
RETENTION = X + "new12_retention_vector_2026-05-29.csv"
VECTOR = X + "sector_contrast_hhi_vectors_2026-06-02.csv"
REFERENCE = X + "reference_values.json"
RESULTS = X + "reproduce_results_2026-05-29.json"
A3 = X + "nansen_reclass_2026-05-29/staking_audit/a3_pca_tighten_apply_2026-05-30.py"
A3_OUT = X + "nansen_reclass_2026-05-29/staking_audit/a3_pca_tighten_results_2026-05-30.json"
AUDIT = X + "b2_apply_cex_audit_2026-05-31.py"
CONSOLIDATED = X + "b2_pca_exclusions_consolidated_2026-05-29.csv"
FIGURE = "b2/paper/figures/gen_sector_3class_n52.py"


def cell(text, token, column, value):
    """The CSV text with one cell of one token changed."""
    lines = text.split("\n")
    names = next(csv.reader([lines[0]]))
    key = names.index("token")
    for i, line in enumerate(lines[1:], 1):
        row = next(csv.reader([line]), None)
        if row and row[key] == token:
            row[names.index(column)] = value
            lines[i] = ",".join('"%s"' % c.replace('"', '""') if "," in c or '"' in c else c for c in row)
            return "\n".join(lines)
    raise AssertionError("no row for " + token)


class Copy:
    """A copy of the package in a temporary folder. `changed` maps a path to its new text, `written` names files that the
    program writes: both become real files, everything else is a link. The programs of analysis/ are copied too: Python looks
    for a module beside the real file of a program, so through a link holder_hhi would read the package and not the copy."""

    def __init__(self, changed=(), written=()):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        self.changed, self.real = dict(changed), set(dict(changed)) | set(written) | {"analysis/" + p.name for p in (ROOT / "analysis").glob("*.py")}
        self.link(Path("."))

    def link(self, rel):
        inside = {Path(p) for p in self.real}
        for entry in sorted((ROOT / rel).iterdir()):
            r = rel / entry.name
            if entry.name in (".git", "__pycache__"):
                continue
            if any(r in p.parents for p in inside):
                (self.root / r).mkdir()
                self.link(r)
            elif r in inside:
                (self.root / r).write_text(self.changed.get(str(r), entry.read_text(encoding="utf-8")), encoding="utf-8")
            else:
                (self.root / r).symlink_to(entry, target_is_directory=entry.is_dir())
        for p in inside:          # a file that the package does not have yet
            if p.parent == rel and not (ROOT / p).exists() and str(p) in self.changed:
                (self.root / p).write_text(self.changed[str(p)], encoding="utf-8")

    def run(self, program, *args, cwd="."):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLCONFIGDIR=str(self.root))
        return subprocess.run([sys.executable, str(self.root / program), *args], cwd=self.root / cwd, env=env, capture_output=True, text=True)

    def text(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")


def original(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class Harness(unittest.TestCase):
    """reproduce.py ended with exit code 0, and said that the finding holds, whatever it computed."""

    def run_with(self, changed):
        return Copy(changed, [RESULTS]).run("reproduce.py")

    def test_passes_on_the_committed_data(self):
        r = self.run_with({})
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr)
        self.assertNotIn("DIFFERS", r.stdout)

    def test_refuses_a_changed_hhi_in_the_dataset(self):
        r = self.run_with({FRAME: cell(original(FRAME), "AAVE", "hhi", "0.9")})
        self.assertEqual(r.returncode, 1, r.stdout[-1500:])
        self.assertIn("49            50   DIFFERS", r.stdout)

    def test_refuses_a_changed_balance_in_a_raw_list(self):
        path = "data/raw/holder_lists/GEOD_holders.csv"
        lines = original(path).split("\n")
        names = next(csv.reader([lines[0]]))
        row = next(csv.reader([lines[500]]))          # a small holder that no exclusion names
        row[names.index("balance")] = "1e12"
        r = self.run_with({path: "\n".join(lines[:500] + [",".join(row)] + lines[501:])})
        self.assertEqual(r.returncode, 1, r.stdout[-1500:])

    def test_refuses_a_missing_exclusion(self):
        r = self.run_with({f: "\n".join(line for line in original(f).split("\n") if not line.startswith("LPT,")) for f in (LOG, CONSOLIDATED)})
        self.assertEqual(r.returncode, 1, r.stdout[-1500:])

    def test_refuses_a_changed_reference_value(self):
        d = json.loads(original(REFERENCE))
        next(v for v in d["values"] if v["quantity"] == "maturity-spec DePIN p")["reference"] = 0.2
        r = self.run_with({REFERENCE: json.dumps(d)})
        self.assertEqual(r.returncode, 1, r.stdout[-1500:])

    def test_says_nothing_good_when_the_finding_is_gone(self):
        text = original(FRAME)
        for t in ("LPT", "WXM", "HNT", "ATH", "POKT", "IOTX", "GEOD"):
            text = cell(text, t, "revenue_annual_usd", "")          # leaves the models without most of their concentrated DePIN rows
        r = self.run_with({FRAME: text})
        self.assertEqual(r.returncode, 1)
        self.assertIn("NOT positive and below 0.05 in both", r.stdout)


class SectorContrast(unittest.TestCase):
    """The companion script printed the expected values beside the computed ones and never compared them."""

    def test_refuses_a_changed_vector(self):
        r = Copy({VECTOR: cell(original(VECTOR), "CRV", "hhi_passthrough", "0.012628")}).run(X + "b2_sector_contrast_reproduce_2026-06-02.py")
        self.assertEqual(r.returncode, 1, r.stdout[-1500:] + r.stderr)
        self.assertIn("DIFFERS", r.stdout)


class FamilyWise(unittest.TestCase):
    """The gate tested the statistics and the order of the p-values, not the adjusted p-values and the decisions."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / "exhibits"))
        sys.dont_write_bytecode = True
        import romano_wolf_stepdown as a
        import romano_wolf_stepdown_sector_mw as b
        self.drivers = ((a, "romano_wolf_results.json"), (b, "romano_wolf_results_sector_mw.json"))
        self.gate = a.gate_on_registered

    def test_the_committed_results_pass(self):
        for driver, name in self.drivers:
            m = json.loads(original("exhibits/" + name))["members"]
            self.assertEqual(set(self.gate(m, driver.REGISTERED).values()), {True}, name)

    def test_a_turned_decision_fails(self):
        driver, name = self.drivers[1]
        m = json.loads(original("exhibits/" + name))["members"]
        m["sector"].update(**{"p_romano_wolf_minP": 0.049, "survives_fwer_0.05": True})          # what one changed Hyperliquid cell gave
        self.assertEqual(set(self.gate(m, driver.REGISTERED).values()), {False})


class RegressionStep(unittest.TestCase):
    """The integrity check of analysis/05_09_regressions.py asked for a value, not for a possible or a right one."""

    PROGRAM = "analysis/05_09_regressions.py"

    def test_passes_on_the_committed_data(self):
        r = Copy().run(self.PROGRAM)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_refuses_an_hhi_of_two(self):
        r = Copy({FRAME: cell(original(FRAME), "ENS", "hhi", "2")}).run(self.PROGRAM)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("hhi outside 0 to 1: ENS", r.stderr)

    def test_refuses_a_possible_but_wrong_hhi(self):
        r = Copy({FRAME: cell(original(FRAME), "ENS", "hhi", "0.09")}).run(self.PROGRAM)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ENS: HHI 0.09, its list gives", r.stderr)

    def test_steps_1_and_4_refuse_it_too(self):
        c = Copy({FRAME: cell(original(FRAME), "ENS", "hhi", "0.09")})
        self.assertEqual([c.run("analysis/01_compute_hhi.py").returncode, c.run("analysis/04_assemble_dataset.py").returncode], [1, 1])

    def test_steps_1_and_4_pass_on_the_committed_data(self):
        c = Copy()
        self.assertEqual([c.run("analysis/01_compute_hhi.py").returncode, c.run("analysis/04_assemble_dataset.py").returncode], [0, 0])


class FigureGuard(unittest.TestCase):
    """The guard asked only whether some holder-measured row is left."""

    OUT = ["b2/paper/figures/fig_sector_3class_n52.png", "b2/paper/figures/fig_sector_3class_n52.pdf"]

    def run_with(self, changed):
        c = Copy(changed)
        # the program writes its two pictures: give it a real folder without them
        figures = c.root / "b2/paper/figures"
        if figures.is_symlink() or any(p.is_symlink() for p in figures.parents if c.root in p.parents):
            c = Copy(dict(changed, **{"b2/paper/figures/.written_by_the_test": ""}))
        for f in self.OUT:
            (c.root / f).unlink(missing_ok=True)
        return c, c.run(FIGURE)

    def test_draws_on_the_committed_data(self):
        c, r = self.run_with({})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(all((c.root / f).stat().st_size > 10000 for f in self.OUT))

    def test_refuses_holder_tokens_marked_as_governance_tokens(self):
        text = original(FRAME)
        for t in ("WLFI", "ENA", "PUMP", "JTO", "KMNO"):          # BONK stays: "some holder row is left"
            text = cell(text, t, "measurement_type", "governance_token")
        c, r = self.run_with({FRAME: text})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("holder-measured tokens are ['BONK']", r.stderr)

    def test_refuses_a_missing_row(self):
        text = "\n".join(line for line in original(FRAME).split("\n") if ",GEOD," not in line)
        c, r = self.run_with({FRAME: text})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("class sizes", r.stderr)


class ExclusionScripts(unittest.TestCase):
    """The script of May 30 looked for one marker, the exchange audit of May 31 for a word that no row carries."""

    def addresses(self, text):
        return sorted((r["token"], r["address"].lower()) for r in csv.DictReader(text.splitlines()))

    def test_may_30_adds_the_addresses_that_are_missing_and_no_other(self):
        lines = original(UNIFIED).split("\n")
        gone = [i for i, line in enumerate(lines) if "a3_pca_tighten_2026-05-30" in line][3:]          # three of them stay, and so does the marker
        c = Copy({UNIFIED: "\n".join(line for i, line in enumerate(lines) if i not in gone)}, [FRAME, RETENTION, A3_OUT])
        r = c.run(A3)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.addresses(c.text(UNIFIED)), self.addresses(original(UNIFIED)))
        c.run(A3)
        self.assertEqual(self.addresses(c.text(UNIFIED)), self.addresses(original(UNIFIED)))

    def test_may_31_changes_nothing_on_a_second_run(self):
        c = Copy({}, [LOG, CONSOLIDATED, FRAME])
        r = c.run(AUDIT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([c.text(p) for p in (LOG, CONSOLIDATED, FRAME)], [original(p) for p in (LOG, CONSOLIDATED, FRAME)])

    def test_may_31_adds_a_wallet_that_is_missing(self):
        wallet = "0x5a801a9418d036fd453078c3adcb761fdc5ae695"
        c = Copy({LOG: "\n".join(line for line in original(LOG).split("\n") if wallet not in line.lower())}, [CONSOLIDATED, FRAME])
        r = c.run(AUDIT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.addresses(c.text(LOG)), self.addresses(original(LOG)))

    def test_one_line_for_each_address(self):
        a = self.addresses(original(LOG))
        self.assertEqual(len(a), len(set(a)))


class PolkadotVotes(unittest.TestCase):
    """The saved votes left out the accounts that only delegated, and marked a delegate that had first voted for itself as an ordinary
    voter. The program runs here on three made-up votes in place of the Subscan answers."""

    DRIVER = """
import sys, types
sys.path.insert(0, "analysis")
import voting_hhi_phase3_dot as m
D = m.DOT_DECIMALS
def vote(a, amount, delegate=None):
    return {"account": {"address": a}, "delegate_account": {"address": delegate} if delegate else None, "amount": amount * D, "votes": amount * D, "conviction": "1", "status": "Ayes"}
m._api_key = lambda: ""
m.fetch_recent_referenda = lambda key, n: [{"referendum_index": 1, "status": "Executed", "origins": "root"}]
m.fetch_all_votes = lambda i, key: [vote("B", 10), vote("A", 5), vote("C", 100, "B")]
m.main()
"""

    def test_own_weights_add_up_and_every_delegate_is_marked(self):
        raw = "data/raw/voting_hhi_phase3_dot"
        c = Copy({raw + "_own_weights.csv": "", raw + "_per_referendum.csv": "", raw + "_votes.csv": "", "driver.py": self.DRIVER}, [raw + "_raw.csv"])
        r = c.run("driver.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        voters = {x["effective_voter"]: x for x in csv.DictReader(c.text(raw + "_raw.csv").splitlines())}
        own = {x["account"]: float(x["own_pooled_conviction_weighted_dot"]) for x in csv.DictReader(c.text(raw + "_own_weights.csv").splitlines())}
        self.assertEqual({k: v["is_delegate"] for k, v in voters.items()}, {"A": "0", "B": "1"})
        self.assertEqual(own, {"A": 5.0, "B": 10.0, "C": 100.0})
        self.assertAlmostEqual(sum(own.values()), sum(float(v["pooled_conviction_weighted_dot"]) for v in voters.values()))


class Paths(unittest.TestCase):
    """The README said that no script depends on the author's computer, but 14 programs named a folder of it."""

    def test_no_folder_of_one_computer_and_every_temporary_one_is_declared(self):
        readme, record = original("README.md"), "data/raw/b2_phase4_minibatch_2026-05-27/"
        for p in sorted(ROOT.rglob("*.py")):
            rel = str(p.relative_to(ROOT))
            if rel.startswith(("_site/", "tests/")):
                continue
            text = p.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"/(Users|home)/[a-z]", text), rel)
            if re.search(r"[\"'(]/tmp/", text):
                self.assertTrue(rel.startswith(record) or "`%s`" % rel in readme, rel + " uses /tmp, and README.md does not name it")


class SideTables(unittest.TestCase):
    """Programs that no longer gave their stored tables have to give them again, byte for byte."""

    U = "b2/paper/supplements/"

    def same(self, program, *tables):
        c = Copy({}, tables)
        r = c.run(program)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        for t in tables:
            self.assertEqual(c.text(t), original(t), t)

    def test_burn_table(self):
        self.same(self.U + "net_flow_burn_data_2026-05-19.py", self.U + "net_flow_burn_data_2026-05-19.csv")

    def test_net_subsidies(self):
        self.same(self.U + "net_subsidy_analysis_2026-05-19.py", self.U + "net_subsidy_analysis_2026-05-19.csv")

    def test_net_subsidies_take_ratio_and_revenue_from_one_source(self):
        frame = {r["token"]: r for r in csv.DictReader(original(FRAME).splitlines())}
        for r in csv.DictReader(original(self.U + "net_subsidy_analysis_2026-05-19.csv").splitlines()):
            if r["gross_subsidy"] and r["revenue_usd"] and float(r["gross_emissions_usd"] or 0) > 0:
                self.assertAlmostEqual(float(r["gross_emissions_usd"]) / float(r["revenue_usd"]) / float(r["gross_subsidy"]), 1, delta=0.02, msg=r["token"] + str(frame[r["token"]]["subsidy_ratio"]))

    def test_scores(self):
        self.same(self.U + "generate_28_protocol_20cell_scoring.py", self.U + "S3_scoring_tables_20cell_extension_2026-05-19.md")
        self.same(self.U + "synergy_index_full_sample_2026-05-19.py", self.U + "synergy_index_full_sample_2026-05-19.csv")

    def test_power_indices_of_the_same_delegates(self):
        self.same(self.U + "power_indices_2026-05-19.py", self.U + "power_indices_2026-05-19.csv", self.U + "power_indices_summary_2026-05-19.csv")

    def test_yearly_token_supply(self):
        self.same(X + "b2_incentive_value_timeseries_2026-05-29.py", X + "incentive_value_monthly_2026-05-29.csv", X + "incentive_value_annual_2026-05-29.csv", X + "b2_incentive_value_results_2026-05-29.json")

    def test_solana_audit_from_its_starting_exclusions(self):
        self.same(self.U + "solana_pca_audit_2026-05-27.py", self.U + "solana_pca_audit_2026-05-27.csv", self.U + "solana_pca_candidates_2026-05-27.csv")
        self.same(self.U + "solana_pca_verified_2026-05-27.py", self.U + "solana_pca_verified_2026-05-27.csv", self.U + "solana_pca_proposed_exclusions_2026-05-27.csv")

    def test_merged_rows_come_back(self):
        r = Copy().run(X + "b2_n52_merge.py")
        self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-400:])

    def test_polkadot_validators_with_a_name(self):
        r = Copy().run("data/raw/b2_phase4_minibatch_2026-05-27/expansion_artifacts/pw_full_attribution.py")
        self.assertRegex(r.stdout, r"all five methods +328 validators, 58.16% of the stake")

    def test_exclusion_test_of_s10(self):
        r = Copy().run(X + "cex_audit_2026-05-31/b2_s10_ofrecord_recompute_2026-06-01.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-400:])
        self.assertIn("S10 table: equal", r.stdout)

    def test_kept_balance_shares(self):
        r = Copy().run("analysis/insider_shares_of_the_kept_balance.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-400:])

    def test_three_sectors_count_each_protocol_once(self):
        r = Copy().run(X + "b2_n52_3class.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("n: DePIN=15 DeFi=18 L1=11  (total 44)", r.stdout)
        self.assertIn("Kruskal-Wallis H=10.434 p=0.0054", r.stdout)


class NamedWallets(unittest.TestCase):
    """Who controls a wallet: the texts called Safes independent whose signers sign for the project, and gave two of
    Hyperliquid's wallets the wrong name."""

    RECLASS = X + "nansen_reclass_2026-05-29/"
    SIGNERS = RECLASS + "safe_signers_2026-12-29/"

    def signers(self, changed=()):
        c = Copy(changed, [self.SIGNERS + "safe_signers.py", self.SIGNERS + "safe_signers.json"])
        return c.run(self.SIGNERS + "safe_signers.py", "--check", "--vector=" + str(c.root / self.SIGNERS / "insider_retention_vector_by_signers_2026-12-29.csv"))

    def test_the_verdicts_follow_from_the_stored_signers(self):
        r = self.signers()
        self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-400:])
        self.assertEqual(r.stdout.count("EQUAL"), 2)

    def test_a_changed_signer_changes_a_verdict(self):
        d = json.loads(original(self.SIGNERS + "safe_signers.json"))
        owner = d["chain_answers"]["arbitrum"]["0xdf3e8d744bfb232b660951fd0d13e67b6be09bbf"]          # the Safe that owns WeatherXM's treasury contract
        owner["owners"] = ["0x" + "11" * 20, "0x" + "22" * 20, "0x" + "33" * 20]
        r = self.signers({self.SIGNERS + "safe_signers.json": json.dumps(d, indent=1)})
        self.assertEqual(r.returncode, 1, r.stdout[-600:] + r.stderr[-400:])

    def test_other_signers_on_the_day_of_a_list_are_seen(self):
        d = json.loads(original(self.SIGNERS + "safe_signers.json"))
        self.assertEqual((d["verdicts_on_the_days_of_the_lists"]["safes"], d["verdicts_on_the_days_of_the_lists"]["same_verdict"]), (38, 38))
        safe = d["chain_answers_on_the_days_of_the_lists"]["WXM"]["0xf20168e846498969f0621d696e97ff13b5b926f3"]          # WeatherXM's largest one
        safe["owners"] = ["0x" + "11" * 20, "0x" + "22" * 20, "0x" + "33" * 20, "0x" + "44" * 20, "0x" + "55" * 20, "0x" + "66" * 20]
        r = self.signers({self.SIGNERS + "safe_signers.json": json.dumps(d, indent=1)})
        self.assertEqual(r.returncode, 1, r.stdout[-600:] + r.stderr[-400:])
        self.assertIn("the same verdict for 37 of 38 Safes", r.stdout)

    def test_the_model_with_the_signers(self):
        results = self.RECLASS + "b2_nansen_v4_headline_impact_results_2026-05-29.json"
        c = Copy({}, [results, self.RECLASS + "b2_nansen_v4_headline_impact_2026-05-29.py"])
        self.assertEqual(c.run(self.RECLASS + "b2_nansen_v4_headline_impact_2026-05-29.py").returncode, 0)
        self.assertEqual(json.loads(c.text(results)), json.loads(original(results)))
        self.assertEqual(json.loads(c.text(results))["retention_specs"]["of_record_by_the_signers"]["depin_p"], 0.0083)

    def test_hyperliquids_wallets_have_their_names(self):
        rows = {r["address"]: r for r in csv.DictReader(original(LOG).splitlines()) if r["token"] == "HYPE"}
        self.assertIn("ontributors", rows["0x43e9abea1910387c4292bca4b94de81462f8a251"]["identity"])
        self.assertNotIn("urn", rows["0x" + "22" * 20]["identity"])


class SecondOutsideCheck(unittest.TestCase):
    """What an outside reader found on December 30, 2026: each case gives the program the wrong data that it had let through."""
    ASSEMBLY = "analysis/04_assemble_dataset.py"
    REGRESSIONS = "analysis/05_09_regressions.py"

    def test_a_vector_that_disagrees_with_the_lists_ends_with_an_error(self):
        c = Copy({VECTOR: cell(original(VECTOR), "ANYONE", "hhi_inflated_completecex", "0.112999")}, [RESULTS])
        r = c.run("reproduce.py")
        self.assertEqual(r.returncode, 1, r.stdout[-600:] + r.stderr[-400:])
        self.assertIn("DIFFERS ANYONE: the committed vector and the holder list disagree", r.stdout)

    def test_a_known_exception_is_one_value(self):
        for token, column, value in (("PUMP", "insider_pct", "166.0"), ("DOT", "top10_pct", "99")):
            r = Copy({FRAME: cell(original(FRAME), token, column, value)}).run(self.ASSEMBLY)
            self.assertEqual(r.returncode, 1, r.stdout[-600:] + r.stderr[-400:])
            self.assertIn("DIFFERS %s %s" % (token, column), r.stdout)

    def test_a_small_ratio_has_a_small_tolerance(self):
        r = Copy({FRAME: cell(original(FRAME), "GMX", "subsidy_ratio", "0.025")}).run(self.ASSEMBLY)
        self.assertEqual(r.returncode, 1, r.stdout[-600:] + r.stderr[-400:])
        self.assertIn("DIFFERS GMX subsidy_ratio", r.stdout)

    def test_a_result_that_is_no_number_is_a_difference(self):
        text = original(FRAME)
        for row in csv.DictReader(text.splitlines()):
            if row["insider_pct"]:
                text = cell(text, row["token"], "insider_pct", "30.0")
        r = Copy({FRAME: text}).run(self.REGRESSIONS)
        self.assertEqual(r.returncode, 1, r.stdout[-600:] + r.stderr[-400:])
        self.assertIn("DIFFERS allocation", r.stdout)

    def test_the_strengthening_program_finds_its_loader(self):
        text = original(X + "b2_strengthen_compute_2026-06-02.py")
        text = text.replace("range(100000)", "range(200)").replace("range(10000)", "range(200)")          # the draws are not what is tested here
        r = Copy({X + "b2_strengthen_compute_2026-06-02.py": text}).run(X + "b2_strengthen_compute_2026-06-02.py")
        self.assertEqual(r.returncode, 0, r.stdout[-600:] + r.stderr[-400:])
        self.assertRegex(r.stdout, r"maturity-spec: base DePIN p=0.0107  LOO worst p=0.0221 \(drop HNT\)")
        self.assertRegex(r.stdout, r"r=0.4718 p=0.0074 \(t with 29 degrees of freedom\)")

    def test_the_coding_sheet_has_the_list_and_the_spelling_of_the_chain(self):
        c = Copy({}, ["outputs/top10_for_coding.csv"])
        self.assertEqual(c.run("analysis/03_insider_classification.py").returncode, 0)
        rows = list(csv.DictReader(c.text("outputs/top10_for_coding.csv").splitlines()))
        dot = {r["address"] for r in rows if r["token"] == "DOT"}
        spelled = {r["address"] for r in csv.DictReader(original("b2/paper/exhibits/dot_holder_hhi/dot_assethub_holders_2026-05-27.csv").splitlines())}
        self.assertTrue(len(dot) == 10 and dot <= spelled, dot)
        self.assertTrue(any(any(ch.isupper() for ch in r["address"]) for r in rows if r["chain"] == "solana"))

    def test_s9_has_one_row_for_each_protocol(self):
        path = "b2/paper/supplements/s9_measures_from_one_list.csv"
        self.assertEqual(Copy().run("analysis/s9_measures_from_one_list.py").returncode, 0)
        self.assertEqual(Copy({path: cell(original(path), "ATH", "theil", "9.9")}).run("analysis/s9_measures_from_one_list.py").returncode, 1)

    def test_a_failed_page_stops_the_refresh_and_the_window_is_utc(self):
        code = """
import importlib.util, os, sys, types
os.environ["TALLY_KEY"] = "none"
class Answer:
    status_code = 200
    def __init__(self, d): self.d = d
    def json(self): return self.d
class Web(types.ModuleType):
    n = 0
    def post(self, *a, **k):
        Web.n += 1
        return Answer({"data": {"votes": [{"voter": "v%d" % i, "vp": 1} for i in range(1000)]}}) if Web.n == 1 else Answer({"errors": [{"message": "too many requests"}]})
sys.modules["requests"] = Web("requests")
spec = importlib.util.spec_from_file_location("refresh", "analysis/b2_voting_hhi_refresh.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print("WINDOW", m.WINDOW_START, m.WINDOW_END)
try: m.snapshot_pull_votes("0x1"); print("PASSED")
except RuntimeError as e: print("STOPPED", e)
"""
        r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, TZ="America/New_York", PYTHONDONTWRITEBYTECODE="1"))
        self.assertIn("WINDOW 1747872000 1779408000", r.stdout, r.stderr[-600:])
        self.assertIn("STOPPED votes: no list in the answer", r.stdout, r.stderr[-600:])


class DelegationProgram(unittest.TestCase):
    """10_delegation_analysis.py first asked Snapshot for every vote and then stopped: it looked for its table in the root folder."""

    def test_finds_its_table(self):
        c = Copy({}, ["data/governance_participation.csv"])
        code = ("import importlib.util, pandas as pd; s = importlib.util.spec_from_file_location('d', 'analysis/10_delegation_analysis.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                "print(m.merge_holding_voting(pd.DataFrame(columns=['symbol', 'voting_hhi']))['holding_hhi'].notna().sum(), 'holding HHIs')")
        r = subprocess.run([sys.executable, "-c", code], cwd=c.root, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True)
        self.assertRegex(r.stdout, r"(19|20) holding HHIs", r.stderr[-600:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
