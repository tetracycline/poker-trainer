"""B1061: authenticate and independently replay B1060 saved-root negative.
No native driver; no ref movement in CI; no registry promotion."""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1059_rank114_root_checkpoint as prior
import hu_b1060_rank114_checkpoint_continuation as continuation
import hu_b856_rank114_midhigh as native

BASE="864b5ed897e3e7295e62e26a18757bc4bf726856"
RUN=47239877745
AUDIT=47239877674
JOB=144728404527
ART=15791121665
SIZE=19384914
DIGEST="d9578aad468d811813b7fea843647043de26920c27ffa905b1f3258b78334b28"
FLOP="Jc4d2h"
PREFIX="data/solver_evidence/b1061_rank114_saved_root/"
FILES={"tools/hu_b1061_rank114_saved_root_archive.py",".github/workflows/nl2-hu-b1061-rank114-saved-root-archive.yml","docs/NL2_HU_B1061_R114_SAVED_ROOT_ARCHIVE.md"}
PINS={
    "tools/hu_b1060_rank114_checkpoint_continuation.py":"afaee19bf5f4a9f87d4f01eb53434aaef2efab62",
    "tools/hu_b856_rank114_midhigh.py":"f62ed39c000dc8844a1a927ca1d45f5b135a8130",
    "tools/hu_b1059_rank114_root_checkpoint.py":"0fa02c78161930a63a6b794747c71d768fd52b02",
    ".github/workflows/nl2-hu-b1060-rank114-checkpoint-continuation.yml":"a61aeb490057f00837bc80782138b443a64945c8",
    **prior.PINS,
}
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,b in PINS.items():assert git("hash-object",f)==b,f
    priority()
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        assert not [r for r in q["workflow_runs"] if r["head_sha"]!=h]
    return h

def prepare(out,solver):
    h=guard();assert git("-C",str(solver),"rev-parse","HEAD")==native.SOLVER
    assert not git("-C",str(solver),"status","--porcelain")
    out.mkdir(parents=True,exist_ok=False)
    prior.reconcile(out)
    receipts={"runs":{}}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(BASE,BRANCH,"completed","success",1)
        receipts["runs"][str(rid)]=r
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    arts=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==arts["total_count"]==len(arts["artifacts"])==1
    j,=jobs["jobs"];assert (j["id"],j["head_sha"],j["conclusion"],j["name"])==(JOB,BASE,"success","continuation")
    steps={s["name"]:s["conclusion"] for s in j["steps"]}
    for step in ("Authenticate completed original root and replay boundary","Compile pinned driver","Missing turn and actor lock only with no-driver replay"):
        assert steps[step]=="success"
    a=api("/actions/artifacts/"+str(ART))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1060-R114-Jc4d2h-saved-root-continuation",SIZE,"sha256:"+DIGEST,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
    assert arts["artifacts"][0]["id"]==ART
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==SIZE and sha(raw)==DIGEST
    receipts.update(job=j,artifact=a)
    with TemporaryDirectory() as tmp,zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        cl=json.loads(z.read(unique(z,"classification.json")))
        rec=json.loads(z.read(unique(z,"continuation-receipt.json")))
        assert (cl["rank"],cl["flop"],cl["classification"],cl["formal_promotions"],cl["native_root_solves_this_batch"])==(114,FLOP,"NATIVE_NEGATIVE",0,0)
        assert cl["source"]==rec and cl["completed_root_reused"] and cl["independent_archive_and_promotion_gate_required"]
        assert (rec["head"],rec["checkpoint_run"],rec["checkpoint_artifact"],rec["checkpoint_zip_sha256"],rec["root_job_sha256"],rec["native_root_solves_this_batch"],rec["formal_promotions"])==(BASE,continuation.RUN,continuation.ART,continuation.DIGEST,continuation.ROOT_JOB,0,0)
        checkpoint=z.read(unique(z,"original-checkpoint.zip"))
        assert len(checkpoint)==continuation.SIZE and sha(checkpoint)==continuation.DIGEST
        with zipfile.ZipFile(io.BytesIO(checkpoint)) as cpz:
            valid(cpz)
            cp=json.loads(cpz.read(unique(cpz,"checkpoint.json")))
            assert (cp["head"],cp["flop"],cp["root_job_sha256"],cp["root_result_sha256"],cp["native_root_solves"],cp["turn_solves"])==(continuation.PARENT,FLOP,rec["root_job_sha256"],rec["root_result_sha256"],1,0)
            assert cp["turn_boundaries"]==rec["boundaries"]
            for f,key in (("flop/job.json","root_job_sha256"),("flop/result.json","root_result_sha256")):
                assert sha(cpz.read(next(n for n in cpz.namelist() if n==f or n.endswith("/"+f))))==rec[key]
        pn,=[n for n in z.namelist() if n=="native/proof.json" or n.endswith("/native/proof.json")];pf=json.loads(z.read(pn))
        assert cl["proof"]==pf
        assert (pf["schema"],pf["rank"],pf["model"],pf["spot"],pf["actor"],pf["flop"],pf["line"])==("NL2_B856_R114_NEW_MIDHIGH_TWO_SEAT_V1",114,native.MODEL,"LMP_CO_BB",0,FLOP,"x x/x b66 c/")
        assert (pf["root_pot"],pf["root_stack"],pf["turn_bet"],pf["river_pot"],pf["river_stack"])==(250,9900,165,580,9735)
        assert abs(9735/580/pf["model_spr"]-1)<.05
        assert (pf["solver"],pf["rust"],pf["range_sha256"],pf["pool_sha256"])==(native.SOLVER,native.RUST,native.RANGES,native.POOL)
        assert pf["selected"] is None and all(not t["common"] for t in pf["turns"])
        assert [t["turn"] for t in pf["turns"]]==rec["turns"]
        assert tuple(pf[k] for k in ("positive_distinct_flops","native_locked_public_boards","joint_halfpot_assessed","nonpolarized_candidates","native_flop_solves_repeated"))==(0,0,0,0,0)
        assert pf["native_files"]["flop/job.json"]==rec["root_job_sha256"] and pf["native_files"]["flop/result.json"]==rec["root_result_sha256"]
        prefix=pn[:-len("proof.json")];dest=Path(tmp)/"native";dest.mkdir()
        for name in z.namelist():
            if not name.startswith(prefix) or name.endswith("/"):continue
            rel=name[len(prefix):]
            p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
        def hashes():return {str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
        assert hashes()==pf["native_files"]
        original=Path(tmp)/"receipts";original.mkdir()
        for name in ("14600026283.json","14600026283.zip"):
            (original/name).write_bytes(z.read(unique(z,name)))
        native.CASES={FLOP:rec["turns"],"2c2dJh":["3s"]}
        # Replay only: guard every call so a missing output cannot invoke a driver.
        real_solve=native.solve
        def replay_only(folder,job,driver_arg):
            assert driver_arg is None and (folder/"result.json").is_file() and (folder/"job.json").is_file()
            return real_solve(folder,job,None)
        native.solve=replay_only
        native.run(SimpleNamespace(solver=solver,receipts=original,output=dest,flop=FLOP,driver=None,preflight=False))
        assert read(dest/"proof.json")==pf and hashes()==pf["native_files"]
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    (root/(FLOP+"-source.zip")).write_bytes(raw)
    dump(root/"receipts.json",receipts)
    dump(root/"classification.json",dict(rank=114,flop=FLOP,source_sha256=DIGEST,classification="NEGATIVE_ON_TESTED_NATIVE_BOUNDARY_ONLY",proof=pf,source=rec,positive_distinct_archived_flops=2,previous_positive_flops=["Th5d2c","2c2dJh"],completed_frozen_cohort_flops=["2c2d8h","2c2dJh","Tc3h2c","Jc4d2h"],no_claim_global_exhaustion=True,native_solves_this_archive=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(out/"prepared.json",dict(parent=h,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps(dict(rank=114,independently_replayed_roots=1,negative_distinct_flops=1,positive_distinct_archived_flops=2,native_solves=0,formal_promotions=0)))

def upload(out):
    parent=guard();p=read(out/"prepared.json")
    assert p["parent"]==parent and p["native_solves"]==p["cert_promotions"]==0
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert path.startswith(PREFIX)
        b=Path(path).read_bytes();assert sha(b)==d
        expect=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(b).decode(),"encoding":"base64"})["sha"]
        assert expect==actual
        entries.append({"path":path,"mode":"100644","type":"blob","sha":actual})
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+parent)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B1061 archive independently replayed rank114 saved-root negative; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
