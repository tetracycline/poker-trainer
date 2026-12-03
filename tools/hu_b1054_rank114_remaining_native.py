"""B1054: remaining two frozen B1052 rank114 candidates, no certification."""
import argparse, io, json, os, re, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b975_rank109_positive_ingress import orbit, archive_inventory
from hu_b976_rank109_native import old_records, literal_pattern
import hu_b899_rank29_cohort_native as history
import hu_b856_rank114_midhigh as native
from hu_b467_river_source_gate import json_bytes

PARENT="c43fb67cdaa7dbd365735f9efb11c01e7a9403e0"
RUN=47145020227
AUDIT=47145019967
ART=15747690849
JOB=144390568654
DIGEST="fcea0015a941ab481d2cf50838bfe831d752d87b11e8797078d53f31c1118445"
FLOPS=("Jc4d2h","Tc3h2c")
BASE="d250215aea1099840ff87453735c08493ddcc090"
FILES={"tools/hu_b1054_rank114_archive.py",".github/workflows/nl2-hu-b1054-rank114-archive.yml","tools/hu_b1054_rank114_remaining_native.py",".github/workflows/nl2-hu-b1054-rank114-remaining-native.yml","docs/NL2_HU_B1054_R114_ARCHIVE_AND_REMAINING.md"}
PINS={"data/nl2_hu_multiboard_status_current.json":"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
      "data/nl2_hu_multiboard_prerank.json":"7519db4affc935040f07d455e090ce9d3bc07138",
      "tools/hu_b856_rank114_midhigh.py":"f62ed39c000dc8844a1a927ca1d45f5b135a8130",
      "tools/hu_b1052_lmp_new_root_cohort.py":"2dbbf1967aded4b5eb8bd7cae45e39fac86da7a0",
      "tools/hu_b733_rank114_routes.cjs":"7386f6544c15b1793419e4a0e9ffb49a190e774f"}
def read(p):return json.loads(p.read_bytes())
def dump(p,x):p.write_bytes(json_bytes(x))
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,b in PINS.items():assert git("hash-object",f)==b,f
    return h
def cohort(raw):
    assert len(raw)==7919 and sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["cohort.json"]
        d=json.loads(z.read("cohort.json"))
    assert (d["schema"],d["head"])==("NL2_B1052_LMP_NEW_ROOT_STATIC_V1",PARENT)
    assert d["native_solves"]==d["cert_promotions"]==0 and d["no_dispatch_clearance"]
    assert d["details"]["114"]["passes_geometry"] and d["details"]["114"]["actor"]==0
    assert d["details"]["114"]["turn_pct"]==66
    assert d["details"]["114"]["model_id"]==native.MODEL
    assert not d["details"]["115"]["passes_geometry"]
    assert d["selected_before_evaluation"]==[[r["stratum"],r["flop"]] for r in d["rows"]]
    good=[r for r in d["rows"] if r["ranks"]["114"]["status"]=="STATIC_POSITIVE_ONLY"]
    assert tuple(r["flop"] for r in good)==("2c2d8h","2c2dJh",*FLOPS)
    assert len({orbit(f) for f in FLOPS})==2
    cases={}
    for r in good[2:]:
        f=r["flop"];w=r["ranks"]["114"]
        assert not r["can_dispatch_native"] and not r["certifiable"]
        cards=f+w["turn"]+w["river"]+w["hero"]+w["villain"]
        assert len(cards)==18 and len({cards[i:i+2] for i in range(0,18,2)})==9
        assert all(x>0 for x in w["assumed_range_weights"])
        cases[f]=[w["turn"]]
    return d,cases
def preflight(a,h):
    priority()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(PARENT,BRANCH,"completed","success",1)
    j=api("/actions/jobs/"+str(JOB))
    assert (j["run_id"],j["head_sha"],j["conclusion"])==(RUN,PARENT,"success")
    assert {s["name"]:s["conclusion"] for s in j["steps"]}["Audit exact rendered routes and freeze previously unmentioned LMP roots"]=="success"
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1052-LMP-new-root-static-cohort",7919,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    d,cases=cohort(raw)
    a.ingress.write_bytes(raw)
    row=next(r for r in d["rows"] if r["flop"]==a.flop)
    rec=dict(head=h,flop=a.flop,turns=cases[a.flop],static_row=row,source_artifact=ART,source_sha256=DIGEST,
             can_dispatch_native=False,no_global_history_clearance=True)
    dump(a.receipt,rec)
    try:
        rec["archive_inventory"]=archive_inventory([dict(canonical_flop=orbit(a.flop))])
        rec["legacy"]=old_records(a.flop)
        paths=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
        pat=literal_pattern(a.flop)
        rec["historical_archive_paths"]=sorted({p for p in paths if re.search(pat,p,re.I)})
        dump(a.receipt,rec)
        assert not(rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"] or rec["historical_archive_paths"])
        # Only the original B1053's exact static cohort assertion may be ignored.
        # It neither selected nor dispatched these two roots; all other matches block.
        assert git("rev-parse",BASE+"^")==PARENT
        assert git("rev-parse",BASE+":tools/hu_b1053_rank114_frozen_native.py")=="a3e4ca1a0e532c1db777dc1259fe2ffcfc20aa2c"
        assert git("rev-parse",BASE+":.github/workflows/nl2-hu-b1053-rank114-frozen-native.yml")=="5d39ff5908ddc60cf5f318b79cd30932605757c6"
        pat="|".join(history.variants(a.flop))
        delta=git("diff","--unified=0",PARENT,BASE,"--","tools",".github/workflows")
        hits=[line for line in delta.splitlines() if line[:1] in ("+","-") and re.search(pat,line,re.I)]
        assert hits==['+    assert tuple(r["flop"] for r in good)==(*FLOPS,"Jc4d2h","Tc3h2c")'],hits
        rec["static_only_previous_diff"]=hits
        history.PARENT=PARENT
        rec["history"]=history.historical_dispatch(a.flop)
        active=[]
        for status in ("queued","in_progress"):
            q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
            assert q["total_count"]==len(q["workflow_runs"])
            active.extend([dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h])
        rec["parallel_other_head"]=active
        assert not active
        native.CASES=cases
        native.run(a)
        rec["can_dispatch_native"]=True
        dump(a.receipt,rec)
        print(json.dumps(dict(flop=a.flop,turns=cases[a.flop],can_dispatch_native=True)))
    except Exception as e:
        rec["blocked_reason"]=type(e).__name__+": "+str(e)[:2000]
        dump(a.receipt,rec)
        raise
def run(a):
    h=guard()
    if a.preflight:return preflight(a,h)
    d,cases=cohort(a.ingress.read_bytes())
    rec=read(a.receipt)
    row=next(r for r in d["rows"] if r["flop"]==a.flop)
    assert (rec["head"],rec["flop"],rec["turns"],rec["static_row"],rec["can_dispatch_native"],rec["source_sha256"])==(h,a.flop,cases[a.flop],row,True,DIGEST)
    assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
    assert not rec["history"]["history_matches"] and not rec["history"]["artifact_name_matches"]
    p=a.output/"proof.json"
    if a.driver:assert not a.output.exists()
    else:
        old=read(p)
        assert old["historical_preflight_sha256"]==sha(a.receipt.read_bytes())
        for path,digest in old["native_files"].items():
            assert sha((a.output/path).read_bytes())==digest
    native.CASES=cases
    native.run(a)
    proof=read(p)
    assert (proof["rank"],proof["model"],proof["spot"],proof["actor"],proof["flop"],proof["line"])==(114,native.MODEL,"LMP_CO_BB",0,a.flop,"x x/x b66 c/")
    assert (proof["root_pot"],proof["root_stack"],proof["turn_bet"],proof["river_pot"],proof["river_stack"])==(250,9900,165,580,9735)
    assert proof["positive_distinct_flops"] in (0,1)
    assert proof["native_flop_solves_repeated"]==0 and not proof["reused_native_flop"]
    assert [t["turn"] for t in proof["turns"]]==cases[a.flop]
    proof.update(schema="NL2_B1054_R114_FROZEN_NATIVE_CANDIDATE_V1",
        historical_preflight_sha256=sha(a.receipt.read_bytes()),cohort_artifact=ART,cohort_sha256=DIGEST,
        not_a_certification=True,independent_source_replay_required=True,certificate_promotions=0)
    dump(p,proof)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","receipts","output","receipt","ingress"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
