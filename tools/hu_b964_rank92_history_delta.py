"""B964: freeze B963 exact job bytes, archive completed boundary receipts and
inspect post-B905 dispatch history. No solver invocation or registry promotion."""
import base64,hashlib,io,json,os,re,subprocess,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b467_river_source_gate import compact
from hu_b908_source_review import canonical
from hu_b905_bb_archive_plan import variants
import hu_b711_bb_lead_rivers as n
import hu_b766_rank75_chance_turns as chance
import hu_b962_archive_b961 as publisher

BASE="17ec5475cb952eb4262978e2d3d03733c470f689"
RUN=46275134878
AUDIT=46275134839
HISTORY_START="dc4bf172fef6dc383859d614807a2bccc044cbb8"
PREFIX=Path("data/solver_evidence/b964_b963_archive")
E=Path("data/solver_evidence")
PINS={
 "7h6h2c":(15315946094,141384568316,"29501d897f0599d31d49d4276f4fadf80eef56fe3d4af01c9c7b45bf314c907c",2509,704),
 "8h7h3c":(15315489108,141384568110,"6c6d99acbab25d834d6685accff57fad2f3fbd33e1de446f8881d455c65741b8",2425,694),
}
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def guard():
    publisher.BASE=BASE
    return publisher.guard()

def freeze(out,solver):
    h=guard();cov=coverage()
    assert not git("status","--porcelain")
    assert git("hash-object","tools/hu_b963_rank92_high_turn.py")=="8a32014ef7beae3ff7245a56084297b6d446b971"
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    assert all((r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success") for r in runs.values())
    assert git("-C",str(solver),"rev-parse","HEAD")==n.SOLVER
    py=solver/"postflop/py"
    assert (sha((py/"pipeline.py").read_bytes()),sha((py/"ranges.py").read_bytes()),sha((solver/"inputs/pool_stats.json").read_bytes()))==(n.PIPELINE,n.RANGES,n.POOL)
    sys.path.insert(0,str(py));import pipeline
    out.mkdir(parents=True,exist_ok=False);PREFIX.mkdir(parents=True,exist_ok=False)
    ledger=read(E/"b913_wrapper_history/narrowed-history.json")
    oldscope=read(E/"b940_import_dispatch_identity/run-scope.json")
    assert oldscope["dispatch_inventory_complete"] and not oldscope["remaining"] and not oldscope["global_history_clearance"]
    receipts={};targets={};deny=set(oldscope["original_native_denylist"])
    for f,(aid,jid,d,size,sym) in PINS.items():
        a=api("/actions/artifacts/"+str(aid));j=api("/actions/jobs/"+str(jid))
        assert (a["name"],a["expired"],a["digest"],a["size_in_bytes"])==("B963-boundary-"+f,False,"sha256:"+d,size)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
        assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"verify ("+f+")","completed","success")
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True);assert sha(raw)==d and len(raw)==size
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None and z.namelist()==["report.json"]
            rb=z.read("report.json")
        p=json.loads(rb)
        assert (p["parent"],p["flop"],p["coverage"])==(BASE,f,cov)
        assert all(p[k]==v for k,v in ZERO.items())
        assert p["symmetry_observed"]==dict(both_observable=sym,equal=sym,mismatch=0,absent_counterpart=0)
        assert len(p["original_heldout_checks"])==3 and all(x["exact_raw_weights"] and x["exact_job_bytes"] for x in p["original_heldout_checks"])
        assert p["tracked_archive_count"]==574 and p["tracked_job_count"]==1485 and not p["archive_errors"] and not p["canonical_collision_leads"]
        assert not p["global_history_clearance"] and p["local_history_remaining"]=="UNKNOWN_FOR_NEW_TURNS"
        old=ledger["rows"][f];assert not old["remaining"] and old["original_native_denylist"]==p["original_native_denylist"]
        original=(E/old["original_native_denylist"]["archive"]).read_bytes()
        assert sha(original)==p["source_archive_sha256"]==old["original_native_denylist"]["archive_sha256"]
        with zipfile.ZipFile(io.BytesIO(original)) as z:
            assert z.testzip() is None
            proof=json.loads(z.read("proof.json"));root_raw=z.read("flop/result.json")
            assert all(sha(z.read(k))==v for k,v in proof["native_file_sha256"].items())
            assert sha(root_raw)==proof["root_source_sha256"] and sha(z.read("flop/job.json"))==proof["root_job_sha256"]
            routes_raw=z.read("rendered-routes.json")
            root=json.loads(root_raw)
            oldturns=[q["turn"] for q in proof["turns"]]
            oldjobs={t:z.read(t+"-gto/job.json") for t in oldturns}
        assert (proof["flop"],proof["spot"],proof["actor"],proof["flop_line"])==(f,"CO_BB",0,"x b50 c")
        assert (root["flop"],root["pot"],root["stack"])==(f,550,9750)
        assert routes_raw==subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"])
        routes=json.loads(routes_raw)
        observed={q["board"][-2:]:q for q in root["nodes"] if q["line"]=="x b50 c/"}
        assert len(oldturns)==3 and set(oldturns)==set(observed)
        masks={t:chance.blocked(root["hands"],t) for t in oldturns+["Ac","Ad"]}
        def rebuilt(t,w):
            rr=dict(root,nodes=[x for x in root["nodes"] if x["line"]!="x b50 c/"]+[dict(observed[oldturns[0]],board=f+t,wr=w)])
            diag,picks=n.gate(rr,t,routes)
            return compact(n.turn_job(rr,t,picks,pipeline)),picks,diag
        for t in oldturns:
            assert rebuilt(t,observed[t]["wr"])[0]==oldjobs[t]
        deny.update(old["original_native_denylist"]["native_job_sha256"].values())
        assert [x["turn"] for x in p["candidates"]]==["Ac","Ad"]
        for c in p["candidates"]:
            t=c["turn"];k=canonical(f,t)
            assert k==c["canonical_flop_turn"] and k not in targets
            assert c["independent_boundary_replay_pass"] and not c["can_dispatch_native"]
            assert len(c["heldout_checks"])==3 and all(x["exact_raw_weights"] and x["exact_job_bytes"] for x in c["heldout_checks"])
            w=chance.reconstruct(root,observed,masks,oldturns,t)
            jb,picks,diag=rebuilt(t,w);job=json.loads(jb)
            assert sha(jb)==c["job_sha256"] and picks==c["rank_picks"] and diag==c["root_gate"]
            assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==(f,t,1100,9475,["x","b50","c","/"])
            assert not job.get("locks") and job.get("hero") is None
            fn=f+"-"+t+"-gto-job.json";(PREFIX/fn).write_bytes(jb)
            targets[k]=dict(flop=f,turn=t,job_sha256=sha(jb),file=fn,rank92_picks=picks["92"],can_dispatch_native=False)
        (PREFIX/(f+".zip")).write_bytes(raw);(PREFIX/(f+".json")).write_bytes(rb)
        receipts[f]=dict(artifact=a,job=j,original_source_sha256=sha(root_raw))
    oldneg=read(E/"b942_b941_negative_archive/receipts.json")
    assert len(oldneg["rows"])==4 and all(x["negative_stage"]=="ZERO_GTO_RENDERED_ACTION_WITNESSES" for x in oldneg["rows"])
    deny.update(x["job_sha256"] for x in oldneg["rows"])
    assert len(targets)==4 and len({x["job_sha256"] for x in targets.values()})==4
    assert not deny.intersection(x["job_sha256"] for x in targets.values())
    dump(PREFIX/"receipts.json",dict(runs=runs,sources=receipts,coverage=cov,targets=targets,original_native_denylist=sorted(deny),**ZERO))
    return h,cov,targets

def inventory(targets):
    # Complement B963's flat job.json scan: check all nested ZIPs and job
    # filename forms, including legacy .job.json. Dedup by archive bytes.
    seen=set();errors=[];hits=[];stats=dict(archives=0,nested=0,unique=0,jobs=0,bytes=0)
    hashes={v["job_sha256"]:k for k,v in targets.items()}
    def walk(raw,label,depth):
        d=sha(raw)
        if d in seen:return
        seen.add(d);stats["unique"]+=1
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=z.namelist()
            if len(names)!=len(set(names)):raise ValueError("duplicate member")
            for i in z.infolist():
                name=i.filename;low=name.lower()
                if i.is_dir() or not (low.endswith(".zip") or low.endswith("job.json")):continue
                if i.file_size>128*1024**2 or stats["bytes"]+i.file_size>4*1024**3:
                    errors.append(dict(source=label+"!"+name,reason="byte budget"));continue
                b=z.read(i);stats["bytes"]+=len(b)
                if low.endswith(".zip"):
                    if depth>=3:errors.append(dict(source=label+"!"+name,reason="depth budget"));continue
                    stats["nested"]+=1
                    try:walk(b,label+"!"+name,depth+1)
                    except (ValueError,RuntimeError,zipfile.BadZipFile,OSError) as e:errors.append(dict(source=label+"!"+name,reason=str(e)))
                    continue
                j=json.loads(b)
                if not isinstance(j,dict):continue
                stats["jobs"]+=1
                k=canonical(j.get("flop"),j.get("turn"));key=k if k in targets else hashes.get(sha(b))
                if key is None:continue
                hits.append(dict(source=label,member=name,canonical=k,target=key,job_sha256=sha(b),
                    exact_job_sha=sha(b)==targets[key]["job_sha256"],geometry=[j.get("pot"),j.get("stack"),j.get("line0")]))
    for p in git("ls-files","data/solver_evidence").splitlines():
        if not p.lower().endswith(".zip"):continue
        stats["archives"]+=1
        try:
            if Path(p).stat().st_size>128*1024**2:raise ValueError("compressed byte budget")
            walk(Path(p).read_bytes(),p,0)
        except (ValueError,RuntimeError,zipfile.BadZipFile,OSError) as e:errors.append(dict(source=p,reason=str(e)))
    # Full ancestry delta since B905 inventory cutoff, including suit aliases,
    # not just filenames. No claim that generic jobs have been cleared.
    hist={}
    for f in PINS:
        pat="|".join(variants(f))
        rows=git("log","--format=%H%x09%s","--regexp-ignore-case","-G",pat,HISTORY_START+".."+BASE,"--",".github/workflows","tools").splitlines()
        hist[f]=[dict(commit=x.split("\t",1)[0],subject=x.split("\t",1)[1]) for x in rows]
    return dict(stats=stats,errors=errors,collision_leads=hits,post_b905_ancestor_matches=hist,history_start=HISTORY_START,history_end=BASE,
        global_history_clearance=False,can_dispatch_native=False,scope="All tracked ZIP job suffixes including nested archives, plus named suit-isomorphic dispatch history delta. Generic/unlisted artifacts and historical leads remain subject to review.",**ZERO)

def prepare(out,solver):
    h,cov,targets=freeze(out,solver)
    p=inventory(targets)
    dump(PREFIX/"history-delta.json",p)
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(x):sha(x.read_bytes()) for x in sorted(PREFIX.iterdir())},**ZERO))
    print(json.dumps(dict(coverage=cov,frozen_jobs=len(targets),archive_stats=p["stats"],errors=len(p["errors"]),collision_leads=len(p["collision_leads"]),history_matches={f:len(v) for f,v in p["post_b905_ancestor_matches"].items()},can_dispatch_native=False)))

def upload(out):
    h=guard();p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==10
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"];assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B964 archive B963 raw boundary receipts and four frozen rank92 job inputs; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))

if __name__=="__main__":
    mode=sys.argv[1];out=Path(sys.argv[2]).resolve()
    if mode=="prepare":prepare(out,Path(sys.argv[3]).resolve())
    elif mode=="publish":
        upload(out)
    else:raise ValueError(mode)
