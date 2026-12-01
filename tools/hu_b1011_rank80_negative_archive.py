"""B1011: independently replay authenticated B1010 sources; no native calls or ref updates."""
import base64, hashlib, io, json, os, sys, subprocess, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
from hu_b467_river_source_gate import compact
import hu_b1010_rank80_frozen_native as wrapper
import hu_b671_rank80 as native

BASE="2e07a02142a45f7744bc29c4d48798d1206e239f"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=46709198730
AUDIT=46709198693
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1011_rank80_negative/"
PINS={
 "2c2d3c":(142863696849,15523250626,170382,"8b9bc487ccfddf70fb06f078528cf6b9059fb40898c3269015b27b88c8449de4"),
 "2c2d5h":(142863697582,15523410919,12714920,"67dff812b14cf20d20474b32f03294c0d674dfcdfe27b69857361a4c2bef6b45"),
}
FILES={"tools/hu_b1011_rank80_negative_archive.py",
       ".github/workflows/nl2-hu-b1011-rank80-negative-archive.yml",
       "docs/NL2_HU_B1011_R80_NEGATIVE_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1010_rank80_frozen_native.py")=="bc2f1b20980d24c1b7f3b6fd39a75932e0e5094a"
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
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1010-R80-"+flop,size,"sha256:"+digest,False)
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
            assert (pf["schema"],pf["rank"],pf["model_id"],pf["flop"],pf["line"])==("NL2_B1010_R80_FROZEN_NATIVE_CANDIDATE_V1",80,native.MODEL,flop,native.LINE)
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
    # Rank83 already has a structural price preflight; replay the current UI, not native.
    r83=json.loads(subprocess.check_output(["node","tools/hu_rank83_ingress_price_audit.cjs"]))
    assert r83["finding"]=="NO_LEGAL_PRIMARY_INGRESS_WITHIN_EXISTING_5PCT_SPR_GATE" and r83["native_solves"]==0 and not r83["labels_or_prices_changed"]
    dump(root/"rank83-current-ingress.json",r83)
    dump(root/"classification.json",dict(rank=80,observations=observations,positive_distinct_flops=0,native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"rank":80,"verified_negative_flops":2,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations],"rank83":r83["finding"]}))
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
    c=api("/git/commits",{"message":"B1011 archive independently replayed B1010 rank80 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
