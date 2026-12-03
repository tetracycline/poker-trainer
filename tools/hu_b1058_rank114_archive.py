"""B1058: independent saved-output replay of the B1057 original.
No driver, no registry change and no ref update. Archive the original ZIP.
"""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1054_rank114_remaining_native as wrapper
import hu_b856_rank114_midhigh as native

BASE="c6fbba163d7966b034089380985d1306f143b636"
RUN=47199946493
AUDIT=47199946318
SOLVER="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
PREFIX="data/solver_evidence/b1058_rank114_native/"
FILES={"tools/hu_b1058_rank114_archive.py",".github/workflows/nl2-hu-b1058-rank114-archive.yml","docs/NL2_HU_B1058_R114_NATIVE_ARCHIVE.md"}
PINS={"Tc3h2c":(144588488514,15772817706,9647899,"5a242fab359c9b8b4397731362c7ec06f8018881f375f5aec006471f39defd7f",(0,0,0,0))}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object","tools/hu_b1057_rank114_schema_native.py")=="55c0388420eb94f62c59888808b6666071ef291e"
    assert git("hash-object","tools/hu_b1054_rank114_remaining_native.py")=="76c47aa18c4344e15047b4dea5d17ac63dc158d6"
    assert git("hash-object","data/solver_evidence/b1054_rank114_native/classification.json")=="23d05bead625fa17844b9403aadbb7b7eff43a14"
    assert git("hash-object",".github/workflows/nl2-hu-b1057-rank114-schema-native.yml")=="c17842901ead22e939004bafd90c36a5448fb528"
    for path,b in wrapper.PINS.items():assert git("hash-object",path)==b,path
    priority()
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        assert not [v for v in q["workflow_runs"] if v["head_sha"]!=h]
    return h

def prepare(out,solver):
    parent=guard()
    assert solver==Path("pinned-solver").resolve()
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    assert not git("-C",str(solver),"status","--porcelain")
    receipts=dict(runs={},jobs=[],artifacts=[])
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(BASE,BRANCH,"completed","success",1)
        receipts["runs"][str(rid)]=r
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    arts=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==arts["total_count"]==len(arts["artifacts"])==1
    assert {a["id"] for a in arts["artifacts"]}=={v[1] for v in PINS.values()}
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    observations=[]
    for flop,(jid,aid,size,digest,counts) in PINS.items():
        j,=[j for j in jobs["jobs"] if j["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate B1052 and original ranges; clear historical dispatches","Compile pinned native driver","Solve one new original and replay saved sources without driver","Run actions/upload-artifact@v4"):
            assert steps[step]=="success"
        receipts["jobs"].append(j)
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1057-R114-"+flop,size,"sha256:"+digest,False)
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
            ingress=z.read(unique(z,"b1052-original.zip"))
            d,cases=wrapper.cohort(ingress)
            row=next(r for r in d["rows"] if r["flop"]==flop)
            assert (rec["head"],rec["flop"],rec["turns"],rec["static_row"],rec["can_dispatch_native"],rec["source_sha256"])==(BASE,flop,cases[flop],row,True,wrapper.DIGEST)
            assert rec["source_artifact"]==wrapper.ART and rec["no_global_history_clearance"]
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
            assert not rec["history"]["history_matches"] and not rec["history"]["artifact_name_matches"]
            assert rec["history"]["historical_ref"]=="4bfae13caf5a43e8bebca457c0456f62c94df971"
            adj={x["id"]:x for x in rec["history"]["artifact_adjudications"]}
            assert set(adj)=={15755653292,15766609134,14897114584}
            assert adj[15755653292]["classification"]==adj[15766609134]["classification"]=="PREFLIGHT_ONLY_NO_NATIVE"
            assert adj[14897114584]["classification"]=="AUTHENTICATED_OTHER_FLOP_AND_TURN"
            assert adj[14897114584]["sha256"]=="e67bf9ca0b717bb175cfa32dd32cec75ef2398a718bc5287a3f83cac66e6b118"
            assert adj[15755653292]["sha256"]=="6bb3d087e89d4fbe11403d56d43920f9ddd80f2f9c08a672a2ed7b71a0562fcc"
            assert adj[15766609134]["sha256"]=="fe36982a7ed926a8a8266e5480b624683ec5e1511bc5f3b97b27ad88db20f00f"
            assert not rec["history"]["global_history_clearance"]
            assert pf["previous_preflight_only"]==[15755653292,15766609134]
            assert pf["collision_artifact"]==14897114584 and pf["collision_sha256"]==adj[14897114584]["sha256"]
            assert (pf["schema"],pf["rank"],pf["model"],pf["spot"],pf["actor"],pf["flop"],pf["line"])==("NL2_B1057_R114_SCHEMA_CLEARED_NATIVE_CANDIDATE_V1",114,native.MODEL,"LMP_CO_BB",0,flop,"x x/x b66 c/")
            assert (pf["root_pot"],pf["root_stack"],pf["turn_bet"],pf["river_pot"],pf["river_stack"])==(250,9900,165,580,9735)
            assert pf["historical_preflight_sha256"]==sha(pre) and pf["cohort_sha256"]==sha(ingress)==wrapper.DIGEST
            assert pf["cohort_artifact"]==wrapper.ART and pf["not_a_certification"] and pf["independent_source_replay_required"]
            assert not pf["reused_native_flop"] and pf["native_flop_solves_repeated"]==pf["certificate_promotions"]==0
            assert tuple(pf[k] for k in ("positive_distinct_flops","native_locked_public_boards","joint_halfpot_assessed","nonpolarized_candidates"))==counts
            assert [t["turn"] for t in pf["turns"]]==cases[flop]
            prefix=pn[:-len("proof.json")]
            dest=Path(tmp)/"native";dest.mkdir()
            for name in z.namelist():
                if not name.startswith(prefix) or name.endswith("/"):continue
                rel=name[len(prefix):]
                if not rel:continue
                p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
            files={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            assert files==pf["native_files"]
            original=Path(tmp)/"receipts";original.mkdir()
            for suffix in ("14600026283.json","14600026283.zip"):
                (original/suffix).write_bytes(z.read(unique(z,suffix)))
            native.CASES=cases
            native.run(SimpleNamespace(solver=solver,receipts=original,output=dest,flop=flop,driver=None,preflight=False))
            replay=json.loads((dest/"proof.json").read_bytes())
            expected=dict(pf)
            for key in ("historical_preflight_sha256","cohort_artifact","cohort_sha256","not_a_certification","independent_source_replay_required","certificate_promotions","previous_preflight_only","collision_artifact","collision_sha256"):expected.pop(key)
            expected["schema"]="NL2_B856_R114_NEW_MIDHIGH_TWO_SEAT_V1"
            assert replay==expected
            assert files=={str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob("*") if p.is_file() and p.name!="proof.json"}
            if counts[0]:
                chosen=pf["selected"];assert chosen["flop"]==flop
                t,=[t for t in pf["turns"] if t["turn"]==chosen["turn"]]
                board=chosen["public_board"];pair=chosen["physical_pair"]
                assert t["common"][board]==pair and board in t["common_prior"]
                cards=[board[i:i+2] for i in range(0,10,2)]+list(pair[0])+list(pair[1])
                assert len(cards)==len(set(cards))==9
                for side in ("gto","nl2"):
                    x=t[side][board]
                    assert pair[0] in x["displayed_check_hands"] and pair[1] in x["prior_villain"]
                    assert x["reach"]["b50"] is not None
                classification="POSITIVE_NATIVE_PAIR_CANDIDATE_ONLY"
            else:
                assert pf["selected"] is None and all(not t["common"] for t in pf["turns"])
                classification="NEGATIVE_ON_TESTED_NATIVE_BOUNDARY_ONLY"
            observations.append(dict(flop=flop,source_sha256=digest,classification=classification,proof=pf,no_repeat_root=True))
    dump(root/"classification.json",dict(rank=114,observations=observations,positive_distinct_flops=0,previous_archived_positive_distinct_flops=1,cohort_completed_negative_flops=["2c2d8h","Tc3h2c"],cohort_archived_positive_flops=["2c2dJh"],remaining_frozen_candidates=["Jc4d2h"],remaining_status="BLOCKED_TIMEOUT_NOT_NEGATIVE",no_claim_global_exhaustion=True,native_solves_this_archive=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps(dict(rank=114,independently_replayed_roots=1,positive_distinct_flops=0,negative_distinct_flops=1,locked_public_boards=0,halfpot_assessed=0,nonpolarized_candidates=0,formal_promotions=0)))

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
    c=api("/git/commits",{"message":"B1058 archive independently replayed B1057 rank114 negative native source; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
