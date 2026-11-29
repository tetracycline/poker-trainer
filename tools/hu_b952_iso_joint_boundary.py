"""B952: new joint-policy exact ISO boundary preflight; no native solves or ref writes."""
import gzip,json,os,subprocess,sys
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b463_rank45_gate import validate_source
from hu_b568_caller_rivers import hand_cell
from hu_sequential_cfr_reach import accepted,cardkey
from hu_trainer_route_gate import compatible,missing_visible_rows
from hu_b676_checked_rivers import DECK,public_cards

BASE="817724649a97558d0ab38293373849118a68d13f"
DATA=Path("data")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def read(p):return json.loads(Path(p).read_bytes())
def cards(h):return set(h)
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def arrival(s,f,t):
    mode=s["version"]
    assert validate_source(s,mode,f,t) is not None
    root,sub,job=s["root"],s["subgame"],s["subgame_job"]
    n,=[n for n in sub["nodes"] if n["line"]=="x x/" and n["player"]==0 and len(n["board"])==8]
    assert (n["pot"],n["bets"],sub["stack"])==(950,[0,0],9600)
    fn={n["line"]:n for n in root["nodes"] if len(n["board"])==6}
    result=[]
    for i,line in ((0,""),(1,"x")):
        alive={cardkey(h) for h,w in zip(sub["hands"][i],n["w"][i],strict=True) if w>1e-4}
        accepted_here=accepted(fn[line],root["hands"],"x")
        result.append(alive&accepted_here)
    assert all(public_cards(n["board"]).isdisjoint(h) for row in result for h in row)
    # Explicit original job weights, if present, rather than treating a positive class count as a range.
    weight_receipt={}
    for i,k in enumerate(("oop_w","ip_w")):
        w=job.get(k)
        if isinstance(w,list) and w and all(isinstance(x,list) and len(x)==2 for x in w):
            positive={cardkey(h) for h,v in w if isinstance(v,(float,int)) and v>1e-4}
            weight_receipt[k]=dict(raw_sha256=sha(json.dumps(w,separators=(",",":"),ensure_ascii=False).encode()),positive_count=len(positive),
                                   arrived_with_explicit_positive_weight=len(result[i]&positive),
                                   all_arrival_weighted=result[i]<=positive)
        else:weight_receipt[k]=dict(available=False)
    return n["board"],result,weight_receipt
def main(out):
    head=guard();cov=coverage()
    frozen=read(DATA/"nl2_hu_b838_234_approx_frequency_priority.json")
    ranks=[r["rank"] for r in frozen["rows"] if r["passes_min_0_2_pct_frequency"]]
    assert ranks[ranks.index(139):ranks.index(139)+4]==[139,141,142,148]
    old=read(DATA/"solver_evidence/b951_b950_archive/iso-ingress.json")
    assert old["coverage"]==cov and not old["scan_errors"]
    route_report=read(DATA/"nl2_hu_b872_b866_iso_rendered_only.json")
    routes={r["rank"]:r for r in route_report["models"]}
    reg=read(DATA/"nl2_hu_multiboard_status_current.json")["records"]
    contracts=read(DATA/"nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"]
    pins={p["flop"]:p for p in read(DATA/"nl2_hu_b463_rank45_three_board_gate.json")["pins"]}
    rows=[]
    # Only B951 positive class-boundary rows, not its six zero rows. A distinct rendered probe parent
    # is not inferred from check-check data; even a positive shared pair is research-only.
    for x in old["rows"]:
        if not x["gto_checkcheck_weighted_hero_class_upper_bound"]:continue
        rank=x["rank"];f=x["flop"];t=x["turn"];p=pins[f];r=routes[rank]
        assert p["turn"]==t and r["model_id"] in reg
        assert reg[r["model_id"]]["label"]=="APPROX"
        raw=Path(x["origin_archive"]).read_bytes();assert sha(raw)==p["archive_sha256"]==x["origin_sha256"]
        pack=json.loads(gzip.decompress(raw));g,e=pack["source_arrays"]
        assert (g["root_sha256"],g["source_sha256"],e["source_sha256"])==(x["root_sha256"],p["original_GTO_SHA256"],p["actual_NL2_SHA256"])
        bg,ag,wg=arrival(g,f,t);be,ae,we=arrival(e,f,t)
        assert bg==be
        cells={v["model_key"] for v in r["primary_ingress"]}
        target={v["model_key"] for v in r["rendered_target_actions"]}
        hero_g={h for h in ag[0] if hand_cell("".join(h),bg)[0] in cells}
        hero_e={h for h in ae[0] if hand_cell("".join(h),bg)[0] in cells}
        bound=set(x["gto_checkcheck_weighted_hero_class_upper_bound"])
        assert {"".join(h) for h in hero_g if any(cards(h).isdisjoint(v) for v in ag[1])}==bound
        heroes=hero_g&hero_e;foes=ag[1]&ae[1]
        pairs=[(h,v) for h in sorted(heroes) for v in sorted(foes) if cards(h).isdisjoint(v)]
        ct=contracts[r["model_id"]];line="x x/b33 c/"
        rivers=[]
        for river in DECK:
            if river in public_cards(bg):continue
            pub=bg+river
            board=dict(public_board=pub,actual_exact_action_line=line,acting_seat=0)
            if not compatible(ct,board) or missing_visible_rows(ct,board):continue
            eligible=[(h,v) for h,v in pairs if river not in h and river not in v and hand_cell("".join(h),pub)[0] in target]
            if eligible:rivers.append(dict(river=river,shared_pairs=len(eligible),hero_combos=len({h for h,v in eligible})))
        rows.append(dict(rank=rank,flop=f,turn=t,source_archive=x["origin_archive"],archive_sha256=sha(raw),
                         gto_sha256=g["source_sha256"],nl2_sha256=e["source_sha256"],original_job_weights=dict(gto=wg,nl2=we),
                         shared_arrival_pairs=len(pairs),shared_arrival_hero_combos=len({h for h,v in pairs}),
                         compatible_river_class_upper_bounds=rivers,rendered_parent=r["source_table"],
                         parent_matches_original_rank45=rank==139,exact_size_already_solved=False,
                         can_dispatch_native=False,cert_eligible=False,
                         scope="Joint physical deal at original check-check boundary only. No b33/c action or river policy proved; historical job dedup not complete. Probe parent not inferred."))
    # Rank148's displayed prices must satisfy conservation before any same-position native solve.
    r=routes[148];assert reg[r["model_id"]]["label"]=="APPROX"
    root_p,root_s=r["assumed_root_pot_bb"],r["assumed_root_stack_bb"]
    p,s=r["model_node_pot_bb"],r["model_node_stack_bb"]
    expected=root_s-(p-root_p)/2
    drift=s-expected
    # Both players have called twice. In a heads-up no-rake-before-river tree, net paid is equal.
    # Quantify any discrepancy; do not edit rendered prices or solve a proxy tree.
    refs=subprocess.run(["git","grep","-ilE","rank.?148|ln-iso-r_model-15ncuqc","--","tools","docs"],capture_output=True,text=True)
    assert refs.returncode in (0,1)
    geometry=dict(rank=148,root_pot_bb=root_p,root_stack_bb=root_s,displayed_pot_bb=p,displayed_stack_bb=s,
        expected_stack_bb_from_equal_contributions=round(expected,6),stack_difference_bb=round(drift,6),
        rendered_spr=r["assumed_model_node_spr"],conserved_spr=round(expected/p,6),
        exact_conservation_with_0_02bb_tolerance=abs(drift)<=.02,
        history_reference_paths=refs.stdout.splitlines(),can_dispatch_native=False,cert_eligible=False,
        scope="Rendered geometry gate only; not a zero-reach negative or authorization to change UI.")
    report=dict(head=head,coverage=cov,rank139_142_joint_boundary_rows=rows,rank148_geometry=geometry,
                rank141_previous_zero_upper_bound_only=True,observed_private_hand_nl2_frequencies=False,**ZERO)
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main(Path(sys.argv[1]))
