#!/usr/bin/env python3
"""B987: reproduce a measured-only partial EXP_OOP job from the frozen B986 GTO.
Configuration preflight, not a solved strategy; no solver invocation or registry mutation.
"""
import copy, hashlib, io, json, re, subprocess, sys, zipfile
from decimal import Decimal
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def compact(v): return json.dumps(v,ensure_ascii=False,separators=(",",":")).encode()
def read(p): return json.loads(Path(p).read_bytes())
def main(archive, solver, out):
    r=read("data/solver_evidence/b987_rank142_measured_candidate/receipt.json")
    raw=Path(archive).read_bytes()
    assert len(raw)==r["b986_zip_bytes"] and sha(raw)==r["b986_zip_sha256"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and sorted(z.namelist())==["candidate-gto-job.json","report.json"]
        graw=z.read("candidate-gto-job.json"); h=json.loads(z.read("report.json"))
    assert sha(graw)==r["gto_job_sha256"]==h["candidate_job_sha256"]
    assert h["rank"]==142 and not h["dispatch_allowed"] and not h["cert_eligible"]
    assert len(h["dynamic_exact_profile_leads"])==r["dynamic_exact_profile_leads"]
    g=json.loads(graw)
    assert (g["flop"],g["turn"],g["line0"],g["pot"],g["stack"])==("8s8h3d","5s",["x","x","/"],950,9600)
    assert (g["turn_oop"],g["river_oop"])==("33%,50%,100%","50%,75%,100%,a")
    assert g.get("hero") is None and not g.get("locks") and not g["root_no_bet"]
    assert dict(prefix=["b33","c","Td"],street=True) in g["extract"]
    assert [len(g[x]) for x in ("oop_w","ip_w")]==[470,223]
    assert subprocess.check_output(["git","-C",solver,"rev-parse","HEAD"],text=True).strip()==r["solver_pin"]
    praw=(Path(solver)/"inputs/pool_stats.json").read_bytes()
    assert sha(praw)==r["pool_sha256"]
    pool=json.loads(praw)["NL2"]; assert pool["hands"]==2334487
    # Only measured response marginals: no assumed checked-to bet frequency,
    # no empirical private-combo claim, no flop lock on the reused GTO root.
    bins={"b33":"≤33%","b50":"34-55%","b75":"56-80%","b100":"81-110%"}
    rules=[]; records=[]
    for s in (2,3):
        p=pool["HU_facing_bet"][str(s)]
        for t in (*bins,"r"):
            v=p["bettor_vs_raise"] if t=="r" else p["by_size"][bins[t]]
            assert v["n"]>=500 and 0<=v["fold"]+v["raise"]<=100
            pat=rf"^(?:[^/]*/){{{s-1}}}(?:[^/]+ )?{t}$"
            rule={"pat":pat,"fold":v["fold"]/100,"raise":v["raise"]/100}
            rules.append(rule)
            records.append(dict(street=s,token=t,n=v["n"],fold=rule["fold"],raise_rate=rule["raise"],pat=pat,
                source=f"NL2.HU_facing_bet[{s}]."+("bettor_vs_raise" if t=="r" else f"by_size[{bins[t]}]"),
                scope="POOLED_STREET_SIZE_MARGINAL_NOT_ISO_CONDITIONAL_NOT_PRIVATE_COMBO"))
    assert len(rules)==10
    def matches(line): return [x for x in records if re.search(x["pat"],line)]
    tests=[]
    for s in (1,2,3):
        for t in (*bins,"r"):
            line="x x/"*(s-1)+("b50 " if t=="r" else "")+t
            m=matches(line)
            assert len(m)==int(s>1) and (not m or (m[0]["street"],m[0]["token"])==(s,t))
            tests.append(dict(line=line,matched=m))
    for line in ("x x/","x x/x","x x/b33 c/","x x/b33 c/x"):
        assert not matches(line)
    for line,s,t,key in (("x x/b33",2,"b33","turn_b33"),("x x/b33 c/b75",3,"b75","river_b75")):
        m=matches(line); assert len(m)==1 and (m[0]["street"],m[0]["token"])==(s,t)
        v=pool["HU_facing_bet"][str(s)]["by_size"][bins[t]]
        assert r[key]==dict(n=v["n"],fold_pct=v["fold"],raise_pct=v["raise"])
    e=copy.deepcopy(g);e.update(hero=0,locks=rules)
    assert set(e)-set(g)=={"hero","locks"} and all(e[k]==g[k] for k in g)
    assert sha(compact(e))==r["exp_job_sha256"]
    # GTO and EXP are separate native jobs only after dedup. No old policy or
    # reach bound is converted into a solved strategy by the preflight.
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    rows=list(reg.values()); cert=[x for x in rows if x["label"]=="CERT-MULTIBOARD"];approx=[x for x in rows if x["label"]=="APPROX"]
    w=lambda xs:sum(Decimal(str(x["estimated_nl2_occurrence_opportunity_frac"])) for x in xs)
    assert len(cert)+len(approx)==len(rows)==392
    cov=str((100*w(cert)/w(rows)).quantize(Decimal(".000001")))
    high=sum(x["estimated_nl2_occurrence_opportunity_frac"]>=.002 for x in approx)
    target=[x for x in rows if x["frequency_rank"]==142]
    assert len(target)==1 and target[0]["label"]=="APPROX"
    assert target[0]["solver_profile"]=="ISO_BTN_CO" and target[0]["street"]==2
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/"candidate-gto-job.json").write_bytes(graw)
    (out/"candidate-exp-oop-job.json").write_bytes(compact(e))
    report=dict(rank=142,gto_job_sha256=sha(graw),exp_job_sha256=sha(compact(e)),hero=0,lock_records=records,street_regression=tests,
      coverage_pct=cov,CERT=len(cert),APPROX=len(approx),high_approx=high,
      dynamic_history_leads_remaining=len(h["dynamic_exact_profile_leads"]),dispatch_allowed=False,cert_eligible=False,
      native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
      limitations=["Historical indirect dispatch identity not fully resolved","No actual GTO or EXP b33/c result yet","Only pooled response marginals; unmatched nodes remain unlocked","Driver-applied lock statistics, convergence and joint exact reach mandatory after native solve"])
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if not isinstance(v,list)},ensure_ascii=False))
if __name__=="__main__": main(*sys.argv[1:])
