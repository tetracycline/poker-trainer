#!/usr/bin/env python3
"""B1000: independently reproduce the new formal registry ranking from all 392 frozen weights."""
import csv, hashlib, json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

D=Path("data")
NAME="nl2_hu_b1000_233_approx_frequency_priority"
def read(p): return json.loads(p.read_bytes())
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def dec(x): return Decimal(str(x))
def r6(x): return x.quantize(Decimal(".000001"), rounding=ROUND_HALF_UP)

def main():
    rp=D/"nl2_hu_multiboard_status_current.json"
    wp=D/"nl2_hu_multiboard_prerank.json"
    m=read(D/(NAME+".json"))
    assert blob(rp)==m["source_status_git_blob_sha"]
    assert blob(wp)==m["source_frozen_rank_git_blob_sha"]
    s,w=read(rp),read(wp)
    assert w["source_hands"]==m["original_pool_hands"]==2334487
    assert w["source_sha256"]==m["original_pool_stats_sha256"]
    nodes=sorted(w["nodes"], key=lambda n:n["rank_by_empirically_grounded_frequency_proxy"])
    assert len(nodes)==len(s["records"])==392
    assert [n["rank_by_empirically_grounded_frequency_proxy"] for n in nodes]==list(range(1,393))
    assert set(n["model_id"] for n in nodes)==set(s["records"])
    for n in nodes:
        r=s["records"][n["model_id"]]
        assert r["frequency_rank"]==n["rank_by_empirically_grounded_frequency_proxy"]
        assert r["solver_profile"]==n["spot"]
        assert dec(r["estimated_nl2_occurrence_opportunity_frac"])==dec(n["estimated_NL2_hand_opportunity_fraction"])
    cert=[n for n in nodes if s["records"][n["model_id"]]["label"]=="CERT-MULTIBOARD"]
    ap=[n for n in nodes if s["records"][n["model_id"]]["label"]=="APPROX"]
    assert (len(cert),len(ap),s["EST"])==(159,233,0)
    assert (s["CERT_MULTIBOARD"],s["APPROX"])==(159,233)
    assert 158 in {n["rank_by_empirically_grounded_frequency_proxy"] for n in cert}
    old=read(D/"nl2_hu_b838_234_approx_frequency_priority.json")
    assert [n["rank_by_empirically_grounded_frequency_proxy"] for n in ap]==[r["rank"] for r in old["rows"] if r["rank"]!=158]
    total=sum(dec(n["estimated_NL2_hand_opportunity_fraction"]) for n in nodes)
    cw=sum(dec(n["estimated_NL2_hand_opportunity_fraction"]) for n in cert)
    assert total==dec(m["total_unnormalized_estimated_node_opportunities_per_hand"])==Decimal("1.5293188403")
    assert cw==dec(m["certified_unnormalized_opportunities_per_hand"])
    assert r6(100*cw/total)==dec(m["current_certified_opportunity_share_pct"])==Decimal("84.833533")
    with (D/(NAME+".csv")).open(encoding="utf-8",newline="") as f: cr=list(csv.DictReader(f))
    assert len(cr)==len(m["rows"])==len(ap)
    cum=Decimal(0);high=0;first=None
    for i,(n,row,c) in enumerate(zip(ap,m["rows"],cr,strict=True),1):
        v=dec(n["estimated_NL2_hand_opportunity_fraction"]);cum+=v
        r=s["records"][n["model_id"]]
        assert (row["priority"],row["rank"],row["model_id"],row["solver_profile"],row["existing_label"])==(i,r["frequency_rank"],n["model_id"],n["spot"],"APPROX")
        assert row["action_history"]==r["abstract_action_history"] and row["preflop_text"]==r["preflop_text"]
        for key,val in zip(("estimated_per_hand_frequency_pct","model_opportunity_share_pct","cumulative_approx_share_of_all_opportunities_pct","cumulative_total_coverage_if_all_above_certified_pct"),(100*v,100*v/total,100*cum/total,100*(cw+cum)/total),strict=True):
            assert dec(row[key])==dec(c[key])==r6(val),(i,key)
        for key in ("priority","rank","model_id","solver_profile","street","preflop_text","action_history","existing_label"):
            assert str(row[key])==c[key]
        eligible=v>=Decimal(".002");high+=int(eligible)
        assert row["passes_min_0_2_pct_frequency"]==eligible and c["passes_min_0_2_pct_frequency"]==str(eligible).lower()
        if first is None and 100*(cw+cum)/total>=90: first=(i,r6(100*(cw+cum)/total))
    assert high==m["remaining_high_frequency_approx"]==29
    assert len(ap)-high==m["remaining_below_0_2_pct"]==204
    assert first==(m["theoretical_count_of_all_successful_prioritized_promotions_to_reach_90pct"],dec(m["theoretical_coverage_at_first_90pct_pct"]))
    print(json.dumps({"PASS":True,"CERT":159,"APPROX":233,"coverage_pct":str(r6(100*cw/total)),"high_approx":high,"hypothetical_first_90":first[0]}))
if __name__=="__main__": main()
