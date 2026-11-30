"""B977: retain B976 exact source negatives; replay saved arrays, never invoke solver."""
import base64,hashlib,io,json,os,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b976_rank109_native import CASES,context,parent_gate,template_jobs,turn_job,compact,observe,witness,DIGEST

BASE="0f48076b5cc659cefc92f5c9741c5636245b584a"
RUN=46349798318
AUDIT=46349798281
ARTS={
 "9h5h2h":(15345208976,61263,"6b73a749c61a43120526c79dec756d2c81fa2a2d19da7b79543c645fce7e8966",3373,0,0),
 "9h5h3c":(15345423888,69703,"7c2f7d4072f37a148dae4f3eaafcf613d4caef4c4d4cd6d5b610d0023069c39b",995,6,195),
}
PREFIX="data/solver_evidence/b977_b976_rank109/"
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def read(p): return json.loads(p.read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def prepare(out,solver):
    h=guard();cov=coverage()
    out.mkdir(parents=True,exist_ok=False)
    sources=out/"archive";sources.mkdir()
    assert not Path(PREFIX).exists()
    runs={}
    for rid in (RUN,AUDIT):
        a=api("/actions/runs/"+str(rid))
        assert (a["head_sha"],a["head_branch"],a["status"],a["conclusion"])==(BASE,BRANCH,"completed","success")
        runs[str(rid)]=a
    _,ranges,_,route=context(solver.resolve())
    rows=[];meta={}
    for f,(aid,size,digest,parent_pairs,strict,pairs) in ARTS.items():
        t,r,rootdigest=CASES[f]
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B976-R109-"+f,size,"sha256:"+digest,False)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            files={"flop/job.json","flop/result.json",t+"-gto/job.json",t+"-gto/result.json"}
            assert set(z.namelist())==files|{"b975-original.zip","frozen-root-job.json","preflight.json","proof.json"}
            proof=json.loads(z.read("proof.json"));pre=json.loads(z.read("preflight.json"))
            assert (proof["head"],proof["run"],proof["rank"],proof["model_id"],proof["spot"],proof["actor"],proof["line"])==(BASE,RUN,109,route["id"],"UTG_CO",0,"x x/b75 c/")
            assert (proof["flop"],proof["turn"],proof["river"])==(f,t,r)
            assert (pre["head"],pre["flop"],pre["root_job_sha256"],pre["coverage"],pre["can_dispatch_native"])==(BASE,f,rootdigest,cov,True)
            assert not pre["historical_source_commits"] and not pre["historical_archive_paths"] and not pre["parallel_other_head"]
            assert not pre["legacy_original_scope"]["matches"]
            original=z.read("b975-original.zip")
            assert sha(original)==DIGEST
            with zipfile.ZipFile(io.BytesIO(original)) as old:
                assert old.testzip() is None
                assert old.read(f+"-root-job.json")==z.read("frozen-root-job.json")==z.read("flop/job.json")
            assert sha(z.read("flop/job.json"))==rootdigest
            assert proof["native_files"]=={n:sha(z.read(n)) for n in files}
            job,root,gj,g=[json.loads(z.read(n)) for n in ("flop/job.json","flop/result.json",t+"-gto/job.json",t+"-gto/result.json")]
            assert (job["oop"],job["ip"])==tuple(ranges.to_str(w) for w in ranges.ranges("UTG_CO","gto"))
            assert (job["pot"],job["stack"],job["rake_rate"],job["rake_cap"])==(650,9750,.05,1000)
            assert all(not j.get("locks") and j.get("hero") is None for j in (job,gj))
            assert all(not x["info"].get("lock_stats") and 0<=x["info"]["gto_expl_pct"]<=.5 for x in (root,g))
            template=template_jobs()
            expected=dict(template["root_job"],flop=f,out="result.json",extract=[dict(prefix=[],street=True),dict(prefix=["x","x",t],street=False,raw=True)])
            assert compact(expected)==compact(job)
            p,pg=parent_gate(root,f,t,r,route)
            assert json.loads(json.dumps(pg))==proof["parent_gate"] and pg["compatible_pairs"]==parent_pairs
            expected=turn_job(template,root,p,[r])
            expected.update(turn_oop="33%,50%,75%,100%",turn_ip="33%,50%,75%,100%",extract=[dict(prefix=[],street=True),dict(prefix=["b75","c",r],street=False)])
            assert compact(expected)==compact(gj)
            actual=observe(root,g,t,[r],route)
            assert json.loads(json.dumps(actual))==proof["gto"]
            board,result=next(iter(actual.items()))
            reach=result["reach"]
            assert (reach["strict_legal_combos"],reach["compatible_hole_card_pairs"])==(strict,pairs)
            assert not result["shown"] and witness(result["shown"],result["opp"]) is None
            assert proof["nl2"] is None and proof["common_displayed_pair"] is None and proof["common_prior_pair"] is None
            assert (proof["native_flop_sources"],proof["native_turn_sources"],proof["native_lock_sources"],proof["positive_distinct_flops"],proof["halfpot_assessed"])==(1,1,0,0,False)
            assert all(proof[k]==0 for k in ("cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
            row=dict(flop=f,turn=t,river=r,artifact=aid,archive_sha256=digest,root_job_sha256=rootdigest,parent_pairs=parent_pairs,gto_strict_combos=strict,gto_joint_pairs=pairs,displayed_gto_combos=0,root_expl_pct=root["info"]["gto_expl_pct"],subgame_expl_pct=g["info"]["gto_expl_pct"],blocker="ZERO_PRIOR_GTO_HERO" if not strict else "NO_RENDERED_GTO_TARGET_ACTION_CLASS_PAIR",nl2_lock_attempted=False)
            rows.append(row)
            (sources/(f+".zip")).write_bytes(raw)
            dump(sources/(f+"-proof.json"),proof)
        meta[f]=a
    report=dict(source_head=BASE,source_run=RUN,source_full_audit=AUDIT,coverage=cov,rows=rows,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,scope="Exact two original native root and fixed subgame negatives only. No global rank exhaustion, no rerun, no NL2 lock inference.")
    dump(sources/"report.json",report);dump(sources/"receipts.json",dict(runs=runs,artifacts=meta))
    dump(out/"prepared.json",dict(parent=h,files={p.name:sha(p.read_bytes()) for p in sorted(sources.iterdir())},report=report))
    print(json.dumps(report,ensure_ascii=False))
def upload(out):
    h=guard();cov=coverage();p=read(out/"prepared.json")
    assert p["parent"]==h and p["report"]["coverage"]==cov
    assert not git("diff","--name-only")
    entries=[]
    for name,digest in sorted(p["files"].items()):
        assert Path(name).name==name
        raw=(out/"archive"/name).read_bytes()
        assert sha(raw)==digest
        expected=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(raw).decode(),"encoding":"base64"})["sha"]
        assert actual==expected
        entries.append(dict(path=PREFIX+name,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+h)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B977 retain independently replayed B976 exact rank109 negatives","tree":tree,"parents":[h]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    dump(out/"detached-candidate.json",dict(expected_sha=h,candidate_commit=c["sha"],candidate_tree=tree,blobs=entries,ref_updated=False,full_audit_completed=True,report=p["report"]))
    print(json.dumps(dict(candidate_commit=c["sha"],expected_sha=h,blobs=entries)))
if __name__=="__main__":
    out=Path(sys.argv[2]).resolve()
    if sys.argv[1]=="prepare": prepare(out,Path(sys.argv[3]))
    elif sys.argv[1]=="upload": upload(out)
    else: raise ValueError("unknown mode")
