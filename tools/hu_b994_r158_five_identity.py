"""B994: one bounded all-five rank158 job-identity review; never runs a driver.
B993 completed report is authenticated against its log and advertised digest.
"""
import itertools,json,os,re,subprocess,sys,zipfile,io
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b975_rank109_positive_ingress import orbit,archive_inventory
from hu_b538_utg_check_calls import RANGE_SHA
from hu_b467_river_source_gate import compact
from hu_b483_locked_medium import PIPELINE,RANGES,POOL
from solve_hu_multiboard_100bb import make_fallbacks
from solve_hu_missing_branches import EXTRA_SPOTS
from hu_b958_dispatch_guard import validate_dispatch_locks

PARENT="396befc323ca989cc05e7d659819c20848219d82"
SOLVER="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RECEIPT=Path("data/nl2_hu_b994_b993_source_log_receipt.json")
def dump(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def variants(f):
    cs=[f[i:i+2] for i in (0,2,4)]
    return {"".join(x).lower() for suits in itertools.permutations("cdhs",3)
            for x in itertools.permutations([c[0]+s for c,s in zip(cs,suits)])}
def source(out):
    pin=json.loads(RECEIPT.read_bytes())
    for rid in (pin["source_run"],pin["full_audit_run"]):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(PARENT,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(pin["artifact"]))
    assert not a["expired"] and a["digest"]=="sha256:"+pin["artifact_sha256"]
    assert a["workflow_run"]["id"]==pin["source_run"] and a["workflow_run"]["head_sha"]==PARENT
    raw=api("/actions/artifacts/"+str(pin["artifact"])+"/zip",raw=True)
    assert len(raw)==pin["artifact_bytes"] and sha(raw)==pin["artifact_sha256"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        name,=[n for n in z.namelist() if n.endswith("report.json")]
        b=z.read(name); r=json.loads(b)
    assert r["rows"]==pin["source_log"]["rows"] and r["coverage"]==pin["source_log"]["coverage"]==coverage()
    assert r["inventory"]["selected_before_evaluation"]==pin["source_log"]["selected"]
    assert r["native_solves"]==r["cert_promotions"]==0
    (out/"b993-source.zip").write_bytes(raw)
    dump(out/"b993-artifact-receipt.json",dict(metadata=a,report_sha256=sha(b),zip_sha256=sha(raw),crc_verified=True))
    return r
def history(rows):
    targets={r["flop"]:variants(r["flop"]) for r in rows}
    union=set().union(*targets.values())
    pattern="|".join(sorted(union))
    # All reachable ancestors of the authorized parent, including deleted code.
    # One combined history sweep, rather than repeating it for every candidate.
    commits=git("log","--full-history","--format=%H","--regexp-ignore-case","-G",pattern,PARENT,"--",".github/workflows","tools").splitlines()
    histories={f:[] for f in targets}
    for commit in commits:
        patch=git("show","--format=","--no-ext-diff","--no-renames",commit,"--",".github/workflows","tools").lower()
        for f,vs in targets.items():
            if any(v in patch for v in vs):histories[f].append(commit)
    # Include generic names in counts; a name-only absence is not proof of nonexecution.
    hits={f:[] for f in targets}; ids=set(); first_total=None; complete=False; error=None
    try:
        for page in range(1,101):
            a=api("/actions/artifacts?per_page=100&page="+str(page))
            if first_total is None:first_total=a["total_count"]
            for row in a["artifacts"]:
                if row["id"] in ids:raise ValueError("shifted artifact listing")
                ids.add(row["id"])
                n=re.sub("[^a-z0-9]","",row["name"].lower())
                for f,vs in targets.items():
                    if any(v in n for v in vs):
                        hits[f].append(dict(id=row["id"],name=row["name"],expired=row["expired"],run=row.get("workflow_run")))
            if len(a["artifacts"])<100:
                complete=len(ids)>=first_total;break
    except Exception as e:
        error=type(e).__name__+": "+str(e)[:240]
    return dict(historical_ref=PARENT,matching_commits=histories,combined_commit_count=len(commits),
                artifact_name_matches=hits,artifact_metadata_rows=len(ids),artifact_first_total=first_total,
                artifact_listing_complete=complete,artifact_listing_error=error,
                global_history_clearance=False)
def plans(rows,solver,out):
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    for path,d in (("postflop/py/pipeline.py",PIPELINE),("postflop/py/ranges.py",RANGES),("inputs/pool_stats.json",POOL)):
        assert sha((solver/path).read_bytes())==d
    sys.path.insert(0,str(solver/"postflop/py"))
    import ranges,pipeline
    ranges.SPOTS.update(EXTRA_SPOTS);pipeline.SPOTS.update(EXTRA_SPOTS)
    pool=json.loads((solver/"inputs/pool_stats.json").read_bytes())["NL2"]
    result=[]
    for row in rows:
        f,t,r=(row[k] for k in ("flop","turn","river"))
        cards=[x[i:i+2] for x in (f,t,r) for i in range(0,len(x),2)]+row["hero"]+row["opponent"]
        assert len(set(cards))==len(cards)==9
        assert row["target_river_action"]=="過" and row["target_turn_paid_cents"]==433
        plan=dict(flop=f,canonical_flop=orbit(f),turn=t,river=r,static_witness=row,
                   spot="UTG_CO",actor=0,flop_line="x b50 c",river_line="x b50 c/b33 c/",
                   root_pot=650,root_stack=9750,turn_pot=1300,turn_stack=9425,
                   river_pot=2166,river_stack=8992,turn_oop_menu="33.333333%,50%,100%",
                   river_action="x",native_dispatched=False,cert_eligible=False,jobs={})
        for mode in ("gto","exp_oop"):
            weights=ranges.ranges("UTG_CO",mode)
            assert sha(compact([ranges.to_str(w) for w in weights]))==RANGE_SHA[mode]
            locks,meta=make_fallbacks("UTG_CO",mode,pool,pipeline.lock_list,f,True)
            if mode!="gto":validate_dispatch_locks(meta,locks,pool,assumed=False)
            j=pipeline.make_job("UTG_CO",mode,f,"result.json",iters=1700,target=.5,
                 rank=.5 if mode!="gto" else 1.5,compress=True,locks=locks,
                 extract=[dict(prefix=[],street=True),dict(prefix=["x","b50","c",t],street=False,raw=True)])
            j["flop_oop"]=j["flop_ip"]="50%"
            assert (j["pot"],j["stack"],j["rake_rate"],j["rake_cap"])==(650,9750,.05,1000)
            if mode=="gto":assert not j.get("locks") and j.get("hero") is None
            else:assert j["hero"]==0 and j["locks"]==locks
            raw=compact(j);name=f+"-"+mode+"-root-job.json"
            (out/name).write_bytes(raw)
            dump(out/(f+"-"+mode+"-lock-provenance.json"),meta)
            plan["jobs"][mode]=dict(file=name,sha256=sha(raw),measured_private_card_frequencies=False)
        result.append(plan)
    return result
def main():
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD^")==PARENT
    out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
    r=source(out)
    assert [x["rank"] for x in r["rows"]]==[157]*8+[158]*8
    assert all(x["status"]=="NO_STATIC_WITNESS_IN_FIXED_TURNS" for x in r["rows"][:8])
    rows=[x for x in r["rows"] if x["status"]=="STATIC_POSITIVE_NOT_NATIVE_REACH"]
    assert len(rows)==5 and all(x["rank"]==158 for x in rows)
    assert len({orbit(x["flop"]) for x in rows})==5
    plan=plans(rows,Path(sys.argv[1]).resolve(),out)
    dump(out/"frozen-plans.json",plan)
    inventory=archive_inventory(plan)
    dump(out/"retained-job-inventory.json",inventory)
    h=history(rows)
    dump(out/"historical-identity-review.json",h)
    final=dict(coverage=coverage(),rank157_static_positive=0,rank158_static_positive=5,
       new_root_job_specs=10,plans=plan,retained_archive_inventory=inventory,history=h,
       native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
       can_dispatch_native=False,
       limitations=["Source log and ZIP are static eligibility only. Root job specs are not executed or solved.",
                    "Prior completed native jobs must be reused, not repeated. Literal history and artifact names alone do not exclude indirect dynamic dispatch.",
                    "Rank157's bounded cohort does not prove exhaustion. No global historical clearance."])
    dump(out/"report.json",final)
    print(json.dumps(dict(coverage=final["coverage"],rank157=0,rank158=5,
        archive_counts=inventory["counts"],archive_hits=len(inventory["hits"]),archive_errors=len(inventory["errors"]),
        history_matches={f:len(v) for f,v in h["matching_commits"].items()},
        artifact_matches={f:len(v) for f,v in h["artifact_name_matches"].items()},
        artifact_listing_complete=h["artifact_listing_complete"],native_solves=0,cert_promotions=0)))
    assert not inventory["errors"],"Retained archive parsing incomplete; block dispatch"
if __name__=="__main__":main()
