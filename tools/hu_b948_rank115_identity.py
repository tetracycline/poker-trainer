"""B948: read-only rank115 exact ingress and existing native job collision check.
Do not invoke a driver, dispatch a solve, or edit the certification registry.
"""
import gzip, io, json, os, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b908_source_review import canonical
from hu_b723_rank115_limp_rivers import load_root
from hu_b947_b946_archive import cards
from hu_sequential_cfr_reach import accepted, cardkey
from hu_b568_caller_rivers import hand_cell
from hu_trainer_route_gate import compatible
BASE="7914afd2f2128e645ebfba160bb4971ae8a7e220"
E=Path("data/solver_evidence")
SOURCE=E/"b947_b946_archive/rank115116-inventory.json"
TARGETS=[("7h6d4s","8c"),("7h6c4h","8d"),("7h6c4h","8s")]
KEYS={canonical(f,t) for f,t in TARGETS}
assert len(KEYS)==2
def read(p): return json.loads(Path(p).read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def identity(j):
    if not isinstance(j,dict):return None
    f,t=j.get("flop"),j.get("turn")
    k=canonical(f,t)
    if k not in KEYS:return None
    line=j.get("line0")
    return dict(key=k,flop=f,turn=t,pot=j.get("pot"),stack=j.get("stack"),line0=line,hero=j.get("hero"),
                same_geometry=(j.get("pot"),j.get("stack"),line)==(500,9775,["b50","c","/"]))
def nested_jobs(obj,loc=""):
    if isinstance(obj,dict):
        if "flop" in obj and "turn" in obj and "line0" in obj and "pot" in obj and "stack" in obj:
            hit=identity(obj)
            if hit:yield loc,hit
        for k,v in obj.items():
            if isinstance(v,dict):yield from nested_jobs(v,loc+"/"+k)
def scan_zip(z,label):
    rows=[]
    for member in z.namelist():
        if not (member.endswith(".job.json") or member.endswith("/job.json") or member=="job.json"):continue
        raw=z.read(member);j=json.loads(raw)
        hit=identity(j)
        if hit: rows.append(dict(archive=label,member=member,job_sha256=sha(raw),**hit))
    return rows
def boundary(f,t,r,route,contract):
    root,template,pin=load_root(f);assert pin==r["source"]
    n0,=[n for n in root["nodes"] if n["line"]=="" and len(n["board"])==6]
    n1,=[n for n in root["nodes"] if n["line"]=="b50" and len(n["board"])==6]
    n,=[n for n in root["nodes"] if n["line"]=="b50 c/" and n["board"][-2:]==t]
    assert cards(n["board"])==cards(f+t)
    assert (n0["player"],n0["pot"],n1["player"],n1["pot"],n1["bets"],n["player"],n["pot"],n["bets"])==(0,250,1,375,[125,0],0,500,[125,125])
    assert (template["pot"],template["stack"],template["line0"])==(500,9775,["b50","c","/"])
    hero=accepted(n1,root["hands"],"c");villain=accepted(n0,root["hands"],"b50")
    w=[{cardkey(h):v for h,v in zip(root["hands"][i],n["wr"][i],strict=True) if v>1e-4 and cards(f+t).isdisjoint(cardkey(h))} for i in (0,1)]
    claim=r["gto_boundary_class_upper_bound"][t]
    h=cardkey("".join(claim["hero"]));v=cardkey("".join(claim["villain"]));river=claim["river"]
    assert h in hero and v in villain and h in w[1] and v in w[0] and set(h).isdisjoint(v) and river not in set(h)|set(v)|cards(f+t)
    public=f+t+river
    cells=[hand_cell("".join(h),public[:i])[0] for i in (6,8,10)]
    assert all(c in route[s] for c,s in zip(cells,("flop","turn","river"),strict=True))
    line="b50 c/x b33 c/x"
    return dict(flop=f,turn=t,canonical=canonical(f,t),root=pin,weighted_witness=claim,
        weights=[w[0][v],w[1][h]],boundary_sha256=sha(json.dumps(n,sort_keys=True,separators=(",",":")).encode()),
        root_pot=500,root_remaining=9775,river_pot=830,river_remaining=9610,actual_spr=9610/830,
        expected_model_spr=route["model_spr"],spr_within_5pct=abs((9610/830)/route["model_spr"]-1)<=.05,
        contract=contract,rendered_route_match=compatible(contract,dict(public_board=public,actual_exact_action_line=line,acting_seat=1)),
        displayed_example_flop_pct=route["example_flop_pct"],actual_flop_pct=50,can_dispatch_native=False,cert_eligible=False)
def main(out):
    head=guard();cov=coverage()
    assert git("hash-object",str(SOURCE))=="cf2f94c2f271c780bd9ab96070c34fc1740b7e27"
    for rid in (46199254146,46199254059):
        a=api("/actions/runs/"+str(rid))
        assert (a["head_sha"],a["head_branch"],a["status"],a["conclusion"])==("776f9c078c670bbb954137929bae0e8cdf98b3be",BRANCH,"completed","success")
    inv=read(SOURCE);routes=read(SOURCE.with_name("rank115116-routes.json"));route=routes["115"]
    contract=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][route["id"]]
    assert contract["seat"]==1
    candidates=[]
    for f,t in TARGETS:
        r,=[x for x in inv["rows"] if x["rank"]==115 and x["flop"]==f]
        candidates.append(boundary(f,t,r,route,contract))
    # Targeted historical scope: all archived job members plus the named successful
    # B532 original GTO/EXP artifacts. This is not global historical clearance.
    hits=[];scanned=0;errors=[]
    for p in sorted(E.rglob("*.zip")):
        try:
            with zipfile.ZipFile(p) as z: hits.extend(scan_zip(z,str(p)));scanned+=1
        except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile) as e:
            errors.append(dict(path=str(p),error=type(e).__name__+":"+str(e)[:300]))
    # Relevant compressed historical result/job records retain identity even if
    # they do not contain a full job. Do not count as a native completion proof.
    for p in sorted(E.rglob("*.json.gz")):
        if not any(s in p.name.upper() for s in ("7H6D4S","7H6C4H","B580","B559")):continue
        try:
            raw=gzip.decompress(p.read_bytes());obj=json.loads(raw)
            for loc,hit in nested_jobs(obj):
                hits.append(dict(archive=str(p),member=loc,record_sha256=sha(raw),**hit))
        except (ValueError,KeyError,TypeError,OSError) as e:
            errors.append(dict(path=str(p),error=type(e).__name__+":"+str(e)[:300]))
    source_run=45119248711;source_head="e490aeaf41c36e054a6f8790dbd66cf26e35dbb2"
    pins={14793354999:("NL2-B532-7h6d4s-gto","624c4a7bcc4e8d90d347473c6927076a1e5e6a9d2c0c20b7709ec67684af57b8"),
          14794441144:("NL2-B532-7h6d4s-exp_oop","aaa6788ccda12e4391fb3a3ac552c807d99cc9d7724b94d5d0fd16a84f5c9529")}
    run=api("/actions/runs/"+str(source_run));assert (run["head_sha"],run["head_branch"],run["status"])==(source_head,BRANCH,"completed")
    receipts=[]
    for aid,(name,digest) in pins.items():
        a=api("/actions/artifacts/"+str(aid));assert (a["name"],a["digest"],a["expired"],a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(name,"sha256:"+digest,False,source_run,source_head)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True);assert sha(raw)==digest
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            rows=scan_zip(z,"artifact:"+str(aid));hits.extend(rows)
            receipts.append(dict(artifact=aid,run=source_run,head=source_head,run_conclusion=run["conclusion"],digest=digest,matching_jobs=rows))
    for c in candidates:
        c["existing_same_geometry_jobs"]=[x for x in hits if x["key"]==c["canonical"] and x["same_geometry"]]
        c["same_orbit_candidate"]=(c["turn"]=="8s" and c["flop"]=="7h6c4h")
    report=dict(head=head,coverage=cov,rank=115,candidates=candidates,distinct_orbits=len(KEYS),archive_zip_count=scanned,
        matching_jobs=hits,scan_errors=errors,original_receipts=receipts,global_history_clearance=False,
        native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
        scope="Read-only weighted ingress plus recorded archive job identities; same geometry is a reuse/block signal, not proof of positive strategy or successful run. The rendered example price and original 50% size are explicitly separate. No candidate cleared for dispatch.")
    out.mkdir(parents=True,exist_ok=False)
    (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(coverage=cov,candidates=[dict(flop=c["flop"],turn=c["turn"],same_geometry_hits=len(c["existing_same_geometry_jobs"]),route_match=c["rendered_route_match"],spr_pass=c["spr_within_5pct"],same_orbit=c["same_orbit_candidate"]) for c in candidates],scan_errors=len(errors),archives=scanned)))
if __name__=="__main__":main(Path(sys.argv[1]))
