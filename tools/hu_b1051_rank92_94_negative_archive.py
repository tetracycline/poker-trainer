"""B1051: independently replay authenticated B1050 sources; no native calls or ref updates."""
import base64, hashlib, io, json, os, sys, subprocess, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
from hu_b467_river_source_gate import compact
import hu_b1050_rank92_repair_native as repair
import hu_b1048_rank92_frozen_native as wrapper
import hu_b711_bb_lead_rivers as native

BASE="3adf258273df5056e6431ad6cb517bd00cc6bdd9"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=47109984992
AUDIT=47109984666
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1051_rank92_94_negative/"
PINS={
 "7c3d2h":(144265851396,15721784742,137612,"405e4f738e55624f75748354d6c4fa821f9ce1f738f4eef4a9cd76734c0dc278"),
 "8c3h2c":(144265850930,15721622778,129127,"2ca97d3d67bf82b6461463043ffbaccd5a25c6bcdd10e6aee3d5d75180d8b887"),
}
FILES={"tools/hu_b1051_rank92_94_negative_archive.py",
       ".github/workflows/nl2-hu-b1051-rank92-94-negative-archive.yml",
       "docs/NL2_HU_B1051_R92_R94_NEGATIVE_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1048_rank92_frozen_native.py")=="7432f6b186dbbeb01db8bfcb55e006f14332da45"
    assert git("hash-object","tools/hu_b711_bb_lead_rivers.py")=="7ba3ce3a3120378cf8de8c252eda0298365714e3"
    assert git("hash-object",".github/workflows/nl2-hu-b1050-rank92-repair-native.yml")=="131dfb889ee8bfe26b03001777b5d0d5dd4dec41"
    assert git("hash-object","tools/hu_b1050_rank92_repair_native.py")=="9f277c7b530160d3410c5e466412bd7d51721eba"
    assert git("hash-object",repair.PIN)=="0f1cba578777db1191fe4dd7b6167376075a86af"
    assert git("hash-object",repair.SCOPE)=="48d5c691c427a3dfb906e140062a7ec5c7212c1c"
    assert git("hash-object","tools/hu_b711_bb_lead_routes.cjs")=="0a18b2f5f11d725244cdaf5091ede76f26272a39"
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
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
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1050-R92-R94-"+flop,size,"sha256:"+digest,False)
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
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"] or rec["parallel_other_head"] or rec["global_history_clearance"])
            old,old_ingress=repair.blocked_source(flop)
            assert ingress==old_ingress and rec["previous_blocked"]==old
            assert set(rec["archive_path_hits"])<={old["path"]}
            wanted=repair.read(repair.PIN)["history_exact_diff_lines"][flop]
            hist=rec["history"]
            assert not hist["unresolved"] and set(hist["hits"])==set(hist["expected"])==set(wanted)
            assert hist["verified"]==wanted
            ah=rec["artifact_history"]
            assert not ah["unresolved"] and not ah["global_history_clearance"] and ah["metadata_rows"]>0
            byid={x["id"]:x for x in ah["adjudicated"]}
            assert len(byid)==len(ah["adjudicated"])
            assert byid.pop(old["id"])==dict(id=old["id"],classification="AUTHENTICATED_PREFLIGHT_ONLY")
            assert set(byid)==(set(repair.B493) if flop=="8c3h2c" else set())
            for collision_id,observed in byid.items():
                actual=repair.b493_source(collision_id,api("/actions/artifacts/"+str(collision_id)))
                assert observed==actual
            assert (pf["schema"],pf["spot"],pf["actor"],pf["flop"],pf["flop_line"])==("NL2_B1050_R92_R94_REPAIRED_PREFLIGHT_NATIVE_CANDIDATE_V1","CO_BB",0,flop,native.FLOP_LINE)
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
    scope=json.loads(Path(repair.SCOPE).read_bytes())
    assert scope["ranks"]==[92,93,94] and scope["cohort_complete"] and scope["no_repeat_native"]
    assert scope["archived_native_negative_flops"]==[f for f in wrapper.SELECTED if f not in repair.FLOPS]
    assert scope["blocked_preflight_flops"]==list(repair.FLOPS) and not scope["unattempted_frozen_flops"]
    assert [o["flop"] for o in observations]==list(repair.FLOPS)
    # Authenticate previous six source-negative classifications, not merely the scope count.
    previous_paths=[wrapper.PRIOR_CLASS,"data/solver_evidence/b1045_rank92_94_negative/classification.json",
                    wrapper.ARCHIVED,"data/solver_evidence/b1049_rank92_94_negative/classification.json"]
    previous=[]
    for path in previous_paths:
        c=json.loads(Path(path).read_bytes())
        assert c["ranks"]==[92,93,94] and c["cert_promotions"]==0
        for o in c["observations"]:
            assert o["no_repeat_root"] and not any(o["proof"]["positive_distinct_flops_by_rank"].values())
            previous.append(o["flop"])
    assert previous==scope["archived_native_negative_flops"]
    assert set(previous+list(repair.FLOPS))==set(wrapper.SELECTED)
    dump(root/"cohort_scope.json",dict(ranks=[92,93,94],previous_scope_sha256=sha(Path(repair.SCOPE).read_bytes()),previous_classification_sha256s={p:sha(Path(p).read_bytes()) for p in previous_paths},archived_native_negative_flops=wrapper.SELECTED,blocked_preflight_flops=[],unattempted_frozen_flops=[],repaired_preflights=list(repair.FLOPS),cohort_complete=True,all_frozen_candidates_accounted_for=True,no_claim_global_exhaustion=True,no_repeat_native=True))
    dump(root/"classification.json",dict(ranks=[92,93,94],observations=observations,positive_distinct_flops_by_rank={"92":0,"93":0,"94":0},native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"ranks":[92,93,94],"verified_negative_flops":2,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations],"blocked_preflight_flops":0,"unattempted_frozen_flops":0}))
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
    c=api("/git/commits",{"message":"B1051 archive independently replayed B1050 rank92-94 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
