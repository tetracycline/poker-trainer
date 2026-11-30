#!/usr/bin/env python3
"""B986: freeze a concrete distinct-menu turn continuation, not a solve or certification."""
import copy, gzip, hashlib, io, json, subprocess, sys, zipfile
from decimal import Decimal
from pathlib import Path

DATA=Path("data")
REC=DATA/"solver_evidence/b986_rank142_candidate/receipt.json"
def sha(b): return hashlib.sha256(b).hexdigest()
def compact(x): return json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()
def read(p): return json.loads(Path(p).read_bytes())
def main(history_path,original_path,out):
    r=read(REC)
    def checked_zip(path,digest,size=None):
        raw=Path(path).read_bytes()
        assert sha(raw)==digest and (size is None or len(raw)==size)
        z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
        return z
    with checked_zip(history_path,r["zip_sha256"],r["zip_bytes"]) as z:
        assert z.namelist()==["b985-history.json"]
        h=json.loads(z.read("b985-history.json"))
    hits=h["literal_flop_leads"]
    turn=[x for x in hits if any(p["compatible_turn_literals"] for p in x["positions"])]
    assert (h["historical_text_blobs"],len(hits),len(turn),len(h["dynamic_entrypoint_leads"]),len(h["unreadable_blobs"]))==(2743,323,99,297,0)
    assert not h["dispatch_allowed"] and not h["cert_eligible"]
    with checked_zip(original_path,r["original_zip_sha256"]) as z:
        prefix="solver/postflop/out/ISO_BTN_CO/gto/8s8h3d"
        rawroot=z.read(prefix+"_multiboard.json")
        rawjob=z.read(prefix+"_xx_5s.job.json")
        sub=json.loads(z.read(prefix+"_xx_5s.json"))
        assert sha(rawroot)==r["original_root_sha256"] and sha(rawjob)==r["original_subgame_job_sha256"]
        root=json.loads(rawroot);job=json.loads(rawjob)
    assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==("8s8h3d","5s",950,9600,["x","x","/"])
    assert job.get("hero") is None and not job.get("locks") and not job["root_no_bet"]
    assert job["turn_oop"]==job["turn_ip"]=="50%,100%" and job["river_oop"]=="50%,100%,a"
    parent,=[n for n in root["nodes"] if n["line"]=="x x/" and n["board"].endswith("5s")]
    for i,k in enumerate(("oop_w","ip_w")):
        assert job[k]==[[hand,w] for hand,w in zip(root["hands"][i],parent["wr"][i],strict=True) if w>1e-4]
    assert [len(job[k]) for k in ("oop_w","ip_w")]==r["range_counts"]
    assert sub["rivers"]==r["source_rivers"] and 0<=sub["info"]["gto_expl_pct"]<=.5
    old=DATA/"solver_evidence/b984_b983_rank142/b983.zip"
    with checked_zip(old,"926ebf0f13018e78eb6d5f77f51517d051ffd0cc3a9fd07d5b29759d63b7121a") as z:
        b=json.loads(z.read("report.json"))
    assert b["exact_primary_ingress_pairs"]==4544 and len(b["candidate_rivers"])==37
    compatible=[x for x in b["candidate_rivers"] if x["board"][-2:] in sub["rivers"]]
    assert len(compatible)==1 and compatible[0]["board"][-2:]=="Td"
    assert {k:v["pairs"] for k,v in compatible[0]["actions"].items()}==r["candidate_upper_bound"]
    # A distinct game: original OOP menu lacked 33% on turn and 75% on river.
    # Preserve all original alternatives and original frozen flop range; do not rerun the old job.
    new=copy.deepcopy(job)
    new.update(turn_oop="33%,50%,100%",river_oop="50%,75%,100%,a",out="turn.json",target_pct=.45,iters=max(2000,new["iters"]))
    new["extract"].append(dict(prefix=["b33","c","Td"],street=True))
    assert sha(compact(new))==r["candidate_gto_job_sha256"]
    assert set(k for k in new if new[k]!=job[k])=={"turn_oop","river_oop","out","target_pct","iters","extract"}
    bet=(job["pot"]*33+50)//100
    assert (bet,job["pot"]+2*bet,job["stack"]-bet)==(314,1578,9286)
    # Narrow historical workflow leads to exact-profile or ambiguous indirect entrypoints.
    # This does not clear dynamic dispatches; keep the native gate closed.
    workflows=[x for x in turn if any(p.startswith(".github/workflows/") for p in x["paths"])]
    assert len(workflows)==31
    def content(x):
        return subprocess.check_output(["git","cat-file","blob",x["blob_sha"]]).decode()
    exact=[dict(blob_sha=x["blob_sha"],paths=x["paths"]) for x in workflows if "ISO_BTN_CO" in content(x)]
    dynamic=[dict(blob_sha=x["blob_sha"],paths=x["paths"]) for x in h["dynamic_entrypoint_leads"] if "ISO_BTN_CO" in content(x)]
    reg=read(DATA/"nl2_hu_multiboard_status_current.json")["records"]
    rows=list(reg.values());c=[x for x in rows if x["label"]=="CERT-MULTIBOARD"];a=[x for x in rows if x["label"]=="APPROX"]
    w=lambda xs:sum(Decimal(str(x["estimated_nl2_occurrence_opportunity_frac"])) for x in xs)
    cov=str((100*w(c)/w(rows)).quantize(Decimal(".000001")))
    assert (len(c),len(a),cov,sum(x["estimated_nl2_occurrence_opportunity_frac"]>=.002 for x in a))==(158,234,"84.700987",30)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/"candidate-gto-job.json").write_bytes(compact(new))
    report=dict(rank=142,old_history_sha256=r["zip_sha256"],candidate_job_sha256=sha(compact(new)),candidate_river="Td",old_compatible_upper_bounds=compatible[0]["actions"],literal_exact_profile_workflows=exact,dynamic_exact_profile_leads=dynamic,coverage_pct=cov,dispatch_allowed=False,cert_eligible=False,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,limitations=["No actual b33/c or river policy yet","Dynamic/history dispatch identity unresolved","Corrected street-specific EXP_OOP not yet generated or validated"])
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if not isinstance(v,list)}))
if __name__=="__main__":main(*sys.argv[1:])
