"""B1015: rank104-107 bounded source-blind BTN_BB static cohort, no native solver."""
import itertools,json,os,sys,subprocess
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b1000_frequency_priority_audit import main as priority
import hu_b898_rank29_static_cohort as inventory
from hu_b711_bb_lead_rivers import DECK,cards,range_class,SOLVER,PIPELINE,RANGES,POOL
from hu_b568_caller_rivers import hand_cell

PARENT="ad6cf7adae4f37694934954725be41cec0d65263"
REG="data/nl2_hu_multiboard_status_current.json"
INV="data/solver_evidence/b1014_rank92_94_negative/next-r104-r107-inventory.json"
NEG="data/solver_evidence/partial/b852_b851_rank106_zero_gate.json"
FILES={"tools/hu_b1015_rank104_107_cohort.py","tools/hu_b1015_rank107_routes.cjs",
       ".github/workflows/nl2-hu-b1015-rank104-107-cohort.yml","docs/NL2_HU_B1015_R104_R107_STATIC_COHORT.md"}
PINS={REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
      INV:"5b7b622bec482b91084a1493765299c416319dcf",NEG:"d38dae4669f8a20ad46b93b5e0a3026cf56ecef5",
      "tools/hu_b713_btn_lead_routes.cjs":"c74c7ec997694924fd5d67ba47aa799b52113023",
      "tools/hu_b851_rank106_routes.cjs":"62aeb80e10de7b39585d9fe528137aeb3db135c7",
      "tools/hu_b898_rank29_static_cohort.py":"d22683714a5ab34eb7c672f88b7dbc5624f07e3a"}
MODELS={104:("ln-ipfr-r_model-1k916pi","b50 c/x b75 c/x",2750,8650,3.045),
        105:("ln-ipfr-r_model-1v72njh","b50 c/x b50 c/x",2200,8925,3.932),
        106:("ln-ipfr-r_model-5ce65m","b33 c/x b75 c/x",2286,8882,3.875),
        107:("ln-ipfr-r_model-ujl14x","b33 c/x b50 c/x",1828,9111,4.968)}
def read(p):return json.loads(Path(p).read_bytes())
def guard(solver):
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,d in PINS.items():assert git("hash-object",f)==d,f
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    assert not git("-C",str(solver),"status","--porcelain")
    assert not git("status","--porcelain","--untracked-files=no")
    assert set(git("status","--porcelain","--untracked-files=normal").splitlines())<={"?? pinned-solver/"}
    priority()
    rows=read("data/nl2_hu_b1000_233_approx_frequency_priority.json")["rows"]
    assert [r["rank"] for r in rows[9:13]]==list(MODELS)
    old=read(INV)
    assert old["rows"]==rows[9:13] and not old["native_dispatch_allowed"]
    reg=read(REG)["records"]
    for row in old["rows"]:
        r=reg[row["model_id"]]
        assert r["label"]=="APPROX" and r["proven_exact_board_count"]==0 and row["estimated_per_hand_frequency_pct"]==.383122
        assert r==old["registry"][row["model_id"]]
    neg=read(NEG)
    assert len(neg["observations"])==2 and all(x["prior_pair_count"]==0 for x in neg["observations"])
    return h

def universe():
    # Freeze one per predeclared stratum, with paired and mono included for
    # rank104's very narrow UI route; no solver output consulted.
    groups={k:{} for k in ("paired_low","paired_high","mono_low","mono_high","rainbow_low","rainbow_high","two_tone_low","two_tone_high")}
    ranks="23456789TJQKA"
    def add(f,kind):
        k=kind+("_low" if max(ranks.index(r) for r in f[::2])<=7 else "_high")
        groups[k].setdefault(inventory.iso(f),f)
    for p in ranks:
        for k in ranks:
            if k!=p:
                for s in "ch":add(p+"c"+p+"d"+k+s,"paired")
    for lo,mid,hi in itertools.combinations(ranks,3):
        for kind,patterns in (("mono",("ccc",)),("rainbow",("cdh",)),("two_tone",("cch","chc","hcc"))):
            for ss in patterns:add("".join(r+s for r,s in zip((hi,mid,lo),ss)),kind)
    assert all(None not in g for g in groups.values())
    return groups

def witness(flop,route,weights):
    dead=cards(flop)
    hs=[a+b for a,b in itertools.combinations(DECK,2) if dead.isdisjoint(cards(a+b))]
    heroes=[h for h in hs if weights[1][range_class(h)]>0 and hand_cell(h,flop)[0] in route["flop"]]
    villains=[h for h in hs if weights[0][range_class(h)]>0]
    tests=0
    for h in heroes:
        used=dead|cards(h)
        for t in DECK:
            if t in used:continue
            pub=flop+t
            if hand_cell(h,pub)[0] not in route["turn"]:continue
            for r in DECK:
                if r in used|{t}:continue
                if tests>=25000:return dict(status="BOUNDED_STATIC_SEARCH_INCOMPLETE",river_evaluations=tests)
                tests+=1
                cell=hand_cell(h,pub+r)[0]
                if cell not in route["river"]:continue
                v=next((v for v in villains if cards(v).isdisjoint(used|{t,r})),None)
                if v:
                    assert len(cards(pub+r+h+v))==9
                    return dict(status="STATIC_POSITIVE_ONLY",river_evaluations=tests,
                        witness=dict(hero_btn=h,villain_bb=v,turn=t,river=r,
                        cells=[hand_cell(h,(pub+r)[:n])[0] for n in (6,8,10)],
                        river_action=route["river"][cell],preflop_weights=[float(weights[1][range_class(h)]),float(weights[0][range_class(v)])]))
    return dict(status="NO_STATIC_WITNESS_IN_THIS_SEARCH",river_evaluations=tests,flop_ui_hands=len(heroes))

def main(out,solver):
    head=guard(solver)
    p=solver/"postflop/py"
    assert (sha((p/"pipeline.py").read_bytes()),sha((p/"ranges.py").read_bytes()),sha((solver/"inputs/pool_stats.json").read_bytes()))==(PIPELINE,RANGES,POOL)
    sys.path.insert(0,str(p));import ranges
    assert ranges.SPOTS["BTN_BB"]["oop"]=="BB" and ranges.SPOTS["BTN_BB"]["ip"]=="BTN"
    weights=[dict(zip(ranges.NAMES,w,strict=True)) for w in ranges.ranges("BTN_BB","gto")]
    raw={k:subprocess.check_output(["node",f]) for k,f in [(104,"tools/hu_b713_btn_lead_routes.cjs"),(106,"tools/hu_b851_rank106_routes.cjs"),(107,"tools/hu_b1015_rank107_routes.cjs")]}
    routes=json.loads(raw[104]);routes.update({str(k):json.loads(raw[k]) for k in (106,107)})
    for rank,(mid,line,pot,stack,spr) in MODELS.items():
        r=routes[str(rank)]
        assert (r["id"],r["spot"],r["actor"],r["line"],r["spr"])==(mid,"BTN_BB",1,line,spr)
        assert (r.get("river_pot",r.get("pot")),r.get("river_stack",r.get("stack")))==(pot,stack)
        assert abs(stack/pot/spr-1)<=.05
    groups=universe();keys=set().union(*(set(g) for g in groups.values()))
    hits,files,members=inventory.inventory(keys)
    known=["6s5h4d","7s5h3d","QsJh4d"]
    assert all(inventory.iso(f) in hits for f in known)
    selected=[(s,f) for s,g in groups.items() for f in [f for k,f in g.items() if k not in hits][:1]]
    assert len(selected)<=8 and len({inventory.iso(f) for s,f in selected})==len(selected)
    rows=[dict(stratum=s,flop=f,can_dispatch_native=False,certifiable=False,
             ranks={str(k):witness(f,routes[str(k)]["routes"],weights) for k in MODELS}) for s,f in selected]
    report=dict(schema="NL2_B1015_R104_R107_STATIC_NEW_ROOT_COHORT_V1",parent=head,source_solver=SOLVER,
      route_sha256={str(k):sha(v) for k,v in raw.items()},routes=routes,ranks=list(MODELS),per_hand_frequency_pct=.383122,
      universe=len(keys),retained_files_scanned=files,archive_members_scanned=members,
      excluded=[dict(flop=f,retained_mention=hits[k]) for g in groups.values() for k,f in g.items() if k in hits],
      selected_before_hand_evaluation=selected,rows=rows,known_originals_excluded=known,
      native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
      limitations="UI and assumed preflop feasibility only. No GTO/NL2 action reach; no native dispatch clearance. Historical artifact gaps may remain.")
    out.mkdir(parents=True,exist_ok=False)
    (out/"cohort.json").write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(dict(universe=len(keys),excluded=len(hits),selected=selected,
       positive={str(k):[r["flop"] for r in rows if r["ranks"][str(k)]["status"]=="STATIC_POSITIVE_ONLY"] for k in MODELS},native_solves=0,cert_promotions=0)))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
