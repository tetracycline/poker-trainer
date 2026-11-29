"""B954 independent rank154 original low-board boundary inventory. No solver or ref writes."""
import io,json,os,re,subprocess,sys,zipfile
from pathlib import Path
from collections import defaultdict
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b908_source_review import canonical
from hu_b568_caller_rivers import hand_cell
from hu_b676_checked_rivers import DECK,public_cards
from hu_sequential_cfr_reach import accepted,cardkey
from hu_trainer_route_gate import compatible,missing_visible_rows,street_texture
from hu_b483_locked_medium import PIPELINE,RANGES,POOL

PARENT="4571e6c28c98f882f9e1abaef6e31d172c70d1a4"
MODEL="ln-ipfr-r_model-1ovsfhk"
LINE="x x/x b75 c/x"
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

def low_flop(f):
    return isinstance(f,str) and len(f)==6 and len(public_cards(f))==3 and all(c in DECK for c in public_cards(f)) and street_texture(f)=="low"

def arrive(root):
    fn={n["line"]:n for n in root["nodes"] if len(n["board"])==6}
    assert (fn[""]["player"],fn["x"]["player"])==(0,1)
    prior=[accepted(fn[""],root["hands"],"x"),accepted(fn["x"],root["hands"],"x")]
    found={};missing=[]
    for n in root["nodes"]:
        board=n["board"]
        if len(board)!=8 or n["line"]!="x x/" or street_texture(board)!="low":continue
        assert (n["pot"],n["bets"],n["player"])==(550,[0,0],0)
        if n.get("wr") is None:missing.append(board);continue
        assert len(n["wr"])==2 and len(public_cards(board))==4
        pair=[]
        for i in (0,1):
            assert len(n["wr"][i])==len(root["hands"][i])
            p={cardkey(h) for h,w in zip(root["hands"][i],n["wr"][i],strict=True) if w>1e-4}
            assert all(public_cards(board).isdisjoint(h) for h in p)
            pair.append(p&prior[i])
        # Only the existing rendered low:2 IP hand class, with the same physical cards.
        pair[1]={h for h in pair[1] if hand_cell("".join(h),board)[0]=="low:2"}
        found[board]=(pair,sha(json.dumps(n["wr"],separators=(",",":")).encode()))
    return found,missing

def main(out):
    h=guard();cov=coverage()
    prio=read("data/nl2_hu_b838_234_approx_frequency_priority.json")["rows"]
    assert [r["rank"] for r in prio if r["passes_min_0_2_pct_frequency"]][-3:]==[154,157,158]
    rank,=[r for r in prio if r["rank"]==154]
    assert (rank["model_id"],rank["solver_profile"],rank["estimated_per_hand_frequency_pct"])==(MODEL,"BTN_BB",0.206221)
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    assert (reg[MODEL]["label"],reg[MODEL]["frequency_rank"])==("APPROX",154)
    route,=[r for r in read("data/nl2_hu_b874_tail_rendered_routes.json") if r["rank"]==154]
    assert (route["root"]["pot"],route["root"]["stack"],route["pot"],route["stack"])==(5.5,97.5,13.75,93.375)
    assert route["turnIngress"]==[{"cell":"low:2","action":"下注 ¾"}] and route["river"]==[{"cell":"low:2","action":"過"}]
    assert route["flopIngressStatus"]=="NO_DIRECT_FLOP_PRIMARY_LINK_FOUND"
    ct=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][MODEL]
    old,=[r for r in read("data/nl2_hu_b874_tail_index_inventory.json")["models"] if r["rank"]==154]
    assert old["exact_actor_line_index_entries"]==49 and old["indexed_candidates_needing_raw_dual_replay"]==0
    assert all("NODE_PRICE_MISMATCH" in s["reasons"] for s in old["sources"])
    roots=defaultdict(dict);all_jobs=[];errors=[];blocked=[];scanned=0
    def inspect(raw,path,depth=0):
        nonlocal scanned
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            scanned+=1
            names=z.namelist();files=set(names)
            for n in names:
                if n.endswith(".zip"):
                    if depth>=3:raise ValueError("nested archive exceeds depth limit")
                    inspect(z.read(n),path+"!"+n,depth+1)
                if not n.endswith("job.json"):continue
                jb=z.read(n);j=json.loads(jb)
                if not isinstance(j,dict):continue
                f=j.get("flop");t=j.get("turn")
                if not low_flop(f):continue
                if (j.get("pot"),j.get("stack"),j.get("line0"))==(550,9750,["x","x","/"]) and canonical(f,t):
                    all_jobs.append(dict(path=path,member=n,flop=f,turn=t,canonical=canonical(f,t),
                                         ip_menu=j.get("turn_ip"),hero=j.get("hero"),sha256=sha(jb)))
                if not n.endswith("_multiboard.job.json") or (j.get("pot"),j.get("stack"))!=(550,9750):continue
                mode={None:"gto",1:"exp_ip"}.get(j.get("hero"))
                if mode is None:continue
                mnames=[x for x in names if x.rsplit("/",1)[-1]==f+"-"+mode+".json" and "evidence/" in x]
                if len(mnames)!=1:
                    blocked.append(dict(path=path,member=n,reason="MISSING_UNIQUE_ORIGINAL_MANIFEST"));continue
                mr=z.read(mnames[0]);m=json.loads(mr)
                if (m.get("schema"),m.get("spot"),m.get("flop"),m.get("version"))!=("NL2_MULTIBOARD_AUTHENTIC_SOURCE_V1","BTN_BB",f,mode):continue
                rn=n[:-9]+".json"
                # .job.json suffix is nine characters; root and raw job must be adjacent.
                if rn not in files:
                    blocked.append(dict(path=path,member=n,reason="MISSING_RAW_ROOT"));continue
                rb=z.read(rn);root=json.loads(rb)
                ranges=m.get("preflop_ranges",{})
                if not (m.get("file_flop_sha256")==sha(rb) and m.get("solver_pin")==PIPELINE and
                        m.get("solver_ranges_sha256")==RANGES and ranges.get("source")=="PINNED_POKER_SOLVER_PREFLOP_CFR" and
                        (ranges.get("profile",{}).get("oop"),ranges.get("profile",{}).get("ip"))==("BB","BTN") and
                        (m.get("root_pot_bb"),m.get("root_remaining_bb"))==(5.5,97.5) and
                        (root.get("flop"),root.get("pot"),root.get("stack"))==(f,550,9750) and
                        0<=root["info"]["gto_expl_pct"]<=.5):
                    blocked.append(dict(path=path,member=n,reason="ORIGINAL_PROFILE_RANGE_OR_SHA_GATE"));continue
                if mode=="gto":
                    if j.get("locks") or root["info"].get("lock_stats"):
                        blocked.append(dict(path=path,member=n,reason="GTO_HAS_LOCK"));continue
                else:
                    pool=[x for x in names if x.endswith("/pool_stats.json")]
                    if not (j.get("locks") and m.get("locks") and root["info"].get("lock_stats") and
                            0<=root["info"]["hero_gap_pct"]<=.5 and any(sha(z.read(x))==POOL for x in pool)):
                        blocked.append(dict(path=path,member=n,reason="MISSING_ORIGINAL_LOCK_POOL_RECEIPT"));continue
                rs,missing=arrive(root)
                pin=dict(path=path,member=rn,root_sha256=sha(rb),root_job_sha256=sha(jb),
                         manifest_sha256=sha(mr),zip_sha256=sha(raw),missing_weight_boundaries=missing)
                # Same source digest means same root, not independent evidence.
                roots[(f,mode)][sha(rb)]=(ranges,rs,pin)
    for p in sorted(Path("data/solver_evidence").rglob("*.zip")):
        try:inspect(p.read_bytes(),str(p))
        except (OSError,ValueError,KeyError,TypeError,AssertionError,zipfile.BadZipFile) as exc:
            errors.append(dict(path=str(p),error=type(exc).__name__+": "+str(exc)[:240]))
    rows=[];keys=set()
    for f in sorted({k[0] for k in roots}):
        for gr,ga,gp in roots.get((f,"gto"),{}).values():
            for er,ea,ep in roots.get((f,"exp_ip"),{}).values():
                if gr!=er:continue
                for b in sorted(set(ga)&set(ea)):
                    (g,gh),(e,eh)=ga[b],ea[b]
                    foes=g[0]&e[0];heroes=g[1]&e[1]
                    if not foes or not heroes:continue
                    river=[]
                    for card in DECK:
                        if card in public_cards(b):continue
                        pub=b+card
                        br=dict(public_board=pub,actual_exact_action_line=LINE,acting_seat=1)
                        if not compatible(ct,br) or missing_visible_rows(ct,br):continue
                        selected=[x for x in heroes if card not in x and hand_cell("".join(x),pub)[0]=="low:2"]
                        pairs=sum(1 for x in selected for y in foes if card not in y and set(x).isdisjoint(y))
                        if pairs:river.append(dict(river=card,physical_pair_upper_bound=pairs))
                    if not river:continue
                    key=canonical(f,b[-2:]);assert key
                    hits=[j for j in all_jobs if j["canonical"]==key and isinstance(j["ip_menu"],str) and re.search(r"(^|,)\s*75(?:\.0+)?%",j["ip_menu"])]
                    rows.append(dict(flop=f,turn=b[-2:],canonical=key,gto=gp,nl2=ep,
                                     gto_weights_sha256=gh,nl2_weights_sha256=eh,
                                     common_hero_combos=len(heroes),common_foe_combos=len(foes),
                                     river_upper_bounds=river,prior_75pct_job_hits=hits,
                                     requires_original_run_reauthentication=True,cert_eligible=False,dispatch_allowed=False))
                    if not hits:keys.add(key)
    refs=subprocess.run(["git","grep","-ilE","rank.?154|ln-ipfr-r_model-1ovsfhk",PARENT,"--","tools","docs",".github/workflows"],capture_output=True,text=True)
    assert refs.returncode in (0,1)
    report=dict(head=h,coverage=cov,rank=154,prior_indexed_price_mismatches=49,
                archive_count=scanned,raw_original_roots=[dict(flop=f,mode=m,source_count=len(v),pins=[x[2] for x in v.values()]) for (f,m),v in sorted(roots.items())],
                source_gate_blockers=blocked,archive_scan_errors=errors,rank_history_references=refs.stdout.splitlines(),
                matching_old_native_jobs=all_jobs,dual_boundary_rows=rows,unduplicated_canonical_upper_bounds=sorted(keys),
                target_geometry=dict(root_pot=550,root_stack=9750,exact_75pct_bet=412.5,rendered_pot=1375,rendered_stack=9337.5,
                                     native_integer_rounding_requires_validation=True),
                scope="Only permanent raw ZIP source roots with explicit original manifest and exported weights. Non-ZIP or unretained artifacts may exist. No 75% actions, terminal check, original run receipts, full dispatch deduplication or certification established. Missing direct rendered flop ingress remains a separate blocker.",**ZERO)
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("rank","coverage","archive_count","prior_indexed_price_mismatches","unduplicated_canonical_upper_bounds","archive_scan_errors","native_solves")}))
    assert not errors,"Incomplete archive inventory; preserve report without dispatch"

if __name__=="__main__":main(Path(sys.argv[1]))
