"""B1032: one frozen never-executed rank157 root, exact authenticated collision exception; no promotion."""
import argparse,io,json,os,re,sys,zipfile
from pathlib import Path
import hu_b899_rank29_cohort_native as history
from hu_b975_rank109_positive_ingress import orbit,archive_inventory
from hu_b976_rank109_native import old_records,literal_pattern
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1025_rank157_texture_ingress import route,MID
from hu_b992_utg_new_ingress import cards,cls,DECK,RANGE_SHA,EXTRA_SPOTS
from hu_b463_rank45_gate import SOLVER,RUST
from hu_b483_locked_medium import PIPELINE,RANGES,POOL,proof
from hu_b467_river_source_gate import json_bytes,compact
from hu_b637_rank57 import solve
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b568_caller_rivers import hand_cell
from hu_checked_gto_boundary import prepare_job
from hu_sequential_cfr_reach import accepted,cardkey,game_reach
from hu_b1023_rank128_native import pair_count,first_pair,weighted,node

PARENT="ea50b6db0eb9b3c537448ffbeb7a495d3bb52fc8"
FAILED_PARENT="a8f6041d9ed59bf2f1e974fa71bc9b46bdb959d1"
FAILED_RUN=46856231533
FAILED_AUDIT=46856231191
HISTORY="aef1608faecf8fb12c21062455a996d35e6ad865"
RUN=46845756338
AUDIT=46845756135
ART=15586691757
DIGEST="468578bf49e9e7ca2c2d7e9732e65669703f576192f2614d5f6d95291ace28a6"
FLOPS=("2c3c7d",)
SELECTED=("2c2d7h","2c3c7c","2c3c7d","2c3cJd")
TURNS={"2c3c7d":"8c","2c3cJd":"Qc"}
REG="data/nl2_hu_multiboard_status_current.json"
REPAIR_PARENT="24830b5eb723a2babaa26269e9cac7cb2612fc60"
B1028="f90f34e31e256e87a29fa955472f17ce6113bae2"
CURRENT_PARENT="4defa86850c0a9f1430f9e2aed14c47feabb7e01"
FILES={"tools/hu_b1032_rank157_native.py",".github/workflows/nl2-hu-b1032-rank157-native.yml","docs/NL2_HU_B1032_R157_ADJUDICATED_NATIVE.md"}
LINE="x b50 c"
RIVER=LINE+"/b75 c/"
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,o):p.write_bytes(json_bytes(o))
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==CURRENT_PARENT
    assert set(git("diff","--name-only",CURRENT_PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,d in {REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0","data/nl2_hu_multiboard_prerank.json":"7519db4affc935040f07d455e090ce9d3bc07138","tools/hu_b1025_rank157_texture_ingress.py":"216f4ff6c8b33c1a9266c3333471b66562bd4a2a"}.items():assert git("hash-object",f)==d,f
    rec=read(REG)["records"][MID]
    assert (rec["frequency_rank"],rec["label"],rec["solver_profile"],rec["assumed_model_node_spr"])==(157,"APPROX","UTG_CO",2.6)
    assert rec["estimated_nl2_occurrence_opportunity_frac"]==.0020270453
    return h
def cohort(raw,f):
    assert len(raw)==2278 and sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        name,=[n for n in z.namelist() if n.endswith("report.json")]
        report=json.loads(z.read(name))
    assert report["schema"]=="NL2_B1025_R157_DISTINCT_TEXTURE_INGRESS_V1"
    assert (report["head"],report["rank"],report["model"],report["solver"],report["actor"],report["flop_line"])==(PARENT,157,MID,SOLVER,0,LINE)
    assert (report["turn_paid_cents"],report["river_pot_cents"],report["river_stack_cents"])==(975,3250,8450)
    assert report["native_solves"]==report["cert_promotions"]==0 and not report["can_dispatch_native"]
    assert tuple(x[1] for x in report["selection"]["selected_before_hand_evaluation"])==SELECTED
    assert tuple(x["flop"] for x in report["rows"])==SELECTED
    assert len({orbit(f) for f in SELECTED})==4
    row,=[x for x in report["rows"] if x["flop"]==f]
    assert row["status"]=="STATIC_POSITIVE_NOT_NATIVE_REACH" and not row["can_dispatch_native"] and not row["certifiable"]
    assert row["witness"]["turn"]==TURNS[f]
    return report,row
def b1026_failed_boundary():
    # B1026 ended before the native driver build. Its two flops stay BLOCKED,
    # and the other two frozen flops were not in its dispatch matrix.
    assert git("rev-parse",FAILED_PARENT+"^")==PARENT
    old_files={"tools/hu_b1026_rank157_native.py",".github/workflows/nl2-hu-b1026-rank157-native.yml","docs/NL2_HU_B1026_R157_FROZEN_NATIVE.md"}
    assert set(git("diff","--name-only",PARENT,FAILED_PARENT).splitlines())==old_files
    assert git("hash-object","tools/hu_b1026_rank157_native.py")=="255a22eaae5fc077edb9e1fc529b63a35dbc62b9"
    assert git("hash-object",".github/workflows/nl2-hu-b1026-rank157-native.yml")=="926cb6ebd477c39e68fdcc5dc8403b5bf46db439"
    assert "flop: [2c2d7h, 2c3c7c]" in Path(".github/workflows/nl2-hu-b1026-rank157-native.yml").read_text()
    for rid,conclusion in ((FAILED_RUN,"failure"),(FAILED_AUDIT,"success")):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(FAILED_PARENT,BRANCH,"completed",conclusion)
    js=api("/actions/runs/"+str(FAILED_RUN)+"/jobs?per_page=100")
    assert js["total_count"]==len(js["jobs"])==2
    assert {j["name"] for j in js["jobs"]}=={"solve (2c2d7h)","solve (2c3c7c)"}
    for j in js["jobs"]:
        assert j["conclusion"]=="failure"
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        assert steps["Authenticate frozen cohort and clear historical dispatches"]=="failure"
        assert steps["Build pinned Rust driver"]==steps["Solve one new original and replay exact sources without driver"]=="skipped"
    ar=api("/actions/runs/"+str(FAILED_RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==0 and not ar["artifacts"]
    return dict(run=FAILED_RUN,audit=FAILED_AUDIT,head=FAILED_PARENT,blocked_flops=["2c2d7h","2c3c7c"],native_solves=0,artifacts=0,reason="PREFLIGHT_REGISTRY_SPR_MISMATCH_NOT_NATIVE_NEGATIVE")
def failed_boundary():
    old=b1026_failed_boundary()
    assert git("rev-parse",REPAIR_PARENT+"^")==FAILED_PARENT
    actual={"tools/hu_b1027_rank157_native.py",".github/workflows/nl2-hu-b1027-rank157-native.yml","docs/NL2_HU_B1027_R157_REMAINING_NATIVE.md"}
    assert set(git("diff","--name-only",FAILED_PARENT,REPAIR_PARENT).splitlines())==actual
    assert git("hash-object","tools/hu_b1027_rank157_native.py")=="ea465b56b3a2954ca8d04c9d0e11870b3ef616d1"
    assert git("hash-object",".github/workflows/nl2-hu-b1027-rank157-native.yml")=="7778e75451127c6f7dd003d4801004c872a5e0ad"
    assert "flop: [2c3c7d, 2c3cJd]" in Path(".github/workflows/nl2-hu-b1027-rank157-native.yml").read_text()
    for rid,conclusion in ((46865347169,"failure"),(46865346997,"success")):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(REPAIR_PARENT,BRANCH,"completed",conclusion,1)
    js=api("/actions/runs/46865347169/jobs?per_page=100")
    assert js["total_count"]==len(js["jobs"])==2
    assert {j["id"]:j["name"] for j in js["jobs"]}=={143405126345:"solve (2c3c7d)",143405126960:"solve (2c3cJd)"}
    for j in js["jobs"]:
        assert j["conclusion"]=="failure"
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        assert steps["Authenticate frozen cohort and clear historical dispatches"]=="failure"
        assert steps["Build pinned Rust driver"]==steps["Solve one new original and replay exact sources without driver"]=="skipped"
    ar=api("/actions/runs/46865347169/artifacts?per_page=100")
    assert ar["total_count"]==0 and not ar["artifacts"]
    return dict(b1026=old,b1027=dict(run=46865347169,audit=46865346997,head=REPAIR_PARENT,blocked_flops=["2c3c7d","2c3cJd"],native_solves=0,artifacts=0,reason="PREFLIGHT_CHANGED_PATH_MISMATCH_NOT_NATIVE_NEGATIVE"))
def b1028_boundary(outdir):
    assert git("rev-parse",B1028+"^")==REPAIR_PARENT
    prior={"tools/hu_b1028_rank157_native.py",".github/workflows/nl2-hu-b1028-rank157-native.yml","docs/NL2_HU_B1028_R157_PREFLIGHT_REPAIR.md"}
    assert set(git("diff","--name-only",REPAIR_PARENT,B1028).splitlines())==prior
    for rid,conclusion in ((46875367264,"failure"),(46875366964,"success")):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(B1028,BRANCH,"completed",conclusion,1)
    js=api("/actions/runs/46875367264/jobs?per_page=100")
    assert js["total_count"]==len(js["jobs"])==2
    assert {j["id"]:j["name"] for j in js["jobs"]}=={143440013167:"solve (2c3cJd)",143440013549:"solve (2c3c7d)"}
    for j in js["jobs"]:
        assert j["conclusion"]=="failure"
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        assert steps["Authenticate frozen cohort and clear historical dispatches"]=="failure"
        assert steps["Build pinned Rust driver"]==steps["Solve one new original and replay exact sources without driver"]=="skipped"
    expected={
        15600621121:("2c3cJd",3577,"5cbe2ef7dfce4d0ff99323152eb91e2000413f8bc33a9bf40ec67f9fa06ef36d"),
        15598294731:("2c3c7d",3554,"3d0181bc0b11282a4555f9a103b5ea688e5b7cbdb5dec8221259b75e2fcfbfe9")}
    inventory=api("/actions/runs/46875367264/artifacts?per_page=100")
    assert inventory["total_count"]==2 and {x["id"] for x in inventory["artifacts"]}==set(expected)
    receipts=[]
    for ident,(f,size,digest) in expected.items():
        meta=next(x for x in inventory["artifacts"] if x["id"]==ident)
        assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1028-R157-"+f,size,"sha256:"+digest,False)
        assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(46875367264,B1028)
        raw=api("/actions/artifacts/"+str(ident)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            members=[n for n in z.namelist() if not n.endswith("/")]
            assert len(members)==2 and {Path(n).name for n in members}=={"preflight.json","b1025-original.zip"}
            rec=json.loads(z.read(next(n for n in members if Path(n).name=="preflight.json")))
            assert sha(z.read(next(n for n in members if Path(n).name=="b1025-original.zip")))==DIGEST
        assert (rec["head"],rec["flop"],rec["can_dispatch_native"],rec["source_artifact"],rec["source_sha256"])==(B1028,f,False,ART,DIGEST)
        assert "dedup" not in rec and not rec["historical_archive_paths"] and not rec["archive_inventory"]["hits"] and not rec["archive_inventory"]["errors"] and not rec["legacy_original_scope"]["matches"]
        (outdir/("b1028-"+f+"-original.zip")).write_bytes(raw)
        receipts.append(dict(flop=f,artifact=ident,sha256=digest,can_dispatch_native=False,native_solves=0))
    return dict(head=B1028,run=46875367264,audit=46875366964,receipts=receipts,
        blocked_other_flop="2c3c7d",unresolved_artifact_name_lead=dict(id=15272283063,name="B941-R92-8h7h3c-2c"),
        note="Artifact-name substring may span a turn boundary; not dismissed without native source review.")

def verified_collision(a,blocked):
    import hu_b1031_rank157_collision_adjudication as prior
    assert a.flop=="2c3c7d" and TURNS[a.flop]=="8c"
    assert git("rev-list","--reverse",HISTORY+".."+CURRENT_PARENT).splitlines()==[
        PARENT,FAILED_PARENT,REPAIR_PARENT,B1028,
        "f3f38f2d4e19f7a7264600cd9026e42a3cb70efe",
        "0564b189f5348e6a1e50fdcf481d84b21e6ecdfa",
        "cbd2ce99ecda70e134b929cca9a8fa82da8b7c03",CURRENT_PARENT]
    # Only this known collision is cleared; neither other artifact names nor
    # other source orbits are exempted. Revalidate original archive bytes.
    for rid in (46895925749,46895925618):
        run=api("/actions/runs/"+str(rid))
        assert (run["head_sha"],run["head_branch"],run["status"],run["conclusion"],run["run_attempt"])==(CURRENT_PARENT,BRANCH,"completed","success",1)
    aid=15612520816;digest="5e353660b72a688d060324a858a1bd1c82bb73182cdfa562325eb45f17e633b0"
    meta=api("/actions/artifacts/"+str(aid))
    assert (meta["name"],meta["digest"],meta["size_in_bytes"],meta["expired"],meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==("B1031-rank157-exact-collision-adjudication","sha256:"+digest,8482,False,46895925749,CURRENT_PARENT)
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(raw)==8482 and sha(raw)==digest
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        name,=[n for n in z.namelist() if Path(n).name=="report.json"]
        q=json.loads(z.read(name))
    assert (q["head"],q["rank"],q["target_flop"],q["target_turn"],q["artifact"],q["artifact_name"],q["original_flop"],q["original_turn"],q["classification"])==(CURRENT_PARENT,157,a.flop,"8c",prior.AID,"B941-R92-8h7h3c-2c","8h7h3c","2c","EXACT_ARTIFACT_NOT_SAME_FLOP_ORBIT")
    assert q["prior_blocked_receipts"]==blocked
    assert q["source_negative_retained"] and q["other_historical_leads_not_cleared"] and q["requires_new_full_history_dedup"] and not q["can_dispatch_native"]
    assert q["native_solves"]==q["cert_promotions"]==0
    assert (q["original_zip_sha256"],q["original_job_sha256"],q["original_result_sha256"])==(prior.DIGEST,prior.JOB,prior.RESULT)
    original=api("/actions/artifacts/"+str(prior.AID))
    assert (original["name"],original["digest"],original["expired"],original["workflow_run"]["id"],original["workflow_run"]["head_sha"])==(q["artifact_name"],"sha256:"+prior.DIGEST,False,46167750321,prior.BASE)
    source=(prior.PREFIX/"8h7h3c-2c.zip").read_bytes()
    assert len(source)==90252 and sha(source)==prior.DIGEST
    assert source==api("/actions/artifacts/"+str(prior.AID)+"/zip",raw=True)
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        assert z.testzip() is None
        j,=[n for n in z.namelist() if n.endswith("gto/job.json")]
        v,=[n for n in z.namelist() if n.endswith("gto/result.json")]
        jb,rs=z.read(j),z.read(v)
    assert (sha(jb),sha(rs))==(prior.JOB,prior.RESULT)
    job=json.loads(jb)
    assert (job["flop"],job["turn"])==("8h7h3c","2c")
    assert orbit(job["flop"])!=orbit(a.flop)
    assert q["original_flop_orbit"]==str(orbit(job["flop"])) and q["target_flop_orbit"]==str(orbit(a.flop))
    (a.receipt.parent/"b1031-original.zip").write_bytes(raw)
    return dict(artifact=aid,sha256=digest,classification=q["classification"],excluded_artifact_id=prior.AID,excluded_artifact_name=q["artifact_name"],original_job_sha256=prior.JOB,original_result_sha256=prior.RESULT)

def stable_historical_dispatch(flop,adjudication):
    # Preserve the original conservative substring matching and historical ref.
    # No concurrent matrix uploads from this workflow. Require two identical,
    # complete metadata snapshots; a shifting page is never considered cleared.
    vs=history.variants(flop)
    pattern="|".join(v for v in vs)
    commits=git("log","--format=%H","--regexp-ignore-case","-G",pattern,HISTORY,"--",".github/workflows","tools")
    assert not commits,("historical dispatch lead: do not solve",commits)
    def snapshot():
        rows={}; total=None
        for page in range(1,101):
            q=api("/actions/artifacts?per_page=100&page="+str(page))
            if total is None: total=q["total_count"]
            if q["total_count"]!=total:return None
            for row in q["artifacts"]:
                if row["id"] in rows:return None
                rows[row["id"]]=row["name"]
            if len(q["artifacts"])<100:
                return rows if len(rows)==total else None
        raise RuntimeError("artifact inventory not exhausted")
    previous=None
    for attempt in range(4):
        current=snapshot()
        if current is not None and previous is not None and current==previous:
            # The exact two B1028 ZIPs were byte-verified as preflight-only
            # by b1028_boundary before this call. Exclude only those IDs,
            # except the one independently adjudicated B941 distinct-flop identity.
            assert flop=="2c3c7d" and adjudication["excluded_artifact_id"]==15272283063 and adjudication["excluded_artifact_name"]=="B941-R92-8h7h3c-2c"
            excluded={15600621121:"B1028-R157-2c3cJd",15598294731:"B1028-R157-2c3c7d",15272283063:"B941-R92-8h7h3c-2c"}
            assert all(current.get(i)==n for i,n in excluded.items()),"missing authenticated preflight-only artifacts"
            hits=[dict(id=i,name=n) for i,n in current.items() if i not in excluded and any(v in re.sub(r"[^a-z0-9]","",n.lower()) for v in vs)]
            assert not hits,("historical artifact lead: do not solve",hits)
            return dict(history_matches=[],artifact_name_matches=[],artifact_metadata_rows=len(current),
                historical_ref=HISTORY,stable_identical_snapshots=2,snapshot_attempts=attempt+1,
                excluded_authenticated_preflight_only_artifact_ids=[15598294731,15600621121],
                excluded_authenticated_distinct_flop_artifact_id=15272283063,
                inventory_identity_sha256=sha(json_bytes(sorted(current.items()))),
                limitations="Expired unlisted sources or unrecorded dispatches cannot be excluded.")
        previous=current
    raise RuntimeError("artifact inventory did not stabilize; do not dispatch")

def preflight(a,h):
    priority()
    blocked=failed_boundary()
    blocked["b1028"]=b1028_boundary(a.receipt.parent)
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(PARENT,BRANCH,"completed","success")
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1025-rank157-distinct-texture-ingress",2278,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    report,row=cohort(raw,a.flop)
    a.ingress.write_bytes(raw)
    inv=archive_inventory([dict(canonical_flop=orbit(a.flop))])
    legacy=old_records(a.flop);pat=literal_pattern(a.flop)
    names=git("log",HISTORY,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    paths=sorted({p for p in names if re.search(pat,p,re.I)})
    rec=dict(head=h,flop=a.flop,blocked_previous_dispatch=blocked,static_row=row,source_artifact=ART,source_sha256=DIGEST,archive_inventory=inv,legacy_original_scope=legacy,historical_archive_paths=paths,can_dispatch_native=False)
    dump(a.receipt,rec)
    assert not(inv["hits"] or inv["errors"] or legacy["matches"] or paths),"Historical collision or incomplete inventory"
    assert git("rev-parse",PARENT+"^")==HISTORY
    assert set(git("diff","--name-only",HISTORY,PARENT).splitlines())=={"tools/hu_b1025_rank157_texture_ingress.py",".github/workflows/nl2-hu-b1025-rank157-texture-ingress.yml","docs/NL2_HU_B1025_R157_TEXTURE_INGRESS.md"}
    history.PARENT=HISTORY
    rec["collision_adjudication"]=verified_collision(a,blocked)
    dump(a.receipt,rec)
    rec["dedup"]=stable_historical_dispatch(a.flop,rec["collision_adjudication"])
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend(dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h)
    rec["parallel_other_head"]=active
    dump(a.receipt,rec);assert not active,"Concurrent other-head work"
    rec["can_dispatch_native"]=True;dump(a.receipt,rec)
    print(json.dumps(dict(flop=a.flop,turn=TURNS[a.flop],dedup=rec["dedup"],can_dispatch_native=True)))
def parent(root,t):
    n,=[x for x in root["nodes"] if x["line"]==LINE+"/" and x["board"].endswith(t)]
    assert (n["player"],n["pot"],n["bets"])==(0,1300,[325,325])
    assert cards(n["board"])==cards(root["flop"]+t)
    return n
def prior(root,p):
    f=p["board"][:6]
    a,b,c=[node(root,line,f,s) for line,s in (("",0),("x",1),("x b50",0))]
    assert [(n["player"],n["pot"],n["bets"]) for n in (a,b,c)]==[(0,650,[0,0]),(1,650,[0,0]),(0,975,[0,325])]
    return [weighted(root,p,0,"wr")&accepted(a,root["hands"],"x")&accepted(c,root["hands"],"c"),weighted(root,p,1,"wr")&accepted(b,root["hands"],"b50")]
def gate(root,t,fc,tc,rc):
    p=parent(root,t);b=p["board"]
    h,v=prior(root,p)
    visible={x for x in h if hand_cell("".join(x),b[:6])[0] in fc and hand_cell("".join(x),b)[0] in tc}
    viable=[]
    for r in DECK:
        if r in cards(b):continue
        hs={x for x in visible if r not in x and hand_cell("".join(x),b+r)[0] in rc}
        vs={x for x in v if r not in x}
        if pair_count(hs,vs):viable.append(r)
    picks=viable if len(viable)<=12 else [viable[round(i*(len(viable)-1)/11)] for i in range(12)]
    return dict(parent_seat_counts=[len(h),len(v)],parent_pair_count=pair_count(h,v),root_ui_hero_combos=len(visible),eligible_rivers=len(viable),preselected_rivers=picks),picks
def turn_job(root,t,picks,pipeline):
    p=parent(root,t)
    job=pipeline.make_job("UTG_CO","gto",root["flop"],"result.json",iters=2450,target=.4,rank=.4,compress=False)
    job.update(pipeline.SUB)
    job.update(oop="",ip="",pot=1300,stack=9425,turn=t,line0=["x","b50","c","/"],root_no_bet=False,
        turn_oop="33%,50%,75%,100%",turn_ip="33%,50%,75%,100%",river_oop="50%,75%,100%,a",river_ip="50%,75%,100%,a",river_donk="50%,75%,100%",
        extract=[dict(prefix=[],street=True)]+[dict(prefix=["b75","c",r],street=False) for r in picks])
    for s,k in enumerate(("oop_w","ip_w")):
        job[k]=[[h,w] for h,w in zip(root["hands"][s],p["wr"][s],strict=True) if w>1e-4]
        assert job[k]
    return job
def observations(root,g,t,picks,fc,tc,rc):
    g.update(line0=LINE,turn=t,rivers=picks)
    masks=game_reach(root,g)[0]
    parent_seats=prior(root,parent(root,t))
    nodes=[n for n in g["nodes"] if (n["line"],n["player"])==(RIVER,0)]
    assert len(nodes)==len(picks) and {n["board"][-2:] for n in nodes}==set(picks)
    out={}
    for n in nodes:
        b=n["board"];tb=b[:8]
        assert cards(b[:6])==cards(root["flop"]) and b[6:8]==t and len(cards(b))==5
        assert (n["pot"],n["bets"],g["stack"]-975)==(3250,[975,975],8450)
        assert abs(8450/3250/2.6-1)<=.05 and {"b50","b75"}<=set(n["acts"])
        a,c=node(g,LINE+"/",tb,0),node(g,LINE+"/b75",tb,1)
        assert (a["pot"],a["bets"],c["pot"],c["bets"])==(1300,[0,0],2275,[975,0])
        seats=[weighted(g,n,s,"w")&parent_seats[s] for s in (0,1)]
        seats[0]&=accepted(a,g["hands"],"b75")
        seats[1]&=accepted(c,g["hands"],"c")
        shown={h for h in seats[0]&accepted(n,g["hands"],"b75")
            if hand_cell("".join(h),b[:6])[0] in fc and hand_cell("".join(h),tb)[0] in tc
            and rc.get(hand_cell("".join(h),b)[0])=="下注 ¾"}
        p=proof(root,g,n,masks)
        assert bool(pair_count(shown,seats[1]))<=bool(p["strict_legal_combos"])
        out[b]=dict(reach=p,hero_displayed=sorted(shown),oop_prior=sorted(seats[0]),ip_prior=sorted(seats[1]))
    return out
def main(a):
    h=guard()
    if a.preflight:preflight(a,h);return
    report,row=cohort(a.ingress.read_bytes(),a.flop);rec=read(a.receipt)
    assert (rec["head"],rec["flop"],rec["static_row"],rec["source_artifact"],rec["source_sha256"],rec["can_dispatch_native"])==(h,a.flop,row,ART,DIGEST,True)
    assert not rec["parallel_other_head"] and not(rec["dedup"]["history_matches"] or rec["dedup"]["artifact_name_matches"])
    assert rec["collision_adjudication"]["excluded_artifact_id"]==rec["dedup"]["excluded_authenticated_distinct_flop_artifact_id"]==15272283063
    assert sha((a.receipt.parent/"b1031-original.zip").read_bytes())==rec["collision_adjudication"]["sha256"]
    solver=a.solver.resolve();py=solver/"postflop/py"
    assert sys.version_info[:2]==(3,11) and git("-C",str(solver),"rev-parse","HEAD")==SOLVER
    for path,d in [(py/"pipeline.py",PIPELINE),(py/"ranges.py",RANGES),(solver/"inputs/pool_stats.json",POOL)]:assert sha(path.read_bytes())==d
    if a.driver:
        assert not a.output.exists() and a.driver.resolve()==solver/"postflop/pfdriver/target/release/pfdriver"
        assert git("-C",str(solver/"postflop/postflop-solver"),"rev-parse","HEAD")==RUST
    else:assert (a.output/"proof.json").is_file()
    sys.path.insert(0,str(py));import pipeline,ranges
    pipeline.SPOTS.update(EXTRA_SPOTS);ranges.SPOTS.update(EXTRA_SPOTS)
    pool=read(solver/"inputs/pool_stats.json")["NL2"]
    r,fc,tc,rc,terminal,digest=route()
    assert (r,digest,terminal)==(report["route"],report["route_sha256"],report["terminal_gate"])
    w=row["witness"];t=TURNS[a.flop];b=a.flop+t+w["river"]
    assert len(cards(b+"".join(w["hero"]+w["opponent"])))==9
    assert [hand_cell("".join(w["hero"]),b[:k])[0] for k in (6,8,10)]==w["cells"]
    assert w["cells"][0] in fc and w["cells"][1] in tc and rc[w["cells"][2]]==w["terminal_action"]
    for mode in ("gto","exp_oop"):
        weights=ranges.ranges("UTG_CO",mode)
        assert sha(compact([ranges.to_str(x) for x in weights]))==RANGE_SHA[mode]
        mapped=[dict(zip(ranges.NAMES,x,strict=True)) for x in weights]
        assert [float(mapped[s][cls(w[key])]) for s,key in enumerate(("hero","opponent"))]==w["source_class_weights"][mode]
    j=pipeline.make_job("UTG_CO","gto",a.flop,"result.json",iters=2300,target=.45,rank=.45,compress=True)
    j.update(flop_oop="33%,50%,75%,100%",flop_ip="33%,50%,75%,100%",extract=[dict(prefix=[],street=True),dict(prefix=["x","b50","c",t],street=False,raw=True)])
    assert (j["pot"],j["stack"],j["rake_rate"],j["rake_cap"])==(650,9750,.05,1000)
    assert (j["oop"],j["ip"])==tuple(ranges.to_str(x) for x in ranges.ranges("UTG_CO","gto")) and not j.get("locks") and j.get("hero") is None
    a.output.mkdir(parents=True,exist_ok=True)
    root=solve(a.output/"flop",j,a.driver)
    assert (root["flop"],root["pot"],root["stack"])==(a.flop,650,9750) and 0<=root["info"]["gto_expl_pct"]<=.5 and not root["info"].get("lock_stats")
    diagnostic,picks=gate(root,t,fc,tc,rc)
    out=dict(schema="NL2_B1032_R157_NATIVE_CANDIDATE_V1",head=h,rank=157,model=MID,flop=a.flop,spot="UTG_CO",actor=0,turn=t,line=RIVER,source_artifact=ART,source_sha256=DIGEST,solver=SOLVER,rust=RUST,pipeline_sha256=PIPELINE,ranges_sha256=RANGES,pool_sha256=POOL,root_gap_pct=root["info"]["gto_expl_pct"],preflight_sha256=sha(a.receipt.read_bytes()),route_sha256=digest,root_gate=diagnostic,picks=picks,positive_distinct_flops=0,native_flop_solves=1,native_turn_solves=0,native_lock_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,negative_stage="ZERO_ROOT_JOINT_UI_RIVERS",not_a_certification=True,scope="Frozen original GTO flop; downstream partial measured NL2 marginal OOP hero-lock only. No private-card empirical data.")
    if picks:
        gj=turn_job(root,t,picks,pipeline);g=solve(a.output/(t+"-gto"),gj,a.driver)
        assert (g["flop"],g["pot"],g["stack"])==(a.flop,1300,9425) and 0<=g["info"]["gto_expl_pct"]<=.5 and not g["info"].get("lock_stats")
        before=observations(root,g,t,picks,fc,tc,rc)
        out.update(native_turn_solves=1,gto=before,gto_gap_pct=g["info"]["gto_expl_pct"],negative_stage="ZERO_GTO_DISPLAYED_PAIR")
        if any(pair_count({tuple(h) for h in x["hero_displayed"]},{tuple(v) for v in x["ip_prior"]}) for x in before.values()):
            ej,rules=prepare_job(dict(source=dict(version="gto",root=root,manifest=dict(spot="UTG_CO",pot_family="SRP")),job=gj),"exp_oop",pool,pipeline)
            ej["out"]="result.json";assert ej["hero"]==0 and ej["locks"]
            e=solve(a.output/(t+"-exp_oop"),ej,a.driver)
            assert (e["flop"],e["pot"],e["stack"],e["hands"])==(a.flop,1300,9425,g["hands"])
            assert 0<=e["info"]["gto_expl_pct"]<=.5 and 0<=e["info"]["hero_gap_pct"]<=.5
            measured=audit_patterns(e,ej,dict(locks=rules),pool,0)
            assert any(v>0 for k,v in measured["driver_tree_nodes"].items() if k in measured["marginal_targets"])
            after=observations(root,e,t,picks,fc,tc,rc)
            assert set(after)==set(before)
            out.update(native_lock_solves=1,nl2=after,measured_lock_application=measured,locked_hero_gap_pct=e["info"]["hero_gap_pct"],negative_stage="ZERO_COMMON_PHYSICAL_PAIR",common={})
            for b,x in after.items():
                y=before[b]
                hs={tuple(v) for v in x["hero_displayed"]}&{tuple(v) for v in y["hero_displayed"]}
                vs={tuple(v) for v in x["ip_prior"]}&{tuple(v) for v in y["ip_prior"]}
                pc=pair_count(hs,vs);w=first_pair(hs,vs)
                assert bool(pc)==bool(w)
                if pc:
                    assert len(cards(b+"".join(w)))==9 and x["reach"]["b50"] is not None and y["reach"]["b50"] is not None
                    out["positive_distinct_flops"]=1;out["negative_stage"]=None
                out["common"][b]=dict(common_displayed_pair_count=pc,physical_utg_co_witness=w,gto_b50=y["reach"]["b50"],nl2_b50=x["reach"]["b50"])
    dest=a.output/"proof.json"
    out["native_file_sha256"]={str(p.relative_to(a.output)):sha(p.read_bytes()) for p in sorted(a.output.rglob("*")) if p.is_file() and p!=dest}
    dump(dest,out)
    print(json.dumps({k:out[k] for k in ("flop","turn","positive_distinct_flops","native_flop_solves","native_turn_solves","native_lock_solves","negative_stage")}))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("solver","output","receipt","ingress"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True);p.add_argument("--driver",type=Path);p.add_argument("--preflight",action="store_true")
    main(p.parse_args())
