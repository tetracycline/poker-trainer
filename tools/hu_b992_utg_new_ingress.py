"""B993: repair B992 terminal-cell gate, bounded new UTG/CO ingress screen.
No native execution, no registry edit, no assumption of global history clearance.
"""
import itertools,json,os,subprocess,sys
from pathlib import Path
from hu_b975_rank109_positive_ingress import git,cls,DECK,orbit
from hu_b898_rank29_static_cohort import inventory,iso
from hu_b568_caller_rivers import hand_cell
from hu_b467_river_source_gate import compact,sha
from hu_b538_utg_check_calls import RANGE_SHA
from hu_b483_locked_medium import PIPELINE,RANGES,POOL
from hu_b895_archive_r158 import coverage
from solve_hu_missing_branches import EXTRA_SPOTS

RANKS="23456789TJQKA"
PARENT="a49b36f708cee5f0f6a61a25652ac7e291136ec3"
SOLVER="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
BRANCH="fix/nl2-hu-lines-audit-20261118"
SIZES={157:975,158:433}
MODELS={157:"ln-opfr-r_model-1puypid",158:"ln-opfr-r_model-tl6ij8"}
REG=Path("data/nl2_hu_multiboard_status_current.json")
def cards(s):return {s[i:i+2] for i in range(0,len(s),2)}
def dump(p,obj):p.write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+"\n")

def cohort():
    # Freeze before classification or strategy results; canonical suit orbits.
    groups={}
    for high in "AKQJ":
        g={}
        for lo,mid in itertools.combinations(RANKS[:RANKS.index(high)],2):
            for suits in ("cdh","cch","chc","hcc"):
                f="".join(r+s for r,s in zip((high,mid,lo),suits))
                g.setdefault(iso(f),f)
        groups[high]=g
    keys=set().union(*(set(g) for g in groups.values()))
    hits,nfiles,nmembers=inventory(keys)
    selected=[f for g in groups.values() for f in [f for k,f in g.items() if k not in hits][:2]]
    assert len(selected)<=8 and len({orbit(f) for f in selected})==len(selected)
    return selected,dict(universe=len(keys),files=nfiles,archive_members=nmembers,excluded=len(hits),
                         selected_before_evaluation=selected,
                         retained_mentions=[dict(flop=f,source=hits[k]) for g in groups.values() for k,f in g.items() if k in hits])

def terminal_gate(route):
    """Never let an empty check subset abort later ranks or invent a check."""
    fc={x["cell"] for x in route["flopIngress"]}
    tc={x["cell"] for x in route["turnIngress"]}
    if not fc or not tc:
        raise ValueError("missing rendered predecessor cells: rank "+str(route["rank"]))
    terminal={}
    for row in route["river"]:
        cell,action=row["cell"],row["action"]
        if cell in terminal and terminal[cell]!=action:
            raise ValueError("conflicting rendered terminal actions: "+cell)
        terminal[cell]=action
    if not terminal:
        raise ValueError("empty rendered river model: rank "+str(route["rank"]))
    checks={c:a for c,a in terminal.items() if a=="過"}
    # Keep the B992 check-only target when it exists. If the renderer has
    # no check, separately screen explicit supported bet labels, not a
    # fabricated check or an unspecified action. Unknown labels stay blocked.
    bet_labels={"下注 ⅓","下注 ½","下注 ¾","下注 1","下注 1¼","下注 1½","下注 2","下注 ¼","下注 ⅔"}
    bets={c:a for c,a in terminal.items() if a in bet_labels}
    selected=checks or bets
    scope=("RENDERED_CHECK" if checks else
           "RENDERED_BET_ALTERNATIVE_NO_CHECK" if bets else
           "BLOCKED_NO_SUPPORTED_TERMINAL_LABEL")
    return fc,tc,selected,dict(scope=scope,rendered_terminal_cells=terminal,
                               selected_terminal_cells=selected,rendered_check_cells=len(checks))

def self_test():
    r=dict(rank=157,flopIngress=[dict(cell="A_high:0")],
           turnIngress=[dict(cell="A_high:0")],
           river=[dict(cell="A_high:0",action="下注 ½")])
    fc,tc,rc,gate=terminal_gate(r)
    assert fc==tc=={"A_high:0"} and rc=={"A_high:0":"下注 ½"}
    assert gate["scope"]=="RENDERED_BET_ALTERNATIVE_NO_CHECK"
    assert gate["rendered_check_cells"]==0
    r["river"].append(dict(cell="A_high:1",action="過"))
    _,_,rc,gate=terminal_gate(r)
    assert rc=={"A_high:1":"過"} and gate["scope"]=="RENDERED_CHECK"
    r["river"]=[dict(cell="A_high:0",action="unknown")]
    _,_,rc,gate=terminal_gate(r)
    assert not rc and gate["scope"]=="BLOCKED_NO_SUPPORTED_TERMINAL_LABEL"
    for bad in (dict(r,flopIngress=[]),dict(r,turnIngress=[]),dict(r,river=[]),
                dict(r,river=[dict(cell="A_high:0",action="過"),
                              dict(cell="A_high:0",action="下注 ½")])):
        try: terminal_gate(bad)
        except ValueError: pass
        else: raise AssertionError("malformed route accepted")
    print("PASS B993 terminal gate regression (synthetic input only)")

def first_witness(f,route,weights):
    dead=cards(f)
    combos=list(itertools.combinations([c for c in DECK if c not in dead],2))
    fc,tc,rc,gate=terminal_gate(route)
    if not rc:
        return dict(status=gate["scope"],terminal_gate=gate,can_dispatch_native=False)
    def supported(h,seat):return all(weights[mode][seat][cls(h)]>=.005 for mode in weights)
    heroes=[h for h in combos if supported(h,0) and hand_cell("".join(h),f)[0] in fc]
    opponents=[v for v in combos if supported(v,1)]
    # Four fixed card ranks, with deterministic first legal suit. No native outcomes.
    turns=[next(c for c in DECK if c[0]==r and c not in dead) for r in "259J"]
    counts=[]
    for t in turns:
        board=f+t
        hs=[h for h in heroes if t not in h and hand_cell("".join(h),board)[0] in tc]
        counts.append(dict(turn=t,eligible_hero_combos=len(hs)))
        for h in hs:
            for river in DECK:
                if river in cards(board) or river in h:continue
                river_cell=hand_cell("".join(h),board+river)[0]
                if river_cell not in rc:continue
                used=cards(board+river)|set(h)
                v=next((v for v in opponents if used.isdisjoint(v)),None)
                if v is None:continue
                assert len(used|set(v))==9
                return dict(status="STATIC_POSITIVE_NOT_NATIVE_REACH",fixed_turns=turns,screened_turns=counts,
                            flop_eligible_hero_combos=len(heroes),turn=t,river=river,
                            hero=list(h),opponent=list(v),terminal_gate=gate,
                            target_river_action=rc[river_cell],
                            cells=[hand_cell("".join(h),b)[0] for b in (f,board,board+river)],
                            source_class_weights={mode:[weights[mode][0][cls(h)],weights[mode][1][cls(v)]] for mode in weights},
                            can_dispatch_native=False)
    return dict(status="NO_STATIC_WITNESS_IN_FIXED_TURNS",fixed_turns=turns,screened_turns=counts,
                flop_eligible_hero_combos=len(heroes),terminal_gate=gate,can_dispatch_native=False)

def main(solver,out):
    assert os.environ["GITHUB_REPOSITORY"]=="tetracycline/poker-trainer"
    assert os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD^")==PARENT
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    assert sha((solver/"postflop/py/ranges.py").read_bytes())==RANGES
    assert sha((solver/"postflop/py/pipeline.py").read_bytes())==PIPELINE
    assert sha((solver/"inputs/pool_stats.json").read_bytes())==POOL
    before=REG.read_bytes()
    cov=coverage()
    reg=json.loads(before)["records"]
    for r,id in MODELS.items():
        assert reg[id]["frequency_rank"]==r and reg[id]["label"]=="APPROX"
        assert reg[id]["estimated_nl2_occurrence_opportunity_frac"]>=.002
    prior=json.loads(Path("data/solver_evidence/b898_boundary_receipts/b896-report.json").read_bytes())
    assert len(prior["rows"])==4 and all(not x["can_dispatch_native"] for x in prior["rows"])
    accepted=json.loads(Path("data/nl2_hu_b895_accepted_r158_witness.json").read_bytes())
    assert accepted["positive_distinct_flops"]==2 and accepted["cert_promotions"]==0
    sys.path.insert(0,str(solver/"postflop/py"))
    import ranges
    ranges.SPOTS.update(EXTRA_SPOTS)
    weights={}
    for mode in ("gto","exp_oop"):
        ws=ranges.ranges("UTG_CO",mode)
        assert sha(compact([ranges.to_str(w) for w in ws]))==RANGE_SHA[mode]
        weights[mode]=[dict(zip(ranges.NAMES,w)) for w in ws]
    routes=[r for r in json.loads(subprocess.check_output(["node","tools/hu_b881_tail_price_routes.cjs"])) if r["rank"] in MODELS]
    assert [r["rank"] for r in routes]==[157,158]
    for r in routes:
        rank=r["rank"]; paid=SIZES[rank]
        assert r["id"]==MODELS[rank] and r["profile"]=="UTG_CO"
        assert (r["root"]["pot"],r["root"]["stack"])==(6.5,97.5)
        assert (r["turn_facts"]["pot"],r["turn_facts"]["stack"])==(13,94.25)
        assert (r["pot"],r["stack"])==((1300+2*paid)/100,(9425-paid)/100)
        assert r["flopIngressStatus"]=="RENDERED_PRIMARY_LINKS"
        assert all(x["action"]=="跟" for x in r["flopIngress"])
        assert all(x["action"]==("下注 ¾" if rank==157 else "下注 ⅓") for x in r["turnIngress"])
    route_gates=[dict(rank=r["rank"],**terminal_gate(r)[3]) for r in routes]
    selected,inventory_report=cohort()
    # No root job is dispatched from this screen; a positive result is only
    # an admissible hypothesis for separate historical and native-source gates.
    rows=[]
    for r in routes:
        for f in selected:
            rows.append(dict(rank=r["rank"],model=r["id"],flop=f,
                             target_turn_paid_cents=SIZES[r["rank"]],**first_witness(f,r,weights)))
    out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="B993_UTG_NEW_SOURCE_BLIND_INGRESS_V2",coverage=cov,source_parent=PARENT,route_gates=route_gates,
                solver=SOLVER,inventory=inventory_report,rows=rows,prior_rank158_distinct_positive_flops=2,
                native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
                limitations=["Retained literal card mentions are conservative exclusions, not native job identities.",
                             "Untracked or expired historical artifacts are not cleared.",
                             "Range support and rendered cells do not prove any solved postflop action or pair reach.",
                             "Fixed cohort and four fixed turns do not exhaust either rank or all higher-frequency ranks.",
                             "Non-check alternatives retain their actual rendered bet label; no solved action, size or policy reach is implied."])
    dump(out/"report.json",result)
    assert REG.read_bytes()==before
    print(json.dumps(dict(coverage=cov,selected=selected,rows=rows),ensure_ascii=False))
if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]: self_test()
    else: main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
