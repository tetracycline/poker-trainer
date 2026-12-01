"""B1001: next frozen B898 rank29 candidate, one new root only.
Fail closed on recorded source collisions, concurrent other head or incomplete history.
No registry changes. Native result is a candidate, not a certificate.
"""
import argparse, io, json, os, re, zipfile
from pathlib import Path
import hu_b703_rank29_highcards as base
import hu_b898_rank29_static_cohort as cohort
import hu_b899_rank29_cohort_native as old
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b975_rank109_positive_ingress import orbit, archive_inventory
from hu_b976_rank109_native import old_records, literal_pattern
from hu_b467_river_source_gate import compact, json_bytes
from hu_b1000_frequency_priority_audit import main as audit_priority

PARENT="7238017a19887d2c8559e65e23f690c6fe20b1b5"
FLOP="Ac4c2h"
FILES={"tools/hu_b1001_rank29_next_frozen.py",
       ".github/workflows/nl2-hu-b1001-rank29-next-frozen.yml",
       "docs/NL2_HU_B1001_R29_NEXT_FROZEN.md"}
REG="data/nl2_hu_multiboard_status_current.json"
REG_BLOB="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"

def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO
    assert os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ.get("GITHUB_RUN_ATTEMPT")=="1","Do not rerun attempted native work"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)==REG_BLOB
    return h

def frozen():
    for rid in (old.RUN,old.AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(old.B898,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(old.ART))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B898-rank29-static-cohort",2116,"sha256:"+old.DIGEST,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(old.RUN,old.B898)
    raw=api("/actions/artifacts/"+str(old.ART)+"/zip",raw=True)
    assert len(raw)==2116 and sha(raw)==old.DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        n,=[x for x in z.namelist() if x.endswith("report.json")]
        r=json.loads(z.read(n))
    assert r["rank"]==29 and r["native_solves"]==r["cert_promotions"]==0
    assert r["selected_before_evaluation"][:3]==["Ac3c2h","Ac3h2c",FLOP]
    row,=[x for x in r["rows"] if x["flop"]==FLOP]
    assert row["status"]=="STATIC_POSITIVE_REQUIRES_FULL_HISTORICAL_DISPATCH_REVIEW" and not row["can_dispatch_native"]
    return row

def config(row):
    w=row["witness"]
    turns=[w["turn"]]+[t for t in row["all_suited_turns"] if t!=w["turn"]][:3]
    assert len(turns)==len(set(turns))==4
    return w,turns

def root_bytes(turns):
    raw=Path(base.TEMPLATE).read_bytes()
    assert sha(raw)==base.TEMPLATE_SHA
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        j=json.loads(z.read("original-flop.job.json"))
    j=dict(j,flop=FLOP,out="result.json",extract=[dict(prefix=[],street=True)]+[dict(prefix=["b50","c",t],street=False,raw=True) for t in turns])
    assert (j["pot"],j["stack"],j["flop_oop"],j["flop_ip"])==(250,9900,"50%","50%")
    assert not j.get("locks") and j.get("hero") is None
    return compact(j)

def freeze(a):
    h=guard()
    audit_priority()
    s=json.loads(Path(REG).read_bytes())["records"][base.MODEL]
    assert s["label"]=="APPROX" and s["frequency_rank"]==29 and s["estimated_nl2_occurrence_opportunity_frac"]>=.002
    row=frozen(); w,turns=config(row)
    rb=root_bytes(turns)
    inv=archive_inventory([dict(canonical_flop=orbit(FLOP))])
    legacy=old_records(FLOP)
    pat=literal_pattern(FLOP)
    names=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    paths=sorted({p for p in names if re.search(pat,p,re.I)})
    receipt=dict(head=h,flop=FLOP,turns=turns,witness=w,root_job_sha256=sha(rb),
                 cohort_artifact=old.ART,cohort_sha256=old.DIGEST,archive_inventory=inv,
                 legacy_original_scope=legacy,historical_archive_paths=paths,
                 can_dispatch_native=False,global_history_clearance=False)
    a.receipt.write_bytes(json_bytes(receipt))
    assert not(inv["hits"] or inv["errors"] or legacy["matches"] or paths),"Recorded source collision or incomplete archive scan; no native"
    previous=old.PARENT
    try:
        old.PARENT=PARENT
        dedup=old.historical_dispatch(FLOP)
    finally:
        old.PARENT=previous
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend(dict(id=x["id"],head=x["head_sha"],name=x["name"]) for x in q["workflow_runs"] if x["head_sha"]!=h)
    receipt.update(dedup=dedup,parallel_other_head=active,can_dispatch_native=not active)
    a.receipt.write_bytes(json_bytes(receipt))
    print(json.dumps(receipt,sort_keys=True))
    assert receipt["can_dispatch_native"],"Another head has active candidate work; no native"
    return receipt

def run(a):
    h=guard()
    if a.preflight:
        r=freeze(a)
    else:
        r=json.loads(a.receipt.read_bytes())
        assert r["head"]==h and r["flop"]==FLOP and r["can_dispatch_native"]
        assert r["cohort_sha256"]==old.DIGEST and r["root_job_sha256"]==sha(root_bytes(r["turns"]))
        if a.driver:
            assert not a.output.exists() or not any(a.output.iterdir())
    w=r["witness"]
    saved=(base.CASES,base.RANGE_WITNESSES,base.APP_PINS)
    try:
        base.CASES={FLOP:r["turns"]}
        base.RANGE_WITNESSES={FLOP:(w["turn"],w["river"],w["hero"],w["villain"])}
        base.APP_PINS=cohort.APP
        base.run(a)
    finally:
        base.CASES,base.RANGE_WITNESSES,base.APP_PINS=saved
    if not a.preflight:
        p=a.output/"proof.json"
        proof=json.loads(p.read_bytes())
        assert proof["root_job_sha256"]==r["root_job_sha256"]
        assert proof["flop"]==FLOP
        proof.update(schema="NL2_B1001_R29_NEXT_FROZEN_CANDIDATE_V1",
                     historical_preflight_sha256=sha(a.receipt.read_bytes()),
                     cohort_artifact_sha256=old.DIGEST,
                     independent_same_two_physical_hands_gate_pending=True,
                     not_a_certification=True)
        p.write_bytes(json_bytes(proof))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","output","receipt"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--flop",choices=[FLOP],required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
