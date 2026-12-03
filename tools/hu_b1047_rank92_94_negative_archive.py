"""B1047: independently replay authenticated B1046 sources; no native calls or ref updates."""
import base64, hashlib, io, json, os, sys, subprocess, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
from hu_b467_river_source_gate import compact
import hu_b1046_rank92_frozen_native as wrapper
import hu_b711_bb_lead_rivers as native

BASE="4c7c66207b8aeb8de20b172518c6cd03bf769d09"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=47061912261
AUDIT=47061912120
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1047_rank92_94_negative/"
PINS={
 "8c3d2h":(144099234481,15699290744,129509,"952ce8f4f20a53594d5833d6fd1f0e8e95b9da8c06e7eb80cd1ff4dcb603a30d"),
}
FILES={"tools/hu_b1047_rank92_94_negative_archive.py",
       ".github/workflows/nl2-hu-b1047-rank92-94-negative-archive.yml",
       "docs/NL2_HU_B1047_R92_R94_NEGATIVE_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1046_rank92_frozen_native.py")=="c8b601f002544b40f4e73ae42bc999f087d4b697"
    assert git("hash-object","tools/hu_b711_bb_lead_rivers.py")=="7ba3ce3a3120378cf8de8c252eda0298365714e3"
    assert git("hash-object",".github/workflows/nl2-hu-b1046-rank92-frozen-native.yml")=="d03ef54f8eef9797fd1398fb692bbfb83a8a1e80"
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        assert not [v for v in q["workflow_runs"] if v["head_sha"]!=h],"Concurrent other-head work"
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
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(BASE,BRANCH,"completed","failure" if rid==RUN else "success",1)
        receipts["runs"][str(rid)]=r
    ar=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==len(ar["artifacts"])==2
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==2
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    observations=[]
    # Separate failed preflight from successful native source. Never call native for blocked root.
    j,=[j for j in jobs["jobs"] if j["id"]==144099235020]
    assert (j["name"],j["head_sha"],j["conclusion"])==("solve (8c3h2c)",BASE,"failure")
    steps={t["name"]:t["conclusion"] for t in j["steps"]}
    assert steps["Authenticate frozen cohort and clear historical dispatches"]=="failure"
    assert steps["Build pinned Rust driver"]==steps["Solve one new original and replay exact sources without driver"]=="skipped"
    assert steps["Run actions/upload-artifact@v4"]=="success"
    aid=15696819337;size=4394;digest="4912b574540174bccc6d4237202ca08f12ca6ffcb1949b63017d43243496a167"
    a=api("/actions/artifacts/"+str(aid))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1046-R92-R94-8c3h2c",size,"sha256:"+digest,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(raw)==size and sha(raw)==digest
    receipts["jobs"].append(j);receipts["artifacts"].append(a)
    (root/"8c3h2c-preflight-only.zip").write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        assert not any(p.endswith(("proof.json","job.json","result.json")) for p in z.namelist())
        rec=json.loads(z.read(unique(z,"preflight.json")))
        ingress=z.read(unique(z,"b1012-original.zip"))
        report,row,turns=wrapper.cohort(ingress,"8c3h2c")
        assert (rec["head"],rec["flop"],rec["can_dispatch_native"])==(BASE,"8c3h2c",False)
        assert rec["static_row"]==row and rec["turns"]==turns and not rec["global_history_clearance"]
        assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"])
        assert "dedup" not in rec
        assert set(rec["post_cohort_literal_commits"])<=set(wrapper.STATIC_ONLY)
        assert set(rec["adjudicated_static_only_lines"])==set(rec["post_cohort_literal_commits"])
        assert rec["archived_scope_sha256"]==sha(Path(wrapper.SCOPE).read_bytes()) and rec["archived_classification_sha256"]==sha(Path(wrapper.ARCHIVED).read_bytes())
    blocked=dict(flop="8c3h2c",classification="BLOCKED_HISTORICAL_DISPATCH_LEADS_UNCLEARED",source_sha256=digest,native_solves=0,not_a_native_negative=True,historical_artifact_leads=[dict(id=14786536069,name="B493-source-CO_BB_Td8h3c_2h-exp_oop"),dict(id=14786048405,name="B493-source-CO_BB_Td8h3c_2h-gto")],dispatch_allowed=False)
    dump(root/"blocked_preflight.json",blocked)
    for flop,(jid,aid,size,digest) in PINS.items():
        j,=[j for j in jobs["jobs"] if j["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate frozen cohort and clear historical dispatches","Build pinned Rust driver","Solve one new original and replay exact sources without driver","Run actions/upload-artifact@v4"):
            assert steps[step]=="success"
        receipts["jobs"].append(j)
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1046-R92-R94-"+flop,size,"sha256:"+digest,False)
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
            ingress=z.read(unique(z,"b1012-original.zip"))
            assert sha(pre)==pf["historical_preflight_sha256"]
            assert sha(ingress)==wrapper.DIGEST==pf["source_sha256"]
            report,row,turns=wrapper.cohort(ingress,flop)
            assert (rec["head"],rec["flop"],rec["can_dispatch_native"])==(BASE,flop,True)
            assert rec["static_row"]==row and rec["turns"]==turns
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
            assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
            assert rec["prior_negative_classification_sha256"]==sha(Path(wrapper.PRIOR_CLASS).read_bytes())
            assert rec["archived_scope_sha256"]==sha(Path(wrapper.SCOPE).read_bytes()) and rec["archived_classification_sha256"]==sha(Path(wrapper.ARCHIVED).read_bytes())
            assert not rec["global_history_clearance"]
            assert set(rec["post_cohort_literal_commits"])<=set(wrapper.STATIC_ONLY)
            assert set(rec["adjudicated_static_only_lines"])==set(rec["post_cohort_literal_commits"])
            assert (pf["schema"],pf["spot"],pf["actor"],pf["flop"],pf["flop_line"])==("NL2_B1046_R92_R94_FROZEN_NATIVE_CANDIDATE_V1","CO_BB",0,flop,native.FLOP_LINE)
            assert pf["source_artifact"]==wrapper.ART and pf["not_a_certification"] and pf["independent_same_two_physical_hands_gate_pending"]
            assert pf["native_flop_solves"]==1
            assert pf["positive_distinct_flops_by_rank"]=={"92":0,"93":0,"94":0}
            assert pf["gto_turn_subgames"]==0
            assert all(pf[k]==0 for k in ("actor_locked_turn_subgames","locked_river_decisions","medium_assessments"))
            assert [t["turn"] for t in pf["turns"]]==turns
            assert all(t["negative_stage"]=="ZERO_ROOT_JOINT_UI_RIVERS" and not t["gto_solved"] and not any(t["river_extracts_by_rank"].values()) and not t["actor_locked"] and not any(t["common_by_rank"].values()) and not any(o["displayed_hands"] for rows in t["gto"].values() for o in rows.values()) for t in pf["turns"])
            prefix=pn[:-len("proof.json")]
            dest=Path(tmp)/"source";dest.mkdir()
            for name in z.namelist():
                if not name.startswith(prefix) or name.endswith("/"):continue
                rel=name[len(prefix):]
                if not rel:continue
                f=dest/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
            files={str(p.relative_to(dest)):sha(p.read_bytes()) for p in sorted(dest.rglob("*")) if p.is_file() and p.name!="proof.json"}
            assert files==pf["native_file_sha256"]
            assert files["flop/job.json"]==pf["root_job_sha256"] and files["flop/result.json"]==pf["root_source_sha256"]
            game=json.loads((dest/"flop/result.json").read_bytes())
            assert (game["flop"],game["pot"],game["stack"])==(flop,550,9750)
            assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
            native.CASES={flop:turns}
            native.static=wrapper.static_factory(row,report)
            native.run(SimpleNamespace(solver=solver,output=dest,flop=flop,driver=None,routes=dest/"rendered-routes.json",preflight=False))
            replay=json.loads((dest/"proof.json").read_bytes())
            expected=dict(pf)
            for key in ("source_artifact","source_sha256","historical_preflight_sha256","independent_same_two_physical_hands_gate_pending"):
                expected.pop(key)
            expected["schema"]="NL2_B711_CO_BB_MULTI_SIZE_NATIVE_SOURCE_V1"
            assert replay==expected
            assert files=={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            observations.append(dict(flop=flop,source_sha256=digest,root_gap_pct=game["info"]["gto_expl_pct"],proof=pf,classification="BLOCKED_ZERO_ROOT_JOINT_UI_RIVERS_ON_TESTED_BOUNDARIES",no_repeat_root=True,no_claim_about_untested_turns=True))
    prior=json.loads(Path(wrapper.PRIOR_CLASS).read_bytes())
    last=json.loads(Path(wrapper.ARCHIVED).read_bytes())
    scope=json.loads(Path(wrapper.SCOPE).read_bytes())
    assert prior["ranks"]==last["ranks"]==scope["ranks"]==[92,93,94]
    assert [o["flop"] for o in prior["observations"]]==wrapper.SELECTED[:2]
    assert [o["flop"] for o in last["observations"]]==[wrapper.SELECTED[3]]
    assert all(o["no_repeat_root"] and not any(o["proof"]["positive_distinct_flops_by_rank"].values()) for o in prior["observations"]+last["observations"])
    assert scope["archived_native_negative_flops"]==wrapper.SELECTED[:2]+[wrapper.SELECTED[3]]
    assert scope["blocked_preflight_flops"]==[wrapper.SELECTED[2]] and scope["unattempted_frozen_flops"]==wrapper.SELECTED[4:]
    dump(root/"cohort_scope.json",dict(ranks=[92,93,94],prior_classification_sha256=sha(Path(wrapper.PRIOR_CLASS).read_bytes()),previous_classification_sha256=sha(Path(wrapper.ARCHIVED).read_bytes()),previous_scope_sha256=sha(Path(wrapper.SCOPE).read_bytes()),archived_native_negative_flops=scope["archived_native_negative_flops"]+[wrapper.SELECTED[4]],blocked_preflight_flops=scope["blocked_preflight_flops"]+[wrapper.SELECTED[5]],unattempted_frozen_flops=wrapper.SELECTED[6:],cohort_complete=False,no_claim_global_exhaustion=True,no_repeat_native=True))
    dump(root/"classification.json",dict(ranks=[92,93,94],observations=observations,positive_distinct_flops_by_rank={"92":0,"93":0,"94":0},native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"ranks":[92,93,94],"verified_negative_flops":1,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations],"blocked_preflight_flops":1,"unattempted_frozen_flops":2}))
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
    c=api("/git/commits",{"message":"B1047 archive independently replayed B1046 rank92-94 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
