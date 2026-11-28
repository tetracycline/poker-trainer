"""B942: independently replay four completed B941 negative sources, archive only.
Never invoke a native driver. Candidate commit detached until full audit and lease.
"""
import argparse,base64,hashlib,io,json,os,zipfile
from pathlib import Path,PurePosixPath
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
import hu_b941_frozen_turns as source

BASE="f28080e2daa26cbc600ef820b5fc1261de3cdf06"
RUN=46167750321
AUDIT=46167750223
PREFIX=Path("data/solver_evidence/b942_b941_negative_archive")
PINS=[
 ("7h6h2c","3c",15272068706,"53cab22f209a4bdec6a8d902155133578e4b6ad5b134f0648fd64e2c78a925af","a4e27a37cbb5f3571207fbb5649aee1d12ed9b273097712a2c5fe18e17b37b1b"),
 ("7h6h2c","4c",15271419677,"0c3e899df81d2498b2d64dd4f3c065f4e1d7a6c2ade9a72e6dfec6907ce9a360","5e4f44f9d2f91e8425153efe018c64ecf38aad8b7b80025fd11226e36cb163f6"),
 ("8h7h3c","2c",15272283063,"f056faec04a9184a05dcb5989fc872c58f0ca099ad5f06ac870ec807baebb690","860a914e1d2e92b5442522166a25836cbac0bcbf436098118535ebadc36ec0da"),
 ("8h7h3c","4c",15271699195,"4f88360d5e7fcb6db976f6e880381d5df9137f727df3dde66ed8193964a1a680","3d2e447b1b3df9a476448e65e3efef4aee1d69e106c15057f097f722c8439cf2")]
def dump(p,obj):
    p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    head=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==head and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,head)
    return head
def prepare(out,solver):
    head=guard();cov=coverage()
    assert not git("status","--porcelain") or git("status","--porcelain")=="?? pinned-solver/"
    for path in ["tools/hu_b941_frozen_turns.py","data/nl2_hu_multiboard_status_current.json","data/nl2_hu_multiboard_prerank.json"]:
        assert git("hash-object",path)==git("rev-parse",BASE+":"+path)
    runs={}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
        runs[str(rid)]=r
    jobs=api("/actions/runs/"+str(RUN)+"/jobs")["jobs"]
    assert len(jobs)==5 and all(j["conclusion"]=="success" for j in jobs)
    assert not PREFIX.exists();PREFIX.mkdir(parents=True)
    out.mkdir(parents=True,exist_ok=True)
    # B941's live dispatch guard cannot apply to archived jobs. Replace ONLY that
    # guard with a read-only source-head receipt; current PR is checked above.
    source.guard=lambda:BASE
    original_solve=source.n.solve
    def no_native(folder,job,driver):
        assert driver is None
        return original_solve(folder,job,None)
    source.n.solve=no_native
    rows=[];meta={}
    for f,t,aid,digest,jobsha in PINS:
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["expired"],a["digest"],a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==("B941-R92-"+f+"-"+t,False,"sha256:"+digest,RUN,BASE)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert sha(raw)==digest
        folder=out/(f+"-"+t);folder.mkdir()
        target=folder/"source";target.mkdir()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            names=[n for n in z.namelist() if not n.endswith("/")]
            assert len(names)==len(set(names))
            def get(suffix):
                hits=[n for n in names if n==suffix or n.endswith("/"+suffix)]
                assert len(hits)==1,(suffix,hits)
                return z.read(hits[0])
            pre=get("b941-preflight.json")
            pbytes=get("proof.json")
            jobraw=get("gto/job.json")
            resraw=get("gto/result.json")
            assert len(names)==4,names
        rec=json.loads(pre);proof=json.loads(pbytes);job=json.loads(jobraw);res=json.loads(resraw)
        assert rec==proof["receipt"] and rec["head"]==BASE and rec["coverage"]==cov
        assert (rec["flop"],rec["turn"],rec["job_sha256"])==(f,t,jobsha)
        assert sha(jobraw)==jobsha==proof["gto_job_sha256"]
        assert sha(resraw)==proof["gto_result_sha256"]
        assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==(f,t,1100,9475,["x","b50","c","/"])
        assert (res["flop"],res["pot"],res["stack"])==(f,1100,9475)
        assert proof["negative_stage"]=="ZERO_GTO_RENDERED_ACTION_WITNESSES"
        assert proof["positive_distinct_flops_by_rank"]=={"92":0,"93":0,"94":0}
        assert (proof["native_flop_solves"],proof["gto_turn_subgames"],proof["actor_locked_turn_subgames"])==(0,1,0)
        assert all(proof[k]==0 for k in ("formal_cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
        assert proof["not_a_certification"] and all(not v for v in proof["common_by_rank"].values())
        assert not any(x["displayed_hands"] for rows_ in proof["gto"].values() for x in rows_.values())
        (folder/"preflight.json").write_bytes(pre)
        (target/"proof.json").write_bytes(pbytes)
        (target/"gto").mkdir()
        (target/"gto/job.json").write_bytes(jobraw)
        (target/"gto/result.json").write_bytes(resraw)
        source.run(SimpleNamespace(flop=f,turn=t,receipt=folder/"preflight.json",solver=solver,output=target,driver=None,preflight=False))
        assert (target/"proof.json").read_bytes()==pbytes
        assert (target/"gto/job.json").read_bytes()==jobraw and (target/"gto/result.json").read_bytes()==resraw
        (PREFIX/(f+"-"+t+".zip")).write_bytes(raw)
        (PREFIX/(f+"-"+t+".json")).write_bytes(pbytes)
        rows.append(dict(flop=f,turn=t,artifact=aid,zip_sha256=digest,job_sha256=jobsha,result_sha256=sha(resraw),negative_stage=proof["negative_stage"],byte_identical_readonly_replay=True))
        meta[str(aid)]=a
    assert len({r["job_sha256"] for r in rows})==4
    dump(PREFIX/"receipts.json",dict(runs=runs,artifacts=meta,rows=rows,coverage=cov,scope="four exact frozen continuations only; no inference of global rank infeasibility",positive_distinct_flops=0,native_solves_this_archive=0,formal_cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0))
    files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())}
    dump(out/"prepared.json",dict(parent=head,coverage=cov,files=files,rows=rows,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0))
def upload(out):
    head=guard();cov=coverage();p=read(out/"prepared.json")
    assert p["parent"]==head and p["coverage"]==cov and len(p["files"])==9
    assert all(p[k]==0 for k in ("native_solves","cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
    assert not git("diff","--name-only")
    entries=[]
    for path,h in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==h
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(b).decode(),"encoding":"base64"})["sha"]
        assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+head)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B942 archive four read-only verified B941 negatives; no native reruns or promotions","tree":tree,"parents":[head]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[head]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=head,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["prepare","upload"]);p.add_argument("out",type=Path);p.add_argument("--solver",type=Path)
    a=p.parse_args()
    if a.phase=="prepare":prepare(a.out.resolve(),a.solver.resolve())
    else:upload(a.out.resolve())
