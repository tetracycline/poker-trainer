"""B1055: read-only recovery of interrupted roots and exact shared-root ingress.
Never call a native driver, never promote, never clear a collision by name alone.
"""
import io, json, os, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b899_rank29_cohort_native import variants
from hu_b1006_rank75_negative_archive import valid

PARENT="12f1a8e33b41f23c0a00fdfc2597c3d747188666"
B1054="7e403bc44a14f371f8fa3f144adbde66fd06a954"
FILES={"tools/hu_b1055_lmp_saved_root_ingress.py",
       ".github/workflows/nl2-hu-b1055-lmp-saved-root-ingress.yml",
       "docs/NL2_HU_B1055_LMP_SAVED_ROOT_INGRESS.md"}
PREFIX=Path("data/solver_evidence/b1054_rank114_native")
PINS={"2c2d8h": "cb33f90678577f7e7e905f2c28b320af10964aef953ffbd4d431c0059792c3c4",
      "2c2dJh": "fd1a71f715c461ce74595d8e638a4da1d95a92903ec0a4c1b88b4cca8b837e90"}
INTERRUPTED={
 "Jc4d2h":(15759775056,144469585586,8920536,"80ad6e1c88a405c7f6e1d384ab544fc371004f128f3ff6eb3b6f24f1c6d761b0","cancelled"),
 "Tc3h2c":(15755653292,144469586269,8919662,"6bb3d087e89d4fbe11403d56d43920f9ddd80f2f9c08a672a2ed7b71a0562fcc","failure")}
COHORT=["2c2d8h","2c2dJh","Jc4d2h","Tc3h2c"]
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object","data/nl2_hu_multiboard_status_current.json")=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","data/nl2_hu_multiboard_prerank.json")=="7519db4affc935040f07d455e090ce9d3bc07138"
    priority()
    return h

def root_rows(raw, expected):
    """Root result and exact job must both exist and independently parse.
    A valid result is only a reuse lead; not an independent solver replay."""
    rows=[]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        names=set(z.namelist())
        for n in sorted(names):
            if not n.endswith("/flop/result.json") and n!="flop/result.json":continue
            j=n[:-len("result.json")]+"job.json"
            row=dict(result_member=n,job_member=j,status="BLOCKED_MISSING_OR_INVALID_ROOT")
            try:
                b=z.read(n);jb=z.read(j);g=json.loads(b);job=json.loads(jb)
                assert g["flop"]==job["flop"]==expected
                assert (g["pot"],g["stack"],job["pot"],job["stack"])==(250,9900,250,9900)
                assert not job.get("locks") and job.get("hero") is None and not g["info"].get("lock_stats")
                assert 0<=g["info"]["gto_expl_pct"]<=.5
                assert job["flop_oop"]==job["flop_ip"]=="33%,50%,75%,100%"
                nodes=g["nodes"]
                f=[x for x in nodes if x["line"]=="" and len(x["board"])==6]
                assert len(f)==1 and f[0]["player"]==0
                assert "b33" in f[0]["acts"]
                # Exact exported boundary only: do not infer weights from a flop
                # action frequency, a different turn, or a static witness.
                bounds=[]
                for x in nodes:
                    if x["line"].strip()!="b33 c/" or len(x["board"])!=8:continue
                    assert x["player"]==0
                    assert x["pot"] in (414,416)
                    assert len(x["wr"])==2 and all(len(w)==len(g["hands"][i]) for i,w in enumerate(x["wr"]))
                    bounds.append(dict(board=x["board"],pot=x["pot"],bets=x["bets"],
                        positive_weights=[sum(v>1e-4 for v in w) for w in x["wr"]]))
                row.update(status="SAVED_ROOT_REUSE_LEAD_ONLY",root_sha256=sha(b),job_sha256=sha(jb),
                           gto_expl_pct=g["info"]["gto_expl_pct"],extract=job.get("extract"),
                           exported_b33_call_boundaries=bounds,all_native_turn_boundaries=sorted(
                               {x["line"]+" "+x["board"] for x in nodes if len(x["board"])==8}))
            except Exception as e:
                row["reason"]=type(e).__name__+": "+str(e)[:400]
            rows.append(row)
        return dict(members=sorted(names),roots=rows,no_native_invocation=True)

def incomplete(flop):
    aid,jid,size,digest,outcome=INTERRUPTED[flop]
    run=api("/actions/runs/47166964842")
    assert (run["head_sha"],run["status"],run["conclusion"])==(B1054,"completed","failure")
    job=api("/actions/jobs/"+str(jid))
    assert (job["run_id"],job["head_sha"],job["name"],job["conclusion"])==(47166964842,B1054,"solve ("+flop+")",outcome)
    a=api("/actions/artifacts/"+str(aid))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1054-R114-"+flop,size,"sha256:"+digest,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(47166964842,B1054)
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(raw)==size and sha(raw)==digest
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        n,=[n for n in z.namelist() if n.endswith("preflight.json")]
        rec=json.loads(z.read(n))
        assert (rec["head"],rec["flop"])==(B1054,flop)
        assert rec["can_dispatch_native"]==(flop=="Jc4d2h")
    return dict(artifact=aid,job=jid,job_outcome=outcome,source_sha256=digest,
                preflight=rec,inspection=root_rows(raw,flop),classification="BLOCKED_INCOMPLETE_NOT_NATIVE_NEGATIVE")

def collision():
    aid=14897114584
    a=api("/actions/artifacts/"+str(aid))
    assert a["id"]==aid and a["name"]=="B776-R150-TdTc3d-2c"
    if a["expired"] or not a.get("digest"):
        return dict(artifact=a,status="BLOCKED_EXPIRED_OR_UNPINNED")
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
    assert len(raw)==a["size_in_bytes"] and "sha256:"+sha(raw)==a["digest"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        valid(z)
        leads=[]
        for n in z.namelist():
            if not n.endswith(".json"):continue
            try:d=json.loads(z.read(n))
            except (ValueError,UnicodeError):continue
            if not isinstance(d,dict):continue
            f=d.get("flop")
            if isinstance(f,str) and len(f)==6:
                leads.append(dict(member=n,sha256=sha(z.read(n)),flop=f,turn=d.get("turn"),
                    same_suit_orbit=f.lower() in variants("Tc3h2c")))
        return dict(artifact=a,status="INSPECTED_METADATA_ONLY_NO_DISPATCH_CLEARANCE",
                    source_sha256=sha(raw),root_identity_leads=leads)

def main(out):
    h=guard()
    ar=api("/actions/artifacts/15747690849")
    assert (ar["name"],ar["digest"],ar["expired"])==("B1052-LMP-new-root-static-cohort","sha256:fcea0015a941ab481d2cf50838bfe831d752d87b11e8797078d53f31c1118445",False)
    raw=api("/actions/artifacts/15747690849/zip",raw=True)
    assert len(raw)==7919 and sha(raw)==ar["digest"].split(":")[1]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["cohort.json"]
        d=json.loads(z.read("cohort.json"))
    assert d["head"]=="c43fb67cdaa7dbd365735f9efb11c01e7a9403e0" and d["no_dispatch_clearance"]
    positives={str(r):[x["flop"] for x in d["rows"] if x["ranks"][str(r)]["status"]=="STATIC_POSITIVE_ONLY"] for r in (114,115,116,118)}
    assert positives=={"114":COHORT,"115":[],"116":COHORT,"118":COHORT[2:]}
    saved={}
    for flop,pin in PINS.items():
        b=(PREFIX/(flop+"-source.zip")).read_bytes()
        assert sha(b)==pin
        saved[flop]=dict(source_sha256=pin,inspection=root_rows(b,flop))
    blocked={f:incomplete(f) for f in INTERRUPTED}
    try: col=collision()
    except Exception as e:col=dict(status="BLOCKED_COLLISION_SOURCE_UNAVAILABLE",reason=type(e).__name__+": "+str(e)[:500])
    report=dict(schema="NL2_B1055_LMP_SAVED_ROOT_INGRESS_V1",head=h,static_positives=positives,
        saved=saved,incomplete=blocked,collision=col,rank115="BLOCKED_RENDERED_EXAMPLE_GEOMETRY",
        scope="Rank116 and 118 share B1052 roots with rank114; no fresh root dispatch without independent source review",
        no_global_exhaustion=True,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    out.mkdir(parents=True,exist_ok=False)
    (out/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(dict(static_positives=positives,root_leads={f:[{k:x.get(k) for k in ("status","exported_b33_call_boundaries","reason")} for x in v["inspection"]["roots"]] for f,v in {**saved,**blocked}.items()},collision_status=col["status"],native_solves=0,cert_promotions=0)))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
