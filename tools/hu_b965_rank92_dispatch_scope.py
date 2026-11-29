#!/usr/bin/env python3
"""B965: inventory every recorded post-B904 workflow at its own historical SHA.
No native invocation, no rerun, no registry or branch mutation.
An absent CLI marker is not a proof that imported code never invokes a solver.
"""
import json, os, re, subprocess, sys, itertools, urllib.parse
from pathlib import Path
import yaml
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage

BASE="ef74f294fef4e28cd68c102eaaf5f4a8906166e6"
START="dc4bf172fef6dc383859d614807a2bccc044cbb8"
WINDOW="2026-11-27T02:55:14Z..2026-11-29T17:46:20Z"
E=Path("data/solver_evidence/b964_b963_archive")
FULL=".github/workflows/nl2-hu-full-batch-audit.yml"
NATIVE={
 46167750321:("6f3f0efbf0f8ed4decd19f88534f619a94a64070",
              "tools/hu_b941_frozen_turns.py",None,
              [("7h6h2c","3c"),("7h6h2c","4c"),("8h7h3c","2c"),("8h7h3c","4c")]),
 46213317769:("9c6b2da40faceb044b580dbf070e6d7aaae6b464",
              "tools/hu_b950_rank136_low_turn.py","3536beaa1b71e42265f9bc524093e0377e0a1b14",[("Ah7d4c","3s")]),
 46227357340:("c204b31091993422d12493a950a6c6313a6ce08d",
              "tools/hu_b953_rank139_third.py","f905fb633e07e56778c03c225e3a119aeb49515b",[("7s5h3d","6c")]),
 46231124622:("b2b5f75c6adfceabda87374043b2be7cd8fe4b49",
              "tools/hu_b954_rank139_third.py","82887e43ac94430c938f27be270c66d01c7f7421",[("7s5h3d","6c")]),
}
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)

def read(p): return json.loads(Path(p).read_bytes())
def show(ref,path): return subprocess.check_output(["git","show",ref+":"+path])
def blob(ref,path): return git("rev-parse",ref+":"+path)
def canonical(f,t):
    cs=[f[i:i+2] for i in (0,2,4)]
    assert len(f)==6 and len(t)==2 and len(set(cs+[t]))==4
    return min("".join(sorted(c[0]+m[c[1]] for c in cs))+"/"+t[0]+m[t[1]]
               for perm in itertools.permutations("cdhs") for m in [dict(zip("cdhs",perm))])
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

def main(out):
    h=guard();cov=coverage()
    receipts=read(E/"receipts.json");hist=read(E/"history-delta.json")
    assert receipts["coverage"]==cov and not hist["errors"] and not hist["collision_leads"]
    assert not hist["can_dispatch_native"] and not hist["global_history_clearance"]
    assert hist["history_start"]==START
    targets=receipts["targets"];deny=set(receipts["original_native_denylist"])
    assert len(targets)==4 and len(deny)==16
    for key,row in targets.items():
        raw=(E/row["file"]).read_bytes();j=json.loads(raw)
        assert sha(raw)==row["job_sha256"] and sha(raw) not in deny
        assert key==canonical(j["flop"],j["turn"])
        assert (j["pot"],j["stack"],j["line0"])==(1100,9475,["x","b50","c","/"])
        assert not row["can_dispatch_native"] and not j.get("locks")
    leads={x["commit"] for rows in hist["post_b905_ancestor_matches"].values() for x in rows}
    assert len(leads)==14
    for c in leads: subprocess.run(["git","merge-base","--is-ancestor",c,BASE],check=True)
    low=read("data/solver_evidence/b942_b941_negative_archive/receipts.json")
    assert len(low["rows"])==4 and all(x["negative_stage"]=="ZERO_GTO_RENDERED_ACTION_WITNESSES" for x in low["rows"])
    assert {x["job_sha256"] for x in low["rows"]}<=deny
    old=read("data/solver_evidence/b940_import_dispatch_identity/run-scope.json")
    assert old["dispatch_inventory_complete"] and not old["remaining"] and not old["global_history_clearance"]
    # Fixed historical interval, two pages, once only; never wait for or poll a run.
    runs=[]
    for page in (1,2):
        q=urllib.parse.urlencode(dict(branch=BRANCH,created=WINDOW,per_page=100,page=page))
        response=api("/actions/runs?"+q)
        assert response["total_count"]==163
        runs.extend(response["workflow_runs"])
    assert len(runs)==len({r["id"] for r in runs})==163
    assert all(r["status"]=="completed" and r["head_branch"]==BRANCH for r in runs)
    result=[];unknown=[];direct=[]
    for r in runs:
        rid=r["id"];ref=r["head_sha"];path=r["path"]
        subprocess.run(["git","merge-base","--is-ancestor",ref,BASE],check=True)
        # Never execute old code. Inspect its pinned bytes, not the present-day file.
        raw=show(ref,path);w=yaml.safe_load(raw)
        wb=blob(ref,path);commands=[];uses=[];entries={}
        for jobname,job in w["jobs"].items():
            if "uses" in job:uses.append(job["uses"])
            for step in job.get("steps",[]):
                if "uses" in step:uses.append(step["uses"])
                if "run" in step:
                    cmd=step["run"];commands.append(dict(job=jobname,step=step.get("name"),run=cmd))
                    for entry in set(re.findall(r"tools/[\w./-]+\.(?:py|sh|cjs|js)",cmd)):
                        entries[entry]=dict(blob=blob(ref,entry),sha256=sha(show(ref,entry)))
        text="\n".join(x["run"] for x in commands)
        markers=[x.strip() for x in text.splitlines() if re.search(r"cargo\s+build|--driver\b|pfdriver/target|postflop-solver\.git|(?:^|\s)workflow\s+run\b",x,re.I)]
        reusable=[x for x in uses if ".github/workflows/" in x]
        classification="ENTRYPOINT_REVIEW_REQUIRED"
        if rid in NATIVE:
            b,entry,sb,boards=NATIVE[rid]
            assert wb==b and entry in entries and markers
            if sb:assert entries[entry]["blob"]==sb
            if rid==46167750321:
                matrix=w["jobs"]["solve"]["strategy"]["matrix"]["include"]
                assert [(x["flop"],x["turn"]) for x in matrix]==boards
            else:
                src=show(ref,entry).decode()
                f,t=boards[0]
                assert re.search(r'\bFLOP\s*=\s*"'+f+r'"',src) and re.search(r'\bTURN\s*=\s*"'+t+r'"',src)
            assert not {canonical(f,t) for f,t in boards}&set(targets)
            classification="EXPLICIT_NATIVE_ENTRYPOINT_DISJOINT_FIXED_FLOP_TURN"
            direct.append(dict(run=rid,boards=boards,entrypoint=entry,source_blob=entries[entry]["blob"]))
        elif path==FULL and not markers and not reusable:
            classification="FULL_AUDIT_ENTRYPOINT_ONLY"
        elif markers or reusable:
            classification="UNREVIEWED_POSSIBLE_NATIVE_ENTRYPOINT"
            unknown.append(rid)
        # A wrapper may invoke a driver indirectly. Do not infer read-only from a title.
        result.append(dict(run=rid,head=ref,path=path,workflow_blob=wb,workflow_sha256=sha(raw),
            conclusion=r["conclusion"],named_history_lead=ref in leads,classification=classification,
            driver_markers=markers,reusable_workflows=reusable,entrypoints=entries,commands=commands,uses=uses))
    assert {x["run"] for x in direct}==set(NATIVE)
    represented={x["head"] for x in result if x["named_history_lead"]}
    remaining_leads=sorted(leads-represented)
    report=dict(parent=h,coverage=cov,window=WINDOW,total_runs=len(runs),named_leads=len(leads),
        named_leads_without_run=remaining_leads,known_disjoint_explicit_native=direct,
        unknown_explicit_native=unknown,entrypoint_review_remaining=[x["run"] for x in result if x["classification"]=="ENTRYPOINT_REVIEW_REQUIRED"],
        targets=targets,original_native_denylist=sorted(deny),runs=result,
        prior_scope="B940 old low-turn inventory only; not a global clearance for new Ac/Ad candidates",
        global_history_clearance=False,can_dispatch_native=False,**ZERO)
    out.mkdir(parents=True,exist_ok=False)
    (out/"scope.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("total_runs","named_leads","named_leads_without_run","known_disjoint_explicit_native","unknown_explicit_native","entrypoint_review_remaining","coverage","can_dispatch_native")}))
if __name__=="__main__":main(Path(sys.argv[1]))
