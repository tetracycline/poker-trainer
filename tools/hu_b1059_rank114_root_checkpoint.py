"""B1059: reconcile both archived rank114 positives; one bounded root-only
recovery of the cancelled B1054 Jc4d2h job. Never rerun a completed root,
never alter the original job, never promote a checkpoint."""
import io, json, os, re, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1054_rank114_remaining_native as old
import hu_b1055_lmp_saved_root_ingress as recovery
import hu_b856_rank114_midhigh as native
from hu_b899_rank29_cohort_native import variants

PARENT="c189892dce838cb1b9ef4bfa7dcb9dcab02976d1"
FLOP="Jc4d2h"
B1054=recovery.B1054
FILES={"tools/hu_b1059_rank114_root_checkpoint.py",
       ".github/workflows/nl2-hu-b1059-rank114-root-checkpoint.yml",
       "docs/NL2_HU_B1059_R114_TWO_POSITIVES_ROOT_CHECKPOINT.md"}
PINS={
 "data/solver_evidence/partial/b857_b854_b856_original_observations.json":"686d34b8ea1b61304f29f053bdf80072eb249f16",
 "data/solver_evidence/NL2_B856_R114_TH5D2C.zip":"39af8a9a2f4fd4262b4e12d006d6b2095f77335c",
 "data/nl2_hu_b857_source_receipts.json":"a63d7e17aaa9c7ec51d0642ef2423c91649a456c",
 "data/solver_evidence/b1054_rank114_native/classification.json":"23d05bead625fa17844b9403aadbb7b7eff43a14",
 "data/solver_evidence/b1054_rank114_native/2c2dJh-source.zip":"009753ba54bbd9771aaf4112b1d169668ac5ca02",
 "data/solver_evidence/b1054_rank114_native/receipts.json":"07677076aea1518954df7f902e22ff6330c959e0",
 "data/solver_evidence/b1058_rank114_native/classification.json":"6f731d93d709ac18266ee639a2553ccedec2ee90",
 "tools/hu_b1054_rank114_remaining_native.py":"76c47aa18c4344e15047b4dea5d17ac63dc158d6",
 "tools/hu_b1055_lmp_saved_root_ingress.py":"fadd8f1172ceb5778b50b40676724a8a8309a9e5",
 **old.PINS}
AID,JID,SIZE,DIGEST,_=recovery.INTERRUPTED[FLOP]
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,b in PINS.items():assert git("hash-object",f)==b,f
    priority()
    return h
def checked_positive(p,archive,expected,flop):
    assert (p["rank"],p["model"],p["spot"],p["actor"],p["line"],p["flop"])==(114,native.MODEL,"LMP_CO_BB",0,"x x/x b66 c/",flop)
    assert (p["root_pot"],p["root_stack"],p["turn_bet"],p["river_pot"],p["river_stack"])==(250,9900,165,580,9735)
    assert abs(9735/580/p["model_spr"]-1)<.05
    assert p["solver"]==native.SOLVER and p["rust"]==native.RUST and p["range_sha256"]==native.RANGES and p["pool_sha256"]==native.POOL
    assert not p["reused_native_flop"] and p["native_flop_solves_repeated"]==0
    raw=Path(archive).read_bytes();assert sha(raw)==expected
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        n=unique(z,"proof.json");assert json.loads(z.read(n))==p
        prefix=n[:-len("proof.json")]
        for f,d in p["native_files"].items():assert sha(z.read(prefix+f))==d,f
    selected=p["selected"];assert selected["flop"]==flop
    common=prior=medium=locked=0
    boards=set()
    for t in p["turns"]:
        locked+=len(t["nl2"])
        if t["nl2"]:
            a=t["measured_lock_application"]
            assert any(v>0 for k,v in a["driver_tree_nodes"].items() if k in a["marginal_targets"])
        for name in ("common","common_prior"):
            for b,pair in t[name].items():
                cards=[b[i:i+2] for i in range(0,10,2)]+pair[0]+pair[1]
                assert len(b)==10 and len(cards)==len(set(cards))==9
                assert set(cards[:3])=={flop[i:i+2] for i in (0,2,4)} and b[6:8]==t["turn"]
                for policy in ("gto","nl2"):
                    z=t[policy][b];r=z["reach"]
                    assert r["acting_seat"]==0 and r["line"]==p["line"] and r["compatible_hole_card_pairs"]>0 and r["b50"] is not None
                    assert pair[0] in z["prior_hero"] and pair[1] in z["prior_villain"]
                    if name=="common":assert pair[0] in z["displayed_check_hands"]
                if name=="common":
                    common+=1;assert b not in boards and b in t["common_prior"];boards.add(b)
                else:
                    prior+=1;medium+=int(t["nl2"][b]["reach"]["b50"]["candidate"])
    t,=[t for t in p["turns"] if t["turn"]==selected["turn"]]
    assert t["common"][selected["public_board"]]==selected["physical_pair"]
    assert (p["positive_distinct_flops"],p["native_locked_public_boards"],p["joint_halfpot_assessed"],p["nonpolarized_candidates"])==(1,locked,prior,medium)
    return dict(flop=flop,selected=selected,archive_sha256=expected,common_public_boards=common,locked_public_boards=locked,joint_b50_assessed=prior,nonpolarized_candidates=medium,root_job_sha256=p["native_files"]["flop/job.json"],root_result_sha256=p["native_files"]["flop/result.json"])
def reconcile(out):
    legacy=read("data/solver_evidence/partial/b857_b854_b856_original_observations.json")
    a,=[x for x in legacy["observations"] if x["rank"]==114]
    recent=read("data/solver_evidence/b1054_rank114_native/classification.json")
    b,=[x for x in recent["observations"] if x["flop"]=="2c2dJh"]
    neg=read("data/solver_evidence/b1058_rank114_native/classification.json")
    assert b["classification"]=="POSITIVE_NATIVE_PAIR_CANDIDATE_ONLY"
    assert neg["observations"][0]["flop"]=="Tc3h2c" and neg["observations"][0]["proof"]["positive_distinct_flops"]==0
    rows=[checked_positive(a["proof"],"data/solver_evidence/"+a["archive"],a["archive_sha256"],"Th5d2c"),
          checked_positive(b["proof"],"data/solver_evidence/b1054_rank114_native/2c2dJh-source.zip",b["source_sha256"],"2c2dJh")]
    assert len({native.suit_isomorphism_class(x["flop"]) for x in rows})==2
    assert [x["common_public_boards"] for x in rows]==[9,14]
    assert [x["joint_b50_assessed"] for x in rows]==[15,16]
    assert [x["nonpolarized_candidates"] for x in rows]==[5,6]
    assert a["proof"]["source_template"]==b["proof"]["source_template"]
    assert a["proof"]["route_sha256"]==b["proof"]["route_sha256"]
    dump(out/"two-positive-reconciliation.json",dict(rank=114,rows=rows,positive_distinct_archived_flops=2,formal_promotions=0,formal_locks=0,formal_nonpolarized=0,scope="Previously independently replayed exact-board candidates only; third distinct root and full promotion gate still required"))
def history(h):
    # The only post-B1054 source workflows through the immutable parent are
    # read-only B1055/B1058 and Tc3h2c-only B1056/B1057. No dynamic new root
    # is assumed cleared beyond the already authenticated B1054 scope.
    actual=set(git("diff","--name-only",B1054,PARENT,"--","tools",".github/workflows").splitlines())
    expected={".github/workflows/nl2-hu-b1055-lmp-saved-root-ingress.yml",".github/workflows/nl2-hu-b1056-rank114-collision-native.yml",".github/workflows/nl2-hu-b1057-rank114-schema-native.yml",".github/workflows/nl2-hu-b1058-rank114-archive.yml","tools/hu_b1055_lmp_saved_root_ingress.py","tools/hu_b1056_rank114_collision_native.py","tools/hu_b1057_rank114_schema_native.py","tools/hu_b1058_rank114_archive.py"}
    assert actual==expected
    for x in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+x+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        assert not [w for w in q["workflow_runs"] if w["head_sha"]!=h]
    ids=set();hits=[];total=None;vs=variants(FLOP)
    for page in range(1,101):
        q=api("/actions/artifacts?per_page=100&page="+str(page))
        if total is None:total=q["total_count"]
        for m in q["artifacts"]:
            assert m["id"] not in ids;ids.add(m["id"])
            if any(v in re.sub(r"[^a-z0-9]","",m["name"].lower()) for v in vs):hits.append(m)
        if len(q["artifacts"])<100:break
    else:raise RuntimeError("artifact inventory not exhausted")
    assert len(ids)>=total
    assert {m["id"] for m in hits}=={AID},[(m["id"],m["name"]) for m in hits]
    return dict(artifact_metadata_rows=len(ids),allowed_incomplete_artifact=AID,post_B1054_source_paths=sorted(actual),global_history_clearance=False)
def prepare(out,solver):
    h=guard();out.mkdir(parents=True,exist_ok=False)
    reconcile(out)
    info=recovery.incomplete(FLOP)
    assert info["job_outcome"]=="cancelled" and not info["inspection"]["roots"]
    rec=info["preflight"];assert rec["can_dispatch_native"] and rec["flop"]==FLOP
    assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"] or rec["history"]["history_matches"] or rec["history"]["artifact_name_matches"])
    assert rec["history"]["historical_ref"]==old.PARENT
    # Confirm actual partial ZIP bytes and reconstruct exactly the original
    # submitted root job from the pinned source template and frozen cohort.
    raw=api("/actions/artifacts/"+str(AID)+"/zip",raw=True)
    assert len(raw)==SIZE and sha(raw)==DIGEST
    receipts=out/"receipts";receipts.mkdir()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        assert not any(n.endswith("result.json") or n.endswith("proof.json") for n in z.namelist())
        jobraw=z.read(unique(z,"flop/job.json"))
        for s in ("14600026283.json","14600026283.zip"):
            (receipts/s).write_bytes(z.read(unique(z,s)))
        _,cases=old.cohort(z.read(unique(z,"b1052-original.zip")))
    assert cases[FLOP]==rec["turns"]
    assert git("-C",str(solver),"rev-parse","HEAD")==native.SOLVER
    assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==native.RUST
    for p,pin in (("postflop/py/pipeline.py",native.PIPELINE),("postflop/py/ranges.py",native.RANGES),("inputs/pool_stats.json",native.POOL)):
        assert sha((solver/p).read_bytes())==pin
    sys.path.insert(0,str(solver/"postflop/py"))
    import pipeline,ranges
    src,template,manifest=native.original(receipts,pipeline,ranges)
    view=json.loads(subprocess.check_output(["node","tools/hu_b733_rank114_routes.cjs"]))
    native.CASES=cases
    w=native.preflight(template,FLOP,view["routes"])
    turns=[t for t in cases[FLOP] if w[t]]
    assert turns==cases[FLOP] and view["id"]==native.MODEL and view["turn_pct"]==66
    expected=dict(template,flop=FLOP,out="result.json",iters=2400,target_pct=.45,
        extract=[dict(prefix=[],street=True)]+[dict(prefix=["x","x",t],street=False,raw=True) for t in turns])
    assert json.loads(jobraw)==json.loads(native.compact(expected))
    native.check_limp_source(dict(manifest=manifest,root_job=expected,subgame_job=None))
    root=out/"flop";root.mkdir();(root/"job.json").write_bytes(jobraw)
    dedup=history(h)
    dump(out/"recovery-preflight.json",dict(head=h,flop=FLOP,old_artifact=AID,old_job=JID,old_zip_sha256=DIGEST,job_sha256=sha(jobraw),turns=turns,history=dedup,root_only=True,completed_root_repeat=False,formal_promotions=0))
    print(json.dumps(dict(rank=114,archived_positive_flops=2,exact_root_job_sha256=sha(jobraw),root_only=True)))
def solve(out,solver,driver):
    h=guard();rec=read(out/"recovery-preflight.json")
    assert rec["head"]==h and rec["flop"]==FLOP and rec["root_only"] and not rec["completed_root_repeat"]
    root=out/"flop";job=(root/"job.json").read_bytes()
    assert sha(job)==rec["job_sha256"] and not (root/"result.json").exists()
    assert driver==solver/"postflop/pfdriver/target/release/pfdriver"
    # Distinct execution remedy: four actual CPU threads, exact same native
    # job and convergence target. No repeat on two-CPU or low-memory runner.
    assert len(os.sched_getaffinity(0))>=4
    kb=int(next(l.split()[1] for l in Path("/proc/meminfo").read_text().splitlines() if l.startswith("MemAvailable:")))
    assert kb>=13*1024*1024, "insufficient available memory; no native retry"
    subprocess.run([str(driver),"job.json"],cwd=root,check=True,env=dict(os.environ,RAYON_NUM_THREADS="4"))
    raw=(root/"result.json").read_bytes();g=json.loads(raw)
    assert sha((root/"job.json").read_bytes())==rec["job_sha256"]
    assert (g["flop"],g["pot"],g["stack"])==(FLOP,250,9900)
    assert not g["info"].get("lock_stats") and 0<=g["info"]["gto_expl_pct"]<=.5
    view=json.loads(subprocess.check_output(["node","tools/hu_b733_rank114_routes.cjs"]))
    rows=[]
    for t in rec["turns"]:
        stats,cards=native.parent_gate(g,t,view["routes"]);rows.append(dict(turn=t,gate=stats,river_extracts=cards))
    dump(out/"checkpoint.json",dict(head=h,flop=FLOP,root_job_sha256=sha(job),root_result_sha256=sha(raw),exploitability_pct=g["info"]["gto_expl_pct"],turn_boundaries=rows,threads=4,completed_root_repeat=False,native_root_solves=1,turn_solves=0,formal_promotions=0,independent_replay_required=True))
    print(json.dumps(dict(flop=FLOP,root_checkpoint=True,turn_solves=0,formal_promotions=0)))
if __name__=="__main__":
    mode=sys.argv[1];out=Path(sys.argv[2]).resolve();solver=Path(sys.argv[3]).resolve()
    if mode=="prepare":prepare(out,solver)
    elif mode=="solve":solve(out,solver,Path(sys.argv[4]).resolve())
    else:raise ValueError(mode)
