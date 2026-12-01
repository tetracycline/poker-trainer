"""B998: build and audit a detached rank158 candidate from archived native bytes.
No solver invocation, no branch/ref update, no promotion until external audit/lease.
"""
import base64, hashlib, io, json, os, subprocess, sys, zipfile
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b995_rank158_native import MODEL, LINE, RIVER_LINE, context, eligible, proof, game_reach
from hu_b996_r158_replay import normalized, ARTS, SOURCE, RUN_ID
from hu_b538_utg_check_calls import authenticate
from hu_b563_rank68_turn import fresh, check_boundary
from hu_b890_b563_static_gate import PINS, RUN
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b467_river_source_gate import compact
from hu_reverified_board_pair import emit_board
from hu_multiboard_promote import texture
from hu_board_reach_corrections import source_key
from hu_trainer_route_gate import rendered_contract, compatible
from hu_b997_rank158_archive import cards, pairs, DIGEST

BASE="c4cc830c4cf9194c587d16bcdc6b63b26f726e65"
AUDIT=46585846465
D=Path("data")
REG=D/"nl2_hu_multiboard_status_current.json"
OLD=D/"solver_evidence/b895_rank158"
NEW=D/"solver_evidence/b997_rank158"
EXT=D/"solver_evidence/reverified/rank158.json"
MED=D/"nl2_hu_b998_locked_medium.json"
VIEWS=D/"solver_evidence"
DERIVED={str(REG),"data/nl2_hu_model_history_crosswalk.json",
    "data/nl2_hu_model_source_references.json","data/nl2_hu_verified_extensions.json"}
MODES=("gto","exp_oop")
CASES=(("Ac8d3h","Qc","Jd",45815112958),("As9d4c","Jc","2d",45843986179),("Ac4d2h","5c","7d",RUN_ID))

def read(p): return json.loads(Path(p).read_bytes())
def dump(p,x): Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
def run(*a): subprocess.run(a,check=True)
def guarded():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def checked(raw,digest):
    assert sha(raw)==digest
    z=zipfile.ZipFile(io.BytesIO(raw))
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    assert all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in z.namelist())
    return z

def sources(out, fl, t, river, rid, mode, report):
    if fl=="Ac4d2h":
        a=ARTS[(fl,mode)]
        with checked((NEW/"b996-replay.zip").read_bytes(),DIGEST) as outer:
            name=fl+"-"+mode
            raw=outer.read(name+".zip")
            with checked(raw,a[2]) as z:
                assert len(raw)==a[1]
                rb,jb,sb,tb=(z.read(p) for p in ("flop/result.json","flop/job.json","turn/result.json","turn/job.json"))
                receipt=json.loads(outer.read(name+"-derived-proof.json"))
                locks=normalized(json.loads(z.read("lock-provenance.json")))
                assert (receipt["root_result_sha256"],receipt["root_job_sha256"],receipt["turn_result_sha256"],receipt["turn_job_sha256"])==tuple(map(sha,(rb,jb,sb,tb)))
                assert receipt["run"]==rid and receipt["head"]==SOURCE and receipt["halfpot_assessed"]
                assert receipt["root_quality_ok"] and receipt["turn_quality_ok"]
                if mode=="exp_oop": assert receipt["turn_lock_applied"]
                s=dict(root=json.loads(rb),root_job=json.loads(jb),root_sha256=sha(rb),
                       manifest=dict(spot="UTG_CO",pot_family="SRP",locks=locks))
                sub,j=json.loads(sb),json.loads(tb)
                digest=a[2]; previous=None; rs=[river]
                archived=receipt["rendered_exact_deals"]
    else:
        if fl=="Ac8d3h":
            prefix="b888"; source_file=OLD/("original-ac8-"+mode+".zip")
            old_pin,=[x for x in read(D/"nl2_hu_b888_r158_raw_dedup.json")["sources"] if x["version"]==mode]
            with checked(source_file.read_bytes(),old_pin["sha256"]) as z:
                dest=out/old_pin["name"];dest.mkdir()
                z.extractall(dest)
            s=authenticate(out,fl,t,mode)
            assert s["root_sha256"]==old_pin["root_result"] and s["source_sha256"]==old_pin["turn_jobs"][t][1]
            digest=report["prior_archive_sha256"][prefix+"-"+mode+".zip"]
        else:
            prefix="b893"
            pair=fresh(out/"original",t,RUN)
            s=next(x for x in pair if x["version"]==mode)
            assert s["archive_sha256"]==PINS[mode]
            check_boundary(s,fl,t)
            pin=read(D/"nl2_hu_b894_b893_replay_pins.json")
            assert pin["native_run"]==rid
            digest=pin["artifacts"][mode]["sha256"]
        previous=s["source_sha256"]
        with checked((OLD/(prefix+"-"+mode+".zip")).read_bytes(),digest) as z:
            folder=prefix+"-source/"
            sb=z.read(folder+"native/result.json");tb=z.read(folder+"native/job.json")
            planraw=z.read(folder+"plan.json")
            pr=json.loads(z.read(folder+"proof.json"));plan=json.loads(planraw)
            assert (pr["rank"],pr["mode"],pr["flop"],pr["turn"])==(158,mode,fl,t)
            assert (pr["original_root_sha256"],pr["previous_turn_sha256"])==(s["root_sha256"],previous)
            assert (pr["result_sha256"],pr["job_sha256"],pr["plan_sha256"])==tuple(map(sha,(sb,tb,planraw)))
            assert not pr["private_card_empirical_frequencies"]
            sub,j=json.loads(sb),json.loads(tb);rs=plan["rivers"]
            pub,=[b for b in pr["rows"] if b[-2:]==river]
            archived=pr["rows"][pub]["rendered_exact_deals"]
    sub.update(line0=LINE,turn=t,rivers=rs)
    s.update(version=mode,subgame=sub,subgame_job=j,source_sha256=sha(sb),run=rid,
             archive_code="B998_R158_"+fl+"_"+mode,archive_sha256=digest)
    return s,archived,sha(tb)

def same_public_history(board, flop, turn, river):
    """Order of the three flop cards is not an action; turn and river order is."""
    return (len(board)==10 and len(flop)==6 and len(turn)==len(river)==2
            and cards(board[:6])==cards(flop) and board[6:]==turn+river
            and len(cards(board))==5)

def exact_terminal(sub, flop, turn, river):
    matches=[n for n in sub["nodes"] if n["line"]==RIVER_LINE
             and n["player"]==0 and same_public_history(n["board"],flop,turn,river)]
    assert len(matches)==1, (flop,turn,river,"terminal match count",len(matches))
    n=matches[0]
    assert {"x","b50"}<=set(n["acts"]), (flop,turn,river,n["board"],n["acts"])
    return n

def regression():
    # Same physical flop with a different serialization must match; swapped
    # turn/river or absent exact menu must fail closed, never synthesize actions.
    node=dict(line=RIVER_LINE,player=0,board="2h4dAc5c7d",acts=["x","b50"])
    assert exact_terminal({"nodes":[node]},"Ac4d2h","5c","7d") is node
    assert not same_public_history(node["board"],"Ac4d2h","7d","5c")
    assert not same_public_history(node["board"],"Ac3d2h","5c","7d")
    for invalid in (dict(node,acts=["x","b100"]),dict(node,player=1),
                    dict(node,board="2h4dAc7d5c")):
        try: exact_terminal({"nodes":[invalid]},"Ac4d2h","5c","7d")
        except AssertionError: pass
        else: raise AssertionError("invalid terminal admitted")
    try: exact_terminal({"nodes":[node,node]},"Ac4d2h","5c","7d")
    except AssertionError: pass
    else: raise AssertionError("ambiguous terminal admitted")

def prepare(out,solver):
    regression()
    h=guarded();cov=coverage()
    full=api("/actions/runs/"+str(AUDIT))
    assert (full["head_sha"],full["status"],full["conclusion"])==(BASE,"completed","success")
    assert not git("status","--porcelain","--untracked-files=no")
    assert not EXT.exists() and not MED.exists()
    out.mkdir(parents=True,exist_ok=False)
    report=read(NEW/"report.json")
    assert report["positive_distinct_flops"]==3 and report["coverage"]==cov and report["cert_promotions"]==0
    before=read(REG);model=before["records"][MODEL]
    assert (model["frequency_rank"],model["solver_profile"],model["family"],model["label"],model["assumed_model_node_spr"])==(158,"UTG_CO","SRP","APPROX",4.151)
    pipeline,ranges,pool,route=context(solver.resolve())
    contract=rendered_contract(before["records"])["routes"][MODEL]
    ext=dict(rank=158,model_id=MODEL,boards=[],pins=[])
    medium=dict(schema="NL2_HU_B998_ORIGINAL_LOCKED_MEDIUM_V1",references={},gto_references={})
    witnesses=[]
    with TemporaryDirectory() as td:
        temp=Path(td)
        for fl,t,river,rid in CASES:
            candidate,=[c for c in report["candidates"] if c["flop"]==fl]
            archived_public=candidate["board"]
            assert same_public_history(archived_public,fl,t,river)
            pair=[];obs=[];deals=[];job_hashes=[];native_public=[]
            for mode in MODES:
                s,archived,job_sha=sources(temp,fl,t,river,rid,mode,report)
                r,sub,rj,j=s["root"],s["subgame"],s["root_job"],s["subgame_job"]
                assert (r["flop"],r["pot"],r["stack"],sub["flop"],sub["pot"],sub["stack"])==(fl,650,9750,fl,1300,9425)
                assert (rj["flop_oop"],rj["flop_ip"],j["line0"],j["turn"],j["turn_oop"],j["rake_rate"],j["rake_cap"])==("50%","50%",["x","b50","c","/"],t,"33.333333%,50%,100%",.05,1000)
                assert (rj["oop"],rj["ip"])==tuple(ranges.to_str(w) for w in ranges.ranges("UTG_CO",mode))
                parent,=[n for n in r["nodes"] if n["line"]==LINE+"/" and cards(n["board"])==cards(fl+t)]
                assert (parent["player"],parent["pot"],parent["bets"])==(0,1300,[325,325])
                for seat,k in enumerate(("oop_w","ip_w")):
                    assert j[k]==[[hh,w] for hh,w in zip(r["hands"][seat],parent["wr"][seat],strict=True) if w>1e-4]
                assert all(0<=g["info"]["gto_expl_pct"]<=.5 for g in (r,sub))
                counts={k+"_applied_rust_lock_nodes":sum(v["nodes"] for v in g["info"].get("lock_stats",{}).values()) for k,g in (("root",r),("subgame",sub))}
                if mode=="exp_oop":
                    assert j["hero"]==rj["hero"]==0 and all(0<=g["info"]["hero_gap_pct"]<=.5 for g in (r,sub))
                    actual=audit_patterns(sub,j,s["manifest"],pool,0)
                    token=r"^(?:[^/]*/){1}(?:[^/]+ )?b33$"
                    assert actual["first_pattern_visible_nodes"].get(token,0)>0 and actual["driver_tree_nodes"].get(token,0)>0
                    assert actual["marginal_targets"][token]["source"]=="NL2.HU_facing_bet[2].by_size[≤33%]"
                else: assert not j.get("locks") and not rj.get("locks") and not any(counts.values())
                n=exact_terminal(sub,fl,t,river)
                assert (n["pot"],n["bets"],sub["stack"]-max(n["bets"]))==(2166,[433,433],8992)
                native_public.append(n["board"])
                print(json.dumps(dict(flop=fl,mode=mode,archive_board=archived_public,
                                      native_board=n["board"],native_actions=n["acts"])),flush=True)
                p=proof(r,sub,n,game_reach(r,sub)[0])
                physical=eligible(r,sub,n,route,p["compatible_action_mask_b64"])
                as_pairs=lambda d:{(hh,oo) for hh,vs in d.items() for oo in vs}
                assert as_pairs(physical)==as_pairs(archived)
                deals.append(as_pairs(physical));pair.append(s);job_hashes.append(job_sha)
                row=dict(p,spot="UTG_CO",family="SRP",version=mode,flop=fl,turn=t,source_run_id=rid,
                         source_sha256=s["source_sha256"],archive_sha256=s["archive_sha256"],root_sha256=s["root_sha256"],
                         gto_gap_pct=sub["info"]["gto_expl_pct"],locked_hero_gap_pct=sub["info"].get("hero_gap_pct"),**counts)
                obs.append(row)
            # Existing viewer indexes exact native board strings, so never rewrite
            # either source. If policies serialize differently, stop for a viewer fix.
            assert len(native_public)==2 and native_public[0]==native_public[1], (fl,native_public)
            public=native_public[0]
            common=deals[0]&deals[1];w=candidate["witness"]
            prior=w.get("shared_rendered_deals",w.get("shared_deals"))
            assert common==pairs(public,prior,candidate["shared_pairs"],candidate["shared_hero_combos"])
            assert common
            code="B998_R158_"+fl.upper()
            path=VIEWS/("NL2_MULTIBOARD_"+code+".json.gz")
            assert not path.exists()
            b,p=emit_board(model,*pair,public,RIVER_LINE,texture(fl),viewer_code=code)
            assert b and p and compatible(contract,b)
            assert (b["actual_pot_bb"],b["actual_effective_stack_bb"],b["acting_seat"])==(21.66,89.92,0)
            b.update(restricted_flop_size_profile="UTG_CO_50PCT_ONLY",restricted_flop_bet_sizes_pct=[50],turn_root_allows_lead=True)
            lock=b["nl2_locked_variants"][0]
            lock.update(measurement_policy="STREET_SPECIFIC_POOL_MARGINALS",viewer_archive_code=p["viewer_archive_code"],viewer_sha256=p["viewer_sha256"])
            p.update(shared_rendered_physical_deals=sorted(common),shared_rendered_route_hands=sorted({hh for hh,oo in common}),
                     common_rendered_physical_pair_count=len(common),native_turn_job_sha256=dict(zip(MODES,job_hashes)))
            ext["boards"].append(b);ext["pins"].append(p)
            for name,row in zip(("gto_references","references"),obs):
                medium[name][source_key(MODEL,row)]=row
            witnesses.append(dict(flop=fl,board=public,archived_board=archived_public,shared_pairs=len(common),shared_heroes=len({hh for hh,oo in common}),
                                  b50={v:r["b50"] for v,r in zip(MODES,obs)}))
    assert len({frozenset(cards(b["flop"])) for b in ext["boards"]})==3
    dump(EXT,ext);dump(MED,medium)
    run("python","tools/hu_apply_cert_extensions.py","--out",str(REG))
    after=read(REG)
    assert set(before["records"])==set(after["records"]) and len(after["records"])==392
    assert all(v==after["records"][k] for k,v in before["records"].items() if k!=MODEL)
    assert (after["CERT_MULTIBOARD"],after["APPROX"],after["EST"])==(159,233,0)
    m=after["records"][MODEL]
    assert m["label"]=="CERT-MULTIBOARD" and len(m["certified_3_to_5_exact_flop_boards"])==3
    weights={n["model_id"]:Decimal(str(n["estimated_NL2_hand_opportunity_fraction"])) for n in read(D/"nl2_hu_multiboard_prerank.json")["nodes"]}
    assert set(weights)==set(after["records"])
    pct=round(100*sum(weights[k] for k,v in after["records"].items() if v["label"]=="CERT-MULTIBOARD")/sum(weights.values()),6)
    high=sum(v["label"]=="APPROX" and weights[k]>=Decimal(".002") for k,v in after["records"].items())
    assert high==29 and pct>Decimal(cov["coverage_pct"])
    extra={str(EXT),str(MED)}|{str(VIEWS/("NL2_MULTIBOARD_"+p["viewer_archive_code"]+".json.gz")) for p in ext["pins"]}
    files=DERIVED|extra
    assert set(git("diff","--name-only").splitlines())<=DERIVED
    for p in extra: assert Path(p).is_file()
    assert set(git("ls-files","--others","--exclude-standard","data").splitlines())==extra
    medium_delta=sum(int(r["b50"]["candidate"]) for r in medium["gto_references"].values())
    result=dict(schema="NL2_B999_R158_DETACHED_CANDIDATE_V1",parent=h,baseline=cov,candidate_only=True,rank=158,
                candidate_cert=159,candidate_approx=233,candidate_coverage_pct=str(pct),candidate_high_approx=high,
                candidate_new_locks=3,candidate_new_gto_medium=medium_delta,native_solves=0,formal_promotions=0,
                witnesses=witnesses,files={p:sha(Path(p).read_bytes()) for p in sorted(files)},
                caveat="Named exact boards only; measured street/size marginal proxy, not observed private-hand frequencies; no ref update.")
    dump(out/"prepared.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="files"}))

def detached(out):
    h=guarded();result=read(out/"prepared.json")
    assert result["parent"]==h and result["candidate_only"]
    entries=[]
    for p,d in result["files"].items():
        raw=Path(p).read_bytes();assert sha(raw)==d
        want=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(raw).decode(),"encoding":"base64"})["sha"]
        assert actual==want
        entries.append(dict(path=p,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+h)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B999 rank158 three audited exact native GTO/NL2 boards","tree":tree,"parents":[h]})
    assert c["tree"]["sha"]==tree and [p["sha"] for p in c["parents"]]==[h]
    dump(out/"detached-candidate.json",dict(result,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,full_audit_completed=True,blobs=entries))
    print(json.dumps(dict(candidate_commit=c["sha"],expected_sha=h,ref_updated=False)))
if __name__=="__main__":
    if sys.argv[1]=="prepare": prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]))
    else:
        assert sys.argv[1]=="detached"
        detached(Path(sys.argv[2]).resolve())
