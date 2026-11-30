"""B976: finite recorded-history gate, then native rank109 fixed-board candidates.
Never promote or rerun. Reuse B975's exact frozen root jobs and B854's
two-seat policy verification; replay only saved native outputs.
"""
import argparse, io, itertools, json, os, re, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b975_rank109_positive_ingress import orbit, cards
from hu_b467_river_source_gate import compact, json_bytes
from hu_b637_rank57 import solve
from hu_b667_rank109_monotone import template_jobs, turn_job
from hu_b854_rank109_broadway import observe, witness, common
from hu_b463_rank45_gate import SOLVER, RUST
from hu_b483_locked_medium import PIPELINE, RANGES, POOL
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b568_caller_rivers import hand_cell
from hu_checked_gto_boundary import prepare_job
from hu_sequential_cfr_reach import accepted, cardkey
from solve_hu_missing_branches import EXTRA_SPOTS

BASE="df89d899c1f69aa9f0c4fff70a2a49002b4ef7cc"
RUN=46344227377
AUDIT=46344227305
ART=15343152411
DIGEST="76ea4f9df855d8829b1fcec08362d33980643556554a1156fa3ac0f8b28460de"
CASES={
    "9h5h2h":("4c","7d","aad3af3cf9d65f882fda29bcab5ea9126be24b847fa1a376706fe6b7ea93e1a0"),
    "9h5h3c":("4h","7d","b7b0150de54f781d7843f1ddee91f6ade40091020f0e34fb1cf411d8456c1f97"),
}
SCOPE=Path("data/solver_evidence/b940_import_dispatch_identity/run-scope.json")
def write(p,o): p.write_bytes(json_bytes(o))
def read(p): return json.loads(p.read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert os.environ.get("GITHUB_RUN_ATTEMPT")=="1","Never rerun an attempted native batch"
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

def literal_pattern(flop):
    # All card orderings and suit relabelings of the actual flop, not just text order.
    vals=set()
    for perm in itertools.permutations("cdhs"):
        relabel=dict(zip("cdhs",perm))
        for order in itertools.permutations(cards(flop)):
            vals.add("".join(c[0]+relabel[c[1]] for c in order))
    return "("+"|".join(sorted(vals))+")"

def old_records(flop):
    assert git("hash-object",str(SCOPE))=="145abd610d140aa7f97c3604e4d10b1e3a45bf8b"
    o=read(SCOPE); assert o["dispatch_inventory_complete"] and not o["remaining"]
    matches=[]; count=0
    def walk(x):
        nonlocal count
        if isinstance(x,dict):
            f=x.get("flop")
            if isinstance(f,str) and len(f)==6:
                count+=1
                try: same=orbit(f)==orbit(flop)
                except (AssertionError,ValueError,KeyError): same=False
                if same: matches.append(f)
            for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(o)
    assert count==63
    return dict(records=count,matches=matches,scope_blob=git("hash-object",str(SCOPE)))

def freeze(flop,output):
    h=guard(); cov=coverage(); t,r,d=CASES[flop]
    for rid in (RUN,AUDIT):
        x=api("/actions/runs/"+str(rid))
        assert (x["head_sha"],x["head_branch"],x["status"],x["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART))
    assert (a["name"],a["digest"],a["size_in_bytes"],a["expired"])==("B975-r109-positive-ingress","sha256:"+DIGEST,1890,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==1890 and sha(raw)==DIGEST
    output.mkdir(parents=True,exist_ok=False)
    (output/"b975-original.zip").write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        old=json.loads(z.read("report.json"))
        job=z.read(flop+"-root-job.json")
    inv=old["archive_inventory"]
    assert old["coverage"]==cov and inv["counts"]==dict(zip=582,nested_zip=46,job=1553)
    assert not inv["hits"] and not inv["errors"] and not inv["global_history_clearance"]
    assert old["native_solves"]==old["formal_cert_promotions"]==0
    row,=[x for x in old["rows"] if x["flop"]==flop]
    assert (row["turn"],row["river"],row["canonical_flop"],row["job_sha256"])==(t,r,orbit(flop),d)
    assert sha(job)==d and compact(json.loads(job))==job
    (output/"frozen-root-job.json").write_bytes(job)
    # A single targeted historical literal/source-name search for this orbit.
    # Exclude B975 itself, which is a confirmed no-native ingress preflight.
    pat=literal_pattern(flop)
    previous=git("rev-parse",BASE+"^")
    history=git("log",previous,"--full-history","--no-renames","--format=%H","-i","-G",pat,"--","tools",".github/workflows").splitlines()
    names=git("log",previous,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    path_hits=sorted({p for p in names if re.search(pat,p,re.I)})
    legacy=old_records(flop)
    # No parallel candidate on a different head; full audit for this same head is fine.
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active += [dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h]
    freq=read(Path("data/nl2_hu_b838_234_approx_frequency_priority.json"))
    fr,=[x for x in freq["rows"] if x["rank"]==109]
    assert fr["estimated_per_hand_frequency_pct"]==.378763 and fr["existing_label"]=="APPROX"
    receipt=dict(head=h,flop=flop,turn=t,river=r,root_job_sha256=d,source_run=RUN,source_artifact=ART,
      source_zip_sha256=DIGEST,coverage=cov,archive_inventory=inv["counts"],history_base=previous,
      exact_orbit=orbit(flop),historical_source_commits=history,historical_archive_paths=path_hits,
      legacy_original_scope=legacy,parallel_other_head=active,frequency_pct=.378763,
      can_dispatch_native=not(history or path_hits or legacy["matches"] or active),
      global_history_clearance=False,
      scope="B975 tracked native archives, B940 recorded originals, historical literal solver/workflow and archive path identity; cannot prove absence of unrecorded or expired native outputs.")
    write(output/"preflight.json",receipt)
    print(json.dumps(receipt))
    return receipt

def context(solver):
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    py=solver/"postflop/py"
    for path,pin in [(py/"pipeline.py",PIPELINE),(py/"ranges.py",RANGES),(solver/"inputs/pool_stats.json",POOL)]:
        assert sha(path.read_bytes())==pin
    sys.path.insert(0,str(py))
    import pipeline,ranges
    pipeline.SPOTS.update(EXTRA_SPOTS); ranges.SPOTS.update(EXTRA_SPOTS)
    pool=read(solver/"inputs/pool_stats.json")["NL2"]
    route=json.loads(subprocess.check_output(["node","tools/hu_b619_utg_routes.cjs","619"]))["109"]
    assert route["id"]=="ln-opfr-r_model-1txz51y" and route["turn"]==["mono:0"] and route["river"]=={"mono:0":"下注 ¾"}
    reg=read(Path("data/nl2_hu_multiboard_status_current.json"))["records"][route["id"]]
    assert (reg["label"],reg["frequency_rank"],reg["solver_profile"],reg["assumed_model_node_spr"])==("APPROX",109,"UTG_CO",5.7)
    return pipeline,ranges,pool,route

def parent_gate(root,flop,t,r,route):
    f0,=[n for n in root["nodes"] if (n["line"],n["player"])==("",0)]
    f1,=[n for n in root["nodes"] if (n["line"],n["player"])==("x",1)]
    p,=[n for n in root["nodes"] if n["line"]=="x x/" and n["board"].endswith(t)]
    assert all((n["pot"],n["bets"])==(650,[0,0]) for n in (f0,f1,p))
    assert p["player"]==0 and set(cards(p["board"]))==set(cards(flop+t))
    assert all(set(cards(n["board"]))==set(cards(flop)) for n in (f0,f1))
    dead=set(cards(flop+t+r))
    live=[]
    for s,n in enumerate((f0,f1)):
        a=accepted(n,root["hands"],"x")
        b={cardkey(h) for h,w in zip(root["hands"][s],p["wr"][s],strict=True) if w>1e-4 and dead.isdisjoint(cardkey(h))}
        live.append(a&b)
    visible={h for h in live[0] if hand_cell("".join(h),p["board"][:6])[0] in route["flop"]
             and hand_cell("".join(h),p["board"])[0] in route["turn"]
             and route["river"].get(hand_cell("".join(h),p["board"]+r)[0])=="下注 ¾"}
    pair=witness(visible,live[1])
    return p,dict(checked_and_live=[len(x) for x in live],displayed_hero=len(visible),
                  compatible_pairs=sum(set(h).isdisjoint(v) for h in visible for v in live[1]),witness=pair)

def run(a):
    h=guard(); out=a.output.resolve(); flop=a.flop; t,r,d=CASES[flop]
    pre=read(out/"preflight.json")
    assert (pre["head"],pre["flop"],pre["root_job_sha256"])==(h,flop,d)
    assert pre["can_dispatch_native"] and pre["coverage"]==coverage()
    assert sha((out/"b975-original.zip").read_bytes())==DIGEST
    solver=a.solver.resolve()
    pipeline,ranges,pool,route=context(solver)
    if a.driver:
        assert a.driver.resolve()==solver/"postflop/pfdriver/target/release/pfdriver"
        assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==RUST
        assert not any(out.glob("*/job.json")) and not any(out.glob("*/result.json"))
    job=read(out/"frozen-root-job.json")
    assert sha(compact(job))==d and (job["flop"],job["pot"],job["stack"],job["rake_rate"],job["rake_cap"])==(flop,650,9750,.05,1000)
    assert (job["oop"],job["ip"])==tuple(ranges.to_str(w) for w in ranges.ranges("UTG_CO","gto"))
    assert not job.get("locks") and job.get("hero") is None
    template=template_jobs()
    expected=dict(template["root_job"],flop=flop,out="result.json",extract=[dict(prefix=[],street=True),dict(prefix=["x","x",t],street=False,raw=True)])
    assert compact(expected)==compact(job)
    def native(folder,j):
        p=out/folder
        if a.driver:
            assert not (p/"job.json").exists() and not (p/"result.json").exists()
        result=solve(p,j,a.driver)
        assert sha((p/"job.json").read_bytes())==sha(compact(j))
        assert 0<=result["info"]["gto_expl_pct"]<=.5
        return result
    root=native("flop",job)
    assert set(cards(root["flop"]))==set(cards(flop)) and (root["pot"],root["stack"])==(650,9750)
    assert not root["info"].get("lock_stats")
    p,parent=parent_gate(root,flop,t,r,route)
    report=dict(rank=109,model_id=route["id"],head=h,run=int(os.environ["GITHUB_RUN_ID"]),flop=flop,turn=t,river=r,
      line="x x/b75 c/",spot="UTG_CO",actor=0,solver=SOLVER,rust=RUST,pool_sha256=POOL,root_job_sha256=d,
      river_spr=9262/1626,parent_gate=parent,gto=None,nl2=None,common_prior_pair=None,common_displayed_pair=None,
      native_flop_sources=1,native_turn_sources=0,native_lock_sources=0,halfpot_assessed=False,
      cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
      scope="Frozen GTO flop plus downstream partial measured NL2 aggregate marginals, not private-hand empirical frequencies or a whole-tree lock.")
    if parent["witness"]:
        gj=turn_job(template,root,p,[r])
        gj.update(turn_oop="33%,50%,75%,100%",turn_ip="33%,50%,75%,100%",
                  extract=[dict(prefix=[],street=True),dict(prefix=["b75","c",r],street=False)])
        g=native(t+"-gto",gj); report["native_turn_sources"]=1
        assert not g["info"].get("lock_stats")
        before=observe(root,g,t,[r],route); b,=before
        report["gto"]=before
        if witness(before[b]["shown"],before[b]["opp"]):
            ej,rules=prepare_job(dict(source=dict(version="gto",root=root,manifest=dict(spot="UTG_CO",pot_family="SRP")),job=gj),"exp_oop",pool,pipeline)
            ej["out"]="result.json"; assert ej["hero"]==0 and ej["locks"]
            e=native(t+"-exp_oop",ej); report["native_lock_sources"]=1
            assert e["hands"]==g["hands"] and 0<=e["info"]["hero_gap_pct"]<=.5
            app=audit_patterns(e,ej,dict(locks=rules),pool,0)
            assert any(v>0 for k,v in app["driver_tree_nodes"].items() if k in app["marginal_targets"])
            after=observe(root,e,t,[r],route); assert set(after)=={b}
            report["measured_lock_application"]=app; report["nl2"]=after
            report["common_prior_pair"]=common(before[b],after[b])
            report["common_displayed_pair"]=common(before[b],after[b],True)
            if report["common_prior_pair"]:
                assert all(x["reach"]["compatible_hole_card_pairs"]>0 and x["reach"]["b50"] is not None for x in (before[b],after[b]))
                report["halfpot_assessed"]=True
    report["native_files"]={str(p.relative_to(out)):sha(p.read_bytes()) for p in sorted(out.glob("*/*.json"))}
    report["positive_distinct_flops"]=int(report["common_displayed_pair"] is not None)
    write(out/"proof.json",report)
    print(json.dumps({k:report[k] for k in ("flop","turn","river","parent_gate","native_flop_sources","native_turn_sources","native_lock_sources","positive_distinct_flops","halfpot_assessed")}))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--flop",choices=CASES,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--solver",type=Path)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    a=p.parse_args()
    if a.preflight: freeze(a.flop,a.output)
    else: run(a)
