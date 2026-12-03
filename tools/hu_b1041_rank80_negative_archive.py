"""B1041: independently replay authenticated B1040 sources; no native calls or ref updates."""
import base64, hashlib, io, json, os, sys, subprocess, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
from hu_b467_river_source_gate import compact
import hu_b1040_rank80_unpaired_native as wrapper
import hu_b671_rank80 as native

BASE="e5c2f6af7b35f5820660c1c4bac9950db65e8f16"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=47016417941
AUDIT=47016417816
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1041_rank80_negative/"
PINS={
 "2c3c4c":(143946888087,15677031790,114421,"a24e2c6e88c8d8533b602bbe4f978b576c2bcf86cdaaaf0e8a9e24c5d856938d"),
 "2c3c5c":(143946888500,15677391081,115394,"93a47ac68158f59c3b66b03f698e9c1051faa27f5b9fab6d762b11c10b34cac1"),
}
FILES={"tools/hu_b1041_rank80_negative_archive.py",
       ".github/workflows/nl2-hu-b1041-rank80-negative-archive.yml",
       "docs/NL2_HU_B1041_R80_NEGATIVE_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1040_rank80_unpaired_native.py")=="0d5c758c13e8f2036b49de3fcfb52a4fbb8dbab6"
    assert git("hash-object","tools/hu_b671_rank80.py")=="56de6ba8eb6a6891c29229cdeaeac7bf410d4fc9"
    priority()
    return h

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
    ar=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==len(ar["artifacts"])==2
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==2
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    observations=[]
    for flop,(jid,aid,size,digest) in PINS.items():
        j,=[j for j in jobs["jobs"] if j["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate frozen cohort and clear historical dispatches","Build pinned Rust driver","Solve one new original and replay exact sources without driver","Run actions/upload-artifact@v4"):
            assert steps[step]=="success"
        receipts["jobs"].append(j)
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1040-R80-"+flop,size,"sha256:"+digest,False)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        receipts["artifacts"].append(a)
        (root/(flop+"-source.zip")).write_bytes(raw)
        with TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(raw)) as z:
            valid(z)
            pn=unique(z,"proof.json")
            pf=json.loads(z.read(pn))
            pre=z.read(unique(z,"preflight.json"));rec=json.loads(pre)
            ingress=z.read(unique(z,"b1009-original.zip"))
            assert sha(pre)==pf["historical_preflight_sha256"]
            assert sha(ingress)==wrapper.DIGEST==pf["source_sha256"]
            row,turns=wrapper.cohort(ingress,flop)
            assert (rec["head"],rec["flop"],rec["can_dispatch_native"])==(BASE,flop,True)
            assert rec["static_row"]==row and rec["turns"]==turns
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
            assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
            assert rec["prior_negative_classification_sha256"]==sha(Path(wrapper.PRIOR_CLASS).read_bytes())
            assert not rec["global_history_clearance"]
            assert set(rec["post_cohort_literal_commits"])<={wrapper.PREVIOUS_NATIVE}
            allowed=sorted({"+"+line for line in Path("tools/hu_b1010_rank80_frozen_native.py").read_text().splitlines() if line.startswith(("SELECTED=","POSITIVE=")) and wrapper.re.search(wrapper.literal_pattern(flop),line,wrapper.re.I)})
            assert rec["adjudicated_static_only_lines"]==(allowed if rec["post_cohort_literal_commits"] else [])
            assert (pf["schema"],pf["rank"],pf["model_id"],pf["flop"],pf["line"])==("NL2_B1040_R80_UNPAIRED_NATIVE_CANDIDATE_V1",80,native.MODEL,flop,native.LINE)
            assert pf["source_artifact"]==wrapper.ART and pf["not_a_certification"] and pf["independent_same_two_physical_hands_gate_pending"]
            assert pf["eligible_exact_candidate_boards"]==0
            assert [t["turn"] for t in pf["turns"]]==turns and all(not t["checks"] for t in pf["turns"])
            prefix=pn[:-len("proof.json")]
            dest=Path(tmp)/"source";dest.mkdir()
            for name in z.namelist():
                if not name.startswith(prefix) or name.endswith("/"):continue
                rel=name[len(prefix):]
                if not rel:continue
                f=dest/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
            raw_files={str(x.relative_to(dest)):sha(x.read_bytes()) for x in sorted(dest.rglob("*.json")) if x.name in ("job.json","result.json")}
            assert raw_files==pf["raw_source_sha256"]
            assert "flop/job.json" in raw_files and "flop/result.json" in raw_files
            game=json.loads((dest/"flop/result.json").read_bytes())
            assert sha(compact(game))==pf["root_sha256"]
            assert (game["flop"],game["pot"],game["stack"])==(flop,250,9900)
            assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
            native.CASES={flop:turns}
            files={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            native.run(SimpleNamespace(solver=solver,output=dest,flop=flop,driver=None))
            replay=json.loads((dest/"proof.json").read_bytes())
            expected=dict(pf)
            for key in ("schema","source_artifact","source_sha256","historical_preflight_sha256","raw_source_sha256","eligible_exact_candidate_boards","independent_same_two_physical_hands_gate_pending","not_a_certification"):
                expected.pop(key)
            assert replay==expected
            assert files=={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            observations.append(dict(flop=flop,source_sha256=digest,root_gap_pct=game["info"]["gto_expl_pct"],proof=pf,classification="BLOCKED_NO_SHARED_DISPLAYED_HERO_HAND_ON_TESTED_BOUNDARIES",no_repeat_root=True,no_claim_about_untested_turns=True))
    # Keep the previous paired archive separate; four tested distinct roots in total.
    prior_path=Path(wrapper.PRIOR_CLASS)
    assert git("hash-object",str(prior_path))=="ee57d585e1c569a0188796a6bb40f66161ffae36"
    prior=json.loads(prior_path.read_bytes())
    assert prior["rank"]==80 and prior["positive_distinct_flops"]==0
    assert [o["flop"] for o in prior["observations"]]==["2c2d3c","2c2d5h"]
    assert all(o["no_repeat_root"] and o["proof"]["eligible_exact_candidate_boards"]==0 for o in prior["observations"])
    dump(root/"cohort_scope.json",dict(rank=80,prior_classification_sha256=sha(prior_path.read_bytes()),archived_negative_flops=["2c2d3c","2c2d5h","2c3c4c","2c3c5c"],deferred_static_positive_flops=["2c2d6c","2c2d6h"],static_negative_not_native=["2c3c4d","2c3c5d"],no_claim_global_exhaustion=True,no_repeat_native=True))
    dump(root/"classification.json",dict(rank=80,observations=observations,positive_distinct_flops=0,native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"rank":80,"verified_negative_flops":2,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations],"prior_negative_flops":2,"deferred_static_positives":2}))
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
    c=api("/git/commits",{"message":"B1041 archive independently replayed B1040 rank80 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
