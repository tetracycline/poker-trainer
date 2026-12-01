"""B1012: new source-blind rank92/93/94 root cohort, not native evidence."""
import itertools,json,os,sys,subprocess
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b1000_frequency_priority_audit import main as priority
import hu_b898_rank29_static_cohort as inventory
import hu_b711_bb_lead_rivers as n
from hu_b568_caller_rivers import hand_cell
PARENT="972add17bbaee7327f046c0089df088e20ef8c01"
FILES={"tools/hu_b1012_rank92_new_root_cohort.py",".github/workflows/nl2-hu-b1012-rank92-cohort.yml","docs/NL2_HU_B1012_R92_R94_NEW_ROOT_COHORT.md"}
REG="data/nl2_hu_multiboard_status_current.json"
PINS={"tools/hu_b711_bb_lead_rivers.py":"7ba3ce3a3120378cf8de8c252eda0298365714e3","tools/hu_b711_bb_lead_routes.cjs":"0a18b2f5f11d725244cdaf5091ede76f26272a39","data/solver_evidence/b970_b969_archive/receipts.json":"13c069ce036e95ea7aa021ed3a3263f9be12d84e",REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"}
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
def guard(solver):
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for path,digest in PINS.items():assert git("hash-object",path)==digest,path
    assert git("-C",str(solver),"rev-parse","HEAD")==n.SOLVER
    assert not git("-C",str(solver),"status","--porcelain")
    assert not git("status","--porcelain","--untracked-files=no")
    assert set(git("status","--porcelain","--untracked-files=normal").splitlines())<={"?? pinned-solver/"}
    priority()
    rows=read("data/nl2_hu_b1000_233_approx_frequency_priority.json")["rows"]
    assert [r["rank"] for r in rows[:9]]==[29,57,75,76,80,83,92,93,94]
    for r in rows[6:9]:assert r["estimated_per_hand_frequency_pct"]==.446055 and r["existing_label"]=="APPROX"
    # The earlier native negatives are scoped, not a claim about all roots.
    old=read("data/solver_evidence/b970_b969_archive/receipts.json")
    assert (old["verified_gto_subgames"],old["distinct_flops"],old["rank92_negative_rows"],old["rank93_negative_rows"],old["rank94_extracted_rows"])==(4,2,48,48,0)
    assert all(r["full_line_positive_rows"]==0 and r["rank94_not_extracted"] for r in old["rows"])
    return h
def universe():
    groups={}
    for high in "6789":
        for kind,suits in (("rainbow",("cdh",)),("two_tone",("cch","chc","hcc"))):
            g={}
            for lo,mid in itertools.combinations("23456789"[: "23456789".index(high)],2):
                for ss in suits:
                    flop="".join(r+s for r,s in zip((high,mid,lo),ss))
                    g.setdefault(inventory.iso(flop),flop)
            groups[high+"_"+kind]=g
    return groups
def witness(flop,route,weights):
    dead=n.cards(flop)
    hands=[a+b for a,b in itertools.combinations(n.DECK,2) if dead.isdisjoint(n.cards(a+b))]
    heroes=[h for h in hands if weights[0][n.range_class(h)]>0 and hand_cell(h,flop)[0] in route["flop"]]
    villains=[h for h in hands if weights[1][n.range_class(h)]>0]
    tests=0
    for hero in heroes:
        used=dead|n.cards(hero)
        for turn in n.DECK:
            if turn in used:continue
            pub=flop+turn
            if hand_cell(hero,pub)[0] not in route["turn"]:continue
            for river in n.DECK:
                if river in used|{turn}:continue
                if tests>=25000:return dict(status="BOUNDED_STATIC_SEARCH_INCOMPLETE",river_evaluations=tests)
                tests+=1
                cell=hand_cell(hero,pub+river)[0]
                if cell not in route["river"]:continue
                villain=next((v for v in villains if n.cards(v).isdisjoint(used|{turn,river})),None)
                if villain:
                    assert len(n.cards(pub+river+hero+villain))==9
                    return dict(status="STATIC_POSITIVE_ONLY",river_evaluations=tests,witness=dict(hero_bb=hero,villain_co=villain,turn=turn,river=river,
                        cells=[hand_cell(hero,(pub+river)[:k])[0] for k in (6,8,10)],
                        river_action=route["river"][cell],preflop_weights=[float(weights[0][n.range_class(hero)]),float(weights[1][n.range_class(villain)])]))
    return dict(status="NO_STATIC_WITNESS_IN_THIS_SEARCH",river_evaluations=tests,flop_ui_hands=len(heroes))
def main(out,solver):
    h=guard(solver)
    p=solver/"postflop/py"
    assert sha((p/"pipeline.py").read_bytes())==n.PIPELINE and sha((p/"ranges.py").read_bytes())==n.RANGES and sha((solver/"inputs/pool_stats.json").read_bytes())==n.POOL
    sys.path.insert(0,str(p));import ranges
    assert ranges.SPOTS[n.SPOT]==n.PROFILE
    ws=ranges.ranges(n.SPOT,"gto")
    weights=[dict(zip(ranges.NAMES,w,strict=True)) for w in ws]
    route_raw=subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"])
    routes=json.loads(route_raw)
    for rank,(mid,pct,pot,stack,spr) in n.MODELS.items():
        r=routes[str(rank)]
        assert (r["id"],r["actor"],r["root_pot"],r["root_stack"],r["turn_pot"],r["turn_stack"],r["river_pot"],r["river_stack"])==(mid,0,550,9750,1100,9475,pot,stack)
        assert r["line"]=="x b50 c/b"+str(pct)+" c/" and abs(stack/pot/spr-1)<=.05
    groups=universe()
    keys=set().union(*(set(g) for g in groups.values()))
    hits,files,members=inventory.inventory(keys)
    # One previously unmentioned representative per stratum; all choices
    # frozen before evaluating ranges or any new strategy output.
    selected=[(s,f) for s,g in groups.items() for f in [f for k,f in g.items() if k not in hits][:1]]
    assert len(selected)<=8 and len({inventory.iso(f) for s,f in selected})==len(selected)
    rows=[]
    for s,f in selected:
        rows.append(dict(stratum=s,flop=f,can_dispatch_native=False,certifiable=False,
            ranks={str(rank):witness(f,routes[str(rank)]["routes"],weights) for rank in (92,93,94)}))
    out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="NL2_B1012_R92_R94_NEW_ROOT_STATIC_COHORT_V1",parent=h,source_solver=n.SOLVER,route_sha256=sha(route_raw),
        ranks=[92,93,94],per_hand_frequency_pct=.446055,universe=len(keys),retained_files_scanned=files,archive_members_scanned=members,
        excluded=[dict(flop=f,retained_mention=hits[k]) for g in groups.values() for k,f in g.items() if k in hits],
        selected_before_hand_evaluation=selected,rows=rows,old_native_scope=dict(rank92_negative_rows=48,rank93_negative_rows=48,rank94_extracted_rows=0),
        native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
        limitations="Bounded UI/preflop feasibility only. No GTO/NL2 strategy or action reach demonstrated. Conservative retained mention scan is not historical dispatch clearance; missing artifacts and generic jobs may remain. No repeated native or new native dispatch.")
    dump(out/"cohort.json",report)
    print(json.dumps(dict(universe=len(keys),excluded=len(hits),selected=selected,
        positive={str(rank):[r["flop"] for r in rows if r["ranks"][str(rank)]["status"]=="STATIC_POSITIVE_ONLY"] for rank in (92,93,94)},
        native_solves=0,cert_promotions=0)))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
