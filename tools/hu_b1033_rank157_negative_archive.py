"""B1033: authenticate and independently replay B1032 original source bytes, without solving or moving ref."""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1032_rank157_native as wrapper

BASE="2d50a9fcfbe94874e733adbec54e63b5b387ee5a"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=46907114342
AUDIT=46907113786
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1033_rank157_negative/"
PINS={"2c3c7d":(143552211945,15616824047,100957,"8464b3f7ebb891231c36f35f52cd26fba696da2d75a005cb40b9cd71740011bf")}
FILES={"tools/hu_b1033_rank157_negative_archive.py",
       ".github/workflows/nl2-hu-b1033-rank157-negative-archive.yml",
       "docs/NL2_HU_B1033_R157_NEGATIVE_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1032_rank157_native.py")=="4d744b6579f9882db9d6aa78025000a4ee7c7df2"
    assert git("hash-object","tools/hu_b1025_rank157_texture_ingress.py")=="216f4ff6c8b33c1a9266c3333471b66562bd4a2a"
    priority()
    return h

def files_at(dest):
    return {str(p.relative_to(dest)):sha(p.read_bytes()) for p in sorted(dest.rglob("*")) if p.is_file() and p!=dest/"proof.json"}

def prepare(out,solver):
    parent=guard()
    assert solver==Path("pinned-solver").resolve()
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER_PIN
    assert not git("-C",str(solver),"status","--porcelain")
    assert not git("status","--porcelain","--untracked-files=no")
    assert set(git("status","--porcelain","--untracked-files=normal").splitlines()) <= {"?? pinned-solver/"}
    receipts={"runs":{},"jobs":[],"artifacts":[]}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(BASE,BRANCH,"completed","success",1)
        receipts["runs"][str(rid)]=r
    flop="2c3c7d"
    jid,aid,size,digest=PINS[flop]
    ar=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==len(ar["artifacts"])==1
    a,=ar["artifacts"]
    assert a["id"]==aid
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1032-R157-"+flop,size,"sha256:"+digest,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==1
    j,=jobs["jobs"]
    assert (j["id"],j["name"],j["head_sha"],j["conclusion"])==(jid,"solve ("+flop+")",BASE,"success")
    steps={s["name"]:s["conclusion"] for s in j["steps"]}
    for step in ("Authenticate frozen cohort and clear historical dispatches","Build pinned Rust driver","Solve one new original and replay exact sources without driver","Run actions/upload-artifact@v4"):
        assert steps[step]=="success"
    receipts["jobs"].append(j);receipts["artifacts"].append(a)
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(raw)==size and sha(raw)==digest
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    (root/(flop+"-source.zip")).write_bytes(raw)
    with TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        pn=unique(z,"proof.json");before=z.read(pn);pf=json.loads(before)
        pre=z.read(unique(z,"preflight.json"));rec=json.loads(pre)
        ingress=z.read(unique(z,"b1025-original.zip"))
        assert sha(pre)==pf["preflight_sha256"] and sha(ingress)==wrapper.DIGEST==pf["source_sha256"]
        report,row=wrapper.cohort(ingress,flop)
        assert (rec["head"],rec["flop"],rec["can_dispatch_native"],rec["static_row"])==(BASE,flop,True,row)
        assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
        dd=rec["dedup"]
        assert not dd["history_matches"] and not dd["artifact_name_matches"]
        assert dd["stable_identical_snapshots"]==2 and dd["artifact_metadata_rows"]==4029
        assert dd["excluded_authenticated_preflight_only_artifact_ids"]==[15598294731,15600621121]
        assert dd["inventory_identity_sha256"]=="9c099518e220555aa585f049de66d15d3759a7bb30abc6d86a18577184536485"
        collision=rec["collision_adjudication"]
        assert dd["excluded_authenticated_distinct_flop_artifact_id"]==collision["excluded_artifact_id"]==15272283063
        assert collision["artifact"]==15612520816 and collision["classification"]=="EXACT_ARTIFACT_NOT_SAME_FLOP_ORBIT"
        collision_raw=z.read(unique(z,"b1031-original.zip"))
        assert len(collision_raw)==8482 and sha(collision_raw)==collision["sha256"]=="5e353660b72a688d060324a858a1bd1c82bb73182cdfa562325eb45f17e633b0"
        with zipfile.ZipFile(io.BytesIO(collision_raw)) as zz:
            valid(zz)
            cr=json.loads(zz.read(unique(zz,"report.json")))
            assert (cr["artifact"],cr["original_flop"],cr["original_turn"],cr["target_flop"],cr["target_turn"],cr["classification"])==(15272283063,"8h7h3c","2c",flop,"8c","EXACT_ARTIFACT_NOT_SAME_FLOP_ORBIT")
            assert cr["original_flop_orbit"]!=cr["target_flop_orbit"] and cr["source_negative_retained"]
            assert cr["original_job_sha256"]==collision["original_job_sha256"] and cr["original_result_sha256"]==collision["original_result_sha256"]
        for old_flop,old_id,old_size,old_digest in [
            ("2c3cJd",15600621121,3577,"5cbe2ef7dfce4d0ff99323152eb91e2000413f8bc33a9bf40ec67f9fa06ef36d"),
            ("2c3c7d",15598294731,3554,"3d0181bc0b11282a4555f9a103b5ea688e5b7cbdb5dec8221259b75e2fcfbfe9")]:
            old=z.read(unique(z,"b1028-"+old_flop+"-original.zip"))
            assert len(old)==old_size and sha(old)==old_digest
            with zipfile.ZipFile(io.BytesIO(old)) as zz:
                valid(zz)
                members=[n for n in zz.namelist() if not n.endswith("/")]
                assert len(members)==2 and {Path(n).name for n in members}=={"preflight.json","b1025-original.zip"}
                o=json.loads(zz.read(unique(zz,"preflight.json")))
                assert (o["head"],o["flop"],o["can_dispatch_native"])==(wrapper.B1028,old_flop,False)
                assert sha(zz.read(unique(zz,"b1025-original.zip")))==wrapper.DIGEST
                assert "dedup" not in o
            assert any(x["artifact"]==old_id and x["sha256"]==old_digest and x["native_solves"]==0 for x in rec["blocked_previous_dispatch"]["b1028"]["receipts"])
        assert (pf["schema"],pf["head"],pf["rank"],pf["spot"],pf["actor"],pf["flop"],pf["turn"],pf["line"])==("NL2_B1032_R157_NATIVE_CANDIDATE_V1",BASE,157,"UTG_CO",0,flop,"8c","x b50 c/b75 c/")
        assert pf["source_artifact"]==wrapper.ART and pf["not_a_certification"]
        assert pf["native_flop_solves"]==1 and pf["negative_stage"]=="ZERO_ROOT_JOINT_UI_RIVERS"
        assert all(pf[k]==0 for k in ("positive_distinct_flops","native_turn_solves","native_lock_solves","cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
        assert pf["picks"]==pf["root_gate"]["preselected_rivers"]==[] and pf["root_gate"]["eligible_rivers"]==0
        prefix=pn[:-len("proof.json")]
        dest=Path(tmp)/"source";dest.mkdir()
        for name in z.namelist():
            if not name.startswith(prefix) or name.endswith("/"):continue
            rel=name[len(prefix):]
            if not rel:continue
            f=dest/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
        files=files_at(dest)
        assert files==pf["native_file_sha256"] and "flop/job.json" in files and "flop/result.json" in files
        game=json.loads((dest/"flop/result.json").read_bytes())
        assert (game["flop"],game["pot"],game["stack"])==(flop,650,9750)
        assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
        assert game["info"]["gto_expl_pct"]==pf["root_gap_pct"]
        prepath=Path(tmp)/"preflight.json";prepath.write_bytes(pre)
        (prepath.parent/"b1031-original.zip").write_bytes(collision_raw)
        inpath=Path(tmp)/"b1025-original.zip";inpath.write_bytes(ingress)
        original_guard=wrapper.guard
        try:
            wrapper.guard=lambda:BASE
            wrapper.main(SimpleNamespace(solver=solver,output=dest,flop=flop,driver=None,receipt=prepath,ingress=inpath,preflight=False))
        finally:wrapper.guard=original_guard
        assert (dest/"proof.json").read_bytes()==before and files_at(dest)==files
        assert prepath.read_bytes()==pre and inpath.read_bytes()==ingress
    dump(root/"classification.json",dict(rank=157,flop=flop,turn="8c",source_sha256=digest,proof=pf,classification="BLOCKED_NO_ROOT_JOINT_UI_RIVERS_ON_TESTED_BOUNDARY",native_solves_this_batch=0,positive_distinct_flops=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"remaining_frozen_cohort.json",dict(rank=157,source_cohort_artifact=wrapper.ART,
        verified_native_negative=["2c3cJd/Qc",flop+"/8c"],preflight_blocked_not_native_negative=["2c2d7h/3c","2c3c7c/2d"],
        adjudicated_lead=dict(id=15272283063,name="B941-R92-8h7h3c-2c",status="DIFFERENT_FLOP_ORBIT_NEGATIVE_RETAINED"),
        native_dispatch_allowed=False,global_exhaustion_claim=False,
        next_scope="Only resolve never-executed frozen candidates after exact dedup; no new broad negative sweep. Higher-frequency authenticated feasible leads take precedence."))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps(dict(rank=157,verified_negative_flops=1,positive_distinct_flops=0,root_gap_pct=pf["root_gap_pct"],root_gate=pf["root_gate"],remaining_preflight_blocked=2)))

def upload(out):
    parent=guard()
    p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==parent and p["native_solves"]==p["cert_promotions"]==0
    assert not git("diff","--name-only")
    entries=[]
    for path,h in p["files"].items():
        assert path.startswith(PREFIX)
        b=Path(path).read_bytes();assert sha(b)==h
        expect=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(b).decode(),"encoding":"base64"})["sha"]
        assert expect==actual
        entries.append({"path":path,"mode":"100644","type":"blob","sha":actual})
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+parent)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B1033 archive independently replayed B1032 rank157 native negative; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
