#!/usr/bin/env python3
"""B989: reconcile imported solver defaults and legacy native callsites, no solver execution."""
import ast, hashlib, io, json, re, subprocess, sys, zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

REC=Path("data/solver_evidence/b989_rank142_pin_review/receipt.json")
def git(*a,cwd=None):
    return subprocess.check_output(["git",*a],cwd=cwd)
def sha(b): return hashlib.sha256(b).hexdigest()
def checked(p,digest,size=None):
    b=Path(p).read_bytes()
    assert sha(b)==digest and (size is None or len(b)==size)
    z=zipfile.ZipFile(io.BytesIO(b))
    assert z.testzip() is None
    return z
def sub_defaults(body):
    tree=ast.parse(body)
    value,=[n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="SUB" for t in n.targets)]
    assert isinstance(value,ast.Call) and isinstance(value.func,ast.Name) and value.func.id=="dict" and not value.args
    return {k.arg:ast.literal_eval(k.value) for k in value.keywords}
def generator_review(body):
    # Historical Git blobs need not be executable Python. Preserve the original
    # source and mark parse errors as unresolved, never as proof of no mutation.
    pattern=r"\bSUB\b|\b(?:turn_oop|river_oop)\b"
    try:
        tree=ast.parse(body)
    except SyntaxError as e:
        return dict(parse_status="UNRESOLVED_HISTORICAL_SYNTAX_ERROR",
                    syntax_error=dict(message=e.msg,line=e.lineno,column=e.offset,text=e.text),
                    size_mutation_review=[],
                    lexical_only_hits=[dict(line=i,code=line) for i,line in enumerate(body.splitlines(),1) if re.search(pattern,line)],
                    can_exclude_runtime_mutation=False)
    relevant=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.Assign,ast.AnnAssign,ast.AugAssign,ast.Call)):
            s=ast.get_source_segment(body,n) or ""
            if len(s)<2000 and re.search(pattern,s):
                relevant.append(dict(line=n.lineno,code=s))
    return dict(parse_status="AST_REVIEWED_STATIC_ONLY",syntax_error=None,
                size_mutation_review=relevant,lexical_only_hits=[],
                can_exclude_runtime_mutation=False)

def selftest_generator_review():
    valid=generator_review("j.update(SUB)\n")
    assert valid["parse_status"]=="AST_REVIEWED_STATIC_ONLY" and valid["size_mutation_review"]
    broken=generator_review("j.update(SUB)\npattern = 'unterminated\n")
    assert broken["parse_status"]=="UNRESOLVED_HISTORICAL_SYNTAX_ERROR"
    assert broken["syntax_error"]["line"]==2 and broken["lexical_only_hits"]
    assert not broken["can_exclude_runtime_mutation"] and not valid["can_exclude_runtime_mutation"]

def main(downloads,solver,out):
    selftest_generator_review()
    r=json.loads(REC.read_bytes());downloads=Path(downloads)
    with checked(downloads/"15406168140.zip",r["b988_artifact_sha256"]) as z:
        assert z.namelist()==["b988-review.json"]
        prior=json.loads(z.read("b988-review.json"))
    assert prior["counts"]=={"GENERIC_GENERATOR":33,"OTHER_TOOL_VERSION":8,"WORKFLOW_VERSION":7}
    assert not prior["dispatch_allowed"] and not prior["cert_eligible"]
    assert git("rev-parse","HEAD",cwd=solver).decode().strip()==r["solver_main_snapshot"]
    source_paths={"postflop/py/pipeline.py":r["pipeline_blob"],"postflop/py/job.py":r["job_blob"]}
    for p,expected in source_paths.items():
        for ref in (r["solver_source_creation"],r["solver_main_snapshot"]):
            assert git("rev-parse",f"{ref}:{p}",cwd=solver).decode().strip()==expected
        commits=git("log","--format=%H",r["solver_main_snapshot"],"--",p,cwd=solver).decode().splitlines()
        assert commits==[r["solver_source_creation"]]
    pipeline=(Path(solver)/"postflop/py/pipeline.py").read_text()
    assert "from job import make_job, run, SUB, tree_cfg" in pipeline and "j.update(SUB)" in pipeline
    defaults=sub_defaults((Path(solver)/"postflop/py/job.py").read_text())
    assert defaults["turn_oop"]==defaults["turn_ip"]==r["default_turn_oop"]
    assert defaults["river_oop"]==r["default_river_oop"]
    assert defaults["turn_oop"]!=r["candidate_turn_oop"] and defaults["river_oop"]!=r["candidate_river_oop"]
    wf=git("show",r["legacy_locked_head"]+":"+r["legacy_locked_workflow"]).decode()
    assert "ref: "+r["solver_main_snapshot"] in wf and "--flop "+r["legacy_locked_flop"] in wf
    assert "solve_hu_iso_lmp_locked.py" in wf
    archive_rows=[]
    for x in r["legacy_locked_sources"]:
        with checked(downloads/(str(x["artifact"])+".zip"),x["sha256"],x["bytes"]) as z:
            jobs=[]
            for name in z.namelist():
                if not name.endswith(".job.json"): continue
                raw=z.read(name);j=json.loads(raw)
                assert j["flop"]==r["legacy_locked_flop"]
                assert j["hero"]==({"exp_ip":1,"exp_oop":0}[x["actor"]])
                jobs.append(dict(member=name,sha256=sha(raw),flop=j["flop"],turn=j.get("turn"),turn_oop=j.get("turn_oop"),river_oop=j.get("river_oop"),line0=j.get("line0")))
            assert jobs
        archive_rows.append(dict(actor=x["actor"],artifact=x["artifact"],jobs=jobs))
    # Inspect *both* historical wrapper versions, without importing or running old code.
    wrappers=[]
    for ref in r["historical_locked_wrapper_commits"]:
        b=git("show",ref+":tools/solve_hu_iso_lmp_locked.py")
        body=b.decode()
        assert "pipeline.solve_sub(" in body and "pipeline.solve_flop(" in body
        wrappers.append(dict(ref=ref,sha256=sha(b),default_flop_matches_target="8s8h3d" in body))
    # Reconcile actual candidate generator source with the pinned imported defaults.
    # Do not conclude absence of a dynamic mutation merely from absence of a literal.
    generators=[]
    for row in prior["source_rows"]:
        if row["category"]!="GENERIC_GENERATOR":continue
        b=git("cat-file","blob",row["blob_sha"]);body=b.decode()
        assert r["candidate_turn_oop"] not in row["explicit_turn_oop_overrides"]
        review=generator_review(body)
        generators.append(dict(blob_sha=row["blob_sha"],source_sha256=sha(b),
                               explicit_turn_oop_overrides=row["explicit_turn_oop_overrides"],**review))
    assert len(generators)==33
    unresolved_syntax=[g['blob_sha'] for g in generators if g['parse_status']=='UNRESOLVED_HISTORICAL_SYNTAX_ERROR']
    # All historic workflow versions (including deleted/replaced). Identify indirect
    # calls with their solver pins; unresolved pins or inputs are emitted, not waived.
    locations=defaultdict(set)
    raw=git("log","--format=%H","--raw","--no-abbrev","--no-renames","-m",r["parent"],"--",".github/workflows").decode()
    for line in raw.splitlines():
        if not line.startswith(":") or "\t" not in line:continue
        h,p=line.split("\t",1);parts=h.split()
        if len(parts)!=5 or not p.endswith((".yml",".yaml")):continue
        for blob in parts[2:4]:
            if blob!="0"*40:locations[blob].add(p)
    callsites=[]
    for blob,paths in sorted(locations.items()):
        s=git("cat-file","blob",blob).decode()
        if not re.search(r"solve_hu_(?:multiboard_100bb|iso_lmp_locked|assumed_pots)\.py",s):continue
        pins=re.findall(r"(?m)^\s*repository:\s*['\"]?tetracycline/poker-solver['\"]?\s*\n\s*ref:\s*([^\n]+)",s)
        pins=[p.strip().strip("'\"") for p in pins]
        pin_rows=[]
        for pin in sorted(set(pins)):
            ref=r["solver_main_snapshot"] if pin=="main" else pin
            if not re.fullmatch("[0-9a-f]{40}",ref):
                pin_rows.append(dict(pin=pin,status="UNRESOLVED_DYNAMIC_OR_BRANCH_PIN"));continue
            try:
                if pin=="main":status="MAIN_HISTORY_SNAPSHOT_NOT_RUNTIME_CHECKOUT_PROOF"
                else:status="PINNED_BLOB_CHECKED"
                blobs={p:git("rev-parse",f"{ref}:{p}",cwd=solver).decode().strip() for p in source_paths}
                pin_rows.append(dict(pin=pin,status=status,source_blobs=blobs,known_default_sources=blobs==source_paths))
            except subprocess.CalledProcessError:
                pin_rows.append(dict(pin=pin,status="UNRESOLVED_UNAVAILABLE_PIN"))
        callsites.append(dict(blob_sha=blob,paths=sorted(paths),pins=pin_rows,command_lines=[l.strip() for l in s.splitlines() if re.search(r"solve_hu_(?:multiboard_100bb|iso_lmp_locked|assumed_pots)\.py|--flop|--turn-size-menu",l)]))
    assert callsites
    reg=json.loads(Path("data/nl2_hu_multiboard_status_current.json").read_bytes())["records"]
    rows=list(reg.values());cert=[x for x in rows if x["label"]=="CERT-MULTIBOARD"];approx=[x for x in rows if x["label"]=="APPROX"]
    w=lambda xs:sum(Decimal(str(x["estimated_nl2_occurrence_opportunity_frac"])) for x in xs)
    coverage=str((100*w(cert)/w(rows)).quantize(Decimal(".000001")))
    report=dict(rank=142,default_sub=defaults,legacy_archive_rows=archive_rows,wrappers=wrappers,generators=generators,unresolved_historical_syntax_blobs=unresolved_syntax,callsites=callsites,
                CERT=len(cert),APPROX=len(approx),coverage_pct=coverage,high_approx=sum(x["estimated_nl2_occurrence_opportunity_frac"]>=.002 for x in approx),
                dispatch_allowed=False,cert_eligible=False,native_solves=0,cert_promotions=0,limitations=r["limitations"])
    Path(out).write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(dict(rank=142,default_sub=defaults,legacy_native_jobs=sum(len(x["jobs"]) for x in archive_rows),generator_versions=len(generators),unresolved_historical_syntax_blobs=unresolved_syntax,workflow_callsite_versions=len(callsites),CERT=len(cert),APPROX=len(approx),coverage_pct=coverage,dispatch_allowed=False)))
if __name__=="__main__":main(*sys.argv[1:])
