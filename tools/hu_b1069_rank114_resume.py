"""B1069: resume exactly one authenticated B1068 root, never re-solve it."""
import argparse
import json
import os
import subprocess
from pathlib import Path
from zipfile import ZipFile
import hu_b1064_rank114_fresh_native as base

PARENT = "81a868e097248098abce33f9a07575e44ca67010"
RUN = 47550230139
AUDIT = 47550230062
ART = 15946076935
ZIP_SHA = "8a2cbb6d1c734e197d13020cf563fecb10d8febc8ff788ba0ceed2b3a55d9dd9"
FLOP, TURN = "Jc3h2c", "3d"
PINS = {
    "native/flop/job.json": "86f050772590039e6ba3226c9efed558ec7cb234e06b07523dad3d8ae3f8aff1",
    "native/flop/result.json": "f0f61a2adea77fc0fc5e713e424d1348629f19351b01347f26230a676aab9100",
    "preflight.json": "a8198eb6e1ad762f900951e20eb90bb40e35c137443a4178f14a57ec06c65a0b",
}
base.PARENT = PARENT
base.FILES = {
    "tools/hu_b1069_rank114_resume.py",
    ".github/workflows/nl2-hu-b1069-rank114-resume.yml",
    "docs/NL2_HU_B1069_R114_ROOT_REPLAY.md",
}

def main(a):
    h = base.guard()
    for run in (RUN, AUDIT):
        x = base.api(f"/actions/runs/{run}")
        assert (x["head_sha"], x["head_branch"], x["status"], x["conclusion"], x["run_attempt"]) == (PARENT,base.BRANCH,"completed","success",1)
    active = []
    for status in ("queued","in_progress"):
        q = base.api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"] == len(q["workflow_runs"])
        active.extend(x["id"] for x in q["workflow_runs"] if x["head_sha"] != h)
    assert not active, active
    m = base.api(f"/actions/artifacts/{ART}")
    assert (m["name"],m["digest"],m["expired"],m["workflow_run"]["id"],m["workflow_run"]["head_sha"]) == ("B1068-R114-Jc3h2c","sha256:"+ZIP_SHA,False,RUN,PARENT)
    assert base.sha(a.archive.read_bytes()) == ZIP_SHA
    assert not a.output.exists() and not a.receipts.exists()
    with ZipFile(a.archive) as z:
        assert z.testzip() is None
        assert len(set(z.namelist())) == len(z.namelist())
        for n,d in PINS.items():
            assert base.sha(z.read(n)) == d
        c = json.loads(z.read("native/root-checkpoint.json"))
        p = json.loads(z.read("preflight.json"))
        assert (c["head"],c["rank"],c["flop"],c["turn"],c["effective_native_threads"],c["subgames"],c["formal_promotions"]) == (PARENT,114,FLOP,TURN,4,0,0)
        assert c["candidate_only"] and c["solver"] == base.native.SOLVER and c["rust"] == base.native.RUST
        assert (c["root_job_sha256"],c["root_result_sha256"],c["preflight_sha256"]) == tuple(PINS.values())
        assert p["head"] == PARENT and p["flop"] == FLOP and p["turn"] == TURN and p["can_dispatch_native"]
        assert not p["parallel_other_head"] and not p["archive_inventory"]["errors"]
        check = p["candidate_check"]
        assert not any((check["legacy"]["matches"],check["archive_hits"],check["historical_archive_paths"],check["historical_dispatch"]["history_matches"],check["historical_dispatch"]["artifact_name_matches"]))
        for n in ("native/flop/job.json","native/flop/result.json","native/root-checkpoint.json","preflight.json","receipts/14600026283.json","receipts/14600026283.zip"):
            dst = a.output/n.removeprefix("native/") if n.startswith("native/") else a.receipts/Path(n).name if n.startswith("receipts/") else a.output/n
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(z.read(n))
    root = base.read(a.output/"flop/result.json")
    assert (root["flop"],root["pot"],root["stack"]) == (FLOP,250,9900)
    assert root["info"]["gto_expl_pct"] == c["gto_expl_pct"] and 0 <= c["gto_expl_pct"] <= .5
    assert not root["info"].get("lock_stats")
    a.flop = FLOP
    a.preflight = False
    base.native.CASES = p["cases"]
    assert base.native.CASES == {FLOP:[TURN],"Jc5d2h":[]}
    assert os.environ["RAYON_NUM_THREADS"] == "4" and (os.cpu_count() or 0) >= 4
    calls=[]
    def solve(folder,job,driver):
        if folder.name == "flop":
            assert driver is None and not calls
            assert json.loads((folder/"job.json").read_bytes()) == json.loads(base.native.compact(job))
            assert base.sha((folder/"result.json").read_bytes()) == PINS["native/flop/result.json"]
            calls.append("root-replay")
            return root
        assert folder.name in (TURN+"-gto",TURN+"-exp_oop") and folder.name not in calls
        assert calls[0] == "root-replay" and driver and not folder.exists()
        if folder.name.endswith("exp_oop"):
            assert calls == ["root-replay",TURN+"-gto"] and job["hero"] == 0 and job["locks"]
        else:
            assert not job.get("locks") and job.get("hero") is None
        assert (job["flop"],job["turn"],job["pot"],job["stack"]) == (FLOP,TURN,250,9900)
        folder.mkdir(parents=True)
        (folder/"job.json").write_bytes(base.native.compact(job))
        calls.append(folder.name)
        subprocess.run([str(driver.resolve()),"job.json"],cwd=folder,check=True,env=dict(os.environ,RAYON_NUM_THREADS="4"))
        return base.read(folder/"result.json")
    base.native.solve = solve
    base.native.run(a)
    q = base.read(a.output/"proof.json")
    assert (q["rank"],q["model"],q["spot"],q["actor"],q["flop"],q["line"]) == (114,base.native.MODEL,"LMP_CO_BB",0,FLOP,"x x/x b66 c/")
    assert (q["root_pot"],q["root_stack"],q["turn_bet"],q["river_pot"],q["river_stack"]) == (250,9900,165,580,9735)
    assert [t["turn"] for t in q["turns"]] == [TURN]
    assert base.sha((a.output/"flop/result.json").read_bytes()) == PINS["native/flop/result.json"]
    q.update(schema="NL2_B1069_R114_RESUMED_NATIVE_CANDIDATE_V1",source_root_run=RUN,source_root_artifact=ART,
             source_root_archive_sha256=ZIP_SHA,reused_native_flop=True,native_flop_solves_repeated=0,
             native_calls=calls,not_a_certification=True,independent_source_replay_required=True,
             certificate_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    base.write(a.output/"proof.json",q)

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","archive","receipts","output","driver"):
        p.add_argument("--"+k,type=Path,required=True)
    main(p.parse_args())
