"""B1060: authenticate B1059 completed original root, then only missing turn/lock.
Never rerun the native root; a candidate is not a certificate."""
import argparse, io, json, os, shutil, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1059_rank114_root_checkpoint as prior
import hu_b856_rank114_midhigh as native

PARENT="c0a6f6afecabcb53c29be78b5fe75b71a87a7f5a"
RUN=47231787152
AUDIT=47231787016
JOB=144700477452
ART=15786893753
DIGEST="1528233ddb5390daa14887aa95d42877423e5163dd019f7a0411049a042d91dc"
SIZE=9259826
FLOP="Jc4d2h"
ROOT_JOB="fad2beb338011c0982b0f4d846b3dc2033d2bce9665710eb39212192134cbd8c"
FILES={"tools/hu_b1060_rank114_checkpoint_continuation.py",".github/workflows/nl2-hu-b1060-rank114-checkpoint-continuation.yml","docs/NL2_HU_B1060_R114_CHECKPOINT_CONTINUATION.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    pr=api("/pulls/2")
    assert (pr["state"],pr["draft"],pr["merged"],pr["head"]["repo"]["full_name"],pr["head"]["ref"],pr["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,b in prior.PINS.items():assert git("hash-object",f)==b,f
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        assert not [r for r in q["workflow_runs"] if r["head_sha"]!=h]
    return h
def read(path):return json.loads(path.read_bytes())
def prepare(out):
    h=guard();priority();out.mkdir(parents=True,exist_ok=False)
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(PARENT,BRANCH,"completed","success",1)
    j=api("/actions/jobs/"+str(JOB))
    assert (j["run_id"],j["head_sha"],j["conclusion"])==(RUN,PARENT,"success")
    assert {s["name"]:s["conclusion"] for s in j["steps"]}["One exact root checkpoint only with four CPU threads"]=="success"
    m=api("/actions/artifacts/"+str(ART))
    assert (m["name"],m["size_in_bytes"],m["digest"],m["expired"])==("B1059-R114-Jc4d2h-root-checkpoint",SIZE,"sha256:"+DIGEST,False)
    assert (m["workflow_run"]["id"],m["workflow_run"]["head_sha"])==(RUN,PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==SIZE and sha(raw)==DIGEST
    (out/"original-checkpoint.zip").write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        for name in ("checkpoint.json","recovery-preflight.json","two-positive-reconciliation.json","flop/job.json","flop/result.json","receipts/14600026283.zip","receipts/14600026283.json"):
            dst=out/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(z.read(unique(z,name)))
    cp=read(out/"checkpoint.json");pre=read(out/"recovery-preflight.json")
    assert (cp["head"],cp["flop"],cp["root_job_sha256"],cp["native_root_solves"],cp["turn_solves"],cp["formal_promotions"])==(PARENT,FLOP,ROOT_JOB,1,0,0)
    assert cp["independent_replay_required"] and not cp["completed_root_repeat"]
    assert (pre["head"],pre["flop"],pre["job_sha256"],pre["root_only"])==(PARENT,FLOP,ROOT_JOB,True)
    assert sha((out/"flop/job.json").read_bytes())==ROOT_JOB
    assert sha((out/"flop/result.json").read_bytes())==cp["root_result_sha256"]
    root=read(out/"flop/result.json")
    assert (root["flop"],root["pot"],root["stack"])==(FLOP,250,9900)
    assert not root["info"].get("lock_stats") and 0<=root["info"]["gto_expl_pct"]<=.5
    assert root["info"]["gto_expl_pct"]==cp["exploitability_pct"]
    import subprocess
    route=json.loads(subprocess.check_output(["node","tools/hu_b733_rank114_routes.cjs"]))["routes"]
    boundaries=[]
    for t in pre["turns"]:
        stats,cards=native.parent_gate(root,t,route)
        boundaries.append(dict(turn=t,gate=stats,river_extracts=cards))
    assert boundaries==cp["turn_boundaries"]
    assert len(pre["turns"])==1
    work=out/"native";(work/"flop").mkdir(parents=True)
    for name in ("job.json","result.json"):shutil.copyfile(out/"flop"/name,work/"flop"/name)
    dump(out/"continuation-receipt.json",dict(head=h,checkpoint_run=RUN,checkpoint_artifact=ART,checkpoint_zip_sha256=DIGEST,root_job_sha256=ROOT_JOB,root_result_sha256=cp["root_result_sha256"],turns=pre["turns"],boundaries=boundaries,native_root_solves_this_batch=0,formal_promotions=0))
def run(out,solver,driver):
    h=guard();rec=read(out/"continuation-receipt.json")
    assert rec["head"]==h and rec["native_root_solves_this_batch"]==0
    work=out/"native"
    def root_guard():
        assert sha((work/"flop/job.json").read_bytes())==ROOT_JOB
        assert sha((work/"flop/result.json").read_bytes())==rec["root_result_sha256"]
    root_guard()
    assert not (work/"proof.json").exists()
    assert {p.name for p in work.iterdir()}=={"flop"}
    native.CASES={FLOP:rec["turns"],"2c2dJh":["3s"]}
    # Native.run's driver=None for existing result files enforces exact saved job
    # equality. Also fail closed if the original root is ever passed a driver.
    real_solve=native.solve
    def safe_solve(folder,job,driver_arg):
        if folder==work/"flop":
            assert driver_arg is None
            root_guard()
        return real_solve(folder,job,driver_arg)
    native.solve=safe_solve
    args=argparse.Namespace(solver=solver,receipts=out/"receipts",output=work,flop=FLOP,driver=driver,preflight=False)
    native.run(args)
    root_guard()
    proof=read(work/"proof.json")
    assert proof["native_files"]["flop/job.json"]==ROOT_JOB and proof["native_files"]["flop/result.json"]==rec["root_result_sha256"]
    assert (proof["rank"],proof["actor"],proof["line"],proof["flop"])==(114,0,"x x/x b66 c/",FLOP)
    assert [t["turn"] for t in proof["turns"]]==rec["turns"]
    assert proof["native_flop_solves_repeated"]==0
    for path,digest in proof["native_files"].items():assert sha((work/path).read_bytes())==digest
    # Independent no-driver replay of all observed results; identical proof.
    args.driver=None
    native.run(args)
    root_guard()
    assert read(work/"proof.json")==proof
    dump(out/"classification.json",dict(rank=114,flop=FLOP,source=rec,proof=proof,classification="POSITIVE_NATIVE_PAIR_CANDIDATE_ONLY" if proof["positive_distinct_flops"] else "NATIVE_NEGATIVE",completed_root_reused=True,native_root_solves_this_batch=0,independent_archive_and_promotion_gate_required=True,formal_promotions=0))
    print(json.dumps(dict(rank=114,positive_distinct_flops=proof["positive_distinct_flops"],native_root_solves=0,formal_promotions=0)))
if __name__=="__main__":
    mode=sys.argv[1];out=Path(sys.argv[2]).resolve()
    if mode=="prepare":prepare(out)
    elif mode=="run":run(out,Path(sys.argv[3]).resolve(),Path(sys.argv[4]).resolve())
    else:raise ValueError(mode)
