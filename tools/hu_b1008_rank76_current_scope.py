"""B1008: read-only current rank76 lock-scope screen; never invoke a driver."""
import argparse, ast, collections, hashlib, importlib.util, itertools, json, re, subprocess
from decimal import Decimal
from pathlib import Path
from hu_sequential_cfr_reach import accepted

REG=Path("data/nl2_hu_multiboard_status_current.json")
WEIGHTS=Path("data/nl2_hu_multiboard_prerank.json")
SOURCE=Path("tools/solve_hu_multiboard_100bb.py")
MID="ln-opfr-r_model-1phsqr4"
PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()
def load(p):
    return json.loads(p.read_bytes())
def main(a):
    assert git("hash-object",str(REG))=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object",str(WEIGHTS))=="7519db4affc935040f07d455e090ce9d3bc07138"
    assert git("hash-object",str(SOURCE))=="327b4efd07fa4bda7872ac415dece570da6c0624"
    assert git("-C",str(a.solver),"rev-parse","HEAD")==PIN
    reg=load(REG)["records"]
    w={n["model_id"]:Decimal(str(n["estimated_NL2_hand_opportunity_fraction"])) for n in load(WEIGHTS)["nodes"]}
    assert set(reg)==set(w) and len(w)==392
    counts=collections.Counter(v["label"] for v in reg.values())
    coverage=round(100*sum(w[k] for k,v in reg.items() if v["label"]=="CERT-MULTIBOARD")/sum(w.values()),6)
    high=sum(v["label"]=="APPROX" and w[k]>=Decimal(".002") for k,v in reg.items())
    assert counts=={"CERT-MULTIBOARD":159,"APPROX":233} and coverage==Decimal("84.833533") and high==29
    assert (reg[MID]["frequency_rank"],reg[MID]["label"],reg[MID]["solver_profile"])==(76,"APPROX","SB_BB")
    assert reg[MID]["assumed_model_node_spr"]==7.833
    hist=load(a.historical)
    assert hist["schema"]=="NL2_R76_B705_ORIGINAL_SIZE_GATE_DIAGNOSIS_V1" and hist["zero_locked_river_nodes"]==112
    assert len(hist["paired_turns"])==7 and hist["new_solves"]==hist["certification_changes"]==0
    # Execute only the two real current trainer function definitions, not its CLI
    # or the CFR driver; SB_BB is not an assumed ISO/LMP spot.
    parsed=ast.parse(SOURCE.read_text())
    names={"marginal_pattern","make_fallbacks"}
    defs=[x for x in parsed.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in defs}==names
    ns={"RULES":{"ISO_BTN_CO":None,"LMP_CO_BB":None}}
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(SOURCE),"exec"),ns)
    lockfile=a.solver/"postflop/py/locks.py"
    spec=importlib.util.spec_from_file_location("pinned_locks",lockfile)
    lk=importlib.util.module_from_spec(spec);spec.loader.exec_module(lk)
    pool=load(a.solver/"inputs/pool_stats.json")["NL2"]
    def orig(spot,ver,flop):
        assert (spot,ver)==("SB_BB","exp_oop")
        # Exact pinned pipeline.lock_list mapping: SB is OOP PFR, villain IP caller.
        L=lk.build("SRP","oop",False,flop)
        return lk.driver_locks(L),L
    deck=[r+s for r in "23456789TJQKA" for s in "cdhs"]
    representatives={}
    for cards in itertools.combinations(deck,3):
        flop="".join(cards); representatives.setdefault(lk.tex(flop),flop)
    rows=[]
    line="x x/x"
    for texture,flop in sorted(representatives.items()):
        rules,meta=ns["make_fallbacks"]("SB_BB","exp_oop",pool,orig,flop,True)
        assert len(rules)==len(meta)
        hits=[(r,m) for r,m in zip(rules,meta) if re.search(r["pat"],line)]
        assert len(hits)==1
        r,m=hits[0]
        assert r=={"pat":".*/x$","bet":.45,"sizes":[[33,.35],[50,.35],[75,.2],[100,.1]]}
        assert m["n"]==m["observed_source_n"]==0 and m["size_source"]=="ASSUMED"
        # Pure policy unit test only: not measured hand frequencies or native source.
        acts=["x","b33","b50","b75","b100"]
        probs=[1-r["bet"]]+[r["bet"]*s for _,s in r["sizes"]]
        test={"player":1,"acts":acts,"w":[[],[1.]],"strat":probs}
        assert not accepted(test,[[],["AsKd"]],"b50")
        rows.append({"texture":texture,"representative":flop,"matched_rule":r,"source":m["src"],"n":m["n"]})
    out={"schema":"B1008_R76_CURRENT_LOCK_SCOPE_V1","rank":76,"registry":dict(counts),"coverage_pct":str(coverage),"high_approx":high,
         "historical_paired_turns":7,"historical_zero_locked_river_nodes":112,
         "distinct_texture_classes":len(rows),"rows":rows,"current_four_size_fallback_has_measured_exact_history":False,
         "conclusion":"Unchanged strict b50 reach blocker under the actual current street-specific dispatch and this four-size fallback; no board change alone resolves it. Not proof of actual pool behavior or all possible trees.",
         "native_solves":0,"cert_promotions":0,"formal_lock_additions":0,"formal_nonpolarized_additions":0}
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--solver",type=Path,required=True)
    p.add_argument("--historical",type=Path,required=True)
    main(p.parse_args())
