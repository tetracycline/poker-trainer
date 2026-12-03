"""B1050: two previously preflight-blocked B1012 roots; authenticate collision identity before any first native solve."""
import argparse, io, json, os, re, subprocess, zipfile
from pathlib import Path
import hu_b1048_rank92_frozen_native as base
import hu_b899_rank29_cohort_native as hist
from hu_b975_rank109_positive_ingress import orbit, archive_inventory
from hu_b976_rank109_native import old_records, literal_pattern
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority

PARENT="42a369c0e48da2c123f54bbcfbe935c57d829441"
COHORT=base.COHORT_PARENT
FLOPS=("7c3d2h","8c3h2c")
PIN="data/nl2_hu_b1050_rank92_94_collision_pins.json"
REG="data/nl2_hu_multiboard_status_current.json"
SCOPE="data/solver_evidence/b1049_rank92_94_negative/cohort_scope.json"
FILES={"data/nl2_hu_b1050_rank92_94_collision_pins.json","tools/hu_b1050_rank92_repair_native.py",".github/workflows/nl2-hu-b1050-rank92-repair-native.yml","docs/NL2_HU_B1050_R92_R94_COLLISION_REPAIR.md"}
BLOCK={
"7c3d2h":("b1045_rank92_94_negative","742c1fe4c8f3200e505f11e30e261c37df676530",47046393953,144047106357,15690796209,4270,"5e8d20fbf89e90c11eb1e84116d5adb209c8002e8319284cfa22c2a9c94eb9c1","B1044-R92-R94-7c3d2h","3dd6008d6ef611e2954bbc5fe382822c83b3fef4","db73186b2e42c6e40ef840f5a3fa2e31dc490582","b86f63d0609c041853720fd62ada486f1e669fe4"),
"8c3h2c":("b1047_rank92_94_negative","4c7c66207b8aeb8de20b172518c6cd03bf769d09",47061912261,144099235020,15696819337,4394,"4912b574540174bccc6d4237202ca08f12ca6ffcb1949b63017d43243496a167","B1046-R92-R94-8c3h2c","e5eb727519505b29d324bd6edb0290b60a8c387b","98c5c86aa4545f8070401626833b3705002d926d","4aba3e953e1f4f5794686b6165f3afafc3126375")}
B493={
14786536069:("B493-source-CO_BB_Td8h3c_2h-exp_oop",145041,"e26a28624ccf2b926bfb6025b2a3d02fd84fdf8628702cf143c7d2c7755d0904"),
14786048405:("B493-source-CO_BB_Td8h3c_2h-gto",616762,"e5e413252da48f23458fb9a7ae9958aa8e7fbf0bbc6414d9d6d90054be977373")}
B493_HEAD="d221351d731e1e516b135b484b3f18536c7df24b"
B493_RUN=45103114190
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,x):Path(p).write_bytes(base.n.json_bytes(x))
def unique(z,s):
    xs=[n for n in z.namelist() if n==s or n.endswith("/"+s)]
    assert len(xs)==1,(s,xs)
    return xs[0]
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH and os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for path,b in {REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",SCOPE:"48d5c691c427a3dfb906e140062a7ec5c7212c1c","tools/hu_b1048_rank92_frozen_native.py":"7432f6b186dbbeb01db8bfcb55e006f14332da45","tools/hu_b711_bb_lead_rivers.py":"7ba3ce3a3120378cf8de8c252eda0298365714e3","tools/hu_b711_bb_lead_routes.cjs":"0a18b2f5f11d725244cdaf5091ede76f26272a39",".github/workflows/nl2-hu-full-batch-audit.yml":"5bdfa177cd4f0edac118fa3a9f87affe81c62973","data/nl2_hu_b493_half_pot_leads.json":"59eae7a4a7c99f271909a9574f92c6fce9cd6427","data/nl2_hu_b493_lead_inputs.json":"f64bcab7fb53b933f75e2fee50356e9f2ec94864"}.items():
        assert git("hash-object",path)==b,path
    return h
def blocked_source(flop):
    d,head,rid,jid,aid,size,digest,name,zipblob,receiptblob,blockedblob=BLOCK[flop]
    root=Path("data/solver_evidence")/d
    p=root/(flop+"-preflight-only.zip")
    for x,b in [(p,zipblob),(root/"receipts.json",receiptblob),(root/"blocked_preflight.json",blockedblob)]:
        assert git("hash-object",str(x))==b,str(x)
    rec=read(root/"receipts.json")
    job,=[j for j in rec["jobs"] if j["id"]==jid]
    assert (job["name"],job["run_id"],job["head_sha"],job["conclusion"])==("solve ("+flop+")",rid,head,"failure")
    steps={t["name"]:t["conclusion"] for t in job["steps"]}
    assert steps["Authenticate frozen cohort and clear historical dispatches"]=="failure"
    assert steps["Build pinned Rust driver"]==steps["Solve one new original and replay exact sources without driver"]=="skipped"
    meta,=[m for m in rec["artifacts"] if m["id"]==aid]
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(name,size,"sha256:"+digest,rid,head)
    b=read(root/"blocked_preflight.json")
    assert b["flop"]==flop and b["native_solves"]==0 and b["not_a_native_negative"] and not b["dispatch_allowed"]
    raw=p.read_bytes()
    assert len(raw)==size and sha(raw)==digest
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        assert not any(x.endswith(("proof.json","job.json","result.json")) for x in z.namelist())
        pre=json.loads(z.read(unique(z,"preflight.json")))
        ingress=z.read(unique(z,"b1012-original.zip"))
        _,row,turns=base.cohort(ingress,flop)
        assert (pre["head"],pre["flop"],pre["can_dispatch_native"],pre["static_row"],pre["turns"])==(head,flop,False,row,turns)
        assert not (pre["archive_inventory"]["hits"] or pre["archive_inventory"]["errors"] or pre["legacy_original_scope"]["matches"] or pre["historical_archive_paths"])
    return dict(path=str(p),id=aid,name=name,size=size,digest="sha256:"+digest,run_id=rid,head_sha=head,job_id=jid,source_zip_sha256=digest),ingress
def match_lines(commit,paths,pat):
    out={}
    for path in paths:
        lines=git("show","--format=","--no-renames","--unified=0",commit,"--",path).splitlines()
        m=sorted(l for l in lines if re.match(r"^[+-](?![+-])",l) and re.search(pat,l,re.I))
        if m:out[path]=m
    return out
def history(flop):
    # Both the original historical range and every post-cohort ancestor are covered.
    # Exact matching changed lines, never commit-wide blanket exceptions.
    pins=read(PIN)
    assert pins["parent"]==PARENT and pins["schema"]=="NL2_B1050_EXACT_HISTORICAL_COLLISION_PINS_V1"
    wanted=pins["history_exact_diff_lines"][flop]
    pat="|".join(hist.variants(flop))
    hits=set(git("log",PARENT,"--full-history","--no-renames","--format=%H","-i","-G",pat,"--","tools",".github/workflows").splitlines())
    rec=dict(hits=sorted(hits),expected=sorted(wanted),unresolved=sorted(hits-set(wanted)),verified={})
    assert not rec["unresolved"],rec
    for c in hits:
        paths=git("show","--format=","--name-only","--no-renames",c,"--","tools",".github/workflows").splitlines()
        observed=match_lines(c,paths,pat)
        assert observed==wanted[c],(c,observed,wanted[c])
        rec["verified"][c]=observed
    return rec
def b493_source(aid,meta):
    name,size,digest=B493[aid]
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"],meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(name,size,"sha256:"+digest,False,B493_RUN,B493_HEAD)
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(raw)==size and sha(raw)==digest
    checked=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        inner,=[n for n in z.namelist() if n.endswith(".zip")]
        with zipfile.ZipFile(io.BytesIO(z.read(inner))) as iz:
            assert iz.testzip() is None
            for member in ("original-flop.job.json","original-subgame.job.json","conditional.job.json"):
                jb=iz.read(unique(iz,member));j=json.loads(jb)
                assert base.n.cards(j["flop"])==base.n.cards("Td8h3c")
                assert orbit(j["flop"])!=orbit("8c3h2c")
                assert (not j.get("turn")) if member=="original-flop.job.json" else j.get("turn")=="2h"
                checked.append(dict(member=member,flop=j["flop"],turn=j.get("turn"),job_sha256=sha(jb)))
    return dict(id=aid,digest=digest,original_root="Td8h3c",turn="2h",jobs=checked,not_same_flop=True)
def artifact_history(flop,old):
    vs=hist.variants(flop); seen=set();hits=[];first=None
    for page in range(1,101):
        a=api("/actions/artifacts?per_page=100&page="+str(page))
        if first is None:first=a["total_count"]
        rows=a["artifacts"]
        for m in rows:
            assert m["id"] not in seen,"artifact listing shifted"
            seen.add(m["id"])
            if any(v in re.sub(r"[^a-z0-9]","",m["name"].lower()) for v in vs):hits.append(m)
        if len(rows)<100:break
    else:raise RuntimeError("artifact inventory not exhausted")
    assert len(seen)>=first
    allowed={old["id"]}|(set(B493) if flop=="8c3h2c" else set())
    assert {m["id"] for m in hits}<=allowed,[(m["id"],m["name"]) for m in hits]
    result=[]
    for m in hits:
        if m["id"]==old["id"]:
            assert (m["name"],m["size_in_bytes"],m["digest"],m["workflow_run"]["id"],m["workflow_run"]["head_sha"])==(old["name"],old["size"],old["digest"],old["run_id"],old["head_sha"])
            result.append(dict(id=m["id"],classification="AUTHENTICATED_PREFLIGHT_ONLY"))
        else:result.append(b493_source(m["id"],m))
    # Independently fetch the exact B493 source ZIPs even if listing did not include them.
    if flop=="8c3h2c":
        for aid in B493:
            if aid not in {r["id"] for r in result}:result.append(b493_source(aid,api("/actions/artifacts/"+str(aid))))
    return dict(metadata_rows=len(seen),adjudicated=result,unresolved=[],global_history_clearance=False)
def preflight(a,h):
    priority()
    scope=read(SCOPE)
    assert scope["cohort_complete"] and scope["no_repeat_native"] and scope["blocked_not_native_negative"]
    assert scope["blocked_preflight_flops"]==list(FLOPS) and not scope["unattempted_frozen_flops"]
    assert a.flop not in scope["archived_native_negative_flops"]
    old,ingress=blocked_source(a.flop)
    report,row,turns=base.cohort(ingress,a.flop)
    a.ingress.write_bytes(ingress)
    rec=dict(head=h,flop=a.flop,turns=turns,static_row=row,source_artifact=base.ART,source_sha256=base.DIGEST,previous_blocked=old,can_dispatch_native=False,global_history_clearance=False)
    dump(a.receipt,rec)
    rec["archive_inventory"]=archive_inventory([dict(canonical_flop=orbit(a.flop))])
    rec["legacy"]=old_records(a.flop)
    pat=literal_pattern(a.flop)
    paths=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    rec["archive_path_hits"]=sorted({p for p in paths if re.search(pat,p,re.I)})
    dump(a.receipt,rec)
    assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"])
    assert set(rec["archive_path_hits"])<={old["path"]}
    rec["history"]=history(a.flop)
    dump(a.receipt,rec)
    rec["artifact_history"]=artifact_history(a.flop,old)
    dump(a.receipt,rec)
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend([dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h])
    rec["parallel_other_head"]=active
    dump(a.receipt,rec)
    assert not active
    rec["can_dispatch_native"]=True
    dump(a.receipt,rec)
    print(json.dumps(dict(flop=a.flop,history_hits=len(rec["history"]["hits"]),artifact_adjudications=rec["artifact_history"]["adjudicated"],can_dispatch_native=True)))
def run(a):
    h=guard()
    if a.preflight:return preflight(a,h)
    rec=read(a.receipt)
    report,row,turns=base.cohort(a.ingress.read_bytes(),a.flop)
    assert (rec["head"],rec["flop"],rec["can_dispatch_native"],rec["static_row"],rec["turns"],rec["source_sha256"])==(h,a.flop,True,row,turns,base.DIGEST)
    assert not(rec["history"]["unresolved"] or rec["artifact_history"]["unresolved"] or rec["parallel_other_head"] or rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy"]["matches"] or rec["global_history_clearance"])
    if a.driver:assert not a.output.exists()
    else:assert (a.output/"proof.json").is_file()
    a.routes.write_bytes(subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"]))
    base.n.CASES={a.flop:turns}
    base.n.static=base.static_factory(row,report)
    base.n.run(a)
    p=a.output/"proof.json";proof=read(p)
    assert (proof["flop"],proof["actor"],proof["spot"])==(a.flop,0,"CO_BB")
    assert [t["turn"] for t in proof["turns"]]==turns
    proof.update(schema="NL2_B1050_R92_R94_REPAIRED_PREFLIGHT_NATIVE_CANDIDATE_V1",source_artifact=base.ART,source_sha256=base.DIGEST,historical_preflight_sha256=sha(a.receipt.read_bytes()),independent_same_two_physical_hands_gate_pending=True,not_a_certification=True)
    dump(p,proof)
    print(json.dumps(dict(flop=a.flop,positive=proof["positive_distinct_flops_by_rank"],cert_promotions=0)))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("solver","output","receipt","ingress","routes"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
