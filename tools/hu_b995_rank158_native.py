"""B995: two frozen rank158 flop families, independent GTO and measured OOP.
Finite recorded-history gate; no rerun, no registry writes. Raw results are
retained even on a blocked/failed gate. Replays never invoke the driver.
"""
import argparse, io, json, os, re, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b975_rank109_positive_ingress import orbit, cards
from hu_b976_rank109_native import old_records, literal_pattern
from hu_b467_river_source_gate import compact
from hu_b637_rank57 import solve
from hu_b463_rank45_gate import SOLVER, RUST
from hu_b483_locked_medium import PIPELINE, RANGES, POOL, proof
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b888_r158_exact_third import eligible
from hu_b568_caller_rivers import hand_cell
from hu_sequential_cfr_reach import accepted, cardkey, game_reach
from hu_b958_dispatch_guard import validate_dispatch_locks
from solve_hu_missing_branches import EXTRA_SPOTS

BASE="5cb7b6727d198be76d75987fb752601f8bc78bb4"
PRIOR="396befc323ca989cc05e7d659819c20848219d82"
RUN=46540143835
AUDIT=46540143738
ART=15436920337
DIGEST="13096b6e4b9e32621bafc631b7295e3128f29cf3d989e7ec39cc83264626e591"
CASES={"Ac3d2h":("5c","7d"),"Ac4d2h":("5c","7d")}
MODEL="ln-opfr-r_model-tl6ij8"
LINE="x b50 c"
RIVER_LINE=LINE+"/b33 c/"
ZERO=dict(cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def read(p):return json.loads(p.read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ.get("GITHUB_RUN_ATTEMPT")=="1","never rerun a native attempt"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def active_other(h):
    active=[]
    for status in ("queued","in_progress"):
        r=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert r["total_count"]==len(r["workflow_runs"])
        active += [dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in r["workflow_runs"] if w["head_sha"]!=h]
    return active
def freeze(a):
    h=guard();c=coverage()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B994-R158-five-native-job-identity-preflight",24215,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,BASE)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==24215 and sha(raw)==DIGEST
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"b994-original.zip").write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        old=json.loads(z.read("report.json"))
        plan,=[p for p in old["plans"] if p["flop"]==a.flop]
        j=plan["jobs"][a.mode]
        job=z.read(j["file"])
        provenance=z.read(a.flop+"-"+a.mode+"-lock-provenance.json")
    assert old["coverage"]==c and old["new_root_job_specs"]==10 and old["native_solves"]==old["cert_promotions"]==0
    assert [x["flop"] for x in old["plans"]][:2]==list(CASES)
    inv=old["retained_archive_inventory"];hist=old["history"]
    assert inv["counts"]==dict(zip=589,nested_zip=48,job=1561) and not inv["hits"] and not inv["errors"]
    assert hist["historical_ref"]==PRIOR and hist["artifact_listing_complete"] and not hist["artifact_listing_error"]
    assert all(not hist["matching_commits"][f] and not hist["artifact_name_matches"][f] for f in CASES)
    assert not old["can_dispatch_native"] and not hist["global_history_clearance"]
    assert (plan["turn"],plan["river"])==CASES[a.flop]
    assert (plan["spot"],plan["actor"],plan["root_pot"],plan["root_stack"],plan["turn_pot"],plan["turn_stack"],plan["river_pot"],plan["river_stack"])==("UTG_CO",0,650,9750,1300,9425,2166,8992)
    assert plan["canonical_flop"]==orbit(a.flop) and not plan["native_dispatched"]
    assert sha(job)==j["sha256"] and compact(json.loads(job))==job
    (a.output/"frozen-root-job.json").write_bytes(job)
    (a.output/"lock-provenance.json").write_bytes(provenance)
    dump(a.output/"plan.json",plan)
    # B994 already reviewed actual retained jobs and literal workflow history.
    # Add the existing B940 original/import receipt scope and historical paths,
    # exactly the finite original-identity standard used for B976.
    legacy=old_records(a.flop)
    pat=literal_pattern(a.flop)
    names=git("log",PRIOR,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    path_hits=sorted({p for p in names if re.search(pat,p,re.I)})
    active=active_other(h)
    freq=read(Path("data/nl2_hu_b838_234_approx_frequency_priority.json"))
    row,=[x for x in freq["rows"] if x["rank"]==158]
    assert row["estimated_per_hand_frequency_pct"]>=.2 and row["existing_label"]=="APPROX"
    receipt=dict(head=h,flop=a.flop,mode=a.mode,source_run=RUN,source_artifact=ART,source_zip_sha256=DIGEST,
       job_sha256=sha(job),coverage=c,artifact_crc_verified=True,retained_jobs=inv["counts"],legacy_original_scope=legacy,
       historical_archive_paths=path_hits,parallel_other_head=active,
       finite_recorded_history_gate=not(legacy["matches"] or path_hits or active),
       global_history_clearance=False,**ZERO)
    dump(a.output/"preflight.json",receipt)
    print(json.dumps(receipt))
def context(solver):
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    for path,d in (("postflop/py/pipeline.py",PIPELINE),("postflop/py/ranges.py",RANGES),("inputs/pool_stats.json",POOL)):
        assert sha((solver/path).read_bytes())==d
    sys.path.insert(0,str(solver/"postflop/py"))
    import ranges,pipeline
    ranges.SPOTS.update(EXTRA_SPOTS);pipeline.SPOTS.update(EXTRA_SPOTS)
    pool=read(solver/"inputs/pool_stats.json")["NL2"]
    route,=[x for x in json.loads(subprocess.check_output(["node","tools/hu_b881_tail_price_routes.cjs"])) if x["rank"]==158]
    assert (route["id"],route["profile"],route["pot"],route["stack"])==(MODEL,"UTG_CO",21.66,89.92)
    assert (route["root"]["pot"],route["root"]["stack"],route["turn_facts"]["pot"],route["turn_facts"]["stack"])==(6.5,97.5,13,94.25)
    return pipeline,ranges,pool,route
def parent_gate(root,f,t,r,route):
    public=set(cards(f+t+r));flop=set(cards(f))
    def node(line,actor):
        n,=[n for n in root["nodes"] if n["line"]==line and n["player"]==actor and set(cards(n["board"]))==flop]
        return n
    x,bet,call=node("",0),node("x",1),node("x b50",0)
    assert (x["pot"],bet["pot"],call["pot"],call["bets"])==(650,650,975,[0,325])
    parents=[n for n in root["nodes"] if n["line"]==LINE+"/" and set(cards(n["board"]))==set(cards(f+t))]
    if not parents:return None,dict(status="BLOCKED_MISSING_NATIVE_PARENT",compatible_pairs=0)
    p,=parents
    assert p["player"]==0 and (p["pot"],p["bets"])==(1300,[325,325])
    live=[]
    for seat,allowed in enumerate((accepted(x,root["hands"],"x")&accepted(call,root["hands"],"c"),accepted(bet,root["hands"],"b50"))):
        live.append(allowed & {cardkey(h) for h,w in zip(root["hands"][seat],p["wr"][seat],strict=True) if w>1e-4 and public.isdisjoint(cardkey(h))})
    fc={v["cell"] for v in route["flopIngress"]};tc={v["cell"] for v in route["turnIngress"]};rc={v["cell"] for v in route["river"] if v["action"]=="過"}
    hs=[h for h in sorted(live[0]) if all(hand_cell("".join(h),b)[0] in cells for b,cells in ((f,fc),(f+t,tc),(f+t+r,rc)))]
    pairs=[["".join(h),"".join(v)] for h in hs for v in sorted(live[1]) if set(h).isdisjoint(v)]
    return p,dict(status="ROOT_PRIOR_POSITIVE" if pairs else "NO_COMPATIBLE_ROOT_PRIOR_PAIR",compatible_pairs=len(pairs),hero_combos=len(hs),opponent_combos=len(live[1]),pairs=pairs)
def execute(a):
    h=guard();out=a.output
    pre=read(out/"preflight.json");plan=read(out/"plan.json")
    assert (pre["head"],pre["flop"],pre["mode"])==(h,a.flop,a.mode)
    assert pre["finite_recorded_history_gate"] and pre["coverage"]==coverage()
    assert sha((out/"b994-original.zip").read_bytes())==DIGEST
    rootraw=(out/"frozen-root-job.json").read_bytes();job=json.loads(rootraw)
    assert sha(rootraw)==pre["job_sha256"] and compact(job)==rootraw
    solver=a.solver.resolve();pipeline,ranges,pool,route=context(solver)
    if a.driver:
        assert a.driver.resolve()==solver/"postflop/pfdriver/target/release/pfdriver"
        assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==RUST
        assert not active_other(h)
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
        if a.driver:
            assert not (p/"job.json").exists() and not (p/"result.json").exists()
        v=solve(p,j,a.driver)
        assert sha((p/"job.json").read_bytes())==sha(compact(j))
        return v
    def quality(g):
        i=g["info"]
        return (0<=i["gto_expl_pct"]<=.5) if a.mode=="gto" else (0<=i["hero_gap_pct"]<=.5 and bool(i.get("lock_stats")))
    root=native("flop",job)
    assert set(cards(root["flop"]))==set(cards(f)) and (root["pot"],root["stack"])==(650,9750)
    if a.mode=="gto":assert not root["info"].get("lock_stats")
    parent,g=parent_gate(root,f,t,r,route)
    report=dict(rank=158,flop=f,turn=t,river=r,mode=a.mode,head=h,run=int(os.environ["GITHUB_RUN_ID"]),
       spot="UTG_CO",actor=0,solver=SOLVER,rust=RUST,pool_sha256=POOL,root_quality_ok=quality(root),
       root_job_sha256=sha(rootraw),root_result_sha256=sha((out/"flop/result.json").read_bytes()),
       parent_gate=g,native_flop_sources=1,native_turn_sources=0,halfpot_assessed=False,rendered_exact_deals={},
       private_card_empirical_frequencies=False,**ZERO)
    if parent is not None and g["compatible_pairs"] and report["root_quality_ok"]:
        if a.driver:
            guard();assert not active_other(h)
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
            report["measured_partial_lock"]=audit_patterns(sub,j,dict(locks=locks),pool,0)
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
    if a.driver:dump(out/"proof.json",report)
    else:assert read(out/"proof.json")==report
    print(json.dumps({k:report[k] for k in ("flop","mode","native_flop_sources","native_turn_sources","root_quality_ok","halfpot_assessed","cert_promotions")}|{"prior_pairs":g["compatible_pairs"],"river_hero_combos":len(report["rendered_exact_deals"])}))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--flop",choices=CASES,required=True)
    p.add_argument("--mode",choices=("gto","exp_oop"),required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--solver",type=Path);p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    a=p.parse_args()
    if a.preflight:freeze(a)
    else:execute(a)
