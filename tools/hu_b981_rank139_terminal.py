#!/usr/bin/env python3
"""No native execution: exact B954 GTO terminal action gate and corrected lock plan."""
import argparse, base64, copy, gzip, hashlib, json, zipfile
from pathlib import Path
from hu_b483_locked_medium import proof, encode
from hu_sequential_cfr_reach import cardkey, game_reach
from hu_b957_lock_preflight import classify, assert_dispatch_safe, PIN, POOL, REVIEW_SHA, git
from hu_b895_archive_r158 import coverage
import hu_b954_rank139_third as prior

P=Path("data/solver_evidence/b955_b954_archive")
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_bytes())
def write(p,v): p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def pairs(d): return sum(map(len,d.values()))
def main(route_path,solver,out):
    out.mkdir(parents=True,exist_ok=True)
    route=read(route_path)
    assert (route["id"],route["source"],route["cell"])==(prior.MODEL,"ln-iso-iso_t_model-1x553s3","low:1")
    contract=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][prior.MODEL]
    assert contract["seat"]==0 and contract["streets"]==["x x","b33 c",""]
    registry=read("data/nl2_hu_multiboard_status_current.json")
    rec=registry["records"][prior.MODEL]
    assert rec["label"]=="APPROX" and rec["frequency_rank"]==139
    priority=read("data/nl2_hu_b838_234_approx_frequency_priority.json")
    assert any(r["rank"]==139 and r["model_id"]==prior.MODEL and r["passes_min_0_2_pct_frequency"] for r in priority["rows"])
    raw=(P/"rank139-review.json").read_bytes();assert sha(raw)==REVIEW_SHA
    review=json.loads(raw)
    assert review["rank"]==139 and review["shared_pair_count"]==1136 and not review["cert_eligible"]
    assert not review["measured_turn_lock_verified"]
    archive=P/"rank139.zip"
    assert sha(archive.read_bytes())=="c34600d6cb5de454f04ae22bbeb24c98cab1fa6fa4c6e4d22902203fe34fad2d"
    packraw=prior.ARCHIVE.read_bytes();assert sha(packraw)==prior.ARCHIVE_SHA
    pack=json.loads(gzip.decompress(packraw))
    source,=[s for s in pack["source_arrays"] if s["version"]=="gto"]
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        gj=z.read("gto/job.json");gr=z.read("gto/result.json")
        ej=z.read("exp_oop/job.json")
    g=review["policies"]["gto"];e=review["policies"]["exp_oop"]
    assert (sha(gj),sha(gr),sha(ej))==(g["job_sha256"],g["raw_result_sha256"],e["job_sha256"])
    gjob=json.loads(gj);graw=json.loads(gr);oldjob=json.loads(ej)
    assert (gjob["pot"],gjob["stack"],gjob["flop"],gjob["turn"],gjob["line0"])==(950,9600,prior.FLOP,prior.TURN,["x","x","/"])
    assert not gjob.get("locks") and gjob.get("hero") is None
    assert 0<=graw["info"]["gto_expl_pct"]<=.5
    root=source["root"]
    sub=dict(graw,line0="x x",turn=prior.TURN,rivers=list(prior.RIVERS))
    masks=game_reach(root,sub)[0]
    hands=sub["hands"][0]
    label=route["label"]
    # No approximate sizing substitution. Unsupported labels fail closed.
    token={"過":"x","下注 ⅓":"b33","下注 ½":"b50","下注 ⅔":"b66","下注 ¾":"b75","下注 1":"b100","下注 100%":"b100","下注 滿池":"b100","全下":"a","下注 全下":"a"}.get(label)
    rows=[]
    for pub,saved in sorted(g["board_proofs"].items()):
        node,=[n for n in sub["nodes"] if n["board"]==pub and n["line"]==prior.LINE and n["player"]==0]
        assert (node["pot"],node["bets"])==(1584,[317,317]) and sub["stack"]-max(node["bets"])==9283
        actual=proof(root,sub,node,masks)
        for k in ("source_hand_order_sha256","source_actions","compatible_action_mask_b64","strict_legal_combos","b50"):
            assert actual[k]==saved[k],(pub,k)
        assert sha(encode(hands))==saved["source_hand_order_sha256"]
        mask=base64.b64decode(actual["compatible_action_mask_b64"],validate=True)
        assert len(mask)==len(hands)
        actions=actual["source_actions"]
        byhand={"".join(cardkey(h)):bits for h,bits in zip(hands,mask,strict=True)}
        arrived=g["physical_deals"][pub]
        assert all(h in byhand and byhand[h] for h in arrived)
        bit=(1<<actions.index(token)) if token in actions else 0
        eligible={h:v for h,v in arrived.items() if byhand[h]&bit}
        public={pub[i:i+2] for i in range(0,len(pub),2)}
        for h,vs in eligible.items():
            hc=set(cardkey(h))
            assert len(hc)==2 and public.isdisjoint(hc)
            for v in vs:
                vc=set(cardkey(v));assert len(vc)==2 and vc.isdisjoint(hc|public)
        rows.append(dict(board=pub,actions=actions,arrival_pairs=pairs(arrived),terminal_action_pairs=pairs(eligible),terminal_hero_combos=len(eligible),terminal_deals=eligible))
    assert {r["board"][-2:] for r in rows}==set(prior.RIVERS)
    positive=sum(r["terminal_action_pairs"] for r in rows)
    report=dict(rank=139,coverage=coverage(),rendered_label=label,exact_native_action=token,rows=rows,gto_terminal_pairs=positive,old_wrong_street_lock_arrival_pairs=1136,old_lock_eligible=False,corrected_candidate_created=False,dispatch_allowed=False,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    if positive:
        # Freeze only a distinctly corrected job. Its historical ancestry and
        # semantic dedup remain mandatory; this program cannot execute a solver.
        assert git("-C",str(solver),"rev-parse","HEAD")==PIN
        poolraw=(solver/"inputs/pool_stats.json").read_bytes();assert sha(poolraw)==POOL
        pool=json.loads(poolraw)["NL2"]
        lp=e["lock_provenance"]
        records=copy.deepcopy(lp["records"]);rules=copy.deepcopy(lp["job_rules"])
        assert oldjob["locks"]==rules and oldjob["hero"]==0
        for i,record in enumerate(records):
            ident=classify(record)
            if ident:
                street,t=ident
                pat=r"^(?:[^/]*/){"+str(street-1)+r"}(?:[^/]+ )?"+t+"$"
                record["street"]=street;record["pat"]=rules[i]["pat"]=pat
        checks=assert_dispatch_safe(records,rules,pool)
        assert len(checks)==15 and rules!=oldjob["locks"]
        newjob=copy.deepcopy(oldjob);newjob["locks"]=rules
        assert {k:v for k,v in newjob.items() if k!="locks"}=={k:v for k,v in oldjob.items() if k!="locks"}
        write(out/"corrected-plan.json",dict(job=newjob,records=records,checks=checks,old_job_sha256=sha(ej),corrected_semantic_sha256=sha(encode(newjob)),dispatch_allowed=False,blockers=["AUTHENTIC_CORRECTED_PARENT_PROVENANCE","COMPLETE_SEMANTIC_HISTORY_DEDUP","INDEPENDENT_AUDIT","NEW_LOCK_NATIVE_RECEIPT_AND_EXACT_B50_REQUIRED"]))
        report["corrected_candidate_created"]=True
        report["blockers"]=["CORRECTED_PLAN_NOT_NATIVE","PARENT_PROVENANCE_AND_HISTORY_DEDUP_REQUIRED"]
    else:
        report["blockers"]=["NO_EXACT_RENDERED_ACTION_IN_ORIGINAL_GTO" if token is not None else "UNMAPPED_RENDERED_TERMINAL_ACTION"]
    write(out/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k!="rows"},ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--route",type=Path,required=True);p.add_argument("--solver",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();main(a.route,a.solver,a.out)
