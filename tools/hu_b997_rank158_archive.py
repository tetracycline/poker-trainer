"""B997: preserve B996 raw evidence and reconcile the three distinct rank158 candidates.
No solver invocation, no registry mutation, no ref mutation. A detached archive
commit is prepared only after the full independent audit; promotion is separate.
"""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b996_r158_replay import ARTS, SOURCE, RUN_ID, FULL
BASE="ea68601f4958db53ed476b43b36e07220c68445f"
RUN=46556409918
AUDIT=46556409794
ART=15444060863
DIGEST="d4988211e806d9abe4bf22a1b693ab8efa392050f1d33a3a602fa9bb1f932ce0"
SIZE=564564
PREFIX="data/solver_evidence/b997_rank158/"
OLD=Path("data/solver_evidence/b895_rank158")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def read(p): return json.loads(p.read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def cards(s):
    assert len(s)%2==0
    a=[s[i:i+2] for i in range(0,len(s),2)]
    assert all(c[0] in "23456789TJQKA" and c[1] in "cdhs" for c in a)
    assert len(set(a))==len(a)
    return set(a)
def pairs(board,rows,n,h):
    p={tuple(x) for x in rows}
    assert len(p)==len(rows)==n and len({x[0] for x in p})==h
    assert len(cards(board))==5
    for a,b in p:
        assert len(cards(a))==len(cards(b))==2 and len(cards(board)|cards(a)|cards(b))==9
    return p
def prepare(out):
    h=guard(); cov=coverage()
    out.mkdir(parents=True,exist_ok=False)
    folder=out/"archive";folder.mkdir()
    assert not Path(PREFIX).exists()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    m=api("/actions/artifacts/"+str(ART))
    assert (m["name"],m["size_in_bytes"],m["digest"],m["expired"])==("B996-R158-read-only-recovery",SIZE,"sha256:"+DIGEST,False)
    assert (m["workflow_run"]["id"],m["workflow_run"]["head_sha"])==(RUN,BASE)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==SIZE and sha(raw)==DIGEST
    (folder/"b996-replay.zip").write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        report=json.loads(z.read("report.json"))
        assert (report["source_head"],report["source_run"],report["full_audit"],report["coverage"])==(SOURCE,RUN_ID,FULL,cov)
        assert all(report[k]==0 for k in ZERO)
        proofs={}
        for (flop,mode),(aid,size,digest) in ARTS.items():
            name=flop+"-"+mode
            rec=report["receipts"][name]
            assert (rec["artifact"],rec["size"],rec["zip_sha256"],rec["crc_verified"])==(aid,size,digest,True)
            b=z.read(name+".zip")
            assert len(b)==size and sha(b)==digest
            with zipfile.ZipFile(io.BytesIO(b)) as sub:
                assert sub.testzip() is None
                files={n:sha(sub.read(n)) for n in sub.namelist() if not n.endswith("/")}
                assert files==rec["raw_files"]
                for n,v in files.items(): assert sha(z.read(name+"/"+n))==v
                proof=json.loads(z.read(name+"-derived-proof.json"))
                assert (proof["rank"],proof["flop"],proof["mode"],proof["spot"],proof["actor"],proof["head"],proof["run"])==(158,flop,mode,"UTG_CO",0,SOURCE,RUN_ID)
                for n,key in (("flop/job.json","root_job_sha256"),("flop/result.json","root_result_sha256"),("turn/job.json","turn_job_sha256"),("turn/result.json","turn_result_sha256")):
                    assert files[n]==proof[key]
                assert proof["root_quality_ok"] and proof["turn_quality_ok"] and proof["halfpot_assessed"]
                obs=proof["river_observation"]
                assert obs["acting_seat"]==0 and obs["line"]=="x b50 c/b33 c/" and "b50" in obs["source_actions"]
                assert cards(obs["public_board"])==cards(flop+"5c7d")
                assert isinstance(obs["b50"],dict)
                if mode=="exp_oop": assert proof["turn_lock_applied"]
                proofs[(flop,mode)]=proof
        new=[]
        for row in report["rows"]:
            f=row["flop"]
            assert row["quality_ok"] and row["turn_measured_lock_applied"] and not row["cert_eligible"]
            g,e=(proofs[(f,mode)] for mode in ("gto","exp_oop"))
            def dealset(p):
                return {(hero,opp) for hero,opps in p["rendered_exact_deals"].items() for opp in opps}
            gp,ep=dealset(g),dealset(e)
            common=pairs(row["board"],row["shared_deals"],row["shared_pairs"],row["shared_hero_combos"])
            assert len(gp)==row["gto_pairs"] and len(ep)==row["nl2_pairs"] and gp&ep==common
            assert bool(common)==row["eligible_candidate"]
            new.append(dict(row,b50_gto=g["river_observation"]["b50"],b50_nl2=e["river_observation"]["b50"]))
        assert [(x["flop"],x["shared_pairs"],x["shared_hero_combos"]) for x in new]==[("Ac3d2h",0,0),("Ac4d2h",11,1)]
    # Reauthenticate the archived prior source families; never count different rivers as new flops.
    old_receipts=read(OLD/"receipts.json")
    old_hashes={}
    for name,meta in old_receipts["artifacts"].items():
        b=(OLD/name).read_bytes()
        assert sha(b)==meta["digest"].removeprefix("sha256:")
        with zipfile.ZipFile(io.BytesIO(b)) as z: assert z.testzip() is None
        old_hashes[name]=sha(b)
    a=read(Path("data/nl2_hu_b892_r158_raw_witness_candidate.json"))
    with zipfile.ZipFile(OLD/"b892-witness.zip") as z:
        matches=[n for n in z.namelist() if n.endswith(".json") and json.loads(z.read(n))==a]
        assert len(matches)==1
    b=read(OLD/"b894-witness.json")
    with zipfile.ZipFile(OLD/"b894-replay.zip") as z:
        assert json.loads(z.read("report-23.json"))==b
        for mode in ("gto","exp_oop"):
            assert sha(z.read(mode+".zip"))==sha((OLD/("b893-"+mode+".zip")).read_bytes())
    assert a["rank"]==b["rank"]==158
    ar,=[x for x in a["rows"] if x["board"]=="3h8dAcQcJd"]
    br,=[x for x in b["rows"] if x["board"]=="4c9dAsJc2d"]
    pairs(ar["board"],ar["shared_rendered_deals"],19,3)
    assert ar["shared_rendered_pairs"]==19 and ar["shared_hero_combos"]==3
    pairs(br["board"],br["shared_deals"],13,2)
    assert br["shared_pairs"]==13 and br["shared_hero_combos"]==2
    candidates=[
        dict(flop="Ac8d3h",board=ar["board"],shared_pairs=19,shared_hero_combos=3,source="B892/B895",witness=ar),
        dict(flop="As9d4c",board=br["board"],shared_pairs=13,shared_hero_combos=2,source="B894/B895",witness=br),
        dict(flop="Ac4d2h",board=new[1]["board"],shared_pairs=11,shared_hero_combos=1,source="B995/B996",witness=new[1])]
    assert len({frozenset(cards(x["flop"])) for x in candidates})==3
    result=dict(rank=158,coverage=cov,source_head=BASE,source_run=RUN,full_audit=AUDIT,artifact=ART,artifact_sha256=DIGEST,
        prior_archive_sha256=old_hashes,positive_distinct_flops=3,candidates=candidates,negative=new[0],
        scope="Three candidate flops, not formal certificates. Viewer packaging, exact route/actor/price and formal registry replay gate still required before promotion.",**ZERO)
    dump(folder/"report.json",result);dump(folder/"artifact-receipt.json",m)
    dump(out/"prepared.json",dict(parent=h,files={p.name:sha(p.read_bytes()) for p in folder.iterdir()},report=result))
    print(json.dumps({k:v for k,v in result.items() if k not in ("candidates","negative","prior_archive_sha256")}))
def upload(out):
    h=guard(); p=read(out/"prepared.json")
    assert p["parent"]==h and p["report"]["coverage"]==coverage()
    assert not git("diff","--name-only")
    entries=[]
    for name,digest in sorted(p["files"].items()):
        assert Path(name).name==name
        raw=(out/"archive"/name).read_bytes()
        assert sha(raw)==digest
        expected=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(raw).decode(),"encoding":"base64"})["sha"]
        assert actual==expected
        entries.append(dict(path=PREFIX+name,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+h)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B997 preserve B996 rank158 source and three-candidate reconciliation; no CERT promotion","tree":tree,"parents":[h]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    receipt=dict(expected_sha=h,candidate_commit=c["sha"],candidate_tree=tree,blobs=entries,ref_updated=False,full_audit_completed=True,report=p["report"])
    dump(out/"detached-candidate.json",receipt)
    print(json.dumps(dict(candidate_commit=c["sha"],expected_sha=h,blobs=entries)))
if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
