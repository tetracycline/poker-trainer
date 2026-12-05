"""B1066: one previously frozen, never dispatched rank114 witness.
The B1064 timed-out root is excluded; no solved root is repeated.
"""
import argparse
import os
import re
from pathlib import Path
import hu_b1064_rank114_fresh_native as base

PARENT = "f3c5e333856f62d31c1e6660bcbd39b524239033"
FILES = {
    "tools/hu_b1066_rank114_fresh_native.py",
    ".github/workflows/nl2-hu-b1066-rank114-fresh-native.yml",
    "docs/NL2_HU_B1066_R114_UNUSED_FROZEN_WITNESSES.md",
}
ARCHIVE = "data/solver_evidence/b1065_rank114_b1064_timeout/"
OLD_PREFLIGHT = ARCHIVE + "original-preflight.json"
CLASSIFICATION = ARCHIVE + "classification.json"
OLD_BASE = "a5f45240d07fd9f52d082967725b2f007595d6dd"
OLD_DISPATCH = "8bdf59a237096bbe70b6857a2ef01f47489bef46"
base.PARENT = PARENT
base.FILES = FILES
base.PINS = dict(base.PINS)
base.PINS.update({
    OLD_PREFLIGHT: "0e6cd7b83e84139da0ecdd1f6267422909718f5f",
    CLASSIFICATION: "c7ecdc76cece04e7abc9d4cba80c21176c24583d",
    ARCHIVE + "original-flop-job.json": "46f55cd958eb150bc955bf25a89fc5ce72555315",
    "tools/hu_b1064_rank114_fresh_native.py": "3cf216c4299af4df716300959ce79c469790d438",
    ".github/workflows/nl2-hu-b1064-rank114-fresh-native.yml": "b2a1dd3e960f0ff98a81c59933b22283c6271ba3",
})

def preflight(a):
    h = base.guard()
    # Exactly the known previous dispatch and timeout archive were added since
    # the original complete retained-card scan. The two remaining leads were
    # selected before any native evaluation and were never dispatched by B1064.
    assert base.git("rev-parse", PARENT+"^") == OLD_DISPATCH
    assert base.git("rev-parse", OLD_DISPATCH+"^") == OLD_BASE
    expected_delta = {
        "tools/hu_b1064_rank114_fresh_native.py",
        ".github/workflows/nl2-hu-b1064-rank114-fresh-native.yml",
        "docs/NL2_HU_B1064_R114_FRESH_NATIVE.md",
        CLASSIFICATION, OLD_PREFLIGHT, ARCHIVE+"original-flop-job.json",
        "docs/NL2_HU_B1065_R114_B1064_TIMEOUT_ARCHIVE.md",
    }
    assert set(base.git("diff","--name-only",OLD_BASE,PARENT).splitlines()) == expected_delta
    audit = base.api("/actions/runs/47527420380")
    assert (audit["head_sha"],audit["head_branch"],audit["status"],audit["conclusion"],audit["run_attempt"]) == (PARENT,base.BRANCH,"completed","success",1)
    _, prev = base.prior_cohort(a)
    p = base.read(OLD_PREFLIGHT)
    c = base.read(CLASSIFICATION)
    assert p["head"] == OLD_DISPATCH and p["can_dispatch_native"]
    assert p["retained_files_scanned"] == 5005 and p["archive_members_scanned"] == 5459
    assert c["status"] == "BLOCKED_NATIVE_ROOT_TIMEOUT_NO_RESULT"
    assert not c["native_root_result_present"] and not c["proof_present"]
    assert c["flop"] == p["flop"] == base.read(ARCHIVE+"original-flop-job.json")["flop"]
    excluded = {base.orbit(x["flop"]) for x in p["candidate_checks"]}
    excluded |= {base.orbit(x) for x in prev["previous_positive_flops"]}
    rows = [x for x in p["rows"] if x["witness"]["status"]=="STATIC_POSITIVE_ONLY" and base.orbit(x["flop"]) not in excluded]
    assert len(rows) == 2
    assert [x["flop"] for x in rows] == c["unexecuted_static_only_flops"]
    assert len({base.orbit(x["flop"]) for x in rows}) == 2
    rec = dict(head=h, rank=114, source_cohort_sha256=base.old.DIGEST,
               frozen_preflight_blob=base.PINS[OLD_PREFLIGHT],
               archived_timeout_blob=base.PINS[CLASSIFICATION],
               previous_positive_flops=prev["previous_positive_flops"],
               rows=rows, candidate_checks=[], can_dispatch_native=False,
               flop=None, formal_promotions=0, global_history_clearance=False)
    base.write(a.receipt,rec)
    # Rescan native job archives including the new archive; unlike static-only
    # card mentions, an actual native job or old dispatch always blocks.
    inv = base.archive_inventory([dict(canonical_flop=base.orbit(x["flop"])) for x in rows])
    rec["archive_inventory"] = inv
    base.write(a.receipt,rec)
    assert not inv["errors"]
    names = base.git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    active = []
    for status in ("queued","in_progress"):
        q = base.api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"] == len(q["workflow_runs"])
        active.extend([dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"] != h])
    rec["parallel_other_head"] = active
    base.write(a.receipt,rec)
    assert not active
    base.history.PARENT = PARENT
    for row in rows:
        f = row["flop"]
        w = row["witness"]
        check = dict(flop=f,turn=w["turn"],legacy=base.old_records(f),
                     archive_hits=[x for x in inv["hits"] if base.orbit(x["flop"])==base.orbit(f)],
                     historical_archive_paths=sorted({n for n in names if re.search(base.literal_pattern(f),n,re.I)}))
        rec["candidate_checks"].append(check)
        base.write(a.receipt,rec)
        if check["legacy"]["matches"] or check["archive_hits"] or check["historical_archive_paths"]:
            check["blocked"] = "Existing source identity; no repeat"
            base.write(a.receipt,rec)
            continue
        try:
            check["historical_dispatch"] = base.history.historical_dispatch(f)
        except AssertionError as e:
            if not any(s in str(e) for s in ("historical dispatch lead","historical artifact lead")):
                raise
            check["blocked"] = str(e)[:2000]
            base.write(a.receipt,rec)
            continue
        companion = next(x for x in rows if x["flop"]!=f)
        cases = {f:[w["turn"]],companion["flop"]:[]}
        assert not {base.orbit(k) for k in cases}&{base.orbit(k) for k in base.native.EXCLUDED}
        base.native.CASES = cases
        a.flop = f
        base.native.run(a)
        rec.update(flop=f,turn=w["turn"],cases=cases,can_dispatch_native=True)
        base.write(a.receipt,rec)
        return
    rec["blocked_reason"] = "Both unexecuted witnesses blocked by historical source identity"
    base.write(a.receipt,rec)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("solver","receipts","output","receipt","ingress"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    a=p.parse_args()
    if a.preflight:
        preflight(a)
    else:
        base.run(a)
