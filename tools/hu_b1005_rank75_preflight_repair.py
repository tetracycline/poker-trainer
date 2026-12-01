"""B1005: repair B1004 pre-native guard; same frozen B1003 rank75 flops.
Native candidates only, fail closed on any historical dispatch or source collision."""
import argparse, io, json, os, re, zipfile
from pathlib import Path
import hu_b830_rank75_new_monotone as old
import hu_b899_rank29_cohort_native as hist
from hu_b886_detached_price_candidate import api, git, REPO, BRANCH
from hu_b975_rank109_positive_ingress import orbit, archive_inventory
from hu_b976_rank109_native import old_records, literal_pattern
from hu_b467_river_source_gate import compact, json_bytes, sha
from hu_b1000_frequency_priority_audit import main as audit_priority

SOURCE="18433e9701ca6bfad5f513ba2db6dbee31ffc652"
PARENT="f08d83a1ce856079193bfa88f161af04b6993479"
FAILED_RUN=46641277455
FULL_AUDIT=46641277410
FAILED_JOBS={142620762205:"Td4d2d",142620762760:"Td3d2d"}
B1004_FILES={"tools/hu_b1004_rank75_frozen_native.py",".github/workflows/nl2-hu-b1004-rank75-frozen-native.yml","docs/NL2_HU_B1004_R75_FROZEN_NATIVE.md"}
RUN=46631529062
AUDIT=46631528856
ART=15479745428
DIGEST="88f20547cd4964fd518cff7069153288dbf16947f9c7260a41185b13aaffc93d"
FLOPS=("Td3d2d","Td4d2d")
REG="data/nl2_hu_multiboard_status_current.json"
WORKER="tools/hu_b1005_rank75_preflight_repair.py"
FILES={WORKER,".github/workflows/nl2-hu-b1005-rank75-preflight-repair.yml",
       "docs/NL2_HU_B1005_R75_PREFLIGHT_REPAIR.md"}
APP=("cf3682f6c04f8dae054010c8e4e192dbed31be56","15aee97e53a156fe073c96a120638a8a3679958f","88f702e6d0a645e23b1f9359febfab658ec92f80")

def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1", "Never rerun attempted native work"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert tuple(git("hash-object",p) for p in old.checked.APP_FILES)==APP
    assert git("hash-object",old.WORKER)=="6a0da607f95ed6327bf2dec80e3b50093063a13a"
    r=json.loads(Path(REG).read_bytes())["records"][old.native.MODEL]
    assert r["label"]=="APPROX" and r["frequency_rank"]==75 and r["estimated_nl2_occurrence_opportunity_frac"]>=.002
    return h

def frozen(raw,flop):
    assert len(raw)==3015 and sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        a,=[n for n in z.namelist() if n.endswith("rank75-static-ingress.json")]
        b,=[n for n in z.namelist() if n.endswith("rank57-current-boundary.json")]
        report=json.loads(z.read(a)); bound=json.loads(z.read(b))
    assert bound["upper_bound_counts"]["passes_both_upper_bounds"]==0
    assert report["rank"]==75 and report["native_solves"]==report["cert_promotions"]==0
    assert report["schema"]=="NL2_B1003_R75_SOURCE_BLIND_MONOTONE_INGRESS_V1"
    assert report["selected_before_hand_evaluation"][:2]==list(FLOPS)
    assert [r["flop"] for r in report["rows"]]==report["selected_before_hand_evaluation"]
    row,=[r for r in report["rows"] if r["flop"]==flop]
    assert not row["can_dispatch_native"] and not row["certifiable"]
    assert (row["hero"],row["opponent"])==(old.HERO,old.FOE)
    turns=row["static_eligible_turns"][:3]
    assert turns and len(turns)==len(set(turns))
    return row,turns

def failed_before_native():
    # Exclude only the proven non-executing B1004 commit from history.
    assert git("rev-parse",PARENT+"^")==SOURCE
    assert set(git("diff","--name-only",SOURCE,PARENT).splitlines())==B1004_FILES
    for rid,conclusion in ((FAILED_RUN,"failure"),(FULL_AUDIT,"success")):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(PARENT,BRANCH,"completed",conclusion,1)
    j=api("/actions/runs/"+str(FAILED_RUN)+"/jobs?per_page=100")
    assert j["total_count"]==len(j["jobs"])==2
    for job in j["jobs"]:
        assert job["id"] in FAILED_JOBS
        assert job["name"]=="solve ("+FAILED_JOBS[job["id"]]+")"
        assert (job["status"],job["conclusion"])==("completed","failure")
        steps={s["name"]:s["conclusion"] for s in job["steps"]}
        assert steps["Authenticate frozen ingress and historical source clearance"]=="failure"
        for name in ("Build pinned native driver","Solve unique original and preserve boundary extractions","Read original checkpoint and verify both policies and replay without driver"):
            assert steps[name]=="skipped"
    art=api("/actions/runs/"+str(FAILED_RUN)+"/artifacts?per_page=100")
    assert art["total_count"]==len(art["artifacts"])==0
    return dict(run=FAILED_RUN,jobs=FAILED_JOBS,native_step_executed=False,artifacts=0)

def preflight(a,h):
    audit_priority()
    failure=failed_before_native()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(SOURCE,BRANCH,"completed","success")
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1003-current-boundary-and-static-ingress",3015,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,SOURCE)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==3015 and sha(raw)==DIGEST
    a.ingress.write_bytes(raw)
    row,turns=frozen(raw,a.flop)
    inv=archive_inventory([dict(canonical_flop=orbit(a.flop))])
    legacy=old_records(a.flop)
    pat=literal_pattern(a.flop)
    names=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    paths=sorted({p for p in names if re.search(pat,p,re.I)})
    receipt=dict(head=h,flop=a.flop,turns=turns,static_row=row,source_artifact=ART,source_sha256=DIGEST,
                 archive_inventory=inv,legacy_original_scope=legacy,historical_archive_paths=paths,
                 can_dispatch_native=False,global_history_clearance=False,prior_pre_native_failure=failure)
    a.receipt.write_bytes(json_bytes(receipt))
    assert not (inv["hits"] or inv["errors"] or legacy["matches"] or paths), "Historical source collision or incomplete review"
    # B1003 has no hardcoded flop literals and no native work. Include all
    # ancestors, not only the retained source inventory.
    prev=hist.PARENT
    try:
        hist.PARENT=SOURCE
        dedup=hist.historical_dispatch(a.flop)
    finally:
        hist.PARENT=prev
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend(dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h)
    receipt.update(dedup=dedup,parallel_other_head=active)
    a.receipt.write_bytes(json_bytes(receipt))
    assert not active, "Another head has active candidate work"
    old.CASES={f:frozen(raw,f)[1] for f in FLOPS}
    old.prior.APP=APP
    _,_,job,eligible=old.preflight(a)
    assert eligible==turns
    receipt.update(root_job_sha256=sha(compact(job)),can_dispatch_native=True)
    a.receipt.write_bytes(json_bytes(receipt))
    print(json.dumps(receipt,sort_keys=True))

def run(a):
    h=guard()
    if a.preflight:
        preflight(a,h)
        return
    rec=json.loads(a.receipt.read_bytes())
    assert rec["head"]==h and rec["flop"]==a.flop and rec["can_dispatch_native"]
    assert rec["source_artifact"]==ART and rec["source_sha256"]==DIGEST
    row,turns=frozen(a.ingress.read_bytes(),a.flop)
    assert rec["static_row"]==row and rec["turns"]==turns
    old.CASES={f:frozen(a.ingress.read_bytes(),f)[1] for f in FLOPS}
    old.prior.APP=APP
    _,_,job,eligible=old.preflight(a)
    assert eligible==turns and sha(compact(job))==rec["root_job_sha256"]
    old.run(a)
    assert sha((a.output/"flop/job.json").read_bytes())==rec["root_job_sha256"]
    if not a.checkpoint_only:
        path=a.output/"proof.json"
        proof=json.loads(path.read_bytes())
        assert proof["flop"]==a.flop and proof["origin"]["root_job_sha256"]==rec["root_job_sha256"]
        proof.update(schema="NL2_B1005_R75_FROZEN_NATIVE_CANDIDATE_V1",
                     historical_preflight_sha256=sha(a.receipt.read_bytes()),ingress_sha256=DIGEST,
                     wrapper_blob=git("hash-object",WORKER),not_a_certification=True,
                     independent_same_two_physical_hands_gate_pending=True)
        path.write_bytes(json_bytes(proof))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","output","receipt","ingress"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--checkpoint",type=Path)
    p.add_argument("--checkpoint-only",action="store_true")
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
