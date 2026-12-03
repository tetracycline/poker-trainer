"""B1052: bounded NEW LMP root screen; static necessary conditions only."""
import itertools
import json
import os
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b898_rank29_static_cohort import inventory, iso
from hu_b1015_rank104_107_cohort import universe
from hu_b703_rank29_highcards import TEMPLATE, TEMPLATE_SHA, range_class, DECK, cards
from hu_b568_caller_rivers import hand_cell

PARENT = "6cae4d268028a4b25a39b8cd54948acb0b5a68d8"
FILES = ["tools/hu_b1052_lmp_new_root_cohort.py",".github/workflows/nl2-hu-b1052-lmp-new-root-cohort.yml","docs/NL2_HU_B1052_LMP_R114_R118_STATIC_INGRESS.md"]
REG = "data/nl2_hu_multiboard_status_current.json"
PINS = {
    REG: "d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
    "data/nl2_hu_multiboard_prerank.json": "7519db4affc935040f07d455e090ce9d3bc07138",
    "data/solver_evidence/b1051_rank92_94_negative/cohort_scope.json": "a1dc3aacea37464e418fbc205d01ffa9b7c2f2d9",
    "data/solver_evidence/b947_b946_archive/b946-routes.json": "6a9ee287ab9fabc104d3bf34f08e0bd80ca2b415",
    "data/solver_evidence/b947_b946_archive/rank115116-routes.json": "0a06342966112175707c124a59a1776e68a26367",
    "tools/hu_b733_rank114_routes.cjs": "7386f6544c15b1793419e4a0e9ffb49a190e774f",
    "tools/hu_b718_limp_routes.cjs": "7091b40ce80d8273752e4ea2b0b0c6ab98df9c0f",
    "tools/hu_b898_rank29_static_cohort.py": "d22683714a5ab34eb7c672f88b7dbc5624f07e3a",
    "tools/hu_b1015_rank104_107_cohort.py": "f94783b45067375d58239c77803c488683b906fc",
    "tools/hu_b703_rank29_highcards.py": "1adbb4fe4bd2ad36643dd3e79bf5f41cd9580ac8",
    "nl2_hu_model.js": "cf3682f6c04f8dae054010c8e4e192dbed31be56",
    "nl2.js": "15aee97e53a156fe073c96a120638a8a3679958f",
}
MODELS = {114: ("ln-iso-lmp_r_model-asilzt", 0, 0, 66),
          115: ("ln-iso-lmp_r_model-17dzvwx", 1, 33, 33),
          116: ("ln-iso-lmp_r_model-1c6f833", 1, 33, 50),
          118: ("ln-iso-lmp_r_model-zhthyp", 1, 33, 66)}

def read(p):
    return json.loads(Path(p).read_bytes())

def guard():
    h = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == REPO
    assert os.environ["GITHUB_REF"] == "refs/heads/" + BRANCH
    assert git("rev-parse", "HEAD") == h and git("rev-parse", "HEAD^") == PARENT
    assert set(git("diff", "--name-only", PARENT, h).splitlines()) == set(FILES)
    p = api("/pulls/2")
    assert (p["state"], p["draft"], p["merged"], p["head"]["repo"]["full_name"],
            p["head"]["ref"], p["head"]["sha"]) == ("open", True, False, REPO, BRANCH, h)
    for f, digest in PINS.items():
        assert git("hash-object", f) == digest, f
    priority()
    return h

def geometry(f, t, target):
    # Integer chip rounding envelope, not a solved size or permission to dispatch.
    def bets(p, pct):
        return sorted({p * pct // 100, (p * pct + 99) // 100})
    rows = []
    for a in bets(250, f):
        p = 250 + 2*a
        for b in bets(p, t):
            stack, pot = 9900-a-b, p+2*b
            rows.append(dict(flop_paid=a, turn_paid=b, pot=pot, stack=stack,
                             spr=stack/pot, relative_error=abs(stack/pot/target-1)))
    return rows

def witness(flop, route, actor, weights):
    dead = cards(flop)
    hands = [a+b for a,b in itertools.combinations(DECK, 2) if dead.isdisjoint(cards(a+b))]
    heroes = [h for h in hands if weights[actor][range_class(h)] > 0]
    villains = [v for v in hands if weights[1-actor][range_class(v)] > 0]
    count = 0
    # Bound all evaluator calls, not just river calls.
    limit = 25000
    def evaluate(hand, board):
        nonlocal count
        if count >= limit:
            raise StopIteration
        count += 1
        return hand_cell(hand, board)[0]
    try:
        for h in heroes:
            fc = evaluate(h, flop)
            if fc not in route["flop"]:
                continue
            used = dead | cards(h)
            for t in DECK:
                if t in used:
                    continue
                tc = evaluate(h, flop+t)
                if tc not in route["turn"]:
                    continue
                for r in DECK:
                    if r in used | {t}:
                        continue
                    rc = evaluate(h, flop+t+r)
                    if rc not in route["river"]:
                        continue
                    v = next((v for v in villains if cards(v).isdisjoint(used | {t,r})), None)
                    if v:
                        assert len(cards(flop+t+r+h+v)) == 9
                        return dict(status="STATIC_POSITIVE_ONLY", evaluations=count, hero=h,
                                    villain=v, turn=t, river=r, cells=[fc,tc,rc],
                                    actions=[route["flop"][fc],route["turn"][tc],route["river"][rc]],
                                    assumed_range_weights=[weights[actor][range_class(h)],
                                                           weights[1-actor][range_class(v)]])
    except StopIteration:
        return dict(status="BOUNDED_STATIC_SEARCH_INCOMPLETE", evaluations=count)
    return dict(status="NO_STATIC_WITNESS_IN_SCOPED_SEARCH", evaluations=count)

def main(out):
    h = guard()
    raw = Path(TEMPLATE).read_bytes()
    assert sha(raw) == TEMPLATE_SHA
    with ZipFile(TEMPLATE) as z:
        manifest = json.loads(z.read("original-manifest.json"))
    assert manifest["spot"] == "LMP_CO_BB" and manifest["pot_family"] == "LMP"
    assert (manifest["root_pot_bb"],manifest["root_remaining_bb"]) == (2.5,99)
    w = manifest["preflop_ranges"]
    weights = [w["oop_169"],w["ip_169"]]
    assert all(len(x)==169 for x in weights)
    a = json.loads(subprocess.check_output(["node","tools/hu_b733_rank114_routes.cjs"]))
    b = json.loads(subprocess.check_output(["node","tools/hu_b718_limp_routes.cjs"]))
    assert a == read("data/solver_evidence/b947_b946_archive/b946-routes.json")
    assert b == read("data/solver_evidence/b947_b946_archive/rank115116-routes.json")
    reg = read(REG)["records"]
    ranks = read("data/nl2_hu_b1000_233_approx_frequency_priority.json")["rows"]
    assert [r["rank"] for r in ranks[14:18]] == list(MODELS)
    details = {}
    for rank,(mid,actor,f,t) in MODELS.items():
        rt = a if rank==114 else b[str(rank)]
        rr = reg[mid]
        assert (rr["label"],rr["frequency_rank"],rr["solver_profile"],rr["street"]) == ("APPROX",rank,"LMP_CO_BB",2)
        assert rr["estimated_nl2_occurrence_opportunity_frac"] >= .002
        assert rt["id"] == mid and rt["turn_pct"] == t
        assert rt["model_spr"] == rr["assumed_model_node_spr"]
        if rank != 114:
            assert rt["example_flop_pct"] == f
        route = rt["routes"] if rank == 114 else {k:rt[k] for k in ("flop","turn","river")}
        g = geometry(f,t,rt["model_spr"])
        details[str(rank)] = dict(model_id=mid,actor=actor,example_flop_pct=f,turn_pct=t,
                                  model_spr=rt["model_spr"],geometry=g,routes=route,
                                  passes_geometry=all(x["relative_error"]<=.05 for x in g))
    assert not details["115"]["passes_geometry"]
    assert all(details[str(r)]["passes_geometry"] for r in (114,116,118))
    # B947/B980 studied b50/b33 for rank115. Do not silently substitute b50
    # for the current UI b33 example. This is a scoped price block, not global.
    groups = universe()
    keys = set().union(*(set(g) for g in groups.values()))
    hits, files, members = inventory(keys)
    selected = [(s,f) for s,g in groups.items() for f in [v for k,v in g.items() if k not in hits][:1]]
    assert len(selected)<=8 and len({iso(f) for _,f in selected})==len(selected)
    rows = []
    for s,f in selected:
        cases = {}
        for rank in MODELS:
            d = details[str(rank)]
            cases[str(rank)] = (witness(f,d["routes"],d["actor"],weights) if d["passes_geometry"]
                                else dict(status="BLOCKED_RENDERED_EXAMPLE_GEOMETRY"))
        rows.append(dict(stratum=s,flop=f,ranks=cases,can_dispatch_native=False,certifiable=False))
    report = dict(schema="NL2_B1052_LMP_NEW_ROOT_STATIC_V1",head=h,details=details,
                  scope="one previously unmentioned suit orbit per existing frozen stratum; assumed range and UI only",
                  assumptions="Original explicit assumed 169-class LMP starting ranges, not empirical private-card rates.",
                  template_sha256=TEMPLATE_SHA, universe_count=len(keys),retained_files_scanned=files,
                  archive_members_scanned=members, selected_before_evaluation=selected,
                  conservative_exclusions=[dict(flop=f,retained_reference=hits[k])
                                           for g in groups.values() for k,f in g.items() if k in hits],
                  rows=rows,native_solves=0,cert_promotions=0,formal_lock_additions=0,
                  formal_nonpolarized_additions=0,no_dispatch_clearance=True,no_global_exhaustion=True)
    out.mkdir(parents=True,exist_ok=False)
    (out/"cohort.json").write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(dict(selected=selected,excluded=len(hits),geometry={r:d["passes_geometry"] for r,d in details.items()},
          positive={str(r):[x["flop"] for x in rows if x["ranks"][str(r)]["status"]=="STATIC_POSITIVE_ONLY"]
                    for r in MODELS},native_solves=0,cert_promotions=0)))
if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
