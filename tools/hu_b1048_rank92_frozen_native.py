"""B1048: last two unattempted frozen B1012 roots for ranks 92/93/94. Candidate only; no registry writes."""
import argparse,io,json,os,re,subprocess,zipfile
from pathlib import Path
import hu_b711_bb_lead_rivers as n
import hu_b899_rank29_cohort_native as history
from hu_b975_rank109_positive_ingress import orbit,archive_inventory
from hu_b976_rank109_native import old_records,literal_pattern
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b568_caller_rivers import hand_cell
PARENT="cc1deef928751079b907a00093529bc462ed224e"
COHORT_PARENT="1167c0ff359a43219f0789c7ede0fbf0dff5d671"
PREVIOUS_NATIVE="4fdfd0d542a641fb40ef55e453c9fe2f123982c3"
LAST_NATIVE="742c1fe4c8f3200e505f11e30e261c37df676530"
B1046_NATIVE="4c7c66207b8aeb8de20b172518c6cd03bf769d09"
STATIC_ONLY={PREVIOUS_NATIVE:"tools/hu_b1013_rank92_frozen_native.py",LAST_NATIVE:"tools/hu_b1044_rank92_frozen_native.py",B1046_NATIVE:"tools/hu_b1046_rank92_frozen_native.py"}
SCOPE="data/solver_evidence/b1047_rank92_94_negative/cohort_scope.json"
ARCHIVED="data/solver_evidence/b1047_rank92_94_negative/classification.json"
BLOCKED="data/solver_evidence/b1047_rank92_94_negative/blocked_preflight.json"
PRIOR_CLASS="data/solver_evidence/b1014_rank92_94_negative/classification.json"
RUN=46731294307
AUDIT=46731293977
ART=15531114975
DIGEST="0d8984a608ef393c8235f4589e16b276c1b1e4a88a5b54e34edff4101e28141b"
FLOPS=("9c3d2h","9c3c2h")
SELECTED=["6c3d2h","6c3c2h","7c3d2h","7c3c2h","8c3d2h","8c3h2c","9c3d2h","9c3c2h"]
REG="data/nl2_hu_multiboard_status_current.json"
FILES={"tools/hu_b1048_rank92_frozen_native.py",".github/workflows/nl2-hu-b1048-rank92-frozen-native.yml","docs/NL2_HU_B1048_R92_R94_NEXT_FROZEN_NATIVE.md"}
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,x):p.write_bytes(n.json_bytes(x))
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for path,blob in {SCOPE:"0cbff5e729e9595eeed17d86476d5f314d50c69e",ARCHIVED:"f7894f06ae2555ad6288d233ed94aa96e30e5fe4",BLOCKED:"4aba3e953e1f4f5794686b6165f3afafc3126375","tools/hu_b1046_rank92_frozen_native.py":"c8b601f002544b40f4e73ae42bc999f087d4b697","data/solver_evidence/b1045_rank92_94_negative/classification.json":"3c70df38353a9819c2497dd13e9044d312aa12a3","data/solver_evidence/b1045_rank92_94_negative/cohort_scope.json":"0e1e8665755942def608965071cb9008499f219e","data/solver_evidence/b1045_rank92_94_negative/blocked_preflight.json":"b86f63d0609c041853720fd62ada486f1e669fe4","tools/hu_b1044_rank92_frozen_native.py":"553b18e8f9705f13b44df73729149c07d250c129",REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",PRIOR_CLASS:"fb234895de7f99f6f2710952363302830151d042","tools/hu_b1013_rank92_frozen_native.py":"1f0d37099e603d16809d93bad2e70e4caa68881a",".github/workflows/nl2-hu-full-batch-audit.yml":"5bdfa177cd4f0edac118fa3a9f87affe81c62973","tools/hu_b711_bb_lead_rivers.py":"7ba3ce3a3120378cf8de8c252eda0298365714e3","tools/hu_b711_bb_lead_routes.cjs":"0a18b2f5f11d725244cdaf5091ede76f26272a39"}.items():
        assert git("hash-object",path)==blob,path
    reg=read(REG)["records"]
    for rank,(mid,*_) in n.MODELS.items():
        assert (reg[mid]["frequency_rank"],reg[mid]["label"],reg[mid]["solver_profile"])==(rank,"APPROX","CO_BB")
        assert reg[mid]["estimated_nl2_occurrence_opportunity_frac"]>=.002
    return h
def cohort(raw,flop):
    assert len(raw)==3109 and sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        name,=[x for x in z.namelist() if x.endswith("cohort.json")]
        report=json.loads(z.read(name))
    assert report["schema"]=="NL2_B1012_R92_R94_NEW_ROOT_STATIC_COHORT_V1"
    assert report["parent"]==COHORT_PARENT and report["source_solver"]==n.SOLVER
    assert report["ranks"]==[92,93,94] and report["per_hand_frequency_pct"]==.446055
    assert report["native_solves"]==report["cert_promotions"]==0
    assert report["universe"]==208 and len(report["excluded"])==119
    assert [x[1] for x in report["selected_before_hand_evaluation"]]==SELECTED
    assert [x["flop"] for x in report["rows"]]==SELECTED
    assert all(x["ranks"][str(r)]["status"]=="STATIC_POSITIVE_ONLY" for x in report["rows"] for r in n.MODELS)
    assert tuple(SELECTED[6:])==FLOPS and len({orbit(f) for f in FLOPS})==2
    row,=[x for x in report["rows"] if x["flop"]==flop]
    assert not row["can_dispatch_native"] and not row["certifiable"]
    turns=list(dict.fromkeys(row["ranks"][str(r)]["witness"]["turn"] for r in n.MODELS))
    assert 1<=len(turns)<=3 and n.cards(flop).isdisjoint(turns)
    return report,row,turns
def preflight(a,h):
    priority()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(COHORT_PARENT,BRANCH,"completed","success")
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1012-rank92-94-static-root-cohort",3109,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,COHORT_PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    report,row,turns=cohort(raw,a.flop)
    a.ingress.write_bytes(raw)
    inv=archive_inventory([dict(canonical_flop=orbit(a.flop))])
    legacy=old_records(a.flop)
    pat=literal_pattern(a.flop)
    names=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    paths=sorted({p for p in names if re.search(pat,p,re.I)})
    rec=dict(head=h,flop=a.flop,turns=turns,static_row=row,source_artifact=ART,source_sha256=DIGEST,archive_inventory=inv,legacy_original_scope=legacy,historical_archive_paths=paths,can_dispatch_native=False)
    dump(a.receipt,rec)
    assert not(inv["hits"] or inv["errors"] or legacy["matches"] or paths),"Historical collision or incomplete inventory"
    prior=read(PRIOR_CLASS)
    assert prior["ranks"]==[92,93,94] and prior["cert_promotions"]==0
    assert [o["flop"] for o in prior["observations"]]==SELECTED[:2]
    assert all(o["no_repeat_root"] and not any(o["proof"]["positive_distinct_flops_by_rank"].values()) for o in prior["observations"])
    scope=read(SCOPE)
    archived=read(ARCHIVED)
    blocked=read(BLOCKED)
    assert scope["ranks"]==[92,93,94] and scope["no_repeat_native"] and not scope["cohort_complete"]
    assert scope["archived_native_negative_flops"]==SELECTED[:2]+[SELECTED[3],SELECTED[4]]
    assert scope["blocked_preflight_flops"]==[SELECTED[2],SELECTED[5]] and scope["unattempted_frozen_flops"]==SELECTED[6:]
    assert archived["cert_promotions"]==0 and not any(archived["positive_distinct_flops_by_rank"].values())
    assert len(archived["observations"])==1 and archived["observations"][0]["flop"]==SELECTED[4] and archived["observations"][0]["no_repeat_root"]
    assert blocked["flop"]==SELECTED[5] and blocked["native_solves"]==0 and not blocked["dispatch_allowed"]
    previous=read("data/solver_evidence/b1045_rank92_94_negative/classification.json")
    assert previous["ranks"]==[92,93,94] and previous["cert_promotions"]==0 and not any(previous["positive_distinct_flops_by_rank"].values())
    assert len(previous["observations"])==1 and previous["observations"][0]["flop"]==SELECTED[3] and previous["observations"][0]["no_repeat_root"]
    oldblocked=read("data/solver_evidence/b1045_rank92_94_negative/blocked_preflight.json")
    assert oldblocked["flop"]==SELECTED[2] and oldblocked["native_solves"]==0 and not oldblocked["dispatch_allowed"]
    assert a.flop in scope["unattempted_frozen_flops"] and a.flop not in scope["archived_native_negative_flops"]+scope["blocked_preflight_flops"]
    rec["archived_scope_sha256"]=sha(Path(SCOPE).read_bytes())
    rec["archived_classification_sha256"]=sha(Path(ARCHIVED).read_bytes())
    assert "flop: [6c3d2h, 6c3c2h]" in Path(".github/workflows/nl2-hu-b1013-rank92-frozen-native.yml").read_text()
    assert git("merge-base","--is-ancestor",PREVIOUS_NATIVE,PARENT)==""
    # Only the exact frozen SELECTED declaration in the three pinned prior native wrappers is permitted.
    # Every other post-cohort match (even a static-looking one) blocks.
    post=git("log","--full-history","--no-renames","--format=%H","-i","-G",pat,COHORT_PARENT+".."+PARENT,"--","tools",".github/workflows").splitlines()
    rec["post_cohort_literal_commits"]=post
    dump(a.receipt,rec)
    assert set(post)<=set(STATIC_ONLY),"Unadjudicated historical source lead"
    adjudicated={}
    for c in post:
        allowed={"+"+line for line in Path(STATIC_ONLY[c]).read_text().splitlines()
                 if line.startswith("SELECTED=") and re.search(pat,line,re.I)}
        assert len(allowed)==1
        changed=git("show","--format=","--unified=0",c,"--","tools",".github/workflows").splitlines()
        matching=[line for line in changed if line.startswith(("+","-")) and re.search(pat,line,re.I)]
        assert len(matching)==1 and set(matching)==allowed,(c,matching)
        adjudicated[c]=sorted(allowed)
    rec["adjudicated_static_only_lines"]=adjudicated
    rec["prior_negative_classification_sha256"]=sha(Path(PRIOR_CLASS).read_bytes())
    rec["global_history_clearance"]=False
    dump(a.receipt,rec)
    history.PARENT=COHORT_PARENT
    rec["dedup"]=history.historical_dispatch(a.flop)
    active=[]
    readonly=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        for w in q["workflow_runs"]:
            if w["head_sha"]==h:continue
            item=dict(id=w["id"],head=w["head_sha"],name=w["name"],path=w.get("path"))
            # Only this parent's pinned contents:read audit may run concurrently.
            if (w["head_sha"],w["name"],w.get("path"))==(PARENT,"NL2 full batch audit",".github/workflows/nl2-hu-full-batch-audit.yml"):
                readonly.append(item)
            else:active.append(item)
    rec["parallel_other_head"]=active
    rec["verified_readonly_parent_audits"]=readonly
    dump(a.receipt,rec)
    assert not active,"Concurrent other-head work"
    rec["can_dispatch_native"]=True
    dump(a.receipt,rec)
    print(json.dumps(dict(flop=a.flop,turns=turns,archive_counts=inv["counts"],dedup=rec["dedup"],can_dispatch_native=True)))
def static_factory(row,report):
    def static(flop,routes,pipeline,ranges):
        assert ranges.SPOTS[n.SPOT]==n.PROFILE
        assert sha(subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"]))==report["route_sha256"]
        job=n.root_job(flop,pipeline)
        assert (job["pot"],job["stack"],job["rake_rate"],job["rake_cap"])==(550,9750,.05,1000)
        ws=ranges.ranges(n.SPOT,"gto")
        assert (job["oop"],job["ip"])==tuple(ranges.to_str(w) for w in ws)
        assert not job.get("locks") and job.get("hero") is None
        weights=[dict(zip(ranges.NAMES,w,strict=True)) for w in ws]
        witnesses={}
        for rank,(mid,pct,pot,stack,spr) in n.MODELS.items():
            c=routes[str(rank)]
            assert (c["id"],c["rank"],c["spot"],c["actor"],c["source"],c["line"],c["pct"],c["root_pot"],c["root_stack"],c["turn_pot"],c["turn_stack"],c["river_pot"],c["river_stack"],c["spr"])==(mid,rank,n.SPOT,0,"ln-bb-t_model-cge9jz",n.FLOP_LINE+"/b"+str(pct)+" c/",pct,550,9750,1100,9475,pot,stack,spr)
            assert abs(stack/pot/spr-1)<=.05
            w=row["ranks"][str(rank)]["witness"]
            hero,villain,turn,river=w["hero_bb"],w["villain_co"],w["turn"],w["river"]
            public=flop+turn+river
            assert turn in n.CASES[flop] and len(n.cards(public+hero+villain))==9
            actual=[float(weights[0][n.range_class(hero)]),float(weights[1][n.range_class(villain)])]
            assert actual==w["preflop_weights"] and min(actual)>0
            cells=[hand_cell(hero,public[:k]) for k in (6,8,10)]
            assert [x[0] for x in cells]==w["cells"]
            route=c["routes"]
            assert route["flop"][cells[0][0]]=="跟" and n.ACTION[route["turn"][cells[1][0]]]=="b"+str(pct)
            assert route["river"][cells[2][0]]==w["river_action"]
            assert n.ACTION[w["river_action"]]=={92:"x",93:"b50",94:"b75"}[rank]
            witnesses[str(rank)]=dict(hero=hero,villain=villain,turn=turn,river=river,cells=cells,pinned_preflop_weights=actual,not_a_native_policy_witness=True)
        return job,witnesses
    return static
def run(a):
    h=guard()
    if a.preflight:
        preflight(a,h)
        return
    rec=read(a.receipt)
    report,row,turns=cohort(a.ingress.read_bytes(),a.flop)
    assert (rec["head"],rec["flop"],rec["source_artifact"],rec["source_sha256"],rec["can_dispatch_native"])==(h,a.flop,ART,DIGEST,True)
    assert rec["turns"]==turns and rec["static_row"]==row and not rec["parallel_other_head"]
    assert not(rec["dedup"]["history_matches"] or rec["dedup"]["artifact_name_matches"])
    assert rec["prior_negative_classification_sha256"]==sha(Path(PRIOR_CLASS).read_bytes())
    assert set(rec["post_cohort_literal_commits"])<=set(STATIC_ONLY) and not rec["global_history_clearance"]
    assert rec["archived_scope_sha256"]==sha(Path(SCOPE).read_bytes()) and rec["archived_classification_sha256"]==sha(Path(ARCHIVED).read_bytes())
    if a.driver:assert not a.output.exists()
    else:assert (a.output/"proof.json").is_file()
    a.routes.write_bytes(subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"]))
    n.CASES={a.flop:turns}
    n.static=static_factory(row,report)
    n.run(a)
    p=a.output/"proof.json";proof=read(p)
    assert (proof["flop"],proof["actor"],proof["spot"])==(a.flop,0,"CO_BB")
    assert [t["turn"] for t in proof["turns"]]==turns
    proof.update(schema="NL2_B1048_R92_R94_FROZEN_NATIVE_CANDIDATE_V1",source_artifact=ART,source_sha256=DIGEST,historical_preflight_sha256=sha(a.receipt.read_bytes()),independent_same_two_physical_hands_gate_pending=True,not_a_certification=True)
    dump(p,proof)
    print(json.dumps(dict(flop=a.flop,positive=proof["positive_distinct_flops_by_rank"],cert_promotions=0)))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("solver","output","receipt","ingress","routes"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
