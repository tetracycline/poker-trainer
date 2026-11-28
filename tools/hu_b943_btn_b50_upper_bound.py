"""B943: screen previously untested fixed-turn categories for rank104/105 from saved b50 roots.
No native solves; upper bounds are never certificate or dispatch clearance."""
import json,os,subprocess,sys
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
import hu_b906_btn_original_gate as old
import hu_b847_btn_heldout_turn as prior
from hu_b910_b33_root_screen import witness
from hu_checked_gto_boundary import load_original
from hu_b470_rank73_new_rivers import audit_patterns
from hu_sequential_cfr_reach import accepted
from hu_b580_rank27_rivers import suit_isomorphism_class

BASE="196a7c336e102521027eb9cdd4084545f199eee1"
ARCHIVE=Path("data/solver_evidence/b942_b941_negative_archive/receipts.json")
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"]
    p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    archive=json.loads(ARCHIVE.read_bytes())
    assert len(archive["rows"])==4 and all(r["byte_identical_readonly_replay"] and r["negative_stage"]=="ZERO_GTO_RENDERED_ACTION_WITNESSES" for r in archive["rows"])
    assert archive["formal_cert_promotions"]==0
    return h
def masks(root,flop,route):
    f,={n["board"] for n in root["nodes"] if n["line"]==""}
    assert prior.cards(f)==prior.cards(flop) and (root["pot"],root["stack"])==(550,9750)
    a,=[n for n in root["nodes"] if (n["line"],n["board"],n["player"])==("",f,0)]
    b,=[n for n in root["nodes"] if (n["line"],n["board"],n["player"])==("b50",f,1)]
    assert (a["pot"],a["bets"],b["pot"],b["bets"])==(550,[0,0],825,[275,0])
    assert "b50" in a["acts"] and "c" in b["acts"]
    live=[accepted(a,root["hands"],"b50"),accepted(b,root["hands"],"c")]
    live=[{h for h in v if prior.cards(f).isdisjoint(h)} for v in live]
    live[1]={h for h in live[1] if prior.hand_cell("".join(h),f)[0] in route["routes"]["flop"]}
    return live,sorted(n["board"][-2:] for n in root["nodes"] if n["line"]=="b50 c/" and len(n["board"])==8)
def main(out,solver,flop):
    head=guard();cov=coverage();out.mkdir(parents=True,exist_ok=False)
    assert git("-C",str(solver),"rev-parse","HEAD")==old.SOLVER
    py=solver/"postflop/py"
    assert (sha((py/"pipeline.py").read_bytes()),sha((py/"ranges.py").read_bytes()),sha((solver/"inputs/pool_stats.json").read_bytes()))==(old.PIPELINE,old.RANGES,old.POOL)
    sys.path.insert(0,str(py));import pipeline,ranges
    pool=json.loads((solver/"inputs/pool_stats.json").read_bytes())["NL2"]
    raw=subprocess.check_output(["node","tools/hu_b713_btn_lead_routes.cjs"])
    routes=json.loads(raw);assert set(routes)=={"104","105"}
    for rank,route in routes.items():
        assert (route["actor"],route["spot"],route["line"])==(1,"BTN_BB","b50 c/x b"+str(route["pct"])+" c/x")
        assert route["pct"]=={"104":75,"105":50}[rank]
        assert abs(route["river_stack"]/route["river_pot"]/route["spr"]-1)<=.05
    # B911 authentic metadata correction, not a relaxation of the historical digest.
    a,j,_=old.PINS["5h4h3s"]["gto"]
    assert (a,j)==(14792264343,137505625094)
    old.PINS["5h4h3s"]["gto"]=(a,j,"63bbcdaa03624c3c37e3e3de35bdcb6ae1c50b12116d1423c5de5d2c34f36d58")
    old.PINS["6s5h4d"]=prior.PINS
    turns,receipts=old.sources(out,flop)
    roots={};identities={}
    for mode,(aid,jid,digest) in old.PINS[flop].items():
        t=sorted(turns[mode])[0]
        orig=load_original(out,aid,dict(name="B524-R8-"+flop+"-"+mode,run=old.RUN,head=old.SOURCE,sha256=digest),"BTN_BB",flop,t,mode,pot=550,stack=9750,pipeline=pipeline,ranges=ranges,flop_line="b50 c")
        roots[mode]=orig["source"]["root"];identities[mode]=orig["identity"]
        assert orig["job"]["turn_ip"]=="50%,100%"
        if mode=="exp_ip":
            src=orig["source"]
            lock=audit_patterns(src["subgame"],orig["job"],src["manifest"],pool,1)
            assert any(v>0 for k,v in lock["driver_tree_nodes"].items() if k in lock["marginal_targets"])
            assert roots[mode]["info"]["lock_stats"]
            identities[mode]["authenticated_b50_source_lock"]=lock
    rows=[]
    for rank,route in routes.items():
        g,gb=masks(roots["gto"],flop,route)
        e,eb=masks(roots["exp_ip"],flop,route)
        both=[g[s]&e[s] for s in (0,1)]
        count=sum(set(h).isdisjoint(v) for h in both[1] for v in both[0])
        # B720/B847/B850/B906/B907 exact shared exported turns are not re-screened
        # for rank105. Rank104's b75 was absent from all those menus: only a
        # flop/category upper bound, including existing exact b50 boundaries.
        historical=set(turns["gto"])|set(turns["exp_ip"])
        if rank=="105": eligible=[t for t in prior.DECK if t not in prior.cards(flop) and t not in historical and not any(suit_isomorphism_class(flop+t)==suit_isomorphism_class(flop+u) for u in historical)]
        else: eligible=[t for t in prior.DECK if t not in prior.cards(flop)]
        possible={}
        if count:
            for t in eligible:
                w=witness(flop,t,both,route)
                if w:possible[t]=w
        rows.append(dict(rank=int(rank),flop=flop,common_flop_counts=[len(s) for s in both],common_flop_pairs=count,
            fixed_turns_examined=eligible,known_original_turns=sorted(historical),possible_turns=possible,
            exported_b50_boundaries={"gto":gb,"exp_ip":eb},
            status="FLOP_CLASS_UPPER_BOUND_POSITIVE_NEEDS_EXACT_BOUNDARY_AND_HISTORY" if possible else "NO_COMMON_FLOP_CLASS_WITNESS_IN_SCREENED_SCOPE",
            cert_eligible=False,can_dispatch_native=False))
    report=dict(head=head,flop=flop,coverage=cov,source_run=old.RUN,source_head=old.SOURCE,identities=identities,receipts=receipts,
        route_sha256=sha(raw),rows=rows,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
        scope="B50 root masks and hand-category upper bounds only; no turn weights inferred, no prior solved b50 turn repeated for rank105, no global rank exhaustion or historical dispatch clearance.")
    dump(out/"report.json",report);(out/"routes.json").write_bytes(raw)
    print(json.dumps(dict(flop=flop,coverage=cov,rows=[dict(rank=r["rank"],common_flop_pairs=r["common_flop_pairs"],fixed_turns_examined=len(r["fixed_turns_examined"]),possible_turns=len(r["possible_turns"]),status=r["status"]) for r in rows])))
    for p in out.glob("*.zip"):p.unlink()
if __name__=="__main__":
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3])
