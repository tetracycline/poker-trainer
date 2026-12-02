"""B1031: exact archived B941 identity adjudication; read only, no native dispatch."""
import argparse,io,json,os,re,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b975_rank109_positive_ingress import orbit
import hu_b1029_rank157_native as previous
from hu_b1000_frequency_priority_audit import main as priority

PARENT="cbd2ce99ecda70e134b929cca9a8fa82da8b7c03"
BASE="f28080e2daa26cbc600ef820b5fc1261de3cdf06"
AID=15272283063
DIGEST="f056faec04a9184a05dcb5989fc872c58f0ca099ad5f06ac870ec807baebb690"
JOB="860a914e1d2e92b5442522166a25836cbac0bcbf436098118535ebadc36ec0da"
RESULT="d97404ab8b89116757b509b75d12265d8649321aa009cd157089c30398ea3b04"
PREFIX=Path("data/solver_evidence/b942_b941_negative_archive")
def read(p):return json.loads(Path(p).read_bytes())
def main(out):
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for path in ("data/nl2_hu_multiboard_status_current.json","data/nl2_hu_multiboard_prerank.json"):
        assert git("hash-object",path)==git("rev-parse",PARENT+":"+path)
    priority()
    out.mkdir(parents=True,exist_ok=True)
    remaining=read("data/solver_evidence/b1030_rank157_negative/remaining_frozen_cohort.json")
    assert remaining["verified_native_negative"]==["2c3cJd/Qc"]
    assert remaining["preflight_blocked_not_native_negative"]==["2c2d7h/3c","2c3c7c/2d","2c3c7d/8c"]
    assert remaining["ambiguous_lead"]["id"]==AID
    pins=read(PREFIX/"receipts.json")
    row,=[x for x in pins["rows"] if x["artifact"]==AID]
    assert (row["flop"],row["turn"],row["zip_sha256"],row["job_sha256"],row["result_sha256"],row["byte_identical_readonly_replay"])==("8h7h3c","2c",DIGEST,JOB,RESULT,True)
    meta=api("/actions/artifacts/"+str(AID))
    assert (meta["name"],meta["digest"],meta["expired"],meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==("B941-R92-8h7h3c-2c","sha256:"+DIGEST,False,46167750321,BASE)
    raw=(PREFIX/"8h7h3c-2c.zip").read_bytes()
    assert len(raw)==90252 and sha(raw)==DIGEST
    assert raw==api("/actions/artifacts/"+str(AID)+"/zip",raw=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        names=[n for n in z.namelist() if not n.endswith("/")]
        assert len(names)==len(set(names))==4
        def get(suffix):
            name,=[n for n in names if n==suffix or n.endswith("/"+suffix)]
            return z.read(name)
        j=get("gto/job.json");v=get("gto/result.json");proof=get("proof.json");pre=get("b941-preflight.json")
    assert sha(j)==JOB and sha(v)==RESULT
    assert proof==(PREFIX/"8h7h3c-2c.json").read_bytes()
    q=json.loads(proof);r=json.loads(pre);job=json.loads(j);res=json.loads(v)
    assert q["receipt"]==r and r["head"]==BASE
    assert (r["flop"],r["turn"],r["job_sha256"])==("8h7h3c","2c",JOB)
    assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==("8h7h3c","2c",1100,9475,["x","b50","c","/"])
    assert (res["flop"],res["pot"],res["stack"])==("8h7h3c",1100,9475)
    assert q["gto_job_sha256"]==JOB and q["gto_result_sha256"]==RESULT
    assert q["negative_stage"]=="ZERO_GTO_RENDERED_ACTION_WITNESSES" and q["not_a_certification"]
    assert (q["native_flop_solves"],q["gto_turn_subgames"],q["actor_locked_turn_subgames"])==(0,1,0)
    target="2c3c7d"
    # Same flattened substring is not a matching flop. Compare the actual
    # source's three-card suit orbit, not a four-card board or artifact name.
    assert orbit(job["flop"])!=orbit(target)
    assert any(v in re.sub(r"[^a-z0-9]","",meta["name"].lower()) for v in previous.history.variants(target))
    # Authenticate all prior preflight-only failure boundaries again.
    blocked=previous.failed_boundary()
    blocked["b1028"]=previous.b1028_boundary(out)
    report=dict(head=h,rank=157,target_flop=target,target_turn="8c",artifact=AID,artifact_name=meta["name"],
        original_flop=job["flop"],original_turn=job["turn"],original_flop_orbit=str(orbit(job["flop"])),target_flop_orbit=str(orbit(target)),
        original_zip_sha256=DIGEST,original_job_sha256=JOB,original_result_sha256=RESULT,
        classification="EXACT_ARTIFACT_NOT_SAME_FLOP_ORBIT",source_negative_retained=True,prior_blocked_receipts=blocked,
        can_dispatch_native=False,other_historical_leads_not_cleared=True,requires_new_full_history_dedup=True,
        native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);main(p.parse_args().out)
