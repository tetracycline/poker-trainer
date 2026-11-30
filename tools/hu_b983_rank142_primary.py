#!/usr/bin/env python3
"""B983: check actual per-hand primary forward links on the one positive archived B952 boundary.
No native solve, no dispatch, no registry/lock changes. A necessary-condition screen only."""
import argparse, gzip, hashlib, json
from collections import Counter
from pathlib import Path
from hu_b952_iso_joint_boundary import arrival
from hu_b568_caller_rivers import hand_cell
from hu_b895_archive_r158 import coverage
from hu_b676_checked_rivers import DECK, public_cards
from hu_trainer_route_gate import compatible, missing_visible_rows

FLOP, TURN = "8s8h3d", "5s"
FIRST, PROBE, MID = "ln-iso-iso_f_first-zd1by2", "ln-iso-iso_t_probe-1vfhv3", "ln-iso-iso_r_model-szxrm3"
ARCHIVE = Path("data/solver_evidence/NL2_B458_R45_8S_8H_3D.json.gz")
PIN = "371d06fc37c70c7ba779d49c4e61de39972b9f682fcb3542793dd28bf1020e40"
CELLS = {"mid_high:4","A_high:4","paired:0","paired:4"}
ACT = {"過":"x","下注 ⅓":"b33","下注 ½":"b50","下注 ⅔":"b66","下注 ¾":"b75","下注 1":"b100","全下":"a"}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def links(cell, dest, label):
    return cell.get("label")==label and cell.get("primary_href") in {dest,*(dest+"-"+t for t in ("low","mid_high","KQ_high","A_high","paired","mono"))}
def main(route,out):
    r=read(route)
    assert (r["first"],r["probe"],r["river"])==(FIRST,PROBE,MID)
    assert set(r["allowed"])==CELLS
    old=read("data/solver_evidence/b953_b952_archive/report.json")
    prior,=[x for x in old["rank139_142_joint_boundary_rows"] if (x["rank"],x["flop"],x["turn"])==(142,FLOP,TURN)]
    assert prior["shared_arrival_pairs"]==4544 and prior["archive_sha256"]==PIN and not prior["parent_matches_original_rank45"]
    raw=ARCHIVE.read_bytes();assert sha(raw)==PIN
    pack=json.loads(gzip.decompress(raw))
    assert (pack["flop"],pack["turn"],pack["source_run_id"])==(FLOP,TURN,45091753191)
    g,e=pack["source_arrays"]
    assert (g["source_sha256"],e["source_sha256"])==(prior["gto_sha256"],prior["nl2_sha256"])
    bg,ag,wg=arrival(g,FLOP,TURN);be,ae,we=arrival(e,FLOP,TURN)
    assert bg==be and all(x["all_arrival_weighted"] for x in [*wg.values(),*we.values()])
    for s in (g,e):
        assert (s["root"]["pot"],s["root"]["stack"])==(950,9600)
        assert s["subgame_job"]["turn_oop"]==s["subgame_job"]["turn_ip"]=="50%,100%"
    cov=coverage()
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"][MID]
    assert (reg["frequency_rank"],reg["label"])==(142,"APPROX")
    ct=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][MID]
    assert ct["seat"]==0
    heroes={h for h in ag[0]&ae[0] if hand_cell("".join(h),bg)[0] in CELLS}
    foes=ag[1]&ae[1]
    pairs=[(h,v) for h in sorted(heroes) for v in sorted(foes) if set(h).isdisjoint(v)]
    assert len(pairs)==4544
    ingress=[];summary=Counter()
    for h,v in pairs:
        f=hand_cell("".join(h),bg[:6])[0];t=hand_cell("".join(h),bg)[0]
        a=r["flop_cells"].get(f,{})
        b=r["turn_cells"].get(t,{})
        # Follow only the real per-cell primary action link, never the table-level navigation.
        flop_ok=links(a,PROBE,"過")
        turn_ok=links(b,MID,"下注 ⅓")
        summary[(f,t,a.get("label"),a.get("primary_href"),b.get("label"),b.get("primary_href"),flop_ok,turn_ok)]+=1
        if flop_ok and turn_ok:ingress.append((h,v))
    previous={x["river"]:x["shared_pairs"] for x in prior["compatible_river_class_upper_bounds"]}
    replay={};candidates=[]
    for card in DECK:
        if card in public_cards(bg):continue
        pub=bg+card
        board=dict(public_board=pub,actual_exact_action_line="x x/b33 c/",acting_seat=0)
        if not compatible(ct,board) or missing_visible_rows(ct,board):continue
        def eligible(rows):
            return [(h,v) for h,v in rows if card not in h and card not in v and hand_cell("".join(h),pub)[0] in CELLS]
        old_eligible=eligible(pairs)
        if old_eligible:replay[card]=len(old_eligible)
        byaction={}
        for h,v in eligible(ingress):
            k=hand_cell("".join(h),pub)[0];c=r["river_cells"].get(k,{})
            action=ACT.get(c.get("label"))
            if action and not c.get("primary_href"):
                byaction.setdefault(action,[]).append(("".join(h),"".join(v)))
        if byaction:
            candidates.append(dict(board=pub,actions={a:dict(pairs=len(deals),example=list(deals[0])) for a,deals in sorted(byaction.items())}))
    assert replay==previous
    report=dict(rank=142,coverage=cov,original_archive=str(ARCHIVE),archive_sha256=PIN,prior_joint_arrival_pairs=len(pairs),
        exact_primary_ingress_pairs=len(ingress),route_cells=[dict(flop=k[0],turn=k[1],flop_label=k[2],flop_href=k[3],
        turn_label=k[4],turn_href=k[5],flop_to_probe=k[6],turn_to_rank142=k[7],pairs=n) for k,n in sorted(summary.items(),key=lambda x:str(x[0]))],
        candidate_rivers=candidates,prior_upper_bound_exact_replay=True,original_turn_menu="50%,100%",
        scope="Necessary rendered forward-link and original dual-policy arrival evidence only. No b33/c or river strategy, no probe-source identity or history-dedup clearance.",
        dispatch_allowed=False,cert_eligible=False,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    Path(out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("route_cells","candidate_rivers")},ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("route");p.add_argument("out");a=p.parse_args();main(a.route,a.out)
