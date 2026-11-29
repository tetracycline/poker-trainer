#!/usr/bin/env python3
"""B959: exercise real pinned source-specific rules and serialized job construction.
No Rust driver execution, no new poker strategy, no registry write.
"""
import itertools, json, re, sys
from collections import Counter
from pathlib import Path
from hu_b957_lock_preflight import PIN, POOL, classify, expected, git, sha
from hu_b958_dispatch_guard import validate_dispatch_locks
from hu_b895_archive_r158 import coverage
from solve_hu_multiboard_100bb import make_fallbacks, EXTRA_SPOTS

# Actual non-assumed profiles used by the frozen high-frequency research.
# Public card fixtures cover different textures, not a claim of new solves.
PROFILES=("SB_BB","CO3_BTN","BTN_BB","CO_BB","BB3_BTN","SB3_BTN","UTG_CO")
FLOPS=("Ad6h6s","Td8d6d","7s5h3d","KsQh4d","Js9h5d","As9h2d")
CLOSED=("x x","b33 c","x b33 c","b50 c","x b50 c","b75 c","x b75 c")
TOKENS=("b33","b50","b75","b100","r")

def response_prefixes(hero,token):
    # Actor is next player after legal check/bet/raise token sequence.
    # Villain IP responds to OOP bet or IP bet raised by OOP.
    if token=="r":
        return ("x b50 r" if hero==0 else "b50 r",)
    return (token if hero==0 else "x "+token,)

def main(solver,out):
    assert git("-C",str(solver),"rev-parse","HEAD")==PIN
    raw=(solver/"inputs/pool_stats.json").read_bytes()
    assert sha(raw)==POOL
    pool=json.loads(raw)["NL2"]
    sys.path.insert(0,str(solver/"postflop/py"))
    import pipeline, job, ranges
    for name, profile in EXTRA_SPOTS.items():
        for node,action in profile["oopc"]+profile["ipc"]:
            assert action in ranges.ACTS[node]
        ranges.SPOTS[name]=pipeline.SPOTS[name]=profile
    rows=[]
    total=Counter()
    for spot,ver,flop in itertools.product(PROFILES,("exp_oop","exp_ip"),FLOPS):
        hero=int(ver=="exp_ip")
        base,base_meta=pipeline.lock_list(spot,ver,flop)
        assert len(base)==len(base_meta)>0
        rules,meta=make_fallbacks(spot,ver,pool,pipeline.lock_list,flop,True)
        assert rules[:len(base)]==base and meta[:len(base)]==base_meta
        assert len(validate_dispatch_locks(meta,rules,pool,assumed=False))==15
        # Real pinned job builder, not B958's stub; construct but never dispatch.
        j=job.make_job(spot,ver,flop,"not-executed.json",locks=rules,extract=[])
        assert json.loads(json.dumps(j))["locks"]==rules and j["hero"]==hero
        assert (j["pot"],j["stack"])==tuple(round(ranges.SPOTS[spot][x]*100) for x in ("pot","stack"))
        assert j["oop"] and j["ip"]
        counts=Counter()
        for street in (1,2,3):
            for pre in itertools.product(CLOSED,repeat=street-1):
                for token in TOKENS:
                    for tail in response_prefixes(hero,token):
                        line="/".join((*pre,tail))
                        matches=[i for i,r in enumerate(rules) if re.search(r["pat"],line)]
                        assert matches,(spot,ver,line)
                        first=matches[0]
                        ident=classify(meta[first])
                        if first<len(base):
                            # Preserve original history-conditioned precedence;
                            # these rows are not generic street marginal locks.
                            assert ident is None and base_meta[first].get("n",0)>=500
                            counts["source_specific_override"]+=1
                        else:
                            assert ident==(street,token),(spot,ver,line,ident,first)
                            want=expected(pool,street,token)
                            assert abs(rules[first]["fold"]-want["fold"])<1e-12
                            assert abs(rules[first]["raise"]-want["raise_rate"])<1e-12
                            counts["correct_street_marginal"]+=1
        # Reject the actual legacy generic patterns, not a stub, and a corrupt rate.
        old,oldmeta=make_fallbacks(spot,ver,pool,pipeline.lock_list,flop,False)
        for badrules,badmeta in ((old,oldmeta),([dict(r) for r in rules],meta)):
            if badrules is not old:
                i=next(i for i,r in enumerate(meta) if classify(r)==(2,"b33"))
                badrules[i]["fold"]+=.01
            try:
                validate_dispatch_locks(badmeta,badrules,pool,assumed=False)
            except (AssertionError,ValueError):
                counts["negative_configuration_rejected"]+=1
            else:
                raise AssertionError("invalid configuration passed")
        rows.append(dict(spot=spot,version=ver,flop=flop,base_rules=len(base),**counts))
        total.update(counts)
    report=dict(coverage=coverage(),cases=len(rows),totals=dict(total),rows=rows,
        native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
        scope="Python regex on representative completed histories with actual pinned original base rules and actual job serialization; not a Rust traversal, convergence result, full history enumeration or proof for custom entrypoints.")
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="rows"},ensure_ascii=False))

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
