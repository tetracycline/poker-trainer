"""B1054: independent saved-output replay of B1053 positive and negative sources.
No driver, no registry change and no ref update. Archive both original ZIPs.
"""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1053_rank114_frozen_native as wrapper
import hu_b856_rank114_midhigh as native

BASE="d250215aea1099840ff87453735c08493ddcc090"
RUN=47155907757
AUDIT=47155907731
SOLVER="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
PREFIX="data/solver_evidence/b1054_rank114_native/"
FILES={"tools/hu_b1054_rank114_archive.py",".github/workflows/nl2-hu-b1054-rank114-archive.yml","tools/hu_b1054_rank114_remaining_native.py",".github/workflows/nl2-hu-b1054-rank114-remaining-native.yml","docs/NL2_HU_B1054_R114_ARCHIVE_AND_REMAINING.md"}
PINS={
 "2c2d8h":(144429733561,15754150025,9747749,"cb33f90678577f7e7e905f2c28b320af10964aef953ffbd4d431c0059792c3c4",(0,0,0,0)),
 "2c2dJh":(144429733247,15752568662,10051516,"fd1a71f715c461ce74595d8e638a4da1d95a92903ec0a4c1b88b4cca8b837e90",(1,16,16,6)),
}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object","tools/hu_b1053_rank114_frozen_native.py")=="a3e4ca1a0e532c1db777dc1259fe2ffcfc20aa2c"
    assert git("hash-object",".github/workflows/nl2-hu-b1053-rank114-frozen-native.yml")=="5d39ff5908ddc60cf5f318b79cd30932605757c6"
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
    assert jobs["total_count"]==len(jobs["jobs"])==arts["total_count"]==len(arts["artifacts"])==2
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
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1053-R114-"+flop,size,"sha256:"+digest,False)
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
            assert rec["history"]["historical_ref"]==wrapper.PARENT
            assert (pf["schema"],pf["rank"],pf["model"],pf["spot"],pf["actor"],pf["flop"],pf["line"])==("NL2_B1053_R114_FROZEN_NATIVE_CANDIDATE_V1",114,native.MODEL,"LMP_CO_BB",0,flop,"x x/x b66 c/")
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
            for key in ("historical_preflight_sha256","cohort_artifact","cohort_sha256","not_a_certification","independent_source_replay_required","certificate_promotions"):expected.pop(key)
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
    dump(root/"classification.json",dict(rank=114,observations=observations,positive_distinct_flops=1,remaining_frozen_candidates=["Jc4d2h","Tc3h2c"],no_claim_global_exhaustion=True,native_solves_this_archive=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps(dict(rank=114,independently_replayed_roots=2,positive_distinct_flops=1,negative_distinct_flops=1,locked_public_boards=16,halfpot_assessed=16,nonpolarized_candidates=6,formal_promotions=0)))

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
    c=api("/git/commits",{"message":"B1054 archive independently replayed B1053 rank114 positive and negative native sources; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
