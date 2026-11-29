#!/usr/bin/env python3
"""B966: archive B965 and inventory transitive historical entrypoints without running them.
This is a static source-review worklist, not a native-dispatch clearance.
"""
import ast, base64, collections, functools, hashlib, io, json, os, posixpath, re, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage

BASE="0acc055b714d520f4974ee047aee9cbb140c33b1"
RUN=46291800512
AUDIT=46291800436
ART=15322546219
DIGEST="c779fa549c15b462f935c3726d9dfde19434e7cf55e3966f17622cdc0b03135e"
PREFIX=Path("data/solver_evidence/b966_b965_archive")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
CODE=re.compile(r"tools/[\w./-]+\.(?:py|sh|cjs|mjs|js|rs)")
RISK=re.compile(r"pfdriver|postflop-solver|cargo\s+build|--driver\b|workflow_dispatch|workflow\s+run\b|/dispatches\b|subprocess\.|child_process|execFile|spawn(?:Sync)?\s*\(|os\.system|os\.popen|importlib|\beval\s*\(|\bexec\s*\(",re.I)
LAUNCH=re.compile(r"pfdriver|--driver\b|postflop-solver|cargo\s+build|/dispatches\b|workflow\s+run\b",re.I)
FULL=".github/workflows/nl2-hu-full-batch-audit.yml"

def dump(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

@functools.lru_cache(maxsize=None)
def blob(ref,path):
    x=subprocess.run(["git","rev-parse","--verify",ref+":"+path],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    return x.stdout.strip() if x.returncode==0 else None

@functools.lru_cache(maxsize=None)
def contents(oid):return subprocess.check_output(["git","cat-file","blob",oid]).decode("utf-8")

def local_path(ref,p):
    p=posixpath.normpath(p)
    return p if not p.startswith(("../","/")) and blob(ref,p) else None

def analyze(ref,path):
    oid=blob(ref,path);assert oid,(ref,path)
    text=contents(oid)
    refs=set(CODE.findall(text))
    unresolved=[];calls=[];imports=[]
    # Literal relative JS dependencies, including UI VM sources where statically named.
    if path.endswith((".js",".cjs",".mjs")):
        for m in re.finditer(r"""(?:require\s*\(\s*|from\s+)['"]([^'"]+)['"]""",text):
            p=m.group(1)
            if p.startswith("."):
                root=posixpath.join(posixpath.dirname(path),p)
                candidates=[root,root+".js",root+".cjs",root+"/index.js"]
                found=[q for q in candidates if local_path(ref,q)]
                if found:refs.add(found[0])
                else:unresolved.append(dict(kind="relative_js_import",name=p))
    if path.endswith(".py"):
        try:tree=ast.parse(text,filename=path)
        except SyntaxError as e:
            unresolved.append(dict(kind="parse_error",name=str(e)));tree=None
        if tree:
            for n in ast.walk(tree):
                names=[]
                if isinstance(n,ast.Import):names=[a.name for a in n.names]
                elif isinstance(n,ast.ImportFrom) and n.module:names=[n.module]
                for name in names:
                    rel=name.replace(".","/")
                    candidates=[posixpath.join(posixpath.dirname(path),rel+".py"),"tools/"+rel+".py",rel+".py",
                                posixpath.join(posixpath.dirname(path),rel,"__init__.py")]
                    found=[q for q in candidates if local_path(ref,q)]
                    if found:refs.add(found[0]);imports.append(dict(line=n.lineno,module=name,source=found[0]))
                    elif name.startswith(("hu_","solve_hu","nl2_")):
                        unresolved.append(dict(kind="unresolved_local_import",name=name,line=n.lineno))
                if isinstance(n,ast.Call):
                    name=ast.unparse(n.func)
                    if RISK.search(name) or name in ("run","Popen","check_call","check_output","system","popen","__import__"):
                        calls.append(dict(line=n.lineno,call=ast.unparse(n)[:1200]))
    hits=[dict(line=i,source=line.strip()[:1200],launch_literal=bool(LAUNCH.search(line)))
          for i,line in enumerate(text.splitlines(),1) if RISK.search(line)]
    children=[]
    for p in sorted(refs):
        q=local_path(ref,p)
        if q and q.endswith((".py",".js",".cjs",".mjs",".sh",".rs")):children.append(q)
        elif not q:unresolved.append(dict(kind="literal_path_missing",name=p))
    return dict(path=path,blob=oid,source_sha256=sha(text.encode()),children=sorted(set(children)),imports=imports,calls=calls,markers=hits,unresolved=unresolved)

def inventory(scope):
    # Per historical ref, resolve the actual dependency blobs. Never execute source.
    # Source data are cached by exact git object; read-only Git commands only.
    nodes={};runrows=[]
    for r in scope["runs"]:
        if r["classification"]=="EXPLICIT_NATIVE_ENTRYPOINT_DISJOINT_FIXED_FLOP_TURN":continue
        ref=r["head"];roots=set(r["entrypoints"])
        for cmd in r["commands"]:roots.update(CODE.findall(cmd["run"]))
        for p,v in r["entrypoints"].items():assert blob(ref,p)==v["blob"],(ref,p)
        assert blob(ref,r["path"])==r["workflow_blob"]
        pending=list(sorted(roots));seen=set();missing=[];risk=[];unresolved=[]
        while pending:
            p=posixpath.normpath(pending.pop())
            if p in seen:continue
            if not blob(ref,p):missing.append(p);continue
            seen.add(p)
            if len(seen)>400:
                unresolved.append(dict(kind="bounded_traversal",name="more than 400 code paths"));break
            n=analyze(ref,p)
            # Dependency resolution can differ even when source blob is identical.
            k=sha(json.dumps(n,sort_keys=True).encode());nodes[k]=n
            risk.append(dict(path=p,key=k,launch_literals=sum(x["launch_literal"] for x in n["markers"]),
                             process_calls=len(n["calls"]),other_markers=len(n["markers"])))
            unresolved.extend(dict(path=p,**x) for x in n["unresolved"])
            pending.extend(n["children"])
        runrows.append(dict(run=r["run"],head=ref,workflow=r["path"],workflow_blob=r["workflow_blob"],
            category=r["classification"],roots=sorted(roots),sources=sorted(risk,key=lambda x:x["path"]),
            missing=missing,unresolved=unresolved,
            literal_launch_paths=[x["path"] for x in risk if x["launch_literals"]],
            process_call_paths=[x["path"] for x in risk if x["process_calls"]],
            # A source marker is neither proof of execution nor proof of no execution.
            clearance=False))
    assert len(runrows)==159
    return dict(runs=runrows,source_nodes=nodes,summary=dict(
        reviewed_runs=len(runrows),distinct_resolved_source_variants=len(nodes),
        with_launch_literals=sum(bool(x["literal_launch_paths"]) for x in runrows),
        with_process_calls=sum(bool(x["process_call_paths"]) for x in runrows),
        with_unresolved=sum(bool(x["missing"] or x["unresolved"]) for x in runrows),
        fully_cleared=0),limitations=[
        "Lexical and import dependency inventory; dynamic paths, external actions, runtime dispatch and reachability require review.",
        "Uncalled imported native functions are not native execution. Absence of literal markers is not global clearance.",
        "No historical code executed; no certification evidence or native rerun."],global_history_clearance=False,can_dispatch_native=False,**ZERO)

def prepare(out):
    h=guard();cov=coverage();assert not git("status","--porcelain")
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART));w=a["workflow_run"]
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B965-rank92-dispatch-scope","sha256:"+DIGEST,False,29164)
    assert (w["id"],w["head_sha"],w["head_branch"])==(RUN,BASE,BRANCH)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True);assert sha(raw)==DIGEST and len(raw)==29164
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["scope.json"]
        rb=z.read("scope.json")
    r=json.loads(rb)
    assert r["parent"]==BASE and r["coverage"]==cov and r["total_runs"]==163
    assert all(r[k]==v for k,v in ZERO.items()) and not r["can_dispatch_native"] and not r["global_history_clearance"]
    assert not r["named_leads_without_run"] and not r["unknown_explicit_native"]
    assert collections.Counter(x["classification"] for x in r["runs"])=={
      "FULL_AUDIT_ENTRYPOINT_ONLY":101,"ENTRYPOINT_REVIEW_REQUIRED":58,"EXPLICIT_NATIVE_ENTRYPOINT_DISJOINT_FIXED_FLOP_TURN":4}
    assert len({x["run"] for x in r["runs"]})==163 and len(r["targets"])==4
    report=inventory(r);report.update(parent=h,coverage=cov,source_zip_sha256=DIGEST)
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    (PREFIX/"b965.zip").write_bytes(raw);(PREFIX/"scope.json").write_bytes(rb)
    dump(PREFIX/"transitive-inventory.json",report)
    dump(PREFIX/"receipts.json",dict(runs=runs,artifact=a,coverage=cov,source_scope="B965 original audit; transitive review inventory only",**ZERO))
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},summary=report["summary"],**ZERO))
    print(json.dumps(dict(coverage=cov,summary=report["summary"],can_dispatch_native=False)))

def upload(out):
    h=guard();p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==4
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"];assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B966 archive B965 audited scope and historical transitive source inventory; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))

if __name__=="__main__":{"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
