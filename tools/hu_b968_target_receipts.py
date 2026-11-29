#!/usr/bin/env python3
"""B968: archive the completed B967 receipt, resolve its only target mention,
and examine the one remaining pinned full-audit workflow group. No native
execution or ref updates. This is exact-candidate dedup evidence, not CERT."""
import base64, collections, concurrent.futures, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b967_execution_receipts import review, pairs, TIME, ANSI, ZERO, SCOPE_SHA, read_pinned
from hu_b965_rank92_dispatch_scope import canonical

BASE="4c74689f0f5cb78c070d1dfd7c535187131d44e7"
RUN=46303792468
AUDIT=46303792407
ART=15327685126
DIGEST="128693f0548c833bd9465d57ab7ddabed054417a944bfc0e337c7ef99baae750"
PREFIX=Path("data/solver_evidence/b968_b967_archive")
SCOPE=Path("data/solver_evidence/b966_b965_archive/scope.json")
MENTION_RUN=46275134878
MENTION_JOBS={141384568110:"8h7h3c",141384568316:"7h6h2c"}
MENTION_HEAD="17ec5475cb952eb4262978e2d3d03733c470f689"

def dump(p,obj): p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"]; p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

def resolve_mention(report,targets):
    hit=[x for x in report["runs"] if x["target_mentions"]]
    assert len(hit)==1 and (hit[0]["run"],hit[0]["head"])==(MENTION_RUN,MENTION_HEAD)
    r=hit[0]
    assert r["workflow_blob"]=="d42eb027418ca37e1f492bc5abf7e6125d35b64a"
    assert git("rev-parse",MENTION_HEAD+":"+r["workflow"])==r["workflow_blob"]
    assert r["driver_text_leads"]==0 and not r["target_job_hash_matches"]
    selected=[j for j in r["jobs"] if j["candidate_receipts"]]
    assert {j["id"] for j in selected}==set(MENTION_JOBS)
    evidence=[]; seen=set()
    for job in selected:
        jid=job["id"]; raw=api("/actions/jobs/"+str(jid)+"/logs",raw=True)
        assert sha(raw)==job["log_sha256"] and len(raw)==job["log_bytes"]
        lines=raw.decode("utf-8",errors="replace").splitlines()
        locations={m["line"] for m in job["candidate_receipts"]}
        assert len(locations)==1
        n=locations.pop()
        line=TIME.sub("",ANSI.sub("",lines[n-1])).strip()
        obj=json.loads(line)
        assert obj["flop"]==MENTION_JOBS[jid] and obj["can_dispatch_native"] is False
        assert obj["original_exact"]==3 and obj["archive_errors"]==0 and not obj["collision_leads"]
        assert {x["turn"] for x in obj["candidates"]}=={"Ac","Ad"}
        assert all(x["boundary_pass"] and x["exact_heldout"]==3 for x in obj["candidates"])
        m=list(pairs(obj,targets))
        assert len(m)==2 and all(x["job_sha256"] is None for x in m)
        seen.update(x["canonical"] for x in m)
        evidence.append(dict(job=jid,log_sha256=sha(raw),line=n,line_sha256=sha(line.encode()),
          flop=obj["flop"],candidate_turns=["Ac","Ad"],kind="B963_BOUNDARY_PREFLIGHT_NOT_NATIVE_EXECUTION"))
    assert seen==set(targets)
    return evidence

def old_scope_exact(targets):
    old=Path("data/solver_evidence/b940_import_dispatch_identity/run-scope.json")
    assert git("hash-object",str(old))=="145abd610d140aa7f97c3604e4d10b1e3a45bf8b"
    obj=json.loads(old.read_bytes())
    assert obj["dispatch_inventory_complete"] and not obj["remaining"]
    matches=[]; count=0
    def walk(x):
        nonlocal count
        if isinstance(x,dict):
            f,t=x.get("flop"),x.get("turn")
            if isinstance(f,str) and len(f)==6 and isinstance(t,str) and len(t)==2:
                try: k=canonical(f,t)
                except (AssertionError,ValueError): k=None
                count+=1
                if k in targets or x.get("job_sha256") in {v["job_sha256"] for v in targets.values()}:
                    matches.append(dict(flop=f,turn=t,job_sha256=x.get("job_sha256"),canonical=k))
            for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    # Old original execution identities only, never re-run old jobs.
    walk(obj["closed_run_scopes"]); walk(obj["closed_artifact_scopes"])
    return dict(compared_old_identity_records=count,matches=matches,scope_blob=git("hash-object",str(old)),
      limitation="Only the recorded B940 original-source identities, not all historical native executions.")

def prepare(out):
    h=guard(); cov=coverage(); assert not git("status","--porcelain")
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART)); w=a["workflow_run"]
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B967-historical-execution-receipts","sha256:"+DIGEST,False,36487)
    assert (w["id"],w["head_sha"],w["head_branch"])==(RUN,BASE,BRANCH)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==DIGEST and len(raw)==36487
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["execution-receipts.json"]
        rb=z.read("execution-receipts.json")
    report=json.loads(rb); scope=read_pinned(SCOPE,SCOPE_SHA); targets=scope["targets"]
    assert report["parent"]==BASE and report["coverage"]==scope["coverage"]==cov
    assert report["summary"]==dict(historical_runs=58,jobs=97,log_digests=97,runs_with_gaps=0,driver_text_lead_runs=0,target_mention_runs=1,target_job_hash_match_runs=0,artifacts=79)
    assert all(report[k]==v for k,v in ZERO.items()) and not report["can_dispatch_native"]
    assert {x["run"] for x in report["runs"]}==set(scope["entrypoint_review_remaining"])
    resolved=resolve_mention(report,targets); old=old_scope_exact(targets)
    rows=[x for x in scope["runs"] if x["classification"]=="FULL_AUDIT_ENTRYPOINT_ONLY"]
    assert len(rows)==101 and len({x["run"] for x in rows})==101
    fingerprints={(x["workflow_blob"],tuple(sorted((p,v["blob"]) for p,v in x["entrypoints"].items()))) for x in rows}
    assert len(fingerprints)==1 and next(iter(fingerprints))[0]=="5bdfa177cd4f0edac118fa3a9f87affe81c62973"
    # Only the remaining finite group, never repeat the 58 B967 receipts.
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results=list(ex.map(lambda r:review(r,targets),rows))
    gaps=[r["run"] for r in results if r.get("gap")]
    leads=[r["run"] for r in results if r.get("driver_text_leads") or r.get("target_mentions")]
    collisions=[r["run"] for r in results if r.get("target_job_hash_matches")]
    summary=dict(full_audit_runs=len(results),same_workflow_entrypoint_fingerprints=len(fingerprints),
       jobs=sum(len(r.get("jobs",[])) for r in results),
       log_digests=sum(bool(j.get("log_sha256")) for r in results for j in r.get("jobs",[])),
       gaps=gaps,leads=leads,target_job_hash_collision_runs=collisions,
       b967_only_mention_resolved_as_preflight=True,old_scope=old)
    receipt=dict(parent=h,coverage=cov,summary=summary,full_audit_receipts=results,preflight_mentions=resolved,
      prior_run_scope=scope["window"],source_zip_sha256=DIGEST,source_runs=runs,artifact=a,
      can_dispatch_native=False,global_history_clearance=False,**ZERO,
      limitations=["Exact historical job hashes, board mentions and executed audit entrypoints only.",
        "No solver rerun, no promotion; silence in logs is not universal evidence of no native execution.",
        "Four turn jobs span only two distinct original flops, not four independent CERT boards.",
        "Any remaining decision must name a concrete missing source or identity; do not repeat generic scans."])
    PREFIX.mkdir(parents=True,exist_ok=False); out.mkdir(parents=True,exist_ok=False)
    (PREFIX/"b967.zip").write_bytes(raw)
    (PREFIX/"execution-receipts.json").write_bytes(rb)
    dump(PREFIX/"target-receipts.json",receipt)
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},summary=summary,**ZERO))
    print(json.dumps(dict(coverage=cov,summary=summary,can_dispatch_native=False)))
    assert coverage()==cov

def upload(out):
    h=guard(); p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==3
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes(); assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"]
        assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B968 archive verified B967 and exact remaining rank92 receipts; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    result=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",result); print(json.dumps(result))

if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
