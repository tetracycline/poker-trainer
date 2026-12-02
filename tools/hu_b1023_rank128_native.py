"""B1023: frozen B1020 rank128 SB/BB native candidate; no registry promotion."""
import argparse,io,json,os,re,subprocess,sys,zipfile
from collections import Counter
from pathlib import Path
import hu_b899_rank29_cohort_native as history
from hu_b975_rank109_positive_ingress import orbit,archive_inventory
from hu_b976_rank109_native import old_records,literal_pattern
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b711_bb_lead_rivers import cards,DECK,range_class,SOLVER,RUST,PIPELINE,RANGES,POOL
from hu_b568_caller_rivers import hand_cell
from hu_b467_river_source_gate import json_bytes
from hu_b637_rank57 import solve
from hu_checked_gto_boundary import prepare_job
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b483_locked_medium import proof
from hu_sequential_cfr_reach import accepted,cardkey,game_reach
PARENT="c91728b613ef4448a622e4a85279d925123415f7"
COHORT_PARENT="28d383c62003b160a884ea4031015ad7bb2dde87"
FIRST_NATIVE="4cc1d8d39f4f54fb2e3b58edff05da6a4dc39502"
ARCHIVE_WORKFLOW="c72c7ced2342ae9832b29cc8fcdb5da6c1796f8e"
BASE="5151e5dd9dad17c2dd8222ff253fa1872d2f22f0"
RUN=46805417126
AUDIT=46805417036
ART=15568801669
DIGEST="a86b8ffa086cd79beab580837c85d8f10451685458a17cced184529d9e871f59"
SELECTED=["Qc4d2h","Qc3h2c","Kc4d2h","Kc3h2c"]
FLOPS=tuple(SELECTED[2:])
MODELS={128:("ln-ipc-r_model-va4mgd",100,2988,8506,2.833)}
REG="data/nl2_hu_multiboard_status_current.json"
FILES={"tools/hu_b1023_rank128_native.py",".github/workflows/nl2-hu-b1023-rank128-native.yml","docs/NL2_HU_B1023_R128_FROZEN_NATIVE.md"}
ACT={"過":"x"}
SPOT="SB_BB"
LINE="b33 c"
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,x):p.write_bytes(json_bytes(x))
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,d in {REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0","tools/hu_b734_rank128_routes.cjs":"cf0b6ddd18623ffa5447a12a3de57f97c342abe3","tools/hu_b1020_rank128_new_root_cohort.py":"4ff17b3ce671d6796dff6a2be356566ca0395015",".github/workflows/nl2-hu-b1020-rank128-cohort.yml":"228d0961e5b5bf17d7e12632ec97875b7a6d4e57","data/nl2_hu_multiboard_prerank.json":"7519db4affc935040f07d455e090ce9d3bc07138"}.items():
        assert git("hash-object",f)==d,f
    rec=read(REG)["records"][MODELS[128][0]]
    assert (rec["frequency_rank"],rec["label"],rec["solver_profile"],rec["proven_exact_board_count"],rec["assumed_model_node_spr"])==(128,"APPROX",SPOT,0,2.833)
    assert rec["estimated_nl2_occurrence_opportunity_frac"]==.002974103
    return h
def cohort(raw,flop):
    assert len(raw)==2325 and sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        name,=[x for x in z.namelist() if x.endswith("report.json")]
        report=json.loads(z.read(name))
    assert report["schema"]=="NL2_B1020_R128_KQ_NEW_ROOT_COHORT_V1"
    assert (report["parent"],report["source_solver"],report["rank"],report["per_hand_frequency_pct"],report["actor"],report["solver_profile"],report["required_line"])==(COHORT_PARENT,SOLVER,128,.29741,1,SPOT,"b33 c/x b100 c/x")
    assert report["native_solves"]==report["cert_promotions"]==0 and report["universe"]==400
    assert [x[1] for x in report["selected_before_evaluation"]]==SELECTED
    assert [x["flop"] for x in report["rows"]]==SELECTED
    assert tuple(r["flop"] for r in report["rows"] if r["result"]["status"]=="STATIC_POSITIVE_ONLY")[2:]==FLOPS
    assert len({orbit(f) for f in FLOPS})==2
    assert (report["historical_root_chips"],report["historical_turn_chips"],report["historical_river_chips"])==([600,9700],[996,9502],[2988,8506])
    row,=[x for x in report["rows"] if x["flop"]==flop]
    assert not row["native_dispatch_allowed"] and not row["certifiable"]
    assert row["result"]["status"]=="STATIC_POSITIVE_ONLY"
    turns=[row["result"]["witness"]["turn"]]
    assert cards(flop).isdisjoint(turns)
    return report,row,turns
def preflight(a,h):
    priority()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(COHORT_PARENT,BRANCH,"completed","success")
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1020-rank128-new-root-cohort",2325,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,COHORT_PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    report,row,turns=cohort(raw,a.flop)
    a.ingress.write_bytes(raw)
    inv=archive_inventory([dict(canonical_flop=orbit(a.flop))])
    legacy=old_records(a.flop);pat=literal_pattern(a.flop)
    names=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    paths=sorted({p for p in names if re.search(pat,p,re.I)})
    rec=dict(head=h,flop=a.flop,turns=turns,static_row=row,source_artifact=ART,source_sha256=DIGEST,archive_inventory=inv,legacy_original_scope=legacy,historical_archive_paths=paths,can_dispatch_native=False)
    dump(a.receipt,rec)
    assert not(inv["hits"] or inv["errors"] or legacy["matches"] or paths),"Historical collision or incomplete inventory"
    # Review every intervening commit; Q-only dispatch contains the frozen
    # K cohort text but executable matrix and CLI never selected K roots.
    assert git("rev-parse",PARENT+"^")==ARCHIVE_WORKFLOW
    assert git("rev-parse",ARCHIVE_WORKFLOW+"^")==FIRST_NATIVE
    assert git("rev-parse",FIRST_NATIVE+"^")==COHORT_PARENT
    assert git("rev-parse",COHORT_PARENT+"^")==BASE
    assert set(git("diff","--name-only",COHORT_PARENT,FIRST_NATIVE).splitlines())=={"tools/hu_b1021_rank128_native.py",".github/workflows/nl2-hu-b1021-rank128-native.yml","docs/NL2_HU_B1021_R128_FROZEN_NATIVE.md"}
    assert git("hash-object","tools/hu_b1021_rank128_native.py")=="d621a10fdef4d120f2eb9b8912b4ea3b66ff3935"
    assert git("hash-object",".github/workflows/nl2-hu-b1021-rank128-native.yml")=="0340f403238a5eb2ab91f008775367178e7d952a"
    assert git("hash-object","tools/hu_b1022_rank128_negative_archive.py")=="5041eb2c3f3da827287fefc8e76c98c3ca949054"
    assert git("hash-object","data/solver_evidence/b1022_rank128_negative/classification.json")=="6d9498881a69b733cde9c4944e4bb5b08d096822"
    assert set(git("diff","--name-only",FIRST_NATIVE,ARCHIVE_WORKFLOW).splitlines())=={"tools/hu_b1022_rank128_negative_archive.py",".github/workflows/nl2-hu-b1022-rank128-negative-archive.yml","docs/NL2_HU_B1022_R128_NEGATIVE_ARCHIVE.md"}
    assert set(git("diff","--name-only",ARCHIVE_WORKFLOW,PARENT).splitlines())=={"data/solver_evidence/b1022_rank128_negative/"+x for x in ("Qc3h2c-source.zip","Qc4d2h-source.zip","classification.json","next-frequency-source-triage.json","receipts.json")}
    for rid in (46821020164,46821020062):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(ARCHIVE_WORKFLOW,BRANCH,"completed","success")
    assert set(git("diff","--name-only",BASE,COHORT_PARENT).splitlines())=={"tools/hu_b1020_rank128_new_root_cohort.py",".github/workflows/nl2-hu-b1020-rank128-cohort.yml","docs/NL2_HU_B1020_R128_NEW_ROOT_COHORT.md"}
    history.PARENT=BASE
    rec["dedup"]=history.historical_dispatch(a.flop)
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend(dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h and not(w["head_sha"]==PARENT and w["name"]=="NL2 full batch audit"))
    rec["parallel_other_head"]=active
    dump(a.receipt,rec);assert not active,"Concurrent other-head work"
    rec["can_dispatch_native"]=True;dump(a.receipt,rec)
    print(json.dumps(dict(flop=a.flop,turns=turns,dedup=rec["dedup"],can_dispatch_native=True)))
def node(g,line,b,s):
    n,=[x for x in g["nodes"] if (x["line"],x["board"],x["player"])==(line,b,s)]
    return n
def parent(root,turn):
    n,=[x for x in root["nodes"] if x["line"]==LINE+"/" and x["board"].endswith(turn)]
    assert (n["player"],n["pot"],n["bets"])==(0,996,[198,198])
    assert cards(n["board"])==cards(root["flop"]+turn)
    return n
def weighted(g,n,s,key):
    return {cardkey(h) for h,w in zip(g["hands"][s],n[key][s],strict=True) if w>1e-4 and cards(n["board"]).isdisjoint(cardkey(h))}
def pair_count(heroes,villains):
    c=Counter(x for v in villains for x in v)
    return sum(len(villains)-c[h[0]]-c[h[1]]+int(h in villains) for h in heroes)
def first_pair(heroes,villains):
    return next((["".join(h),"".join(v)] for h in sorted(heroes) for v in sorted(villains) if set(h).isdisjoint(v)),None)
def gate(root,turn,routes):
    p=parent(root,turn);b=p["board"];f=b[:6]
    a=node(root,"",f,0);c=node(root,"b33",f,1)
    assert (a["pot"],a["bets"],c["pot"],c["bets"])==(600,[0,0],798,[198,0])
    vv=weighted(root,p,0,"wr")&accepted(a,root["hands"],"b33")
    hh=weighted(root,p,1,"wr")&accepted(c,root["hands"],"c")
    picks={};counts={}
    for rank in MODELS:
        route=routes[str(rank)]["routes"]
        heroes={h for h in hh if hand_cell("".join(h),f)[0] in route["flop"] and hand_cell("".join(h),b)[0] in route["turn"]}
        viable=[]
        for river in DECK:
            if river in cards(b):continue
            hv={h for h in heroes if river not in h and hand_cell("".join(h),b+river)[0] in route["river"]}
            opp={v for v in vv if river not in v}
            if pair_count(hv,opp):viable.append(river)
        picks[str(rank)]=viable if len(viable)<=12 else [viable[round(i*(len(viable)-1)/11)] for i in range(12)]
        counts[str(rank)]=dict(eligible_rivers=len(viable),root_ui_hero_combos=len(heroes),preselected_rivers=picks[str(rank)])
    return dict(parent_seat_counts=[len(vv),len(hh)],parent_pair_count=pair_count(hh,vv),by_rank=counts),picks
def turn_job(root,turn,picks,pipeline):
    p=parent(root,turn)
    job=pipeline.make_job(SPOT,"gto",root["flop"],"result.json",iters=2450,target=.4,rank=.4,compress=False)
    job.update(pipeline.SUB)
    job.update(oop="",ip="",pot=996,stack=9502,turn=turn,line0=["b33","c","/"],root_no_bet=False,
        turn_oop="33%,50%,75%,100%",turn_ip="33%,50%,75%,100%",river_oop="50%,75%,100%,a",river_ip="50%,75%,100%,a",river_donk="50%,75%,100%",extract=[dict(prefix=[],street=True)])
    for rank,(_,pct,*_) in MODELS.items():
        for r in picks[str(rank)]:
            job["extract"] += [dict(prefix=["x","b"+str(pct),"c",r],street=False),dict(prefix=["x","b"+str(pct),"c",r,"x"],street=False)]
    for s,k in enumerate(("oop_w","ip_w")):
        job[k]=[[h,w] for h,w in zip(root["hands"][s],p["wr"][s],strict=True) if w>1e-4]
        assert job[k]
    return job
def observations(root,g,turn,picks,routes):
    g.update(line0=LINE,turn=turn,rivers=sorted({r for v in picks.values() for r in v}))
    masks=game_reach(root,g)[0];out={}
    for rank,(_,pct,pot,stack,spr) in MODELS.items():
        route=routes[str(rank)];line=route["line"];tbet=(996*pct+50)//100
        prefix="b33 c/x b"+str(pct)
        nodes=[n for n in g["nodes"] if (n["line"],n["player"])==(line,1)]
        assert len(nodes)==len(picks[str(rank)]) and {n["board"][-2:] for n in nodes}==set(picks[str(rank)])
        rows={}
        for n in nodes:
            b=n["board"];f=b[:6];t=b[:8]
            assert cards(f)==cards(root["flop"]) and b[6:8]==turn and len(cards(b))==5
            assert (n["pot"],n["bets"],g["stack"]-tbet)==(pot,[tbet,tbet],stack) and abs(stack/pot/spr-1)<=.05
            assert {"x","b50","b75"}<=set(n["acts"])
            seq=[(root,"",f,0,"b33"),(root,"b33",f,1,"c"),
                 (g,"b33 c/",t,0,"x"),(g,"b33 c/x",t,1,"b"+str(pct)),(g,prefix,t,0,"c"),(g,prefix+" c/",b,0,"x")]
            seats=[weighted(g,n,s,"w") for s in (0,1)]
            for gg,l,board,s,act in seq:seats[s]&=accepted(node(gg,l,board,s),gg["hands"],act)
            shown=set()
            for h in seats[1]:
                cls=[hand_cell("".join(h),b[:k])[0] for k in (6,8,10)]
                if all(k in route["routes"][st] for k,st in zip(cls,("flop","turn","river"))):
                    act=ACT[route["routes"]["river"][cls[-1]]]
                    if act in n["acts"] and h in accepted(n,g["hands"],act):shown.add(h)
            row=proof(root,g,n,masks)
            assert bool(pair_count(shown,seats[0]))<=bool(row["strict_legal_combos"])
            rows[b]=dict(reach=row,hero_displayed=sorted(shown),oop_prior=sorted(seats[0]),ip_prior=sorted(seats[1]))
        out[str(rank)]=rows
    return out
def main(a):
    h=guard()
    if a.preflight:preflight(a,h);return
    report,row,turns=cohort(a.ingress.read_bytes(),a.flop);rec=read(a.receipt)
    assert (rec["head"],rec["flop"],rec["turns"],rec["static_row"],rec["source_artifact"],rec["source_sha256"],rec["can_dispatch_native"])==(h,a.flop,turns,row,ART,DIGEST,True)
    assert not rec["parallel_other_head"] and not(rec["dedup"]["history_matches"] or rec["dedup"]["artifact_name_matches"])
    solver=a.solver.resolve();py=solver/"postflop/py"
    assert sys.version_info[:2]==(3,11) and git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    for path,d in [(py/"pipeline.py",PIPELINE),(py/"ranges.py",RANGES),(solver/"inputs/pool_stats.json",POOL)]:assert sha(path.read_bytes())==d
    if a.driver:
        assert not a.output.exists() and a.driver.resolve()==solver/"postflop/pfdriver/target/release/pfdriver"
        assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==RUST
    else:assert (a.output/"proof.json").is_file()
    sys.path.insert(0,str(py));import pipeline,ranges
    pool=read(solver/"inputs/pool_stats.json")["NL2"]
    assert ranges.SPOTS[SPOT]==dict(oop="SB",ip="BB",oopc=[("SBrfi","open")],ipc=[("SBopen>BB","call")],pot=6.0,stack=97.0,pfr="oop",kind="SRP")
    one=subprocess.check_output(["node","tools/hu_b734_rank128_routes.cjs"])
    assert sha(one)==report["route_sha256"]
    route=json.loads(one)
    assert route==report["route"] and (route["model"],route["turn"],route["river"])==(MODELS[128][0],["KQ_high:1"],{"KQ_high:1":"過"})
    routes={"128":dict(line="b33 c/x b100 c/x",routes={k:route[k] for k in ("flop","turn","river")})}
    raw=json_bytes(routes)
    weights=[dict(zip(ranges.NAMES,w,strict=True)) for w in ranges.ranges(SPOT,"gto")]
    w=row["result"]["witness"];hero,villain,t,r=w["hero_bb_ip"],w["villain_sb_oop"],w["turn"],w["river"];b=a.flop+t+r
    assert t in turns and len(cards(b+hero+villain))==9
    assert [float(weights[1][range_class(hero)]),float(weights[0][range_class(villain)])]==w["preflop_weights"] and min(w["preflop_weights"])>0
    assert [hand_cell(hero,b[:k])[0] for k in (6,8,10)]==w["cells"]
    assert w["cells"][0] in route["flop"] and w["cells"][1] in route["turn"] and route["river"][w["cells"][2]]==w["river_action"]
    j=pipeline.make_job(SPOT,"gto",a.flop,"result.json",iters=2300,target=.45,compress=True)
    j.update(flop_oop="33%,50%,75%,100%",flop_ip="33%,50%,75%,100%",extract=[dict(prefix=[],street=True)]+[dict(prefix=["b33","c",t],street=False,raw=True) for t in turns])
    assert (j["pot"],j["stack"],j["rake_rate"],j["rake_cap"])==(600,9700,.05,1000)
    assert (j["oop"],j["ip"])==tuple(ranges.to_str(w) for w in ranges.ranges(SPOT,"gto")) and not j.get("locks") and j.get("hero") is None
    a.output.mkdir(parents=True,exist_ok=True);(a.output/"routes.json").write_bytes(raw)
    root=solve(a.output/"flop",j,a.driver)
    assert (root["flop"],root["pot"],root["stack"])==(a.flop,600,9700) and 0<=root["info"]["gto_expl_pct"]<=.5 and not root["info"].get("lock_stats")
    plans={t:gate(root,t,routes) for t in turns}
    out=dict(schema="NL2_B1023_R128_NATIVE_CANDIDATE_V1",flop=a.flop,spot=SPOT,actor=1,source_artifact=ART,source_sha256=DIGEST,solver=SOLVER,rust=RUST,pipeline_sha256=PIPELINE,ranges_sha256=RANGES,pool_sha256=POOL,root_gap_pct=root["info"]["gto_expl_pct"],preflight_sha256=sha(a.receipt.read_bytes()),route_sha256=sha(raw),turns=[],positive_distinct_flops_by_rank={str(r):0 for r in MODELS},native_flop_solves=1,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,not_a_certification=True,scope="Frozen original GTO flop; measured pool marginal partial IP hero-lock turn/river only, no empirical per-private-hand data.")
    for t,(diagnostic,picks) in plans.items():
        rr=dict(turn=t,root_gate=diagnostic,picks=picks,gto_solved=False,actor_locked=False,common={},negative_stage="ZERO_ROOT_JOINT_UI_RIVERS")
        out["turns"].append(rr)
        if not any(picks.values()):continue
        job=turn_job(root,t,picks,pipeline);g=solve(a.output/(t+"-gto"),job,a.driver)
        assert (g["flop"],g["pot"],g["stack"])==(a.flop,996,9502) and 0<=g["info"]["gto_expl_pct"]<=.5 and not g["info"].get("lock_stats")
        before=observations(root,g,t,picks,routes)
        rr.update(gto_solved=True,gto=before,gto_gap_pct=g["info"]["gto_expl_pct"],negative_stage="ZERO_GTO_DISPLAYED_PAIR")
        if not any(pair_count({tuple(h) for h in x["hero_displayed"]},{tuple(v) for v in x["oop_prior"]}) for rows in before.values() for x in rows.values()):continue
        locked,meta=prepare_job(dict(source=dict(version="gto",root=root,manifest=dict(spot=SPOT)),job=job),"exp_ip",pool,pipeline)
        locked["out"]="result.json";assert locked["hero"]==1 and locked["locks"]
        e=solve(a.output/(t+"-exp_ip"),locked,a.driver)
        assert (e["flop"],e["pot"],e["stack"],e["hands"])==(a.flop,996,9502,g["hands"])
        assert 0<=e["info"]["gto_expl_pct"]<=.5 and 0<=e["info"]["hero_gap_pct"]<=.5
        measured=audit_patterns(e,locked,dict(locks=meta),pool,1)
        assert any(v>0 for k,v in measured["driver_tree_nodes"].items() if k in measured["marginal_targets"])
        after=observations(root,e,t,picks,routes)
        rr.update(actor_locked=True,nl2=after,measured_lock_application=measured,locked_hero_gap_pct=e["info"]["hero_gap_pct"],negative_stage="ZERO_COMMON_PHYSICAL_PAIR")
        for rank,rows in after.items():
            assert set(rows)==set(before[rank]);rr["common"][rank]={}
            for b,x in rows.items():
                y=before[rank][b]
                hh={tuple(v) for v in x["hero_displayed"]}&{tuple(v) for v in y["hero_displayed"]}
                vv={tuple(v) for v in x["oop_prior"]}&{tuple(v) for v in y["oop_prior"]}
                pc=pair_count(hh,vv);w=first_pair(hh,vv)
                assert bool(pc)==bool(w)
                if pc:
                    assert len(cards(b+"".join(w)))==9 and x["reach"]["b50"] is not None and y["reach"]["b50"] is not None
                    out["positive_distinct_flops_by_rank"][rank]=1;rr["negative_stage"]=None
                rr["common"][rank][b]=dict(common_displayed_pair_count=pc,physical_bb_sb_witness=w,gto_b50=y["reach"]["b50"],nl2_b50=x["reach"]["b50"])
    dest=a.output/"proof.json";out["native_file_sha256"]={str(p.relative_to(a.output)):sha(p.read_bytes()) for p in sorted(a.output.rglob("*")) if p.is_file() and p!=dest}
    dump(dest,out);print(json.dumps(dict(flop=a.flop,positive=out["positive_distinct_flops_by_rank"],cert_promotions=0)))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("solver","output","receipt","ingress"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True);p.add_argument("--driver",type=Path);p.add_argument("--preflight",action="store_true")
    main(p.parse_args())
