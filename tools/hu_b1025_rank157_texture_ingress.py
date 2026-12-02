"""B1025: distinct rank157 texture-transition ingress; no native execution."""
import itertools, json, os, re, subprocess, sys
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b992_utg_new_ingress import terminal_gate, cards, cls, DECK, RANGE_SHA, EXTRA_SPOTS, RANGES, PIPELINE, POOL, compact
from hu_b568_caller_rivers import hand_cell
from hu_b536_sb_barrels import tx
from hu_b898_rank29_static_cohort import inventory, iso

PARENT="aef1608faecf8fb12c21062455a996d35e6ad865"
SOLVER="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
MID="ln-opfr-r_model-1puypid"
REG="data/nl2_hu_multiboard_status_current.json"
PINS={
 REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
 "data/nl2_hu_multiboard_prerank.json":"7519db4affc935040f07d455e090ce9d3bc07138",
 "tools/hu_b881_tail_price_routes.cjs":"2468f029cbc0f1bbc473c4f6dd44298188aebb21",
 "tools/hu_b992_utg_new_ingress.py":"d0483d57d84f924abdc8759b8ba93a8b6a3ea3d0",
 "data/nl2_hu_b994_b993_source_log_receipt.json":"9616b5cb9c06e9873298d2a09e2b649948c38f75",
 "data/solver_evidence/b898_boundary_receipts/b896-report.json":"c3a38a982c2c81001fd7149a1875b2af0ea11418",
 "data/solver_evidence/b1024_rank128_negative/classification.json":"4c2a6f190d88857b9726c002e04e8639af05f15a",
}
FILES={"tools/hu_b1025_rank157_texture_ingress.py",
 ".github/workflows/nl2-hu-b1025-rank157-texture-ingress.yml",
 "docs/NL2_HU_B1025_R157_TEXTURE_INGRESS.md"}
STRATA=("paired","mono","low","mid_high")
RIVER_BUDGET=100000

def read(p):return json.loads(Path(p).read_bytes())

def route():
    # B881's exporter requires rank158 to still be APPROX. Run exactly its
    # existing logic with the one target selection changed, not the old file.
    src=Path("tools/hu_b881_tail_price_routes.cjs").read_text()
    sel="const targets="+json.dumps([[157,"opfr",MID,"UTG_CO"]])+";"
    src,n=re.subn(r"(?m)^const targets=.*;$",lambda _:sel,src)
    assert n==1
    raw=subprocess.check_output(["node","-e",src])
    r,=json.loads(raw)
    assert (r["rank"],r["id"],r["profile"])==(157,MID,"UTG_CO")
    assert r["flopIngressStatus"]=="RENDERED_PRIMARY_LINKS" and r["flop_source"]
    assert (r["root"]["pot"],r["root"]["stack"])==(6.5,97.5)
    assert (r["turn_facts"]["pot"],r["turn_facts"]["stack"])==(13,94.25)
    assert (r["pot"],r["stack"])==(32.5,84.5)
    assert all(x["action"]=="跟" for x in r["flopIngress"])
    assert all(x["action"]=="下注 ¾" for x in r["turnIngress"])
    fc,tc,rc,gate=terminal_gate(r)
    assert gate["scope"]=="RENDERED_BET_ALTERNATIVE_NO_CHECK"
    assert rc=={"paired:0":"下注 ¾","mono:0":"下注 ¾"}
    return r,fc,tc,rc,gate,sha(raw)

def frozen_cohort(fc,tc,previous):
    # B993 used A/K/Q/J-high nonpaired nonmonotone flops and four fixed ranks.
    # Do not pick another from those strata. Filter only by rendered texture
    # transitions (not hand/range or native outcomes) before freezing.
    allowed_f={c.split(":")[0] for c in fc}
    allowed_t={c.split(":")[0] for c in tc}
    groups={s:{} for s in STRATA if s in allowed_f}
    for cs in itertools.combinations(DECK,3):
        f="".join(cs);s=tx(f)
        if s not in groups:continue
        if not any(tx(f+t) in allowed_t for t in DECK if t not in cs):continue
        groups[s].setdefault(iso(f),f)
    keys=set().union(*(set(g) for g in groups.values()))
    hits,files,members=inventory(keys) if keys else ({},0,0)
    exclude={iso(f) for f in previous}
    picked=[(s,f) for s,g in groups.items() for f in
            [f for k,f in g.items() if k not in hits and k not in exclude][:1]]
    assert len(picked)<=len(STRATA)
    assert len({iso(f) for s,f in picked})==len(picked)
    return picked,dict(universe_by_stratum={s:len(g) for s,g in groups.items()},
        allowed_flop_textures=sorted(allowed_f),allowed_turn_textures=sorted(allowed_t),
        excluded_prior_mentions=len(hits),retained_files_scanned=files,archive_members_scanned=members,
        excluded_previous_flops=sorted(previous),selected_before_hand_evaluation=picked)

def witness(f,fc,tc,rc,weights):
    dead=cards(f)
    combos=list(itertools.combinations([c for c in DECK if c not in dead],2))
    def support(h,seat):
        return all(weights[m][seat][cls(h)]>=.005 for m in weights)
    heroes=[h for h in combos if support(h,0) and hand_cell("".join(h),f)[0] in fc]
    villains=[h for h in combos if support(h,1)]
    ttypes={c.split(":")[0] for c in tc};rtypes={c.split(":")[0] for c in rc}
    turns=[t for t in DECK if t not in dead and tx(f+t) in ttypes]
    result=dict(eligible_flop_hero_combos=len(heroes),all_texture_compatible_turns=turns,
        tested_turns=[],river_classifier_evaluations=0,can_dispatch_native=False,certifiable=False)
    for t in turns:
        board=f+t
        hs=[h for h in heroes if t not in h and hand_cell("".join(h),board)[0] in tc]
        row=dict(turn=t,eligible_hero_combos=len(hs));result["tested_turns"].append(row)
        rivers=[r for r in DECK if r not in cards(board) and tx(board+r) in rtypes]
        for h in hs:
            for r in rivers:
                if r in h:continue
                if result["river_classifier_evaluations"]>=RIVER_BUDGET:
                    return dict(result,status="BUDGET_LIMIT_NOT_NEGATIVE")
                result["river_classifier_evaluations"]+=1
                cell=hand_cell("".join(h),board+r)[0]
                if cell not in rc:continue
                used=cards(board+r)|set(h)
                v=next((v for v in villains if used.isdisjoint(v)),None)
                if v is None:continue
                assert len(used|set(v))==9
                return dict(result,status="STATIC_POSITIVE_NOT_NATIVE_REACH",
                    witness=dict(flop=f,turn=t,river=r,hero=list(h),opponent=list(v),
                    cells=[hand_cell("".join(h),b)[0] for b in (f,board,board+r)],
                    terminal_action=rc[cell],source_class_weights={m:[weights[m][0][cls(h)],weights[m][1][cls(v)]] for m in weights}))
    return dict(result,status="NO_STATIC_WITNESS_FOR_THIS_FLOP_ALL_TEXTURE_COMPATIBLE_TURNS")

def main(out,solver):
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,d in PINS.items():assert git("hash-object",f)==d,f
    priority()
    reg=read(REG)["records"][MID]
    assert (reg["frequency_rank"],reg["label"],reg["solver_profile"])==(157,"APPROX","UTG_CO")
    assert reg["estimated_nl2_occurrence_opportunity_frac"]==.0020270453
    old=read("data/nl2_hu_b994_b993_source_log_receipt.json")["source_log"]
    oldrows=[x for x in old["rows"] if x["rank"]==157]
    assert len(oldrows)==8 and all(x["status"]=="NO_STATIC_WITNESS_IN_FIXED_TURNS" for x in oldrows)
    b896=read("data/solver_evidence/b898_boundary_receipts/b896-report.json")
    assert all(x["rendered_eligible_hero_combos"]==0 for x in b896["rows"] if x["rank"]==157)
    prior=set(old["selected"])|{x["flop"] for x in b896["rows"]}
    r,fc,tc,rc,gate,digest=route()
    assert abs((84.5/32.5)/reg["assumed_model_node_spr"]-1)<=.05
    selected,selection=frozen_cohort(fc,tc,prior)
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    assert not git("-C",str(solver),"status","--porcelain")
    py=solver/"postflop/py"
    assert (sha((py/"pipeline.py").read_bytes()),sha((py/"ranges.py").read_bytes()),sha((solver/"inputs/pool_stats.json").read_bytes()))==(PIPELINE,RANGES,POOL)
    sys.path.insert(0,str(py))
    import ranges
    ranges.SPOTS.update(EXTRA_SPOTS)
    weights={}
    for mode in ("gto","exp_oop"):
        w=ranges.ranges("UTG_CO",mode)
        assert sha(compact([ranges.to_str(x) for x in w]))==RANGE_SHA[mode]
        weights[mode]=[dict(zip(ranges.NAMES,x,strict=True)) for x in w]
    rows=[dict(stratum=s,flop=f,**witness(f,fc,tc,rc,weights)) for s,f in selected]
    report=dict(schema="NL2_B1025_R157_DISTINCT_TEXTURE_INGRESS_V1",rank=157,model=MID,head=h,
      per_hand_frequency_pct=.202705,route=r,route_sha256=digest,terminal_gate=gate,
      selection=selection,rows=rows,solver=SOLVER,actor=0,flop_line="x b50 c",
      turn_paid_cents=975,river_pot_cents=3250,river_stack_cents=8450,
      native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
      can_dispatch_native=False,scope="Distinct B993-untested rendered flop strata, at most one new orbit each; all compatible turns per selected flop until witness or explicit budget. No strategy reach, no global historical clearance or exhaustive rank negative. No native retry.")
    out.mkdir(parents=True,exist_ok=False)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(rank=157,selection=selection,rows=rows,native_solves=0,cert_promotions=0),ensure_ascii=False))
    assert git("hash-object",REG)==PINS[REG]

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
