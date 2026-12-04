"""B1063: authenticate and independently replay B1062 negatives without native solver.
Create detached archive candidate only after full audit; never move a ref in CI."""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1062_rank104_105_mono_native as native

BASE="98589dd9c4a5beca591be595dbe108860ded7b34"
RUN=47284572223
AUDIT=47284572117
PREFIX="data/solver_evidence/b1063_rank104_105_mono_negative/"
FILES={"tools/hu_b1063_rank104_105_mono_archive.py",".github/workflows/nl2-hu-b1063-rank104-105-mono-archive.yml","docs/NL2_HU_B1063_R104_R105_MONO_ARCHIVE.md"}
PINS={
    "tools/hu_b1062_rank104_105_mono_native.py":"6598739edf65918b008e1eac8a0a5f304a954316",
    ".github/workflows/nl2-hu-b1062-rank104-105-mono-native.yml":"2ab2e1faaf72800f1f05759046a37d0ad50a4c52",
    native.REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
    "tools/hu_b713_btn_lead_routes.cjs":"c74c7ec997694924fd5d67ba47aa799b52113023",
    "tools/hu_b1015_rank104_107_cohort.py":"f94783b45067375d58239c77803c488683b906fc",
}
CASES={
    "6c3c2c":(144878038030,15817274098,133413,"167d1afcca10d2fe3fae06421f96920c7ddf3c95f64fc30e43da47ef9ebf7470"),
    "Jc3c2c":(144878038393,15816926899,127696,"425d32b69bf13b554817cc23109c0ac012e4afda13168d2f8a178430c9b56005"),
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
    for f,b in PINS.items():
        assert git("hash-object",f)==git("rev-parse",BASE+":"+f)==b,f
    priority()
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        assert not [r for r in q["workflow_runs"] if r["head_sha"]!=h]
    return h

def prepare(out,solver):
    h=guard()
    assert solver==Path("pinned-solver").resolve()
    assert git("-C",str(solver),"rev-parse","HEAD")==native.SOLVER
    assert not git("-C",str(solver),"status","--porcelain")
    out.mkdir(parents=True,exist_ok=False)
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    receipts={"runs":{},"jobs":[],"artifacts":[]}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(BASE,BRANCH,"completed","success",1)
        receipts["runs"][str(rid)]=r
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    arts=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==arts["total_count"]==len(arts["artifacts"])==2
    assert {j["id"] for j in jobs["jobs"]}=={v[0] for v in CASES.values()}
    assert {a["id"] for a in arts["artifacts"]}=={v[1] for v in CASES.values()}
    observations=[]
    real_solve=native.solve
    def replay_only(folder,job,driver):
        assert driver is None and (folder/"job.json").is_file() and (folder/"result.json").is_file()
        return real_solve(folder,job,None)
    native.solve=replay_only
    # The original guard applies to the original dispatch commit; the archive's
    # own guard pins its descendant, original script/registry, PR and ancestry.
    native.guard=lambda:BASE
    for flop,(jid,aid,size,digest) in CASES.items():
        j,=[x for x in jobs["jobs"] if x["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate frozen cohort and clear historical dispatches","Build pinned Rust driver","Solve one new original and replay exact sources without driver","Run actions/upload-artifact@v4"):
            assert steps[step]=="success"
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1062-R104-R105-"+flop,size,"sha256:"+digest,False)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        receipts["jobs"].append(j);receipts["artifacts"].append(a)
        with TemporaryDirectory() as tmp,zipfile.ZipFile(io.BytesIO(raw)) as z:
            valid(z)
            d=Path(tmp)
            recraw=z.read(unique(z,"preflight.json"))
            ingress=z.read(unique(z,"b1015-original.zip"))
            rec=json.loads(recraw)
            report,row,turns=native.cohort(ingress,flop)
            assert (rec["head"],rec["flop"],rec["turns"],rec["static_row"],rec["can_dispatch_native"])==(BASE,flop,turns,row,True)
            assert not(rec["parallel_other_head"] or rec["historical_archive_paths"] or rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["dedup"]["history_matches"] or rec["dedup"]["artifact_name_matches"])
            receipt=d/"preflight.json";receipt.write_bytes(recraw)
            ing=d/"b1015-original.zip";ing.write_bytes(ingress)
            pn,=[n for n in z.namelist() if n=="native/proof.json" or n.endswith("/native/proof.json")]
            pf=json.loads(z.read(pn))
            assert (pf["schema"],pf["flop"],pf["spot"],pf["actor"],pf["solver"],pf["rust"])==("NL2_B1062_R104_R105_MONO_NATIVE_CANDIDATE_V1",flop,"BTN_BB",1,native.SOLVER,native.RUST)
            assert pf["preflight_sha256"]==sha(recraw) and pf["source_sha256"]==sha(ingress)==native.DIGEST
            assert pf["positive_distinct_flops_by_rank"]=={"104":0,"105":0}
            assert (pf["native_flop_solves"],pf["cert_promotions"],pf["formal_lock_additions"],pf["formal_nonpolarized_additions"])==(1,0,0,0)
            assert pf["not_a_certification"] and 0<=pf["root_gap_pct"]<=.5
            assert [t["turn"] for t in pf["turns"]]==turns
            # The jobs emitted only root files: no GTO or lock subgame was eligible.
            assert all(t["negative_stage"]=="ZERO_ROOT_JOINT_UI_RIVERS" and not t["gto_solved"] and not t["actor_locked"] and not t["common"] and not any(t["picks"].values()) for t in pf["turns"])
            prefix=pn[:-len("proof.json")];dest=d/"native";dest.mkdir()
            for name in z.namelist():
                if not name.startswith(prefix) or name.endswith("/"):continue
                p=dest/name[len(prefix):];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
            def hashes():return {str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            assert hashes()==pf["native_file_sha256"]
            assert set(hashes())=={"flop/job.json","flop/result.json","routes.json"}
            native.main(SimpleNamespace(solver=solver,flop=flop,output=dest,receipt=receipt,ingress=ing,driver=None,preflight=False))
            assert read(dest/"proof.json")==pf and hashes()==pf["native_file_sha256"]
        (root/(flop+"-source.zip")).write_bytes(raw)
        observations.append(dict(flop=flop,ranks=[104,105],classification="NEGATIVE_ON_TESTED_NATIVE_BOUNDARY_ONLY",source_artifact=aid,source_sha256=digest,proof=pf,preflight=rec))
    dump(root/"receipts.json",receipts)
    dump(root/"classification.json",dict(ranks=[104,105],observations=observations,no_claim_global_exhaustion=True,native_solves_this_archive=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(out/"prepared.json",dict(parent=h,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps(dict(ranks=[104,105],independently_replayed_roots=2,negative_distinct_flops=2,native_solves=0,formal_promotions=0)))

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
    c=api("/git/commits",{"message":"B1063 archive two independently replayed rank104/105 mono negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))
if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
