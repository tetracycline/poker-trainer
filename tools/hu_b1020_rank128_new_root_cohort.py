"""B1020: bounded rank128 new K/Q-high root preflight, not native dispatch."""
import itertools, json, os, subprocess, sys
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
import hu_b898_rank29_static_cohort as inventory
from hu_b1015_rank104_107_cohort import witness
from hu_b711_bb_lead_rivers import SOLVER, PIPELINE, RANGES, POOL

PARENT = "5151e5dd9dad17c2dd8222ff253fa1872d2f22f0"
PINS = {
  "data/nl2_hu_multiboard_status_current.json": "d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
  "data/nl2_hu_multiboard_prerank.json": "7519db4affc935040f07d455e090ce9d3bc07138",
  "data/nl2_hu_b1000_233_approx_frequency_priority.json": "97b07d6365469fd2c493e4f1d55b722cf8cb444f",
  "data/solver_evidence/partial/sb_iso_co_range_sources.json": "10d723b44ad9e18d17013efedeb611f6eb078d36",
  "data/solver_evidence/partial/b862_rank128_report.json": "1d459adeea8d463e498c8f3c2486b5c43c4a930a",
  "data/solver_evidence/partial/b735/summary.json": "159575721b0e6a098a62e278cbcc4d60bbb2e746",
  "tools/hu_b734_rank128_routes.cjs": "cf0b6ddd18623ffa5447a12a3de57f97c342abe3",
  "tools/hu_b898_rank29_static_cohort.py": "d22683714a5ab34eb7c672f88b7dbc5624f07e3a",
  "tools/hu_b1015_rank104_107_cohort.py": "f94783b45067375d58239c77803c488683b906fc"
}
REG = "data/nl2_hu_multiboard_status_current.json"
PRIOR = "data/solver_evidence/partial/b862_rank128_report.json"
ISO = "data/solver_evidence/partial/sb_iso_co_range_sources.json"
FILES = {"tools/hu_b1020_rank128_new_root_cohort.py", ".github/workflows/nl2-hu-b1020-rank128-cohort.yml", "docs/NL2_HU_B1020_R128_NEW_ROOT_COHORT.md"}
MODEL = "ln-ipc-r_model-va4mgd"

def read(path):
    return json.loads(Path(path).read_bytes())

def main(out, solver):
    head = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == REPO
    assert os.environ["GITHUB_REF"] == "refs/heads/" + BRANCH
    assert git("rev-parse", "HEAD") == head and git("rev-parse", "HEAD^") == PARENT
    assert set(git("diff", "--name-only", PARENT, head).splitlines()) == FILES
    p = api("/pulls/2")
    assert (p["state"], p["draft"], p["merged"], p["head"]["repo"]["full_name"], p["head"]["ref"], p["head"]["sha"]) == ("open", True, False, REPO, BRANCH, head)
    for path, digest in PINS.items():
        assert git("hash-object", path) == digest, path
    assert git("-C", str(solver), "rev-parse", "HEAD") == SOLVER
    assert not git("-C", str(solver), "status", "--porcelain")
    priority()
    rows = read("data/nl2_hu_b1000_233_approx_frequency_priority.json")["rows"]
    assert [r["rank"] for r in rows[18:21]] == [122, 123, 128]
    rec = read(REG)["records"][MODEL]
    assert (rec["frequency_rank"], rec["label"], rec["solver_profile"], rec["assumed_model_node_spr"], rec["proven_exact_board_count"]) == (128, "APPROX", "SB_BB", 2.833, 0)
    assert rows[20]["estimated_per_hand_frequency_pct"] == .29741
    blocked = read(ISO)
    assert blocked["ranks"] == [122, 123] and blocked["eligible_native_source_boards"] == 0
    assert all(x > 5 for x in blocked["chart_5bb_spr_relative_error_pct"].values())
    prior = read(PRIOR)
    assert prior["rank"] == 128 and prior["native_solves"] == 0
    old = read("data/solver_evidence/partial/b735/summary.json")
    assert old["rank"] == 128 and old["positive_distinct_flops"] == 0
    raw = subprocess.check_output(["node", "tools/hu_b734_rank128_routes.cjs"])
    route = json.loads(raw)
    assert (route["model"], route["turn"], route["river"]) == (MODEL, ["KQ_high:1"], {"KQ_high:1": "過"})
    assert abs((8506 / 2988) / rec["assumed_model_node_spr"] - 1) <= .05
    pydir = solver / "postflop/py"
    assert (sha((pydir/"pipeline.py").read_bytes()), sha((pydir/"ranges.py").read_bytes()), sha((solver/"inputs/pool_stats.json").read_bytes())) == (PIPELINE, RANGES, POOL)
    sys.path.insert(0, str(pydir))
    import ranges
    assert (ranges.SPOTS["SB_BB"]["oop"], ranges.SPOTS["SB_BB"]["ip"]) == ("SB", "BB")
    weights = [dict(zip(ranges.NAMES, w, strict=True)) for w in ranges.ranges("SB_BB", "gto")]
    # Only four outcome-blind strata, tailored to the exact KQ_high turn/river route.
    # Freeze first unmentioned orbit in each stratum before evaluating hand feasibility.
    groups = {}
    ranks = "23456789TJQKA"
    for high in "QK":
        for kind, patterns in (("rainbow", ("cdh",)), ("two_tone", ("cch","chc","hcc"))):
            g = groups[high + "_" + kind] = {}
            for lo, mid in itertools.combinations(ranks[:ranks.index(high)], 2):
                for suits in patterns:
                    f = "".join(r+s for r,s in zip((high,mid,lo),suits))
                    g.setdefault(inventory.iso(f), f)
    keys = set().union(*(set(g) for g in groups.values()))
    assert None not in keys
    hits, files, members = inventory.inventory(keys)
    # Prior scopes must never be selected even if a retained archive mention is absent.
    previous = {inventory.iso(x["flop"]) for x in prior["source_flops"]} | {inventory.iso(old["flop"])}
    selected = [(s,f) for s,g in groups.items() for f in [f for k,f in g.items() if k not in hits and k not in previous][:1]]
    assert len(selected) <= 4 and len({inventory.iso(f) for s,f in selected}) == len(selected)
    results = []
    for s,f in selected:
        result = witness(f, route, weights)
        if "witness" in result:
            # Shared helper's seat names are BTN/BB; here actor is BB-IP and villain SB-OOP.
            w = result["witness"]
            w["hero_bb_ip"] = w.pop("hero_btn")
            w["villain_sb_oop"] = w.pop("villain_bb")
        results.append(dict(stratum=s, flop=f, result=result, native_dispatch_allowed=False, certifiable=False))
    report = dict(schema="NL2_B1020_R128_KQ_NEW_ROOT_COHORT_V1", rank=128, model=MODEL, parent=head,
                  prior_iso_blocker_ranks=[122,123], prior_iso_missing_inputs=blocked["missing_inputs"],
                  per_hand_frequency_pct=.29741, route=route, route_sha256=sha(raw), actor=1,
                  solver_profile="SB_BB", required_line="b33 c/x b100 c/x",
                  historical_root_chips=[600,9700], historical_turn_chips=[996,9502],
                  historical_river_chips=[2988,8506], registry_spr=2.833,
                  universe=len(keys), retained_files_scanned=files, archive_members_scanned=members,
                  excluded=[dict(flop=f, retained_mention=hits[k]) for g in groups.values() for k,f in g.items() if k in hits],
                  selected_before_evaluation=selected, rows=results, source_solver=SOLVER,
                  native_solves=0, cert_promotions=0, formal_lock_additions=0, formal_nonpolarized_additions=0,
                  limitations="Static UI and nonzero preflop range only. At most one new orbit per stratum and 25000 river evaluations each. No GTO action reach, joint NL2 reach or full historical job dedup; no dispatch clearance. Unexamined boards are not negative.")
    out.mkdir(parents=True, exist_ok=False)
    (out/"report.json").write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2)+"\n")
    print(json.dumps(dict(universe=len(keys), excluded=len(hits), selected=selected,
        positive=[r["flop"] for r in results if r["result"]["status"]=="STATIC_POSITIVE_ONLY"],
        native_solves=0, cert_promotions=0)))

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
