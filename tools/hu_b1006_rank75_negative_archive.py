"""B1006: independently replay B1005 rank75 negatives, archive original bytes.
No driver, no new native work, no registry changes, no ref movement."""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b467_river_source_gate import compact, json_bytes
import hu_b1005_rank75_preflight_repair as wrapper
import hu_b830_rank75_new_monotone as worker

BASE="3b6e044a6dc1f250107281465e9bdd11aa098bac"
REPAIR_PARENT="0f61882898ab2298ca1c87bd516f6c9e486fcaab"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=46650421170
AUDIT=46650420868
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1006_rank75_negative/"
PINS={
 "Td3d2d":(142652787559,15488159329,60419,"23bc2ecc54a286b768714e6b245d27c74f64d0b1464deed3559ac828868d00be",15488249158,55924,"61244ae4929e4809906d903f8d7f4e48ed553f5aa6b983f29940c0a3eae5ca54"),
 "Td4d2d":(142652787838,15489313460,61359,"537af4a05827962037ec46b35dbaa72cdc5073d911cb96cda9c5af035d04f28d",15489883109,56864,"bf59305310dac4a5300869927b84be502a1c0ac667eb856daedfac159d7bc103")
}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==REPAIR_PARENT
    assert set(git("diff","--name-only",REPAIR_PARENT,h).splitlines())=={
        "tools/hu_b1006_rank75_negative_archive.py",
        "docs/NL2_HU_B1007_R75_ARCHIVE_CHECKOUT_REPAIR.md"}
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    priority()
    return h
def dump(path,obj):
    path.write_bytes(json_bytes(obj))
def fetch(aid,size,digest,name):
    a=api("/actions/artifacts/"+str(aid))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==(name,size,"sha256:"+digest,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
    b=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(b)==size and sha(b)==digest
    return a,b
def unique(z,suffix):
    names=[n for n in z.namelist() if n==suffix or n.endswith("/"+suffix)]
    assert len(names)==1,(suffix,names)
    return names[0]
def valid(z):
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    assert all(not PurePosixPath(n).is_absolute() and ".." not in PurePosixPath(n).parts for n in z.namelist())
def prepare(out,solver):
    parent=guard()
    # The workflow deliberately checks the pinned solver out inside the trainer.
    # Allow only this clean nested checkout, never arbitrary untracked or tracked changes.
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
    ar=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==len(ar["artifacts"])==4
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==2
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    observations=[]
    for flop,(jid,aid,size,digest,rid,rsize,rdigest) in PINS.items():
        j,=[j for j in jobs["jobs"] if j["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate frozen ingress and historical source clearance","Build pinned native driver","Solve unique original and preserve boundary extractions","Read original checkpoint and verify both policies and replay without driver"):
            assert steps[step]=="success"
        receipts["jobs"].append(j)
        a,raw=fetch(aid,size,digest,"B1005-R75-"+flop)
        b,rawroot=fetch(rid,rsize,rdigest,"B1005-root-R75-"+flop)
        receipts["artifacts"] += [a,b]
        (root/(flop+"-source.zip")).write_bytes(raw)
        (root/(flop+"-root.zip")).write_bytes(rawroot)
        with TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(raw)) as z, zipfile.ZipFile(io.BytesIO(rawroot)) as rz:
            valid(z);valid(rz)
            pn=unique(z,"proof.json")
            pf=json.loads(z.read(pn))
            pre=z.read(unique(z,"b1005-preflight.json"));rec=json.loads(pre)
            ingress=z.read(unique(z,"b1003-original.zip"))
            assert sha(pre)==pf["historical_preflight_sha256"]
            assert sha(ingress)==wrapper.DIGEST==pf["ingress_sha256"]
            row,turns=wrapper.frozen(ingress,flop)
            assert (rec["head"],rec["flop"],rec["can_dispatch_native"],rec["global_history_clearance"])==(BASE,flop,True,False)
            assert rec["static_row"]==row and rec["turns"]==turns
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
            assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
            assert pf["schema"]=="NL2_B1005_R75_FROZEN_NATIVE_CANDIDATE_V1"
            assert (pf["rank"],pf["flop"],pf["preregistered_turns"])==(75,flop,turns)
            assert pf["not_a_certification"] and pf["independent_same_two_physical_hands_gate_pending"]
            assert all(pf[k]==0 for k in ("positive_distinct_flops","locked_public_boards","joint_halfpot_assessed","halfpot_candidates"))
            prefix=pn[:-len("proof.json")]
            dest=Path(tmp)/"source";dest.mkdir()
            for name in z.namelist():
                if not name.startswith(prefix) or name.endswith("/"):continue
                rel=name[len(prefix):]
                if not rel or rel in ("b1005-preflight.json","b1003-original.zip"):continue
                f=dest/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
            for name in ("flop/job.json","flop/result.json"):
                assert (dest/name).read_bytes()==rz.read(unique(rz,name))
            assert json.loads(rz.read(unique(rz,"checkpoint.json")))==pf["origin"]
            jobraw=(dest/"flop/job.json").read_bytes()
            rootraw=(dest/"flop/result.json").read_bytes()
            game=json.loads(rootraw)
            assert sha(jobraw)==pf["origin"]["root_job_sha256"]==rec["root_job_sha256"]
            assert sha(rootraw)==pf["origin"]["root_sha256"]
            assert (game["flop"],game["pot"],game["stack"])==(flop,1650,9250)
            assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
            assert pf["wrapper_blob"]==git("hash-object",wrapper.WORKER)
            worker.CASES={f:wrapper.frozen(ingress,f)[1] for f in wrapper.FLOPS}
            worker.prior.APP=wrapper.APP
            files={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            worker.run(SimpleNamespace(solver=solver,output=dest,flop=flop,driver=None,checkpoint=None,checkpoint_only=False,preflight=False))
            replay=json.loads((dest/"proof.json").read_bytes())
            expected=dict(pf)
            for key in ("historical_preflight_sha256","ingress_sha256","wrapper_blob","independent_same_two_physical_hands_gate_pending"):
                expected.pop(key)
            expected["schema"]="NL2_B830_R75_TWO_NEW_MONOTONE_V1"
            assert replay==expected
            assert files=={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            assert all(not r["shared_displayed_pairs"] for r in replay["turns"])
            observations.append(dict(flop=flop,source_sha256=digest,root_archive_sha256=rdigest,root_gap_pct=game["info"]["gto_expl_pct"],proof=pf,classification="BLOCKED_NO_SHARED_DISPLAYED_PHYSICAL_PAIRS_ON_TESTED_BOUNDARIES",no_repeat_root=True,no_claim_about_untested_turns=True))
    dump(root/"classification.json",dict(rank=75,observations=observations,positive_distinct_flops=0,native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"rank":75,"verified_negative_flops":2,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations]}))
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
    c=api("/git/commits",{"message":"B1006 archive independently replayed B1005 rank75 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))
if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
