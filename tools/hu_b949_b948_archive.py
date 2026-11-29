"""B949: retain completed B948 evidence and screen rank118 exact original b33 ingress.
Read-only native evidence; no driver, dispatch, registry change or ref update.
"""
import base64,hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b947_b946_archive import OLD,old_root,screen,read,dump
from hu_b908_source_review import canonical
from hu_trainer_route_gate import compatible

BASE="db72eb5bd80f0b2b5093db49bec8df49e0f5c594"
RUN=46203520696
AUDIT=46203520567
AID=15286502404
JOB=141160844827
DIGEST="46fdc1f884189c264c86b751b2aa36f29aee5639c599dc9398b476948f577cb4"
PREFIX=Path("data/solver_evidence/b949_b948_archive")
E=Path("data/solver_evidence")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)

def guard():
    h=os.environ["GITHUB_SHA"]; p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h

def archive(cov):
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(AID));j=api("/actions/jobs/"+str(JOB))
    assert (a["name"],a["digest"],a["expired"])==("B948-rank115-identity","sha256:"+DIGEST,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"review","completed","success")
    raw=api("/actions/artifacts/"+str(AID)+"/zip",raw=True);assert sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["report.json"]
        rb=z.read("report.json")
    r=json.loads(rb)
    assert (r["head"],r["coverage"],r["rank"],r["distinct_orbits"],r["archive_zip_count"])==(BASE,cov,115,2,566)
    assert not r["global_history_clearance"] and not r["scan_errors"]
    assert all(r[k]==v for k,v in ZERO.items())
    expect=[("7h6d4s","8c",3,False),("7h6c4h","8d",2,False),("7h6c4h","8s",2,True)]
    assert [(c["flop"],c["turn"],len(c["existing_same_geometry_jobs"]),c["same_orbit_candidate"]) for c in r["candidates"]]==expect
    for c in r["candidates"]:
        assert c["rendered_route_match"] and c["spr_within_5pct"] and not c["can_dispatch_native"] and not c["cert_eligible"]
    (PREFIX/"b948.zip").write_bytes(raw);(PREFIX/"b948-report.json").write_bytes(rb)
    dump(PREFIX/"b948-receipts.json",dict(runs=runs,artifact=a,job=j,coverage=cov))

def inventory(cov):
    routes_raw=subprocess.check_output(["node","tools/hu_b718_limp_routes.cjs"])
    routes=json.loads(routes_raw);route=routes["118"]
    assert (route["id"],route["turn_pct"],route["example_flop_pct"])==("ln-iso-lmp_r_model-zhthyp",66,33)
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"][route["id"]]
    assert (reg["label"],reg["frequency_rank"],reg["proven_exact_board_count"])==("APPROX",118,0)
    contract=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][route["id"]]
    assert contract["seat"]==1
    rows=[];keys={}
    for f,pin in OLD.items():
        root,source=old_root(f,pin)
        n,=[n for n in root["nodes"] if n["line"]=="b33" and len(n["board"])==6]
        paid=n["bets"][0];assert paid in (82,83)
        # Examine every exported weighted turn, including turns used for a different target.
        # Different target action does not authorize solving the same native continuation again.
        r=screen(root,f,"b33",paid,route,set())
        r.update(rank=118,source=source,prior_other_target_turn=pin[5],candidate_checks=[])
        for t,w in r["gto_boundary_class_upper_bound"].items():
            # Native cent rounding not assumed; report both adjacent 66% integer amounts.
            turn_pot=250+2*paid;remaining=9900-paid
            amounts=sorted({turn_pot*66//100,(turn_pot*66+99)//100})
            spr=[(remaining-a)/(turn_pot+2*a) for a in amounts]
            public=f+t+w["river"]
            match=compatible(contract,dict(public_board=public,actual_exact_action_line="b33 c/x b66 c/x",acting_seat=1))
            k=canonical(f,t);assert k is not None
            keys.setdefault(k,[]).append((f,t))
            r["candidate_checks"].append(dict(turn=t,canonical=k,turn_pot=turn_pot,turn_remaining=remaining,possible_66pct_integer_amounts=amounts,possible_spr=spr,
                all_spr_within_5pct=all(abs(s/route["model_spr"]-1)<=.05 for s in spr),rendered_route_match=match,can_dispatch_native=False,cert_eligible=False))
        rows.append(r)
    # Search archived native jobs and the exact original source artifacts for collision evidence.
    hits=[];errors=[];scanned=0
    def examine(z,label):
        names=set(z.namelist())
        for n in sorted(names):
            if not (n.endswith(".job.json") or n.endswith("/job.json") or n=="job.json"):continue
            raw=z.read(n);j=json.loads(raw)
            if not isinstance(j,dict):continue
            k=canonical(j.get("flop"),j.get("turn"))
            if k not in keys:continue
            f,t=j.get("flop"),j.get("turn")
            pot,stack,line=j.get("pot"),j.get("stack"),j.get("line0")
            sibling=(n[:-len(".job.json")]+".json") if n.endswith(".job.json") else (n[:-len("job.json")]+"result.json")
            menu=j.get("turn_ip")
            hits.append(dict(source=label,member=n,job_sha256=sha(raw),flop=f,turn=t,canonical=k,pot=pot,stack=stack,line0=line,hero=j.get("hero"),turn_ip=menu,
                same_b33_geometry=pot in (414,416) and stack in (9818,9817) and line==["b33","c","/"],
                includes_66pct_menu=isinstance(menu,str) and "66%" in menu.split(","),result_member=sibling if sibling in names else None))
    if keys:
        for p in sorted(E.rglob("*.zip")):
            try:
                with zipfile.ZipFile(p) as z:examine(z,str(p));scanned+=1
            except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile) as exc:
                errors.append(dict(path=str(p),error=type(exc).__name__+":"+str(exc)[:300]))
        for f,p in OLD.items():
            aid=p[2];raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True);assert sha(raw)==p[4]
            with zipfile.ZipFile(io.BytesIO(raw)) as z:examine(z,"artifact:"+str(aid))
    # Current source references are a targeted history lead list, not a global dedup clearance.
    q=subprocess.run(["git","grep","-ilE","rank.?118|ln-iso-lmp_r_model-zhthyp","--","tools","docs"],capture_output=True,text=True)
    assert q.returncode in (0,1)
    report=dict(rank=118,coverage=cov,route=route,rows=rows,canonical_candidate_count=len(keys),candidate_keys=keys,matching_job_records=hits,
        archive_zip_count=scanned,scan_errors=errors,reference_paths=q.stdout.splitlines(),global_history_clearance=False,
        scope="Three pinned B375/B391 original b33 roots; class upper bounds only. Other-target used turns retained for read-only job reuse review. Half-pot-flop sources not used because b50 then b66 has incompatible SPR. No inference of unexported weights, no dispatch, no certification.",**ZERO)
    dump(PREFIX/"rank118-inventory.json",report);(PREFIX/"rank118-routes.json").write_bytes(routes_raw)
    print(json.dumps(dict(coverage=cov,rank=118,rows=[dict(flop=r["flop"],exported=r["exported_turns"],weighted=r["untested_weighted_turns"],class_upper_bound=len(r["gto_boundary_class_upper_bound"]),checks=r["candidate_checks"]) for r in rows],canonical_candidates=len(keys),matching_job_records=len(hits),scan_errors=len(errors),archives=scanned)))

def prepare(out):
    h=guard();cov=coverage();assert not git("status","--porcelain")
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    archive(cov);inventory(cov)
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},**ZERO))

def upload(out):
    h=guard();p=read(out/"prepared.json")
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==5
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"];assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B949 archive B948 identity checks and inventory rank118 b33 ingress; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))

if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
