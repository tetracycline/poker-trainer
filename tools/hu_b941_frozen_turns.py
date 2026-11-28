"""B941: run four exact frozen turn continuations, never re-solve their roots.
Candidate evidence only. Same physical two-seat reach and measured lock audit."""
import argparse,copy,io,json,os,subprocess,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b467_river_source_gate import compact,json_bytes
from hu_sequential_cfr_reach import accepted,cardkey
import hu_b711_bb_lead_rivers as n
import hu_b766_rank75_chance_turns as chance
from hu_b908_source_review import canonical

BASE="503aa0c433939009bb0764a6bd79d650490e0226"
E=Path("data/solver_evidence")
SCOPE=E/"b940_import_dispatch_identity/run-scope.json"
BOUND=E/"b915_boundary_archive"
PINS={
 "7h6h2c":("d291273cbdfd654b3cde0d304ebb7cac46949eb9","b908_source_review/bb-7h6h2c.zip",["3c","4c"]),
 "8h7h3c":("e55b87aadd5ca42c28ba3de2a852de15e14b27fe","b907_readonly_gate/b905-plan-8h7h3c.zip",["2c","4c"]),
}
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    head=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1","No rerun of a native dispatch"
    assert git("rev-parse","HEAD")==head and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,head)
    return head
def completed(rid,head):
    x=api("/actions/runs/"+str(rid))
    assert (x["head_sha"],x["head_branch"],x["status"],x["conclusion"])==(head,BRANCH,"completed","success")
def inputs(a):
    head=guard();cov=coverage()
    assert git("hash-object",str(SCOPE))=="145abd610d140aa7f97c3604e4d10b1e3a45bf8b"
    s=read(SCOPE)
    assert s["coverage"]==cov and s["dispatch_inventory_complete"] and not s["remaining"] and not s["blocked_selected"]
    assert not s["global_history_clearance"] and not s["can_dispatch_native"]
    assert set(s["blocked_original_certification_artifacts"])=={14792312789,14790353462}
    for rid in (46162194709,46162194616):completed(rid,"983fcd913b97eb50fc774efc7affe6bb89ca9ca0")
    assert sum(v["candidate"]["boundary_pass"] for v in s["targets"].values())==4
    assert all(not v["native_duplicate_candidates"] for v in s["targets"].values())
    f,t=a.flop,a.turn
    blob,planpath,turns=PINS[f];assert t in turns
    assert git("hash-object",str(BOUND/(f+".json")))==blob
    b=read(BOUND/(f+".json"))
    assert git("hash-object",str(BOUND/"receipts.json"))=="546e95766442e8eb42abe9e76eb7abea0144b9bf"
    for rid in (46002855987,46002856288):completed(rid,"3298e1220c06782c84b7ca7b3b406a0e8775315a")
    assert b["coverage"]==cov and b["symmetry_observed"]["mismatch"]==0 and b["local_history_remaining"]==0
    assert all(x["exact_job_bytes"] for x in b["original_heldout_checks"])
    c,=[x for x in b["candidates"] if x["turn"]==t]
    assert c["independent_boundary_replay_pass"] and c["not_same_native_job_sha"] and c["not_same_orbit_as_original_or_other_candidate"]
    key=canonical(f,t);assert key==c["canonical_flop_turn"]
    target=s["targets"][key]["candidate"]
    assert target["boundary_pass"] and (target["flop"],target["turn"],target["job_sha256"])==(f,t,c["job_sha256"])
    assert not s["targets"][key]["native_duplicate_candidates"] and c["job_sha256"] not in s["original_native_denylist"]
    freq=read("data/nl2_hu_b838_234_approx_frequency_priority.json")
    for rank in n.MODELS:
        row,=[r for r in freq["rows"] if r["rank"]==rank]
        assert row["existing_label"]=="APPROX" and row["estimated_per_hand_frequency_pct"]==0.446055
    plan_raw=(E/planpath).read_bytes();assert sha(plan_raw)==b["plan_archive_sha256"]
    with zipfile.ZipFile(io.BytesIO(plan_raw)) as z:
        job_raw=z.read(t+"-gto-job.json")
        plan=json.loads(z.read("plan.json"))
    assert sha(job_raw)==c["job_sha256"]
    job=json.loads(job_raw);assert compact(job)==job_raw
    assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==(f,t,1100,9475,["x","b50","c","/"])
    assert not job.get("locks") and job.get("hero") is None
    deny=b["original_native_denylist"]
    completed(deny["original_source_run"],"3adcd4ccbf81e2f7946f7ddbb9ea88436ecd2a4f")
    source=(E/deny["archive"]).read_bytes();assert sha(source)==deny["archive_sha256"]==b["source_archive_sha256"]
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        assert z.testzip() is None
        proof=json.loads(z.read("proof.json"))
        assert (proof["flop"],proof["spot"],proof["actor"],proof["flop_line"])==(f,"CO_BB",0,"x b50 c")
        assert all(sha(z.read(k))==v for k,v in proof["native_file_sha256"].items())
        assert {k:sha(z.read(k)) for k in z.namelist() if k.endswith("/job.json")}==deny["native_job_sha256"]
        assert set(deny["native_job_sha256"].values())<=set(s["original_native_denylist"])
        root_raw=z.read("flop/result.json")
        assert sha(root_raw)==proof["root_source_sha256"] and sha(z.read("flop/job.json"))==proof["root_job_sha256"]
        root=json.loads(root_raw);routes_raw=z.read("rendered-routes.json")
    assert (root["flop"],root["pot"],root["stack"])==(f,550,9750)
    assert 0<=root["info"]["gto_expl_pct"]<=.5 and not root["info"].get("lock_stats")
    assert routes_raw==subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"])
    routes=json.loads(routes_raw)
    solver=a.solver.resolve();py=solver/"postflop/py"
    assert git("-C",str(solver),"rev-parse","HEAD")==n.SOLVER
    assert (sha((py/"pipeline.py").read_bytes()),sha((py/"ranges.py").read_bytes()),sha((solver/"inputs/pool_stats.json").read_bytes()))==(n.PIPELINE,n.RANGES,n.POOL)
    sys.path.insert(0,str(py));import pipeline
    pool=read(solver/"inputs/pool_stats.json")["NL2"]
    observed={x["board"][-2:]:x for x in root["nodes"] if x["line"]=="x b50 c/"}
    old=[x["turn"] for x in proof["turns"]]
    assert set(old)==set(observed) and len(old)==3
    assert key not in {canonical(f,x) for x in old}
    masks={x:chance.blocked(root["hands"],x) for x in old+[t]}
    weights=chance.reconstruct(root,observed,masks,old,t)
    boundary=dict(observed[old[0]],board=f+t,wr=weights)
    rr=dict(root,nodes=[x for x in root["nodes"] if x["line"]!="x b50 c/"]+[boundary])
    diag,picks=n.gate(rr,t,routes)
    assert picks["92"] and compact(n.turn_job(rr,t,picks,pipeline))==job_raw
    planrow,=[x for x in plan["plans"] if x["turn"]==t]
    assert planrow["rank_picks"]==picks and planrow["job_sha256"]==sha(job_raw)
    receipt=dict(head=head,flop=f,turn=t,canonical=key,root_sha256=sha(root_raw),root_job_sha256=proof["root_job_sha256"],root_archive_sha256=sha(source),plan_sha256=sha(plan_raw),job_sha256=sha(job_raw),boundary_blob=blob,history_blob=git("hash-object",str(SCOPE)),coverage=cov,rank92_frequency_pct=.446055,original_root_reused=True,scope="Frozen recorded history scopes exhausted; unrecorded or expired unlisted dispatches cannot be proven absent.")
    return receipt,root,job,picks,routes,pipeline,pool,diag
def opponent(root,sub,public,line):
    node,=[x for x in sub["nodes"] if (x["board"],x["line"],x["player"])==(public,line,0)]
    dead=n.cards(public)
    villains={cardkey(h) for h,w in zip(sub["hands"][1],node["w"][1],strict=True) if w>1e-4 and dead.isdisjoint(cardkey(h))}
    streets=line.split("/")
    for street,history in enumerate(streets):
        game=root if street==0 else sub
        board=public[:6+2*street]
        parents={x["line"]:x for x in game["nodes"] if x["board"]==board}
        actions=history.split()
        for i,action in enumerate(actions):
            parent=parents["/".join(streets[:street]+[" ".join(actions[:i])])]
            if parent["player"]==1:villains &= accepted(parent,game["hands"],action)
    return villains
def run(a):
    receipt,root,job,picks,routes,pipeline,pool,diag=inputs(a)
    out=a.output
    if a.preflight:
        assert not out.exists()
        a.receipt.write_bytes(json_bytes(receipt));print(json.dumps(receipt));return
    assert read(a.receipt)==receipt
    if a.driver:
        assert not out.exists()
        solver=a.solver.resolve()
        assert a.driver.resolve()==solver/"postflop/pfdriver/target/release/pfdriver"
        assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==n.RUST
        out.mkdir(parents=True)
    else:assert (out/"proof.json").is_file()
    gto=n.solve(out/"gto",job,a.driver)
    assert (out/"gto/job.json").read_bytes()==compact(job)
    assert (gto["flop"],gto["pot"],gto["stack"])==(a.flop,1100,9475)
    assert 0<=gto["info"]["gto_expl_pct"]<=.5 and not gto["info"].get("lock_stats")
    before=n.decisions(root,gto,a.turn,picks,routes)
    report=dict(schema="NL2_B941_FROZEN_NATIVE_CONTINUATION_V1",receipt=receipt,root_gate=diag,gto=before,
        gto_job_sha256=sha((out/"gto/job.json").read_bytes()),gto_result_sha256=sha((out/"gto/result.json").read_bytes()),
        gto_gap_pct=gto["info"]["gto_expl_pct"],native_flop_solves=0,gto_turn_subgames=1,actor_locked_turn_subgames=0,
        common_by_rank={str(r):[] for r in n.MODELS},not_a_certification=True,formal_cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    if any(x["displayed_hands"] for rows in before.values() for x in rows.values()):
        locked_job,rules=n.prepare_job(dict(source=dict(version="gto",root=root,manifest=dict(spot="CO_BB")),job=job),"exp_oop",pool,pipeline)
        locked_job["out"]="result.json"
        assert locked_job["hero"]==0 and locked_job["locks"]
        exp=n.solve(out/"exp_oop",locked_job,a.driver)
        assert (out/"exp_oop/job.json").read_bytes()==compact(locked_job)
        assert (exp["flop"],exp["pot"],exp["stack"],exp["hands"])==(a.flop,1100,9475,gto["hands"])
        assert 0<=exp["info"]["gto_expl_pct"]<=.5 and 0<=exp["info"]["hero_gap_pct"]<=.5
        measured=n.audit_patterns(exp,locked_job,dict(locks=rules),pool,0)
        assert any(v>0 for k,v in measured["driver_tree_nodes"].items() if k in measured["marginal_targets"])
        after=n.decisions(root,exp,a.turn,picks,routes)
        report.update(nl2=after,measured_lock_application=measured,actor_locked_turn_subgames=1,
            nl2_job_sha256=sha((out/"exp_oop/job.json").read_bytes()),nl2_result_sha256=sha((out/"exp_oop/result.json").read_bytes()),
            locked_hero_gap_pct=exp["info"]["hero_gap_pct"],lock_scope="FROZEN_GTO_FLOP_TURN_RIVER_PARTIAL_NL2_MARGINALS",no_observed_private_card_NL2_frequencies=True)
        for rank,rows in after.items():
            assert set(rows)==set(before[rank])
            line=routes[rank]["line"]
            for public,obs in sorted(rows.items()):
                g=before[rank][public]["displayed_hands"];e=obs["displayed_hands"]
                common=sorted(g.keys()&e.keys())
                if not common:continue
                v=opponent(root,gto,public,line)&opponent(root,exp,public,line)
                dead=n.cards(public);pairs=[]
                for hero in common:
                    assert g[hero]["displayed_suggestion"]==e[hero]["displayed_suggestion"]
                    hc=set(cardkey(hero))
                    assert dead.isdisjoint(hc)
                    pairs.extend([hero,"".join(villain)] for villain in sorted(v) if hc.isdisjoint(villain))
                if pairs:
                    assert obs["reach"]["b50"] is not None
                    report["common_by_rank"][rank].append(dict(public_board=public,shared_physical_deals=pairs,shared_deal_count=len(pairs),medium_assessment=obs["reach"]["b50"]))
    report["positive_distinct_flops_by_rank"]={r:int(bool(v)) for r,v in report["common_by_rank"].items()}
    report["negative_stage"]=None if any(report["positive_distinct_flops_by_rank"].values()) else ("ZERO_COMMON_PHYSICAL_DEAL" if report["actor_locked_turn_subgames"] else "ZERO_GTO_RENDERED_ACTION_WITNESSES")
    (out/"proof.json").write_bytes(json_bytes(report))
    print(json.dumps({k:report[k] for k in ("native_flop_solves","gto_turn_subgames","actor_locked_turn_subgames","positive_distinct_flops_by_rank","negative_stage")}))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("solver","output","receipt"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--flop",choices=PINS,required=True);p.add_argument("--turn",required=True)
    p.add_argument("--driver",type=Path);p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
