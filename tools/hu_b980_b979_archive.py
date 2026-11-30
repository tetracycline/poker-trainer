"""B980: archive B979 exact saved-policy replay and original B532 source.
No native solver, no registry edits, no reference update.
"""
import base64, hashlib, io, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b978_rank115_b532_replay import evaluate, authenticate, FLOP, TURN, MID, MEMBER, JOB_SHA, SOURCE, RUN as ORIGINAL_RUN, JOB as ORIGINAL_JOB, AID as ORIGINAL_AID, DIGEST as ORIGINAL_DIGEST

BASE = "2f8f6a80996b7babad5a93c726d4d1f7cb3a5f7d"
RUN, AUDIT, JOB, AID = 46377785713, 46377785691, 141709317150, 15357142362
DIGEST = "1d0f32b2a3242aa0d7c33739432cb1948c77d908ae1d6c160a540cc723b7e01b"
PREFIX = "data/solver_evidence/b980_b979_rank115/"

def read(p):
    return json.loads(Path(p).read_bytes())

def dump(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n")

def guard():
    h = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == REPO
    assert os.environ["GITHUB_REF"] == "refs/heads/" + BRANCH
    assert git("rev-parse", "HEAD") == h and git("rev-parse", "HEAD^") == BASE
    p = api("/pulls/2")
    assert (p["state"], p["draft"], p["merged"], p["head"]["repo"]["full_name"], p["head"]["ref"], p["head"]["sha"]) == ("open", True, False, REPO, BRANCH, h)
    return h

def completed(rid, head):
    r = api("/actions/runs/" + str(rid))
    assert (r["head_sha"], r["head_branch"], r["status"], r["conclusion"]) == (head, BRANCH, "completed", "success")
    return r

def artifact(aid, run, head, digest, name, size):
    a = api("/actions/artifacts/" + str(aid))
    assert (a["name"], a["size_in_bytes"], a["expired"], a["digest"]) == (name, size, False, "sha256:" + digest)
    assert (a["workflow_run"]["id"], a["workflow_run"]["head_sha"]) == (run, head)
    raw = api("/actions/artifacts/" + str(aid) + "/zip", raw=True)
    assert len(raw) == size and sha(raw) == digest
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
    return a, raw

def prepare(out):
    h = guard()
    cov = coverage()
    assert not Path(PREFIX).exists()
    assert not git("status", "--porcelain")
    reg = read("data/nl2_hu_multiboard_status_current.json")["records"][MID]
    assert (reg["frequency_rank"], reg["label"], reg["proven_exact_board_count"]) == (115, "APPROX", 0)
    runs = {str(k): completed(k, BASE) for k in (RUN, AUDIT)}
    runs[str(ORIGINAL_RUN)] = completed(ORIGINAL_RUN, SOURCE)
    job = api("/actions/jobs/" + str(JOB))
    oldjob = api("/actions/jobs/" + str(ORIGINAL_JOB))
    assert (job["run_id"], job["name"], job["status"], job["conclusion"]) == (RUN, "replay", "completed", "success")
    assert (oldjob["run_id"], oldjob["name"], oldjob["status"], oldjob["conclusion"]) == (ORIGINAL_RUN, "solve (7h6d4s, gto)", "completed", "success")
    meta, raw = artifact(AID, RUN, BASE, DIGEST, "B979-rank115-b532-replay", 3999)
    oldmeta, oldraw = artifact(ORIGINAL_AID, ORIGINAL_RUN, SOURCE, ORIGINAL_DIGEST, "NL2-B532-7h6d4s-gto", 2895803)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert set(z.namelist()) == {"report.json", "receipts.json"}
        report = json.loads(z.read("report.json"))
        rec = json.loads(z.read("receipts.json"))
    assert (report["head"], report["rank"], report["model"], report["coverage"]) == (BASE, 115, MID, cov)
    assert (report["source_run"], report["source_job"], report["source_artifact"], report["source_zip_sha256"]) == (ORIGINAL_RUN, ORIGINAL_JOB, ORIGINAL_AID, ORIGINAL_DIGEST)
    assert (rec["run"]["id"], rec["run"]["head_sha"], rec["job"]["id"], rec["job"]["conclusion"], rec["artifact"]["id"], rec["artifact"]["digest"]) == (ORIGINAL_RUN, SOURCE, ORIGINAL_JOB, "success", ORIGINAL_AID, "sha256:" + ORIGINAL_DIGEST)
    assert all(report[k] == 0 for k in ("native_solves", "cert_promotions", "formal_lock_additions", "formal_nonpolarized_additions"))
    route = json.loads(subprocess.check_output(["node", "tools/hu_b718_limp_routes.cjs"]))["115"]
    contract = read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][MID]
    assert (route["id"], route["turn_pct"], contract["seat"]) == (MID, 33, 1)
    with tempfile.TemporaryDirectory() as d:
        rootdir = Path(d)
        target = rootdir / oldmeta["name"]
        target.mkdir()
        with zipfile.ZipFile(io.BytesIO(oldraw)) as z:
            assert sha(z.read(MEMBER)) == JOB_SHA
            for entry in z.infolist():
                assert (target / entry.filename).resolve().is_relative_to(target.resolve())
                z.extract(entry, target)
        runouts = read("data/nl2_hu_b532_flops.json")["27"][FLOP]
        src = authenticate(rootdir, FLOP, TURN, runouts, "gto")
        gj = src["subgame_job"]
        assert src["version"] == "gto" and gj is not None
        assert all(j.get("hero") is None and not j.get("locks") for j in (src["root_job"], gj))
        assert "33%" in gj["turn_ip"].split(",")
        saved = report["source"]
        assert (saved["root_sha256"], saved["subgame_sha256"], saved["job_sha256"], saved["original_turn_menu"], saved["root_gap"], saved["subgame_gap"]) == (src["root_sha256"], src["source_sha256"], JOB_SHA, gj["turn_ip"], src["root"]["info"]["gto_expl_pct"], src["subgame"]["info"]["gto_expl_pct"])
        result = evaluate(src, route, contract)
        assert json.loads(json.dumps(result)) == report["result"]
    assert result["status"] == "TURN_POLICY_REPLAYED"
    assert len(result["steps"]) == 3 and all((x["hero_combos"], x["villain_combos"], x["compatible_pairs"]) == (12, 0, 0) and x["witness"] is None for x in result["steps"])
    assert len(result["rows"]) == 48
    assert all(x["turn_reach_upper_bound_pairs"] == 0 and not x["river_exported"] and x["river_gto_pairs"] is None for x in result["rows"])
    out.mkdir(parents=True, exist_ok=False)
    root = out / "archive"
    root.mkdir()
    (root / "b979-replay.zip").write_bytes(raw)
    (root / "b532-original-gto.zip").write_bytes(oldraw)
    dump(root / "b979-report.json", report)
    dump(root / "receipts.json", dict(runs=runs, jobs={str(JOB):job, str(ORIGINAL_JOB):oldjob}, artifacts={str(AID):meta, str(ORIGINAL_AID):oldmeta}))
    summary = dict(source_head=BASE, source_run=RUN, source_full_audit=AUDIT, rank=115, model=MID, coverage=cov, exact_flop=FLOP, exact_turn=TURN, replayed_steps=result["steps"], runouts_upper_bound_zero=48, exported_rivers=0, native_solves=0, cert_promotions=0, formal_lock_additions=0, formal_nonpolarized_additions=0, scope="This original B532 GTO source only: the opponent has zero accepted combos at the first turn check under the saved strict path rule. Unexported river policy remains unknown, and the wrong-seat NL2 source is not used. No claim of rank-wide exhaustion.")
    dump(root / "summary.json", summary)
    dump(out / "prepared.json", dict(parent=h, files={p.name:sha(p.read_bytes()) for p in sorted(root.iterdir())}, summary=summary))
    print(json.dumps(summary, ensure_ascii=False))

def upload(out):
    h = guard()
    p = read(out / "prepared.json")
    assert p["parent"] == h and p["summary"]["coverage"] == coverage()
    assert not git("diff", "--name-only")
    entries = []
    for name, digest in sorted(p["files"].items()):
        assert Path(name).name == name
        raw = (out / "archive" / name).read_bytes()
        assert sha(raw) == digest
        expected = hashlib.sha1(("blob " + str(len(raw)) + "\0").encode() + raw).hexdigest()
        actual = api("/git/blobs", {"content":base64.b64encode(raw).decode(), "encoding":"base64"})["sha"]
        assert actual == expected
        entries.append(dict(path=PREFIX+name, mode="100644", type="blob", sha=actual))
    tree = api("/git/trees", {"base_tree":api("/git/commits/"+h)["tree"]["sha"], "tree":entries})["sha"]
    c = api("/git/commits", {"message":"B980 retain independently verified B979 B532 rank115 source and exact replay", "tree":tree, "parents":[h]})
    assert c["tree"]["sha"] == tree and [x["sha"] for x in c["parents"]] == [h]
    dump(out / "detached-candidate.json", dict(expected_sha=h, candidate_commit=c["sha"], candidate_tree=tree, blobs=entries, ref_updated=False, full_audit_completed=True, summary=p["summary"]))
    print(json.dumps(dict(candidate_commit=c["sha"], expected_sha=h, blobs=entries)))

if __name__ == "__main__":
    out = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "prepare":
        prepare(out)
    elif sys.argv[1] == "upload":
        upload(out)
    else:
        raise ValueError("unknown mode")
