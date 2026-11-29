"""B954 rank139: new exact one-third turn continuation from original dual policies.

No original flop or old b50/b100 turn solve repeated. Fail closed on source,
history, exact chip price or lock provenance. A native result is research-only;
the independent source/terminal-action gate precedes any registry promotion.
"""
import argparse,base64,copy,gzip,io,json,os,re,subprocess,sys,zipfile
from pathlib import Path
from hu_b953_archive_b952 import BASE,RUN,ART,DIGEST,coverage
from hu_b886_detached_price_candidate import REPO
from hu_b886_detached_price_candidate import api,git,sha,BRANCH
from hu_b463_rank45_gate import validate_source,SOLVER,RUST
from hu_b467_river_source_gate import compact,json_bytes
from hu_b483_locked_medium import POOL,PIPELINE,RANGES,proof
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b637_rank57 import solve
from hu_b568_caller_rivers import hand_cell
from hu_b908_source_review import canonical
from hu_sequential_cfr_reach import accepted,cardkey,game_reach
from hu_trainer_route_gate import compatible,missing_visible_rows

PARENT="4571e6c28c98f882f9e1abaef6e31d172c70d1a4"
FAILED="3bb719eeea8ff63d9433539e6b8a6afa91083888"
FAILED_RUN=46227357340
FAILED_JOB=141235290781

def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert git("rev-parse",PARENT+"^")==FAILED
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    r=api("/actions/runs/"+str(FAILED_RUN));j=api("/actions/jobs/"+str(FAILED_JOB))
    assert (r["head_sha"],r["status"],r["conclusion"])==(FAILED,"completed","failure")
    assert (j["head_sha"],j["run_id"],j["status"],j["conclusion"])==(FAILED,FAILED_RUN,"completed","failure")
    steps={x["number"]:x["conclusion"] for x in j["steps"]}
    assert (steps[7],steps[8],steps[9])==("failure","skipped","skipped")
    return h

FLOP="7s5h3d"; TURN="6c"; MODEL="ln-iso-iso_r_model-11rm8wu"
ORUN=45095528936
OHEAD="989d521082c5a9d112b8d35949c20f88e4d0790b"
ARCHIVE=Path("data/solver_evidence/NL2_B463_R45_7S_5H_3D.json.gz")
ARCHIVE_SHA="d57e71d14b293b163bc3b0178965171c995d21eda5d8e3e1a50b1451a9b40334"
PINS={"gto":(14782828483,137434373149,"5ff45fca23c3f8edeb59efed79353f43a9a73743a0560d1ea00f5d77c33258f1"),"exp_oop":(14783233364,137434372844,"2773b6a699f2ef7b9dd99da2776ecc828ef97662baa0f3cef828e101d1fc1818")}
RIVERS=("2c","2d","2h","2s"); KEY=canonical(FLOP,TURN)
MENU="33.333333%,50%,100%"
LINE="x x/b33 c/"
ZERO=dict(cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def read(p):return json.loads(Path(p).read_bytes())
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(json_bytes(v))
def original_report():
    a=api("/actions/artifacts/"+str(ART));r=api("/actions/runs/"+str(RUN))
    assert (a["digest"],a["workflow_run"]["head_sha"],r["head_sha"],r["conclusion"])==("sha256:"+DIGEST,BASE,BASE,"success")
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True);assert sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:return json.loads(z.read("report.json"))
def authenticate(out):
    assert sha(ARCHIVE.read_bytes())==ARCHIVE_SHA
    p=json.loads(gzip.decompress(ARCHIVE.read_bytes()))
    assert (p["run_id"],p["flop"],p["turn"],p["pinned_solver"],p["pinned_rust"])==(ORUN,FLOP,TURN,SOLVER,RUST)
    run=api("/actions/runs/"+str(ORUN))
    assert (run["head_sha"],run["head_branch"],run["status"],run["conclusion"])==(OHEAD,BRANCH,"completed","success")
    rows={}
    for s in p["source_arrays"]:
        mode=s["version"];aid,jid,digest=PINS[mode]
        assert validate_source(s,mode,FLOP,TURN) is not None
        a=api("/actions/artifacts/"+str(aid));j=api("/actions/jobs/"+str(jid))
        assert (a["digest"],a["expired"],a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==("sha256:"+digest,False,ORUN,OHEAD)
        assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(ORUN,OHEAD,"solve ("+mode+")","completed","success")
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True);assert sha(raw)==digest and len(raw)==a["size_in_bytes"]
        (out/(mode+"-original.zip")).write_bytes(raw)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            f,=[n for n in z.namelist() if n.endswith(FLOP+"_multiboard.json")]
            t,=[n for n in z.namelist() if n.endswith(FLOP+"_xx_"+TURN+".json")]
            fr,tr=z.read(f),z.read(t);fj,tj=z.read(f[:-5]+".job.json"),z.read(t[:-5]+".job.json")
        assert (sha(fr),sha(tr))==(s["root_sha256"],s["source_sha256"])
        assert json.loads(fr)==s["root"] and json.loads(tr)==s["subgame"] and json.loads(tj)==s["subgame_job"]
        rj,old=json.loads(fj),json.loads(tj)
        assert all((x["pot"],x["stack"],x["rake_rate"],x["rake_cap"])==(950,9600,.05,1000) for x in (rj,old))
        assert old["line0"]==["x","x","/"] and old["turn"]==TURN and old["turn_oop"]==old["turn_ip"]=="50%,100%"
        assert not old["root_no_bet"] and rj.get("hero")==old.get("hero")==({"gto":None,"exp_oop":0}[mode])
        assert rj.get("locks",[])==old.get("locks",[])
        root=s["root"]
        parent,=[n for n in root["nodes"] if n["line"]=="x x/" and n["board"].endswith(TURN)]
        assert (parent["pot"],parent["bets"])==(950,[0,0])
        for i,k in enumerate(("oop_w","ip_w")):
            assert old[k]==[[h,w] for h,w in zip(root["hands"][i],parent["wr"][i],strict=True) if w>1e-4]
        job=copy.deepcopy(old)
        job.update(turn_oop=MENU,out="result.json",iters=max(2200,old["iters"]),target_pct=.45,rank_pct=.45,
                   extract=[dict(prefix=[],street=True)]+[dict(prefix=["b33","c",r],street=True) for r in RIVERS])
        assert job["turn_ip"]==old["turn_ip"]
        if mode=="gto":
            assert not job.get("locks") and not old.get("locks") and job.get("hero") is None
        else:
            assert job["locks"]==old["locks"] and bool(job["locks"]) and job["hero"]==0
        d=out/mode;d.mkdir(exist_ok=False);(d/"planned.job.json").write_bytes(compact(job))
        rows[mode]=dict(artifact_id=aid,job_id=jid,archive_sha256=digest,root_sha256=sha(fr),old_turn_sha256=sha(tr),root_job_sha256=sha(fj),old_turn_job_sha256=sha(tj),planned_job_sha256=sha(compact(job)),old_turn_oop=old["turn_oop"],new_turn_oop=job["turn_oop"],new_turn_ip=job["turn_ip"],original_boundary_weights_verified=True)
    assert set(rows)==set(PINS)
    return rows
def history(out):
    hits=[];errors=[];scans=0
    def inspect(raw,label,depth=0):
        nonlocal scans
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            scans+=1
            for n in z.namelist():
                if n.endswith("job.json"):
                    b=z.read(n);j=json.loads(b)
                    if not isinstance(j,dict) or canonical(j.get("flop"),j.get("turn"))!=KEY:continue
                    if (j.get("pot"),j.get("stack"),j.get("line0"))!=(950,9600,["x","x","/"]):continue
                    hits.append(dict(path=label,member=n,job_sha256=sha(b),menu=j.get("turn_oop"),hero=j.get("hero")))
                elif n.endswith(".zip"):
                    if depth>=3:raise ValueError("nested archive depth")
                    inspect(z.read(n),label+"!"+n,depth+1)
    for path in sorted(Path("data/solver_evidence").rglob("*.zip"))+sorted(out.glob("*-original.zip")):
        try:inspect(path.read_bytes(),str(path))
        except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile) as e:errors.append(dict(path=str(path),error=str(e)[:300]))
    # The compressed original source packs are not ZIPs. Inspect the stored native jobs too.
    gzip_hits=[]
    for path in sorted(Path("data/solver_evidence").glob("*.json.gz")):
        # The explicit board token narrows only the archive read; the ZIP and history inventories
        # still retain isomorphic board matches. Any unresolved dispatch lead blocks native execution.
        if "7S_5H_3D" not in path.name.upper() and "7S5H3D" not in path.name.upper():continue
        try:
            p=json.loads(gzip.decompress(path.read_bytes()))
            for s in p.get("source_arrays",[]):
                j=s.get("subgame_job") or {}
                if canonical(j.get("flop"),j.get("turn"))==KEY and (j.get("pot"),j.get("stack"),j.get("line0"))==(950,9600,["x","x","/"]):
                    gzip_hits.append(dict(path=str(path),menu=j.get("turn_oop"),hero=j.get("hero"),job_sha256=sha(compact(j))))
        except (ValueError,KeyError,TypeError,OSError) as e:errors.append(dict(path=str(path),error=str(e)[:300]))
    # Search historical workflows, not only current filenames. Unknown ISO native dispatches
    # on this board or rank must be inspected before running. B463 is the authenticated old menu.
    log=git("log","--format=%H","--regexp-ignore-case","-G","7s5h3d|rank.?139|r139",PARENT,"--",".github/workflows").splitlines()
    possible=[];reviewed=[]
    for commit in log:
        paths=git("show","--format=","--name-only",commit,"--",".github/workflows").splitlines()
        for path in paths:
            p=subprocess.run(["git","show",commit+":"+path],capture_output=True,text=True)
            if p.returncode:continue
            c=p.stdout
            if not re.search(r"7s5h3d|rank.?139|r139",c,re.I):continue
            if not re.search(r"\bISO_BTN_CO\b|rank.?139|r139",c,re.I):continue
            if not re.search(r"pfdriver|solve_hu_multiboard_100bb",c,re.I):continue
            item=dict(commit=commit,path=path)
            if path.endswith("nl2-hu-hybrid-b463-r45-iso-xx-third-board.yml"):reviewed.append(item)
            elif commit==FAILED and path==".github/workflows/nl2-hu-b953-rank139-third.yml":
                reviewed.append(dict(item,status="PRECHECK_FAILED_NATIVE_SKIPPED",run_id=FAILED_RUN,job_id=FAILED_JOB))
            else:possible.append(item)
    # Additional indirect job-plan references are leads, not proof that a native job ran.
    q=subprocess.run(["git","grep","-ilE","7s5h3d|rank.?139|ln-iso-iso_r_model-11rm8wu",PARENT,"--","tools","data","docs"],capture_output=True,text=True)
    assert q.returncode in (0,1)
    reference_paths=q.stdout.splitlines()
    # The pinned original pair is expected; no other size menu may be silently treated as novel.
    unknown=[x for x in hits+gzip_hits if x["menu"]!="50%,100%"]
    return dict(archive_count=scans,matching_geometry_jobs=hits,matching_named_compressed_sources=gzip_hits,
                old_dispatch_workflows=reviewed,possible_other_native_dispatches=possible,reference_paths=reference_paths,
                scan_errors=errors,unresolved_menu_hits=unknown,dispatch_history_clear=bool(reviewed and hits) and not (unknown or possible or errors))
def preflight(out):
    h=guard();cov=coverage();out.mkdir(parents=True,exist_ok=False)
    r=original_report()
    row,=[x for x in r["rank139_142_joint_boundary_rows"] if x["rank"]==139]
    assert (row["shared_arrival_pairs"],row["shared_arrival_hero_combos"],row["parent_matches_original_rank45"])==(1107,12,True)
    assert tuple(x["river"] for x in row["compatible_river_class_upper_bounds"])==RIVERS
    routes=read("data/nl2_hu_b872_b866_iso_rendered_only.json")["models"]
    route,=[x for x in routes if x["rank"]==139]
    assert (route["model_id"],route["source_table"],route["model_node_pot_bb"],route["model_node_stack_bb"])==(MODEL,"ln-iso-iso_t_model-1x553s3",15.833,92.833)
    assert [x["model_key"] for x in route["primary_ingress"]]==["low:1"] and route["primary_ingress"][0]["entry_actions"]==["下注 ⅓"]
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    assert (reg[MODEL]["label"],reg[MODEL]["frequency_rank"])==("APPROX",139)
    pri=read("data/nl2_hu_b838_234_approx_frequency_priority.json")["rows"]
    ranks=[x["rank"] for x in pri if x["passes_min_0_2_pct_frequency"]]
    assert ranks[ranks.index(139):ranks.index(139)+6]==[139,141,142,148,152,154]
    # Rank152 previously failed exact price; do not rerun its three original flops.
    q=read("data/nl2_hu_b874_b873_rank152_report.json")
    assert q["rank"]==152 and q["positive_distinct_flops"]==0
    assert [x["gto"]["status"] for x in q["rows"]]==["BLOCKED_EXACT_CHIP_PRICE"]*3
    rr=read("data/nl2_hu_b874_b873_rank152_route.json")
    expected=rr["root"]["stack"]-(rr["pot"]-rr["root"]["pot"])/2
    rank152=dict(rendered_pot=rr["pot"],rendered_stack=rr["stack"],conserved_stack=expected,stack_error_bb=rr["stack"]-expected,original_rows=[dict(flop=x["flop"],gto=x["gto"]["status"],nl2=x["nl2"]["status"]) for x in q["rows"]],native_solves=0)
    pins=authenticate(out);history_receipt=history(out)
    bet=(950+1)//3;pot=950+2*bet;stack=9600-bet
    assert bet==317 and abs(pot/100-route["model_node_pot_bb"])<.02 and abs(stack/100-route["model_node_stack_bb"])<.02
    receipt=dict(head=h,coverage=cov,rank=139,flop=FLOP,turn=TURN,actor=0,original_sources=pins,history=history_receipt,
                 expected_integer_bet=bet,expected_pot=pot,expected_stack=stack,exact_rendered_one_third=True,
                 rank152_existing_blocker=rank152,rank142_probe_parent_not_inferred=True,
                 dispatch_allowed=history_receipt["dispatch_history_clear"],native_solves=0,prior_failed_preflight=dict(run_id=FAILED_RUN,job_id=FAILED_JOB,native_steps_skipped=True),
                 scope="New one-third sizing plan only. Solver rounds 1/3 to integer chips; NL2 b33 lock uses existing rounded-label marginal bucket as proxy, not observed exact private-card frequencies.",**ZERO)
    save(out/"preflight.json",receipt)
    print(json.dumps({k:receipt[k] for k in ("rank","dispatch_allowed","expected_integer_bet","expected_pot","expected_stack","rank152_existing_blocker")}))
def run_native(out,solver,driver):
    h=guard();pre=read(out/"preflight.json");assert pre["head"]==h and pre["dispatch_allowed"]
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    if driver:
        assert driver.resolve()==solver.resolve()/"postflop/pfdriver/target/release/pfdriver"
        assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==RUST
    py=solver/"postflop/py"
    poolraw=(solver/"inputs/pool_stats.json").read_bytes()
    assert (sha((py/"pipeline.py").read_bytes()),sha((py/"ranges.py").read_bytes()),sha(poolraw))==(PIPELINE,RANGES,POOL)
    pool=json.loads(poolraw)["NL2"]
    assert sha(ARCHIVE.read_bytes())==ARCHIVE_SHA
    pack=json.loads(gzip.decompress(ARCHIVE.read_bytes()))
    contract=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][MODEL]
    policies={};results={}
    for s in pack["source_arrays"]:
        mode=s["version"];d=out/mode;plan=d/"planned.job.json";assert sha(plan.read_bytes())==pre["original_sources"][mode]["planned_job_sha256"]
        job=read(plan)
        if driver:assert not (d/"result.json").exists() and not (d/"job.json").exists()
        raw=solve(d,job,driver)
        assert (raw["pot"],raw["stack"],raw["flop"])==(950,9600,FLOP) and 0<=raw["info"]["gto_expl_pct"]<=.5
        lock=None
        if mode=="exp_oop":
            assert job["hero"]==0 and 0<=raw["info"]["hero_gap_pct"]<=.5
            lock=audit_patterns(raw,job,s["manifest"],pool,0)
            assert any(n>0 for k,n in lock["driver_tree_nodes"].items() if k in lock["marginal_targets"])
        else:assert not raw["info"].get("lock_stats") and not job.get("locks")
        root=s["root"];sub=dict(raw,line0="x x",turn=TURN,rivers=list(RIVERS));masks=game_reach(root,sub)[0];hands=sub["hands"]
        turn,=[n for n in sub["nodes"] if n["line"]=="x x/" and n["player"]==0]
        response,=[n for n in sub["nodes"] if n["line"]=="x x/b33" and n["player"]==1]
        assert (response["pot"],response["bets"])==(1267,[317,0])
        if mode=="exp_oop":
            matched=next((rule for rule in job["locks"] if re.search(rule["pat"],response["line"])),None)
            assert matched is not None and matched["pat"] in lock["marginal_targets"]
            assert lock["marginal_targets"][matched["pat"]]["street"]==2
            assert lock["driver_tree_nodes"].get(matched["pat"],0)>0
        flopnodes={n["line"]:n for n in root["nodes"] if len(n["board"])==6}
        hh=accepted(flopnodes[""],root["hands"],"x") & accepted(turn,hands,"b33")
        vv=accepted(flopnodes["x"],root["hands"],"x") & accepted(response,hands,"c")
        target={n["board"]:n for n in sub["nodes"] if n["line"]==LINE and n["player"]==0}
        assert {p[-2:] for p in target}==set(RIVERS)
        rows={};deals={}
        for pub,n in sorted(target.items()):
            assert (n["pot"],n["bets"],sub["stack"])==(1584,[317,317],9600)
            assert sub["stack"]-max(n["bets"])==pre["expected_stack"]
            assert n["pot"]==sub["pot"]+sum(n["bets"])
            # Node's post-turn stack is the original stack less the exact turn investment.
            # Driver carries cumulative paid chips in stack/pot; enforce the actual conserved stack
            # from original 9600 and the response's verified bet, never assume rendered rounding.
            assert pre["expected_stack"]==9283 and pre["expected_pot"]==n["pot"]
            b=dict(public_board=pub,actual_exact_action_line=LINE,acting_seat=0)
            assert compatible(contract,b) and not missing_visible_rows(contract,b)
            p=proof(root,sub,n,masks);rows[pub]=p
            mask=base64.b64decode(p["compatible_action_mask_b64"],validate=True)
            legal={cardkey(x) for x,v in zip(hands[0],mask,strict=True) if v}
            legal &= hh
            opp=vv & {cardkey(x) for x,w in zip(hands[1],n["w"][1],strict=True) if w>1e-4}
            public={pub[i:i+2] for i in range(0,len(pub),2)}
            filtered={}
            for hero in sorted(legal):
                if not public.isdisjoint(hero) or hand_cell("".join(hero),turn["board"])[0]!="low:1" or hand_cell("".join(hero),pub)[0]!="low:1":continue
                foes=["".join(v) for v in sorted(opp) if public.isdisjoint(v) and set(hero).isdisjoint(v)]
                if foes:filtered["".join(hero)]=foes
            deals[pub]=filtered
        policies[mode]=deals
        results[mode]=dict(job_sha256=sha((d/"job.json").read_bytes()),source_sha256=sha((d/"result.json").read_bytes()),applied_lock=lock,boards=rows,arrived_deals=deals)
    joint={}
    for pub,heroes in policies["gto"].items():
        other=policies["exp_oop"].get(pub,{})
        joint[pub]={h:sorted(set(v)&set(other.get(h,[]))) for h,v in heroes.items() if set(v)&set(other.get(h,[]))}
    result=dict(rank=139,flop=FLOP,turn=TURN,actor=0,line=LINE,head=h,original_sources=pre["original_sources"],
                original_flop_solves_repeated=0,original_turn_solves_repeated=0,native_solves=2,
                policies=results,joint_physical_deals=joint,shared_pair_count=sum(len(v) for m in joint.values() for v in m.values()),
                exact_board_halfpot_assessed_in_both_policies=len(set(results["gto"]["boards"])&set(results["exp_oop"]["boards"])),
                terminal_displayed_action_independently_verified=False,cert_eligible=False,
                scope="Exact one-third arrival and per-policy b50 evidence only. No claim of observed private-card NL2 frequency or formal CERT.",**ZERO)
    p=out/"proof.json";b=json_bytes(result)
    if driver:p.write_bytes(b)
    else:assert p.read_bytes()==b
    print(json.dumps({k:result[k] for k in ("rank","native_solves","shared_pair_count","exact_board_halfpot_assessed_in_both_policies","cert_eligible")}))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["preflight","native"]);p.add_argument("--out",type=Path,required=True);p.add_argument("--solver",type=Path);p.add_argument("--driver",type=Path)
    a=p.parse_args()
    if a.mode=="preflight":preflight(a.out.resolve())
    else:run_native(a.out.resolve(),a.solver.resolve(),a.driver)
