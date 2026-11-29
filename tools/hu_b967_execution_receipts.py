#!/usr/bin/env python3
"""B967: collect actual historical job/attempt receipts for the 58 non-audit
entrypoints in B965; do not execute historical code or launch a native solve.
A missing or silent log is NOT evidence that an invocation did not occur.
"""
import collections, concurrent.futures, json, os, re, sys
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b965_rank92_dispatch_scope import canonical

BASE="832d7caac1ff7f9705e0e03335a1a2dbb98c36b5"
ARCH=Path("data/solver_evidence/b966_b965_archive")
SCOPE_SHA="3ddacf1b0142897fca6e3778525432ebcc399e1ea3ef159cd9c67a75daff35ac"
INVENTORY_SHA="787d92dd1d8dc1df0b4bde53dd9eae51988eec5a208c3d0c03b79f43c63a0368"
ANSI=re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
TIME=re.compile(r"^\d{4}-\d\d-\d\dT\S+\s+")
CARD=r"[2-9TJQKA][cdhs]"
FLOP=re.compile(r"^(?:"+CARD+r"){3}$")
TURN=re.compile(r"^"+CARD+r"$")
DRIVER=re.compile(r"(?:^|[/\s\"'])pfdriver(?:\.exe)?(?:$|[\s\"'])|cargo\s+(?:run|build)|--driver\b|/dispatches\b|(?:^|\s)gh\s+workflow\s+run\b",re.I)
HASH=re.compile(r"^[0-9a-f]{64}$")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)

def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

def read_pinned(path,digest):
    raw=path.read_bytes()
    assert sha(raw)==digest,path
    return json.loads(raw)

def pages(path,key):
    results=[];expected=None
    for page in range(1,11):
        r=api(path+("&" if "?" in path else "?")+"per_page=100&page="+str(page))
        if expected is None:expected=r["total_count"]
        assert r["total_count"]==expected,(path,"changed collection")
        results.extend(r[key])
        if len(results)>=expected:break
    assert len(results)==expected and len({x["id"] for x in results})==expected,(path,"incomplete pagination")
    return results

def pairs(obj,targets,loc="$",flop=None):
    # Only parse actual machine-readable JSON receipts. A target mentioned in
    # an input preflight or audit is not a native execution receipt.
    if isinstance(obj,dict):
        f=obj.get("flop",flop);t=obj.get("turn")
        if isinstance(f,str) and isinstance(t,str) and FLOP.fullmatch(f) and TURN.fullmatch(t) and len(set([f[:2],f[2:4],f[4:],t]))==4:
            key=canonical(f,t)
            if key in targets:
                yield dict(path=loc,flop=f,turn=t,canonical=key,job_sha256=obj.get("job_sha256") if isinstance(obj.get("job_sha256"),str) and HASH.fullmatch(obj["job_sha256"]) else None)
        for k,v in obj.items():
            yield from pairs(v,targets,loc+"."+str(k),f)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):yield from pairs(v,targets,loc+"["+str(i)+"]",flop)

def read_log(job,targets):
    jid=job["id"]
    out={k:job.get(k) for k in ("id","name","run_attempt","status","conclusion","head_sha","started_at","completed_at")}
    out["steps"]=[{k:s.get(k) for k in ("number","name","status","conclusion","started_at","completed_at")} for s in job.get("steps",[])]
    try:
        raw=api("/actions/jobs/"+str(jid)+"/logs",raw=True)
        assert isinstance(raw,bytes) and len(raw)>0
        out.update(log_bytes=len(raw),log_sha256=sha(raw))
        if len(raw)>32*1024*1024:
            out["gap"]="log exceeds bounded parser size";return out
        markers=[];matches=[];receipts=[]
        for n,line in enumerate(raw.decode("utf-8",errors="replace").splitlines(),1):
            line=TIME.sub("",ANSI.sub("",line)).strip()
            if DRIVER.search(line):
                # Record only a marker class, line number and hash, not raw logs
                # (which may contain unrelated output or sensitive values).
                markers.append(dict(line=n,line_sha256=sha(line.encode()),kind="native_or_dispatch_text"))
            if not line.startswith(("{","[")):continue
            try:obj=json.loads(line)
            except (ValueError,RecursionError):continue
            if isinstance(obj,dict):
                meta={k:obj[k] for k in ("native_solves","cert_promotions","can_dispatch_native","global_history_clearance","native_invocations") if k in obj and isinstance(obj[k],(bool,int))}
                if meta:receipts.append(dict(line=n,**meta))
            for p in pairs(obj,targets):
                matches.append(dict(line=n,**p))
        out.update(driver_text_count=len(markers),driver_text=markers[:200],candidate_receipts=matches,explicit_counters=receipts)
        if len(markers)>200:out["gap"]="marker list truncated"
    except Exception as e:
        # No error bodies, log text or token material is persisted.
        out["gap"]=type(e).__name__+":"+str(getattr(e,"code","unavailable"))
    return out

def review(row,targets):
    rid=row["run"];head=row["head"]
    out=dict(run=rid,head=head,workflow=row["path"],workflow_blob=row["workflow_blob"],source_entrypoints=row["entrypoints"],historical_conclusion=row["conclusion"])
    try:
        run=api("/actions/runs/"+str(rid))
        assert (run["head_sha"],run["head_branch"],run["status"])==(head,BRANCH,"completed")
        assert git("rev-parse",head+":"+row["path"])==row["workflow_blob"]
        for path,pin in row["entrypoints"].items():assert git("rev-parse",head+":"+path)==pin["blob"]
        out["attempts"]=run["run_attempt"]
        jobs=pages("/actions/runs/"+str(rid)+"/jobs?filter=all","jobs")
        assert all(j["head_sha"]==head and j["status"]=="completed" for j in jobs)
        out["jobs"]=[read_log(j,targets) for j in jobs]
        arts=pages("/actions/runs/"+str(rid)+"/artifacts","artifacts")
        out["artifacts"]=[{k:a.get(k) for k in ("id","name","digest","size_in_bytes","expired","workflow_run")} for a in arts]
        if not jobs or any(j.get("gap") for j in out["jobs"]):out["gap"]="one or more historical job logs unavailable/incomplete"
        if set(j.get("run_attempt") for j in jobs if j.get("run_attempt"))!=set(range(1,run["run_attempt"]+1)):
            out["gap"]="attempt coverage incomplete or missing metadata"
        out["driver_text_leads"]=sum(j.get("driver_text_count",0) for j in out["jobs"])
        out["target_mentions"]=sum(len(j.get("candidate_receipts",[])) for j in out["jobs"])
        out["target_job_hash_matches"]=[dict(job=j["id"],**m) for j in out["jobs"] for m in j.get("candidate_receipts",[]) if m.get("job_sha256") and m["job_sha256"]==targets[m["canonical"]]["job_sha256"]]
    except Exception as e:
        out["gap"]=type(e).__name__+":"+str(getattr(e,"code","unavailable"))
    out["native_history_clearance"]=False
    return out

def main(out):
    head=guard();cov=coverage()
    scope=read_pinned(ARCH/"scope.json",SCOPE_SHA)
    inv=read_pinned(ARCH/"transitive-inventory.json",INVENTORY_SHA)
    assert scope["coverage"]==inv["coverage"]==cov and len(scope["targets"])==4
    rows=[r for r in scope["runs"] if r["classification"]=="ENTRYPOINT_REVIEW_REQUIRED"]
    assert len(rows)==58 and {r["run"] for r in rows}==set(scope["entrypoint_review_remaining"])
    assert all(r["run"] in {x["run"] for x in inv["runs"]} for r in rows)
    targets=scope["targets"]
    out.mkdir(parents=True,exist_ok=False)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures=[executor.submit(review,r,targets) for r in rows]
        result=[f.result() for f in futures]
    summary=dict(historical_runs=len(result),jobs=sum(len(r.get("jobs",[])) for r in result),
        log_digests=sum(bool(j.get("log_sha256")) for r in result for j in r.get("jobs",[])),
        runs_with_gaps=sum(bool(r.get("gap")) for r in result),
        driver_text_lead_runs=sum(bool(r.get("driver_text_leads")) for r in result),
        target_mention_runs=sum(bool(r.get("target_mentions")) for r in result),
        target_job_hash_match_runs=sum(bool(r.get("target_job_hash_matches")) for r in result),
        artifacts=sum(len(r.get("artifacts",[])) for r in result))
    report=dict(parent=head,coverage=cov,summary=summary,runs=result,
        can_dispatch_native=False,global_history_clearance=False,
        limitations=["58 non-audit source workflows only; 101 full-audit entries are not globally cleared.",
        "Text markers and JSON target mentions may be dry-run preflights, not actual driver invocations.",
        "All attempts and artifact metadata inventoried where API supports them; missing logs are blockers, not negative proof.",
        "Do not rerun prior work or promote any board from this report."],**ZERO)
    (out/"execution-receipts.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(coverage=cov,summary=summary,can_dispatch_native=False)))
    assert coverage()==cov
if __name__=="__main__":main(Path(sys.argv[1]))
