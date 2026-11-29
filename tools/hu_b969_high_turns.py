"""B969: four exact new rank92 turn jobs, after finite recorded history closure.
Reuse original flop results and existing B941 native/replay gate; no promotion.
"""
import argparse, io, json, os, subprocess, sys, zipfile
from pathlib import Path
import hu_b941_frozen_turns as runner
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b467_river_source_gate import compact
from hu_b908_source_review import canonical
import hu_b711_bb_lead_rivers as n
import hu_b766_rank75_chance_turns as chance

BASE="157ea5df74bd13cb5daab55cf9501a9af1c51f8f"
E=Path("data/solver_evidence")
P=E/"b964_b963_archive"
Q=E/"b968_b967_archive"
JOBS={
 ("7h6h2c","Ac"):"042338dede1ef3a7a513e7f267081bdffa2eb2209a790fd93aaa730897297b2b",
 ("7h6h2c","Ad"):"418b2b6af4630bc23152ee3cdf7c9c30d6d4e1404ac09c19c3febee6210781cf",
 ("8h7h3c","Ac"):"8c38361b3a40795a1939edea86f6e31e1e5db9b80ad80fbf64a3a30a45f5b62f",
 ("8h7h3c","Ad"):"e61780912ba88ff90259c0e89cb0654dc068bc6ccec38d662b941a636e99361e",
}
def read(p):return json.loads(Path(p).read_bytes())
def pin(p,d):
    assert git("hash-object",str(p))==d
    return read(p)
def guard():
    runner.BASE=BASE
    return runner.guard()
def inputs(a):
    h=guard();cov=coverage()
    assert sys.version_info[:2]==(3,11)
    receipt=pin(P/"receipts.json","9f2105ada4fb1318f9463cd8eb3156e6df69ebc0")
    delta=pin(P/"history-delta.json","caa47a53ad83bf1e6cc2abe2227b4af885ebdc8a")
    last=pin(Q/"target-receipts.json","f652d14b44664d4b92f61b8255806d00a5bf9f5a")
    assert receipt["coverage"]==last["coverage"]==cov
    assert last["parent"]=="9632448aae3ce172d3b4b6eb3d101d9a8f63af63"
    for rid in (46308993887,46308993800):runner.completed(rid,last["parent"])
    prev=pin(Q/"execution-receipts.json","0c344a47606152021fe567d38b5c53e395204d41")
    assert prev["coverage"]==cov and prev["summary"]==dict(historical_runs=58,jobs=97,log_digests=97,runs_with_gaps=0,driver_text_lead_runs=0,target_mention_runs=1,target_job_hash_match_runs=0,artifacts=79)
    assert sha((Q/"b967.zip").read_bytes())=="128693f0548c833bd9465d57ab7ddabed054417a944bfc0e337c7ef99baae750"
    s=last["summary"]
    assert s["full_audit_runs"]==s["jobs"]==s["log_digests"]==101
    assert s["same_workflow_entrypoint_fingerprints"]==1 and s["b967_only_mention_resolved_as_preflight"]
    assert not s["gaps"] and not s["leads"] and not s["target_job_hash_collision_runs"]
    assert s["old_scope"]["compared_old_identity_records"]==40 and not s["old_scope"]["matches"]
    assert not delta["errors"] and not delta["collision_leads"]
    assert delta["stats"]["archives"]==574 and delta["stats"]["jobs"]==1481
    assert not last["global_history_clearance"] and not last["can_dispatch_native"]
    assert {(v["flop"],v["turn"]):v["job_sha256"] for v in receipt["targets"].values()}==JOBS
    assert not set(JOBS.values()).intersection(receipt["original_native_denylist"])
    f,t=a.flop,a.turn; key=canonical(f,t);target=receipt["targets"][key]
    job_raw=(P/target["file"]).read_bytes();job=json.loads(job_raw)
    assert sha(job_raw)==target["job_sha256"]==JOBS[f,t] and compact(job)==job_raw
    assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==(f,t,1100,9475,["x","b50","c","/"])
    assert not job.get("locks") and job.get("hero") is None
    b=read(P/(f+".json"))
    assert b["coverage"]==cov and b["flop"]==f and b["symmetry_observed"]["mismatch"]==0
    c,=[x for x in b["candidates"] if x["turn"]==t]
    assert c["independent_boundary_replay_pass"] and c["canonical_flop_turn"]==key and c["job_sha256"]==sha(job_raw)
    assert len(c["heldout_checks"])==3 and all(x["exact_raw_weights"] and x["exact_job_bytes"] for x in c["heldout_checks"])
    assert len(b["original_heldout_checks"])==3 and all(x["exact_raw_weights"] and x["exact_job_bytes"] for x in b["original_heldout_checks"])
    deny=b["original_native_denylist"];source=(E/deny["archive"]).read_bytes()
    runner.completed(deny["original_source_run"],"3adcd4ccbf81e2f7946f7ddbb9ea88436ecd2a4f")
    assert sha(source)==deny["archive_sha256"]==b["source_archive_sha256"]
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        assert z.testzip() is None
        proof=json.loads(z.read("proof.json"))
        assert (proof["flop"],proof["spot"],proof["actor"],proof["flop_line"])==(f,"CO_BB",0,"x b50 c")
        assert all(sha(z.read(k))==v for k,v in proof["native_file_sha256"].items())
        assert {k:sha(z.read(k)) for k in z.namelist() if k.endswith("/job.json")}==deny["native_job_sha256"]
        root_raw=z.read("flop/result.json")
        assert sha(root_raw)==proof["root_source_sha256"] and sha(z.read("flop/job.json"))==proof["root_job_sha256"]
        root=json.loads(root_raw);routes_raw=z.read("rendered-routes.json")
        old=[x["turn"] for x in proof["turns"]]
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
    assert set(old)==set(observed) and len(old)==3
    assert key not in {canonical(f,x) for x in old+b["prior_low_turns"]}
    masks={x:chance.blocked(root["hands"],x) for x in old+[t]}
    weights=chance.reconstruct(root,observed,masks,old,t)
    boundary=dict(observed[old[0]],board=f+t,wr=weights)
    rr=dict(root,nodes=[x for x in root["nodes"] if x["line"]!="x b50 c/"]+[boundary])
    diag,picks=n.gate(rr,t,routes)
    assert picks["92"]==target["rank92_picks"] and picks==c["rank_picks"] and diag==c["root_gate"]
    assert compact(n.turn_job(rr,t,picks,pipeline))==job_raw
    freq=read("data/nl2_hu_b838_234_approx_frequency_priority.json")
    for rank in n.MODELS:
        row,=[r for r in freq["rows"] if r["rank"]==rank]
        assert row["existing_label"]=="APPROX" and row["estimated_per_hand_frequency_pct"]==.446055
    r=dict(head=h,flop=f,turn=t,canonical=key,root_sha256=sha(root_raw),root_job_sha256=proof["root_job_sha256"],root_archive_sha256=sha(source),job_sha256=sha(job_raw),history_blob=git("hash-object",str(Q/"target-receipts.json")),coverage=cov,rank92_frequency_pct=.446055,original_root_reused=True,scope="Bounded recorded B964/B967/B968 history closure; unrecorded or expired dispatches cannot be proven absent.")
    return r,root,job,picks,routes,pipeline,pool,diag
if __name__=="__main__":
    runner.inputs=inputs
    p=argparse.ArgumentParser()
    for key in ("solver","output","receipt"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--flop",choices=["7h6h2c","8h7h3c"],required=True)
    p.add_argument("--turn",choices=["Ac","Ad"],required=True)
    p.add_argument("--driver",type=Path);p.add_argument("--preflight",action="store_true")
    runner.run(p.parse_args())
