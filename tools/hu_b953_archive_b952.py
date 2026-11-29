"""B953: archive already audited B952 artifact; never solve or move a ref."""
import base64,hashlib,io,json,os,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
BASE="d850178d31848cf9969f2f357e30416c0819b0f0"
RUN=46222239220
AUDIT=46222239096
JOB=141219332383
ART=15294119220
DIGEST="a5f25b3a35170c122b6ee5d4166c9a5524ae60a9f5744436fb13cd9c166fe9e1"
PREFIX=Path("data/solver_evidence/b953_b952_archive")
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
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B952-ISO-joint-boundary","sha256:"+DIGEST,False,2653)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"review","completed","success")
    assert all(x["conclusion"]=="success" for x in j["steps"])
    for p in ("tools/hu_b952_iso_joint_boundary.py",".github/workflows/nl2-hu-b952-iso-joint-boundary.yml"):
        assert git("hash-object",p)==git("rev-parse",BASE+":"+p)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==DIGEST and len(raw)==a["size_in_bytes"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["report.json"]
        rb=z.read("report.json")
    r=json.loads(rb)
    assert r["head"]==BASE and r["coverage"]==cov and all(r[k]==v for k,v in ZERO.items())
    assert not r["observed_private_hand_nl2_frequencies"]
    assert [(x["rank"],x["flop"],x["turn"],x["shared_arrival_pairs"],x["shared_arrival_hero_combos"],len(x["compatible_river_class_upper_bounds"])) for x in r["rank139_142_joint_boundary_rows"]]==[(142,"AsKh3d","8s",0,0,0),(142,"8s8h3d","5s",4544,59,37),(139,"7s5h3d","6c",1107,12,4)]
    assert all(not x["can_dispatch_native"] and not x["cert_eligible"] for x in r["rank139_142_joint_boundary_rows"])
    g=r["rank148_geometry"];assert (g["stack_difference_bb"],g["conserved_spr"],g["exact_conservation_with_0_02bb_tolerance"])==(-9.8955,2.32807,False)
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    (PREFIX/"b952.zip").write_bytes(raw);(PREFIX/"report.json").write_bytes(rb)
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
    c=api("/git/commits",dict(message="B953 archive audited B952 ISO boundary and rank148 geometry; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":{"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
