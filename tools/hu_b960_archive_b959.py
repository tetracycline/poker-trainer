"""B960: archive already audited B959 artifact; never solve or move a ref."""
import base64,hashlib,io,json,os,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
BASE="89c5dff197b2b4885d7d6cb596f965fb0ff40286"
RUN=46254700650
AUDIT=46254700597
JOB=141320570690
ART=15307581358
DIGEST="a8c42fd6fae9c98d5a9a79f9496f84155e227346b361f09113b10c91653a5ddc"
PREFIX=Path("data/solver_evidence/b960_b959_archive")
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
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B959-actual-base-regression","sha256:"+DIGEST,False,1099)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"review","completed","success")
    assert all(x["conclusion"]=="success" for x in j["steps"])
    for p in ("tools/hu_b959_actual_base_regression.py",".github/workflows/nl2-hu-b959-actual-base-regression.yml"):
        assert git("hash-object",p)==git("rev-parse",BASE+":"+p)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==DIGEST and len(raw)==a["size_in_bytes"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["report.json"]
        rb=z.read("report.json")
    r=json.loads(rb)
    assert r["coverage"]==cov and all(r[k]==v for k,v in ZERO.items())
    from collections import Counter
    import itertools
    profiles=("SB_BB","CO3_BTN","BTN_BB","CO_BB","BB3_BTN","SB3_BTN","UTG_CO")
    versions=("exp_oop","exp_ip")
    flops=("Ad6h6s","Td8d6d","7s5h3d","KsQh4d","Js9h5d","As9h2d")
    rows=r["rows"]
    assert r["cases"]==len(rows)==84
    assert {(x["spot"],x["version"],x["flop"]) for x in rows}==set(itertools.product(profiles,versions,flops))
    keys=("source_specific_override","correct_street_marginal","negative_configuration_rejected")
    assert all(x["base_rules"]>0 and x[keys[2]]==2 and x.get(keys[0],0)+x.get(keys[1],0)==285 for x in rows)
    sums=Counter()
    for row in rows:
        sums.update({k:row.get(k,0) for k in keys})
    assert dict(sums)==r["totals"]==dict(source_specific_override=1578,correct_street_marginal=22362,negative_configuration_rejected=168)
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    (PREFIX/"b959.zip").write_bytes(raw);(PREFIX/"report.json").write_bytes(rb)
    dump(PREFIX/"receipts.json",dict(runs=runs,artifact=a,job=j,coverage=cov,scope="Verified B959 actual pinned base rule and serialized job regression; no new native or CERT",**ZERO))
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
    c=api("/git/commits",dict(message="B960 archive audited B959 actual base lock regression; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":{"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
