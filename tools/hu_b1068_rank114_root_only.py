"""B1068: remaining frozen rank114 root only; fix effective thread override.
No already executed root, registry mutation, or CERT claim.
"""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path
import hu_b1064_rank114_fresh_native as base

PARENT = "91d1882a094e67433c53c6b0f91fc9965c1558e9"
PREVIOUS = "61e40fdc8bed8dc81b6bbed47898b5430d21b960"
FILES = {
    "tools/hu_b1068_rank114_root_only.py",
    ".github/workflows/nl2-hu-b1068-rank114-root-only.yml",
    "docs/NL2_HU_B1068_R114_EFFECTIVE_THREADS.md",
}
ARCHIVE = "data/solver_evidence/b1067_rank114_b1066_timeout/"
base.PARENT = PARENT
base.FILES = FILES
base.PINS = dict(base.PINS, **{
    ARCHIVE+"original-preflight.json": "17cdada6910f64671719c5394ab089032f417328",
    ARCHIVE+"classification.json": "8c410845ec844d13048f4e896a4fd2a14a6267ef",
    ARCHIVE+"original-flop-job.json": "bf0487433c055ae782bdf6e7f6524f2bb29d218b",
    "tools/hu_b1066_rank114_fresh_native.py": "c0da62348de324c019dfa6a906f631141e433ba5",
    "tools/hu_b1064_rank114_fresh_native.py": "3cf216c4299af4df716300959ce79c469790d438",
    "tools/hu_b637_rank57.py": "86b795adbd8ff4e6e411a70cebf8b3db1efc4ff9",
})

def preflight(a):
    h = base.guard()
    assert base.git("rev-parse", PARENT+"^") == PREVIOUS
    assert set(base.git("diff","--name-only",PREVIOUS,PARENT).splitlines()) == {
        ARCHIVE+"classification.json", ARCHIVE+"original-preflight.json",
        ARCHIVE+"original-flop-job.json", "docs/NL2_HU_B1067_R114_B1066_TIMEOUT_ARCHIVE.md"}
    audit = base.api("/actions/runs/47544870790")
    assert (audit["head_sha"],audit["head_branch"],audit["status"],audit["conclusion"],audit["run_attempt"]) == (PARENT,base.BRANCH,"completed","success",1)
    _, prev = base.prior_cohort(a)
    p = base.read(ARCHIVE+"original-preflight.json")
    c = base.read(ARCHIVE+"classification.json")
    assert p["head"] == PREVIOUS and p["can_dispatch_native"]
    assert c["status"] == "BLOCKED_NATIVE_ROOT_TIMEOUT_NO_RESULT"
    assert not c["native_root_result_present"] and not c["proof_present"]
    assert p["flop"] == c["flop"] == base.read(ARCHIVE+"original-flop-job.json")["flop"]
    assert c["previous_positive_flops"] == prev["previous_positive_flops"]
    row, = [r for r in p["rows"] if r["flop"] in c["unexecuted_static_only_flops"]]
    f, w = row["flop"], row["witness"]
    assert w["status"] == "STATIC_POSITIVE_ONLY"
    assert base.orbit(f) not in {base.orbit(x) for x in prev["previous_positive_flops"]+[p["flop"]]}
    assert base.orbit(f) not in {base.orbit(x["flop"]) for x in p["candidate_checks"]}
    rec = dict(head=h, rank=114, row=row, previous_positive_flops=prev["previous_positive_flops"],
               source_cohort_sha256=base.old.DIGEST, can_dispatch_native=False, flop=None,
               candidate_only=True, formal_promotions=0, global_history_clearance=False,
               effective_native_threads=4, root_only=True)
    base.write(a.receipt,rec)
    inv = base.archive_inventory([dict(canonical_flop=base.orbit(f))])
    rec["archive_inventory"] = inv
    base.write(a.receipt,rec)
    assert not inv["errors"]
    names = base.git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    check = dict(legacy=base.old_records(f), archive_hits=inv["hits"],
                 historical_archive_paths=sorted({n for n in names if re.search(base.literal_pattern(f),n,re.I)}))
    rec["candidate_check"] = check
    base.write(a.receipt,rec)
    if check["legacy"]["matches"] or check["archive_hits"] or check["historical_archive_paths"]:
        rec["blocked_reason"]="Existing native identity or historical archive path"
        base.write(a.receipt,rec)
        return
    active=[]
    for status in ("queued","in_progress"):
        q=base.api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"] == len(q["workflow_runs"])
        active.extend(dict(id=x["id"],head=x["head_sha"]) for x in q["workflow_runs"] if x["head_sha"] != h)
    rec["parallel_other_head"]=active
    base.write(a.receipt,rec)
    assert not active
    base.history.PARENT = PARENT
    try:
        check["historical_dispatch"]=base.history.historical_dispatch(f)
    except AssertionError as e:
        if not any(s in str(e) for s in ("historical dispatch lead","historical artifact lead")):
            raise
        rec["blocked_reason"]=str(e)[:2000]
        base.write(a.receipt,rec)
        return
    cases={f:[w["turn"]],p["flop"]:[]}
    base.native.CASES=cases
    a.flop=f
    base.native.run(a)  # static only; preflight flag is true
    rec.update(flop=f,turn=w["turn"],cases=cases,can_dispatch_native=True)
    base.write(a.receipt,rec)

class RootComplete(Exception):
    pass

def root_only(a):
    h=base.guard()
    r=base.read(a.receipt)
    assert r["head"]==h and r["can_dispatch_native"] and r["root_only"]
    assert not r["parallel_other_head"] and not r["archive_inventory"]["errors"]
    c=r["candidate_check"]
    assert not c["legacy"]["matches"] and not c["archive_hits"] and not c["historical_archive_paths"]
    assert not c["historical_dispatch"]["history_matches"] and not c["historical_dispatch"]["artifact_name_matches"]
    assert base.sha(a.ingress.read_bytes())==base.old.DIGEST
    assert a.driver and not a.output.exists()
    assert os.environ["RAYON_NUM_THREADS"]=="4" and (os.cpu_count() or 0)>=4
    a.flop=r["flop"]
    base.native.CASES=r["cases"]

    def solve_root(folder,job,driver):
        # hu_b637_rank57.solve overrides the caller's env to TWO threads.
        # Use exactly the same serialized job, with four actual child threads.
        # Stop after this root: no native subgames may be launched by this batch.
        assert folder.name=="flop" and driver and not folder.exists()
        assert (job["flop"],job["pot"],job["stack"],job["iters"],job["target_pct"])==(r["flop"],250,9900,2400,.45)
        assert job["flop_oop"]==job["flop_ip"]=="33%,50%,75%,100%"
        assert not job.get("turn") and not job.get("locks") and job.get("hero") is None
        folder.mkdir(parents=True)
        jf=folder/"job.json"
        jf.write_bytes(base.native.compact(job))
        env=dict(os.environ,RAYON_NUM_THREADS="4")
        print("Actual native child RAYON_NUM_THREADS="+env["RAYON_NUM_THREADS"],flush=True)
        subprocess.run([str(driver.resolve()),"job.json"],cwd=folder,check=True,env=env)
        raw=(folder/"result.json").read_bytes()
        game=json.loads(raw)
        assert json.loads(jf.read_bytes())==json.loads(base.native.compact(job))
        assert (game["flop"],game["pot"],game["stack"])==(r["flop"],250,9900)
        assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
        node,=[n for n in game["nodes"] if n["line"]=="x x/" and n["board"][6:]==r["turn"]]
        assert (node["player"],node["pot"],node["bets"])==(0,250,[0,0])
        assert base.native.public_cards(node["board"][:6])==base.native.public_cards(r["flop"])
        base.write(a.output/"root-checkpoint.json",dict(
            schema="NL2_B1068_R114_ROOT_CHECKPOINT_V1",head=h,rank=114,flop=r["flop"],turn=r["turn"],
            root_job_sha256=base.sha(jf.read_bytes()),root_result_sha256=base.sha(raw),
            preflight_sha256=base.sha(a.receipt.read_bytes()),solver=base.native.SOLVER,rust=base.native.RUST,
            effective_native_threads=4,gto_expl_pct=game["info"]["gto_expl_pct"],
            candidate_only=True,subgames=0,formal_promotions=0))
        raise RootComplete()

    base.native.solve=solve_root
    try:
        base.native.run(a)
    except RootComplete:
        return
    raise AssertionError("Expected exactly one new root checkpoint")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","receipts","output","receipt","ingress"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    a=p.parse_args()
    if a.preflight:
        preflight(a)
    else:
        root_only(a)
