"""B996: read-only recovery of the four B995 native artifacts.
No native invocation, no registry mutation, no certification. The original bytes
and job specifications are retained; only provenance spelling is normalized.
"""
import argparse, io, json, os, zipfile
from pathlib import Path
from types import SimpleNamespace
from hu_b995_rank158_native import (
    api, git, sha, REPO, BRANCH, coverage, read, dump, compact, context,
    validate_dispatch_locks, solve, cards, parent_gate, proof, eligible,
    audit_patterns, game_reach, SOLVER, RUST, POOL, DIGEST, CASES, LINE,
    RIVER_LINE, ZERO,
)

SOURCE="ab71518a585941f18649dd2c2bed1badda9a9da0"
RUN_ID=46549099817
FULL=46549099855
ARTS={
    ("Ac3d2h","gto"):(15440137752,80847,"f2fb7b12e1478fb44860aaab8cbe15d58f8a572ae1b6f5aeaca7baf3d08cdc02"),
    ("Ac3d2h","exp_oop"):(15441235223,56277,"435e0712044990260611c185a878d222b84e8fab01945c026ce78e31216ae45e"),
    ("Ac4d2h","gto"):(15441215111,81983,"fc6d11a270e5ca878aeadf51384bfcea778be451d51a6d89cf7f20c8e8d40ae9"),
    ("Ac4d2h","exp_oop"):(15439503751,56302,"da7af15add4de4316d57b9c7c8fd86895f58a420a40326c00e7d05df54159cc4"),
}

def normalized(records):
    out=[]
    for rec in records:
        v=dict(rec)
        if v.get("street"):
            if "source" in v and "src" in v:
                assert v["source"]==v["src"], "conflicting provenance aliases"
            source=v.get("source",v.get("src"))
            assert isinstance(source,str) and source.startswith("NL2.HU_facing_bet[")
            v["source"]=source
        out.append(v)
    return out

def regression():
    original=[{"street":2,"src":"NL2.HU_facing_bet[2].by_size[≤33%]","n":10,"pat":"x"}]
    result=normalized(original)
    assert "source" not in original[0] and result[0]["source"]==original[0]["src"]
    assert normalized(result)==result
    for bad in ({"street":2},{"street":2,"src":"unknown"},
                {"street":2,"src":original[0]["src"],"source":"conflict"}):
        try: normalized([bad])
        except AssertionError: pass
        else: raise AssertionError("invalid provenance accepted")

def replay(a):
    h=SOURCE;out=a.output
    pre=read(out/"preflight.json");plan=read(out/"plan.json")
    assert (pre["head"],pre["flop"],pre["mode"])==(h,a.flop,a.mode)
    assert pre["finite_recorded_history_gate"] and pre["coverage"]==coverage()
    assert sha((out/"b994-original.zip").read_bytes())==DIGEST
    rootraw=(out/"frozen-root-job.json").read_bytes();job=json.loads(rootraw)
    assert sha(rootraw)==pre["job_sha256"] and compact(job)==rootraw
    solver=a.solver.resolve();pipeline,ranges,pool,route=context(solver)
    f=a.flop;t,r=CASES[f]
    assert (job["flop"],job["pot"],job["stack"],job["flop_oop"],job["flop_ip"])==(f,650,9750,"50%","50%")
    assert (job["oop"],job["ip"])==tuple(ranges.to_str(w) for w in ranges.ranges("UTG_CO",a.mode))
    locks=read(out/"lock-provenance.json")
    if a.mode=="exp_oop":
        assert job["hero"]==0 and job["locks"]
        validate_dispatch_locks(locks,job["locks"],pool,assumed=False)
    else:assert not job.get("locks") and job.get("hero") is None
    def native(name,j):
        p=out/name
        v=solve(p,j,None)
        assert sha((p/"job.json").read_bytes())==sha(compact(j))
        return v
    def quality(g):
        i=g["info"]
        return (0<=i["gto_expl_pct"]<=.5) if a.mode=="gto" else (0<=i["hero_gap_pct"]<=.5 and bool(i.get("lock_stats")))
    root=native("flop",job)
    assert set(cards(root["flop"]))==set(cards(f)) and (root["pot"],root["stack"])==(650,9750)
    if a.mode=="gto":assert not root["info"].get("lock_stats")
    parent,g=parent_gate(root,f,t,r,route)
    report=dict(rank=158,flop=f,turn=t,river=r,mode=a.mode,head=h,run=RUN_ID,
       spot="UTG_CO",actor=0,solver=SOLVER,rust=RUST,pool_sha256=POOL,root_quality_ok=quality(root),
       root_job_sha256=sha(rootraw),root_result_sha256=sha((out/"flop/result.json").read_bytes()),
       parent_gate=g,native_flop_sources=1,native_turn_sources=0,halfpot_assessed=False,rendered_exact_deals={},
       private_card_empirical_frequencies=False,**ZERO)
    if parent is not None and g["compatible_pairs"] and report["root_quality_ok"]:
        j=pipeline.make_job("UTG_CO",a.mode,f,"result.json",iters=2000,target=.45,rank=.45,
           locks=job.get("locks",[]),compress=False,extract=[dict(prefix=[],street=True),dict(prefix=["b33","c",r],street=True)])
        j.update(pipeline.SUB)
        j.update(oop="",ip="",turn=t,line0=["x","b50","c","/"],pot=1300,stack=9425,root_no_bet=False,
                 turn_oop="33.333333%,50%,100%")
        for seat,key in enumerate(("oop_w","ip_w")):
            j[key]=[[hh,w] for hh,w in zip(root["hands"][seat],parent["wr"][seat],strict=True) if w>1e-4]
        sub=native("turn",j)
        report.update(native_turn_sources=1,turn_job_sha256=sha((out/"turn/job.json").read_bytes()),
                      turn_result_sha256=sha((out/"turn/result.json").read_bytes()),turn_quality_ok=quality(sub))
        assert set(cards(sub["flop"]))==set(cards(f)) and (sub["pot"],sub["stack"])==(1300,9425)
        if a.mode=="exp_oop":
            report["measured_partial_lock"]=audit_patterns(sub,j,dict(locks=normalized(locks)),pool,0)
            token=r"^(?:[^/]*/){1}(?:[^/]+ )?b33$"
            ap=report["measured_partial_lock"]
            report["turn_lock_applied"]=ap["driver_tree_nodes"].get(token,0)>0 and ap["first_pattern_visible_nodes"].get(token,0)>0
        else:assert not sub["info"].get("lock_stats")
        sub.update(line0=LINE,turn=t,rivers=[r])
        if report["turn_quality_ok"]:
            masks=game_reach(root,sub)[0]
            n,=[n for n in sub["nodes"] if n["line"]==RIVER_LINE and n["player"]==0 and set(cards(n["board"]))==set(cards(f+t+r))]
            assert (n["pot"],n["bets"],9425-max(n["bets"]))==(2166,[433,433],8992)
            assert "b50" in n["acts"] and "x" in n["acts"]
            obs=proof(root,sub,n,masks)
            report["river_observation"]=obs
            report["rendered_exact_deals"]=eligible(root,sub,n,route,obs["compatible_action_mask_b64"])
            report["halfpot_assessed"]=True
    report["scope"]="one policy only; independent cross-policy identical physical deal, raw receipts and full audit required before any CERT; no new formal lock or half-pot entry"
    if a.mode=="gto":assert read(out/"proof.json")==report
    else:assert not (out/"proof.json").exists(), "unexpected completed proof; do not overwrite"
    return report
    print(json.dumps({k:report[k] for k in ("flop","mode","native_flop_sources","native_turn_sources","root_quality_ok","halfpot_assessed","cert_promotions")}|{"prior_pairs":g["compatible_pairs"],"river_hero_combos":len(report["rendered_exact_deals"])}))

def main(a):
    regression()
    head=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==head and git("rev-parse","HEAD^")==SOURCE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,head)
    for rid,conclusion in ((RUN_ID,"failure"),(FULL,"success")):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(SOURCE,BRANCH,"completed",conclusion)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    results={};receipts={}
    for (flop,mode),(aid,size,digest) in ARTS.items():
        name=flop+"-"+mode
        meta=api("/actions/artifacts/"+str(aid))
        assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B995-R158-"+name,size,"sha256:"+digest,False)
        assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN_ID,SOURCE)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        (out/(name+".zip")).write_bytes(raw)
        folder=out/name;folder.mkdir()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            for member in z.infolist():
                path=(folder/member.filename).resolve()
                assert path.is_relative_to(folder)
                if member.is_dir():path.mkdir(parents=True,exist_ok=True)
                else:
                    path.parent.mkdir(parents=True,exist_ok=True)
                    assert not path.exists()
                    path.write_bytes(z.read(member))
        original={str(f.relative_to(folder)):sha(f.read_bytes()) for f in folder.rglob("*") if f.is_file()}
        assert {"flop/job.json","flop/result.json","turn/job.json","turn/result.json"}<=set(original)
        report=replay(SimpleNamespace(flop=flop,mode=mode,output=folder,solver=a.solver))
        assert original=={str(f.relative_to(folder)):sha(f.read_bytes()) for f in folder.rglob("*") if f.is_file()}, "raw artifact mutated"
        dump(out/(name+"-derived-proof.json"),report)
        results[(flop,mode)]=report
        receipts[name]=dict(artifact=aid,zip_sha256=digest,size=size,crc_verified=True,raw_files=original)
    rows=[]
    for flop in CASES:
        g,e=[results[(flop,m)] for m in ("gto","exp_oop")]
        def pairs(r):
            return {(h,o) for h,vs in r["rendered_exact_deals"].items() for o in vs}
        gp,ep=pairs(g),pairs(e)
        shared=sorted(gp&ep)
        board=flop+"".join(CASES[flop])
        for h,o in shared:assert len(set(cards(board+h+o)))==9
        lock=bool(e.get("turn_lock_applied"))
        quality=all(r.get("root_quality_ok") and r.get("turn_quality_ok") and r.get("halfpot_assessed") for r in (g,e))
        rows.append(dict(flop=flop,board=board,gto_pairs=len(gp),nl2_pairs=len(ep),
                         shared_pairs=len(shared),shared_hero_combos=len({h for h,o in shared}),
                         shared_deals=shared,quality_ok=quality,turn_measured_lock_applied=lock,
                         eligible_candidate=bool(shared and lock and quality),cert_eligible=False))
    report=dict(source_head=SOURCE,source_run=RUN_ID,full_audit=FULL,coverage=coverage(),
        receipts=receipts,rows=rows,native_solves=0,**ZERO,
        scope="read-only repaired source audit; distinct same-physical-deal candidates only; no registry writes or empirical private-card NL2 frequencies")
    dump(out/"report.json",report)
    print(json.dumps(dict(coverage=report["coverage"],rows=[{k:v for k,v in r.items() if k!="shared_deals"} for r in rows],native_solves=0,**ZERO),ensure_ascii=False))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--solver",type=Path,required=True)
    main(p.parse_args())
