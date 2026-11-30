#!/usr/bin/env python3
"""B988: reproduce the 48-source classification and verify completed artifacts.
Read-only: no imports of old solver entrypoints, no native execution, no registry writes.
"""
import ast, hashlib, io, json, re, subprocess, sys, zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_bytes())
def checked(p,digest,size=None):
    b=Path(p).read_bytes()
    assert sha(b)==digest and (size is None or len(b)==size)
    z=zipfile.ZipFile(io.BytesIO(b))
    assert z.testzip() is None
    return z
def git(*a): return subprocess.check_output(["git",*a]).decode()
def main(b986,b987,old,out):
    r=read("data/solver_evidence/b988_rank142_dynamic_review/receipt.json")
    with checked(b986,r["b986_zip_sha256"]) as z:
        h=json.loads(z.read("report.json"))
    with checked(b987,r["b987_zip_sha256"],r["b987_zip_bytes"]) as z:
        g=z.read("candidate-gto-job.json"); e=z.read("candidate-exp-oop-job.json")
        assert sha(g)==r["gto_job_sha256"] and sha(e)==r["exp_job_sha256"]
        p=json.loads(z.read("report.json")); g=json.loads(g);e=json.loads(e)
    assert not p["dispatch_allowed"] and not p["cert_eligible"]
    assert len(p["lock_records"])==10 and len(p["street_regression"])==15
    assert g["turn_oop"]==r["candidate_turn_oop"]
    assert set(e)-set(g)=={"hero","locks"} and all(e[k]==g[k] for k in g)
    with checked(old,r["assumed_iso_zip_sha256"],r["assumed_iso_zip_bytes"]) as z:
        oldjobs=[]
        for n in z.namelist():
            if n.endswith(".job.json"):
                j=json.loads(z.read(n))
                assert j["flop"]==r["assumed_iso_native_flop"]
                oldjobs.append(dict(member=n,sha256=sha(z.read(n)),flop=j["flop"],turn=j.get("turn"),line0=j.get("line0"),turn_oop=j.get("turn_oop")))
    assert len(oldjobs)==r["assumed_iso_native_jobs"]
    rows=[]; menus=set()
    for lead in h["dynamic_exact_profile_leads"]:
        b=lead["blob_sha"]; paths=lead["paths"]; s=git("cat-file","blob",b)
        row=dict(blob_sha=b,paths=paths)
        if paths==["tools/solve_hu_multiboard_100bb.py"]:
            # This source is a parameterized generator, not a record of a dispatch.
            assert re.search(r"add_argument\('--flop',required=True",s)
            overrides=sorted(set(re.findall(r"pipeline\.SUB\.update\(turn_oop='([^']+)'",s)))
            menus.update(overrides)
            assert r["candidate_turn_oop"] not in overrides
            row.update(category="GENERIC_GENERATOR",explicit_turn_oop_overrides=overrides,imported_default_requires_historical_pin=True)
        elif all(x.startswith(".github/workflows/") for x in paths):
            row.update(category="WORKFLOW_VERSION")
            if "assumed-validation" in paths[0]:
                assert "44508547280" in s and "verify_hu_assumed_pots.py" in s
                row.update(scope="VERIFY_ONLY")
            elif "assumed-iso-lmp" in paths[0]:
                assert "--flop-start 0" in s
                row.update(scope="PILOT_ORIGINAL_ARTIFACT_EXCLUDES_TARGET",artifact=r["assumed_iso_artifact"])
            elif "b539" in paths[0]:
                assert "flop: [8c6h3d, 9s7d4h, Kh8c5d, Qh7c4s, 8s5s3s]" in s
                row.update(scope="DIFFERENT_FLOP_RANKS")
            elif "b457" in paths[0]:
                assert "--flop AsKh3d" in s
                row.update(scope="DIFFERENT_FLOP_RANKS")
            elif "b463" in paths[0]:
                assert "--flop 7s5h3d" in s
                row.update(scope="DIFFERENT_FLOP_RANKS")
            elif "stage2-isolmp" in paths[0]:
                assert "--flop Ks7h2d" in s
                row.update(scope="DIFFERENT_FLOP_RANKS")
            else: raise AssertionError(paths)
        else:
            assert len(paths)==1
            row.update(category="OTHER_TOOL_VERSION",scope="REQUIRES_CALLSITE_OR_PIN_RECONCILIATION")
            if "hu_b951_b950_archive" in paths[0]:
                assert "Never rerun a native job" in s
                row["scope"]="ARCHIVE_REPLAY_ONLY"
            elif "hu_b953_rank139_third" in paths[0] or "hu_b954_rank139_third" in paths[0]:
                assert 'FLOP="7s5h3d"' in s or 'FLOP = "7s5h3d"' in s
                row["scope"]="DIFFERENT_FLOP_RANKS"
            elif "hu_b592_iso_turns" in paths[0] or "hu_b539_iso_boundaries" in paths[0]:
                assert "x b33 c" in s or '["x", "b50", "c", "/"]' in s
                row["scope"]="DIFFERENT_FLOP_INGRESS"
        rows.append(row)
    assert len(rows)==len({x["blob_sha"] for x in rows})==48
    counts=Counter(x["category"] for x in rows)
    assert counts=={"GENERIC_GENERATOR":33,"WORKFLOW_VERSION":7,"OTHER_TOOL_VERSION":8}
    assert menus==set(r["explicit_generic_turn_menus"])
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    allrows=list(reg.values());cert=[x for x in allrows if x["label"]=="CERT-MULTIBOARD"];approx=[x for x in allrows if x["label"]=="APPROX"]
    w=lambda xs:sum(Decimal(str(x["estimated_nl2_occurrence_opportunity_frac"])) for x in xs)
    cov=str((100*w(cert)/w(allrows)).quantize(Decimal(".000001")))
    assert len(allrows)==392 and len(cert)+len(approx)==392
    report=dict(rank=142,counts=dict(counts),explicit_turn_oop_menus=sorted(menus),old_pilot_jobs=oldjobs,source_rows=rows,CERT=len(cert),APPROX=len(approx),coverage_pct=cov,high_approx=sum(x["estimated_nl2_occurrence_opportunity_frac"]>=.002 for x in approx),dispatch_allowed=False,cert_eligible=False,native_solves=0,cert_promotions=0,limitations=r["limitations"])
    Path(out).write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="source_rows"}))
if __name__=="__main__":main(*sys.argv[1:])
