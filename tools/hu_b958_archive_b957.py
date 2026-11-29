"""B958: archive already audited B957 artifact; never solve or move a ref."""
import base64,hashlib,io,json,os,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
BASE="03f1ace5fe0df18b156094f679bc61b1bdd7563a"
RUN=46239881741
AUDIT=46239881633
JOB=141274039720
ART=15300894881
DIGEST="9651a301de7a0c0da09bde87855de16b2368a19c927668746c1d013dc5c371a1"
PREFIX=Path("data/solver_evidence/b958_b957_archive")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def prepare(out):
    h=guard();cov=coverage();assert not git("status","--porcelain")
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART));j=api("/actions/jobs/"+str(JOB))
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B957-lock-preflight","sha256:"+DIGEST,False,2057)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"review","completed","success")
    assert all(x["conclusion"]=="success" for x in j["steps"])
    for p in ("tools/hu_b957_lock_preflight.py",".github/workflows/nl2-hu-b957-lock-preflight.yml"):
        assert git("hash-object",p)==git("rev-parse",BASE+":"+p)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==DIGEST and len(raw)==a["size_in_bytes"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["report.json"]
        rb=z.read("report.json")
    r=json.loads(rb)
    assert r["coverage"]==cov and all(r[k]==v for k,v in ZERO.items())
    assert r["rank139_wrong_street_rows"]==10 and len(r["rank139_first_match_rows"])==15
    assert sum(not x["correct"] for x in r["rank139_first_match_rows"])==10
    assert r["old_configuration_rejected"] and r["synthetic_corrected_configuration_passed"]
    assert r["rank139_expected_turn_b33"]==dict(n=71741,fold=.299,raise_rate=.129)
    assert abs(r["rank139_actual_turn_b33"]["fold"]-.32)<1e-6
    q=r["rank142"]
    assert q["rank"]==142 and len(q["reference_paths"])==62
    assert q["new_authenticated_parent_count"]==0 and not q["dispatch_allowed"]
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    (PREFIX/"b957.zip").write_bytes(raw);(PREFIX/"report.json").write_bytes(rb)
    dump(PREFIX/"receipts.json",dict(runs=runs,artifact=a,job=j,coverage=cov,scope="Verified original preflight; no new native or CERT",**ZERO))
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},**ZERO))
def upload(out):
    h=guard();p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==3
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"];assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B958 archive audited B957 first-match regression and rank142 inventory; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":{"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
