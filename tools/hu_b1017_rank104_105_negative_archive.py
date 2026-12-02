"""B1017: authenticate and independently replay B1016 original source bytes, without solving or moving ref."""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1016_rank104_105_native as wrapper

BASE="bcb10953b9ac227a9758167c42e66cf903ba4d33"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=46773918634
AUDIT=46773918643
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1017_rank104_105_negative/"
PINS={
 "2c2d7c":(143094292755,15553088372,196979,"531b729bb86db1a6a2ffef406a53b8b93efb4f8d69bd5a0c07070baf8a4a6664"),
 "2c2dJc":(143094293260,15554711744,186694,"4e4dc5f5e423891cf954d2aee74dc163f821a830469da2bc740c2ff8ff13e968"),
}
FILES={"tools/hu_b1017_rank104_105_negative_archive.py",
       ".github/workflows/nl2-hu-b1017-rank104-105-negative-archive.yml",
       "docs/NL2_HU_B1017_R104_R105_NEGATIVE_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1016_rank104_105_native.py")=="97266d989c6e7a9790898d25b10c4a5c7a3aded2"
    assert git("hash-object","tools/hu_b1015_rank104_107_cohort.py")=="f94783b45067375d58239c77803c488683b906fc"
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
    ar=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==len(ar["artifacts"])==2
    assert {a["id"] for a in ar["artifacts"]}=={p[1] for p in PINS.values()}
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==2
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    observations=[]
    cohort_report=None
    for flop,(jid,aid,size,digest) in PINS.items():
        j,=[j for j in jobs["jobs"] if j["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate frozen cohort and clear historical dispatches","Build pinned Rust driver","Solve one new original and replay exact sources without driver","Run actions/upload-artifact@v4"):
            assert steps[step]=="success"
        receipts["jobs"].append(j)
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1016-R104-R105-"+flop,size,"sha256:"+digest,False)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        receipts["artifacts"].append(a)
        (root/(flop+"-source.zip")).write_bytes(raw)
        with TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(raw)) as z:
            valid(z)
            pn=unique(z,"proof.json");before=z.read(pn);pf=json.loads(before)
            pre=z.read(unique(z,"preflight.json"));rec=json.loads(pre)
            ingress=z.read(unique(z,"b1015-original.zip"))
            assert sha(pre)==pf["preflight_sha256"]
            assert sha(ingress)==wrapper.DIGEST==pf["source_sha256"]
            report,row,turns=wrapper.cohort(ingress,flop)
            if cohort_report is None:cohort_report=report
            else:assert cohort_report==report
            assert (rec["head"],rec["flop"],rec["can_dispatch_native"])==(BASE,flop,True)
            assert rec["static_row"]==row and rec["turns"]==turns
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
            assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
            assert (pf["schema"],pf["spot"],pf["actor"],pf["flop"])==("NL2_B1016_R104_R105_NATIVE_CANDIDATE_V1","BTN_BB",1,flop)
            assert pf["source_artifact"]==wrapper.ART and pf["not_a_certification"] and pf["native_flop_solves"]==1
            assert pf["positive_distinct_flops_by_rank"]=={"104":0,"105":0}
            assert all(pf[k]==0 for k in ("cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
            assert [t["turn"] for t in pf["turns"]]==turns
            for t in pf["turns"]:
                assert t["negative_stage"] in ("ZERO_ROOT_JOINT_UI_RIVERS","ZERO_GTO_DISPLAYED_PAIR","ZERO_COMMON_PHYSICAL_PAIR")
                assert all(c["common_displayed_pair_count"]==0 and c["physical_btn_bb_witness"] is None for rows in t["common"].values() for c in rows.values())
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
            assert (game["flop"],game["pot"],game["stack"])==(flop,550,9750)
            assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
            assert game["info"]["gto_expl_pct"]==pf["root_gap_pct"]
            prepath=Path(tmp)/"preflight.json";prepath.write_bytes(pre)
            inpath=Path(tmp)/"b1015-original.zip";inpath.write_bytes(ingress)
            # Only replace B1016's dispatch-head guard after authenticating the original
            # job, SHA, receipt, code and current branch independently. Driver is None.
            original_guard=wrapper.guard
            try:
                wrapper.guard=lambda:BASE
                wrapper.main(SimpleNamespace(solver=solver,output=dest,flop=flop,driver=None,receipt=prepath,ingress=inpath,preflight=False))
            finally:wrapper.guard=original_guard
            assert (dest/"proof.json").read_bytes()==before
            assert files_at(dest)==files
            assert prepath.read_bytes()==pre and inpath.read_bytes()==ingress
            observations.append(dict(flop=flop,source_sha256=digest,root_gap_pct=game["info"]["gto_expl_pct"],proof=pf,classification="BLOCKED_NO_COMMON_PHYSICAL_PAIR_ON_TESTED_BOUNDARIES",negative_stages=[t["negative_stage"] for t in pf["turns"]],no_repeat_root=True,no_claim_about_untested_turns=True))
    # Preserve original frozen ordering for the equal-frequency 106/107 cohort.
    # Static necessity is not a native result or a dispatch-clearance receipt.
    reg=json.loads(Path(REG).read_bytes())["records"]
    pr=json.loads(Path("data/nl2_hu_b1000_233_approx_frequency_priority.json").read_bytes())
    rows=[r for r in pr["rows"] if r["rank"] in (104,105,106,107)]
    assert [r["rank"] for r in rows]==[104,105,106,107] and all(r["passes_min_0_2_pct_frequency"] for r in rows)
    assert all(reg[r["model_id"]]["label"]=="APPROX" and reg[r["model_id"]]["solver_profile"]=="BTN_BB" for r in rows)
    assert cohort_report is not None
    next_rows=[dict(flop=r["flop"],static_status={str(k):r["ranks"][str(k)]["status"] for k in (106,107)},static_witness={str(k):r["ranks"][str(k)].get("witness") for k in (106,107)}) for r in cohort_report["rows"] if r["flop"] not in PINS]
    assert len(next_rows)==6
    for k in (106,107):
        assert sum(r["static_status"][str(k)]=="STATIC_POSITIVE_ONLY" for r in next_rows)==4
    dump(root/"next-r106-r107-static-inventory.json",dict(rows=rows,cohort_sha256=wrapper.DIGEST,remaining_frozen_order=next_rows,scope="STATIC_ONLY_NOT_NATIVE_CLEARANCE",native_dispatch_allowed=False))
    dump(root/"classification.json",dict(ranks=[104,105],observations=observations,positive_distinct_flops_by_rank={"104":0,"105":0},native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"ranks":[104,105],"verified_negative_flops":2,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations],"negative_stages":[o["negative_stages"] for o in observations],"next_static_order":next_rows}))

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
    c=api("/git/commits",{"message":"B1017 archive independently replayed B1016 rank104-105 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
