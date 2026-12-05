"""B1064: one new rank114 root, after fixed-orbit ingress and historical dedup.
Never rerun a retained native root; no formal certificate or registry change.
"""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile
import hu_b1052_lmp_new_root_cohort as screen
import hu_b1053_rank114_frozen_native as old
import hu_b856_rank114_midhigh as native
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b975_rank109_positive_ingress import orbit, archive_inventory
from hu_b976_rank109_native import old_records, literal_pattern
import hu_b899_rank29_cohort_native as history
from hu_b467_river_source_gate import json_bytes

PARENT="a5f45240d07fd9f52d082967725b2f007595d6dd"
FILES={"tools/hu_b1064_rank114_fresh_native.py",
       ".github/workflows/nl2-hu-b1064-rank114-fresh-native.yml",
       "docs/NL2_HU_B1064_R114_FRESH_NATIVE.md"}
B1061="data/solver_evidence/b1061_rank114_saved_root/classification.json"
PINS={**old.PINS,
      B1061:"7414b6b6c552b4722946f7019f0f14aa20217a89",
      "data/solver_evidence/b1054_rank114_native/classification.json":"23d05bead625fa17844b9403aadbb7b7eff43a14",
      "data/nl2_hu_b857_results.json":"d5a01d3a1e665c5e26e1238e974b9f5554921366",
      "tools/hu_b1053_rank114_frozen_native.py":"a3e4ca1a0e532c1db777dc1259fe2ffcfc20aa2c",
      "tools/hu_b1052_lmp_new_root_cohort.py":"2dbbf1967aded4b5eb8bd7cae45e39fac86da7a0",
      "tools/hu_b898_rank29_static_cohort.py":"d22683714a5ab34eb7c672f88b7dbc5624f07e3a",
      "tools/hu_b1015_rank104_107_cohort.py":"f94783b45067375d58239c77803c488683b906fc",
      "tools/hu_b899_rank29_cohort_native.py":"d61b82152ddf5589c1813a3686677f18a1a2b0ed",
      "tools/hu_b975_rank109_positive_ingress.py":"621abd3b723e234f841e518786e8d61751aa827f",
      "tools/hu_b976_rank109_native.py":"052775ba393253186d2468b6ec0efe4d4c7a2615"}

def read(p):
    return json.loads(Path(p).read_bytes())

def write(p,d):
    Path(p).write_bytes(json_bytes(d))

def guard():
    h=os.environ["GITHUB_SHA"]
    assert (os.environ["GITHUB_REPOSITORY"],os.environ["GITHUB_REF"],os.environ["GITHUB_RUN_ATTEMPT"])==(REPO,"refs/heads/"+BRANCH,"1")
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,b in PINS.items():
        assert git("hash-object",f)==b,f
    priority()
    return h

def prior_cohort(a):
    for rid in (old.RUN,old.AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(old.PARENT,BRANCH,"completed","success",1)
    m=api("/actions/artifacts/"+str(old.ART))
    assert (m["name"],m["size_in_bytes"],m["digest"],m["expired"])==("B1052-LMP-new-root-static-cohort",7919,"sha256:"+old.DIGEST,False)
    assert (m["workflow_run"]["id"],m["workflow_run"]["head_sha"])==(old.RUN,old.PARENT)
    raw=api("/actions/artifacts/"+str(old.ART)+"/zip",raw=True)
    d,_=old.cohort(raw)
    a.ingress.write_bytes(raw)
    r=read(B1061)
    assert r["positive_distinct_archived_flops"]==2 and r["no_claim_global_exhaustion"]
    assert len({orbit(f) for f in r["previous_positive_flops"]})==2
    assert len(r["completed_frozen_cohort_flops"])==4
    assert set(r["completed_frozen_cohort_flops"])=={x["flop"] for x in d["rows"] if x["ranks"]["114"]["status"]=="STATIC_POSITIVE_ONLY"}
    b=read("data/solver_evidence/b1054_rank114_native/classification.json")
    assert b["positive_distinct_flops"]==1
    assert read("data/nl2_hu_b857_results.json")["positive_distinct_flops_by_rank"]["114"]==1
    return d,r

def preflight(a,h):
    d,prev=prior_cohort(a)
    raw=Path(screen.TEMPLATE).read_bytes()
    assert sha(raw)==screen.TEMPLATE_SHA
    with ZipFile(screen.TEMPLATE) as z:
        manifest=json.loads(z.read("original-manifest.json"))
    assert (manifest["spot"],manifest["pot_family"],manifest["root_pot_bb"],manifest["root_remaining_bb"])==("LMP_CO_BB","LMP",2.5,99)
    weights=[manifest["preflop_ranges"][s] for s in ("oop_169","ip_169")]
    assert all(len(x)==169 for x in weights)
    view=json.loads(subprocess.check_output(["node","tools/hu_b733_rank114_routes.cjs"]))
    assert view==read("data/solver_evidence/b947_b946_archive/b946-routes.json")
    assert view["id"]==native.MODEL and view["turn_pct"]==66
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"][native.MODEL]
    assert (reg["label"],reg["frequency_rank"],reg["solver_profile"])==("APPROX",114,"LMP_CO_BB")
    assert reg["estimated_nl2_occurrence_opportunity_frac"]>=.002
    assert view["model_spr"]==reg["assumed_model_node_spr"]
    assert abs(9735/580/view["model_spr"]-1)<=.05
    groups=screen.universe()
    keys=set().union(*(set(g) for g in groups.values()))
    hits,files,members=screen.inventory(keys)
    # Exclude ALL old B1052 screened rows, not just its native-positive rows.
    previous={screen.iso(x["flop"]) for x in d["rows"]}
    previous|={screen.iso(f) for f in prev["previous_positive_flops"]}
    selected=[(s,f) for s,g in groups.items() for f in [v for k,v in g.items() if k not in hits and k not in previous][:1]]
    assert len(selected)<=8 and len({orbit(f) for _,f in selected})==len(selected)
    rows=[]
    for s,f in selected:
        w=screen.witness(f,view["routes"],0,weights)
        rows.append(dict(stratum=s,flop=f,witness=w))
    # Source-blind stratum order; static support only, no native-policy selection.
    positives=[x for x in rows if x["witness"]["status"]=="STATIC_POSITIVE_ONLY"]
    rec=dict(head=h,rank=114,source_cohort_sha256=old.DIGEST,previous_positive_flops=prev["previous_positive_flops"],
             previous_cohort_excluded=[x["flop"] for x in d["rows"]],selected_before_evaluation=selected,rows=rows,
             retained_files_scanned=files,archive_members_scanned=members,retained_orbits_excluded=len(hits),
             candidate_checks=[],can_dispatch_native=False,flop=None,formal_promotions=0,global_history_clearance=False)
    write(a.receipt,rec)
    if not positives or len(rows)<2:
        rec["blocked_reason"]="No new static supported candidate in this bounded cohort, or fewer than two frozen case-map entries"
        write(a.receipt,rec)
        return
    # Test at most two independently frozen new static positives; native execution
    # is restricted to the first history-cleared one, not both.
    trials=positives[:2]
    inv=archive_inventory([dict(canonical_flop=orbit(x["flop"])) for x in trials])
    rec["archive_inventory"]=inv
    write(a.receipt,rec)
    assert not inv["errors"],"Archive scan incomplete; do not dispatch"
    names=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend([dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h])
    rec["parallel_other_head"]=active
    write(a.receipt,rec)
    assert not active,"Other head is active; do not dispatch"
    history.PARENT=PARENT
    for row in trials:
        f=row["flop"]; w=row["witness"]
        c=dict(flop=f,turn=w["turn"],legacy=old_records(f),
               archive_hits=[x for x in inv["hits"] if orbit(x["flop"])==orbit(f)],
               historical_archive_paths=sorted({n for n in names if re.search(literal_pattern(f),n,re.I)}))
        rec["candidate_checks"].append(c)
        write(a.receipt,rec)
        if c["legacy"]["matches"] or c["archive_hits"] or c["historical_archive_paths"]:
            c["blocked"]="Existing source or historical path collision; no repeat"
            write(a.receipt,rec)
            continue
        try:
            c["historical_dispatch"]=history.historical_dispatch(f)
        except AssertionError as e:
            if not any(s in str(e) for s in ("historical dispatch lead","historical artifact lead")):
                raise
            c["blocked"]=str(e)[:2000]
            write(a.receipt,rec)
            continue
        # Existing native worker expects two distinct entries in CASES. The
        # companion is a frozen static-only orbit and is NEVER executed.
        companion=next(x for x in rows if x["flop"]!=f)
        cases={f:[w["turn"]],companion["flop"]:[]}
        assert len({orbit(k) for k in cases})==2
        assert not {orbit(k) for k in cases}&{orbit(k) for k in native.EXCLUDED}
        native.CASES=cases
        a.flop=f
        native.run(a)
        rec.update(flop=f,turn=w["turn"],cases=cases,can_dispatch_native=True)
        write(a.receipt,rec)
        return
    rec["blocked_reason"]="Both scoped new static leads were blocked by historical source identity"
    write(a.receipt,rec)

def run(a):
    h=guard()
    if a.preflight:
        return preflight(a,h)
    rec=read(a.receipt)
    assert rec["head"]==h and rec["can_dispatch_native"] and rec["rank"]==114
    assert not rec["parallel_other_head"] and not rec["archive_inventory"]["errors"]
    assert sha(a.ingress.read_bytes())==old.DIGEST
    c,=[x for x in rec["candidate_checks"] if x["flop"]==rec["flop"]]
    assert not c["legacy"]["matches"] and not c["archive_hits"] and not c["historical_archive_paths"] and not c.get("blocked")
    assert not c["historical_dispatch"]["history_matches"] and not c["historical_dispatch"]["artifact_name_matches"]
    native.CASES=rec["cases"]
    a.flop=rec["flop"]
    p=a.output/"proof.json"
    if a.driver:
        assert not a.output.exists(),"No existing native files may be re-solved"
    else:
        previous=read(p)
        assert previous["historical_preflight_sha256"]==sha(a.receipt.read_bytes())
        for f,d in previous["native_files"].items():
            assert sha((a.output/f).read_bytes())==d
    native.run(a)
    proof=read(p)
    assert (proof["rank"],proof["model"],proof["spot"],proof["actor"],proof["flop"],proof["line"])==(114,native.MODEL,"LMP_CO_BB",0,a.flop,"x x/x b66 c/")
    assert (proof["root_pot"],proof["root_stack"],proof["turn_bet"],proof["river_pot"],proof["river_stack"])==(250,9900,165,580,9735)
    assert proof["native_flop_solves_repeated"]==0 and not proof["reused_native_flop"]
    assert [t["turn"] for t in proof["turns"]]==[rec["turn"]]
    proof.update(schema="NL2_B1064_R114_FRESH_NATIVE_CANDIDATE_V1",historical_preflight_sha256=sha(a.receipt.read_bytes()),
                 source_cohort_sha256=old.DIGEST,not_a_certification=True,independent_source_replay_required=True,
                 certificate_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    write(p,proof)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","receipts","output","receipt","ingress"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
