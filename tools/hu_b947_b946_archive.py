"""B947: archive B946 ingress evidence; inventory new exported boundaries of ranks 115/116.
No native solver invocation or registry change; detached archival candidate only.
"""
import base64,hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b945_rank114_paired_ingress import PINS,load as load114,possible,cards
from hu_b723_rank115_limp_rivers import CASES,load_root
from hu_sequential_cfr_reach import accepted,cardkey
from hu_b568_caller_rivers import hand_cell

BASE="577ddaffe1528da710ef7e96256c0ac45a6ea8a0"
RUN=46193942648
AUDIT=46193942698
AID=15282368802
JOB=141130781803
DIGEST="34e2032fcbf3352e4a5e865107a2a290eb6fec2bc0b8c741ed71c38a56db32c7"
PREFIX=Path("data/solver_evidence/b947_b946_archive")
OLD={
"7s5h3d":(45017303339,137192272119,14752468630,"8b903e00ffbac41fbf83a0f03a57330ccb442cca","8316542329ab70a334b2805e66c1b22af18b6ee2cb25a2e568f1fddc21e046fc","6c","69bd6a238b9ff15b9a0e9940348d71ffe651a767026961e1101f6a8e061b4ee6","4e15215869544c596a5889cebfabc85455dd02b137da2909dbec63b493b6fef9"),
"8s8h3d":(45017303339,137192272101,14752951411,"8b903e00ffbac41fbf83a0f03a57330ccb442cca","b489f90a76339a28d9a990535c9371781c8789c3e059ff8c9a3b12c4dda256a2","5s","a9fd7263c7537ec1de670e8425fadaa4cd77670ccc186844b6c67d935fc87312","cac5cc762d6d1f05ea11e3a487b4fcbb7b02c3c0c1749ba6e8ac14d60e0625f1"),
"As9h2d":(45025985414,137219000060,14756452851,"01f521d9c70b32a6b6128b193ea599e682c2d561","3f623507bb459b039198571e1281f9412adfda5513971e915393067a857b1ff6","Kd","32e582fa008a5bfbcb0e1d4f3fc4e9d91a1b79e8b446d5ab0bc9d23295867d5e","a03e9dd511552f4b848cb965ddf6d3420c99c5021e77b3d9844135a090299bde")}
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def archive(cov):
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(AID));j=api("/actions/jobs/"+str(JOB))
    assert (a["name"],a["digest"],a["expired"])==("B946-rank114-paired-ingress","sha256:"+DIGEST,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"screen","completed","success")
    raw=api("/actions/artifacts/"+str(AID)+"/zip",raw=True);assert sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and set(z.namelist())=={"report.json","routes.json"}
        rb=z.read("report.json");route=z.read("routes.json")
    r=json.loads(rb)
    assert (r["head"],r["coverage"],r["rank"],r["route_sha256"])==(BASE,cov,114,sha(route))
    assert all(r[k]==0 for k in ("native_solves","cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
    assert {x["flop"] for x in r["rows"]}==set(PINS)
    expected={"3s3h2d":(44,44),"4s4h2d":(47,44),"2c2d4h":(43,43),"3c3d4h":(0,0),"5c5d2h":(47,44)}
    for row in r["rows"]:
        f=row["flop"]
        assert (len(row["gto_class_upper_bound"]),len(row["historical_dual_policy_class_upper_bound"]))==expected[f]
        assert not row["gto_exported_xx_turns"] and not row["gto_weighted_boundary_witnesses"] and not row["historical_dual_weighted_boundary_witnesses"]
        assert not row["can_dispatch_native"] and not row["cert_eligible"]
        for mode,key in (("gto","gto"),("exp_oop","historical_exp_oop")):
            _,pin=load114(f,mode)
            assert pin==row["source"][key]
    (PREFIX/"b946.zip").write_bytes(raw);(PREFIX/"b946-report.json").write_bytes(rb);(PREFIX/"b946-routes.json").write_bytes(route)
    dump(PREFIX/"b946-receipts.json",dict(runs=runs,artifact=a,job=j,coverage=cov))
def screen(root,f,action,paid,route,used):
    n0,=[n for n in root["nodes"] if n["line"]=="" and len(n["board"])==6]
    n1,=[n for n in root["nodes"] if n["line"]==action and n["board"]==n0["board"]]
    assert cards(n0["board"])==cards(f) and (n0["player"],n0["pot"],n1["player"],n1["pot"],n1["bets"])==(0,250,1,250+paid,[paid,0])
    # CO hero is IP; possible() accepts hero first.
    bb=accepted(n0,root["hands"],action);co=accepted(n1,root["hands"],"c")
    co={p for p in co if cards(f).isdisjoint(p) and hand_cell("".join(p),f)[0] in route["flop"]}
    bb={p for p in bb if cards(f).isdisjoint(p)}
    export={}
    all_turns=[]
    for n in root["nodes"]:
        if n["line"]!=action+" c/" or len(n["board"])!=8:continue
        assert cards(n["board"][:6])==cards(f)
        assert (n["player"],n["pot"],n["bets"])==(0,250+2*paid,[paid,paid])
        t=n["board"][-2:];assert t not in all_turns;all_turns.append(t)
        if "wr" not in n or t in used:continue
        assert all(len(n["wr"][i])==len(root["hands"][i]) for i in (0,1))
        mask=[{cardkey(p) for p,w in zip(root["hands"][i],n["wr"][i],strict=True) if w>1e-4} for i in (1,0)]
        export[t]=mask
    candidates=possible(f,[co,bb],route,sorted(export),export)
    return dict(flop=f,flop_action=action,actor="CO_IP",flop_class_counts=[len(co),len(bb)],exported_turns=sorted(all_turns),prior_tested_turns=sorted(used),untested_weighted_turns=sorted(export),gto_boundary_class_upper_bound=candidates,can_dispatch_native=False,cert_eligible=False)
def old_root(f,pin):
    rid,jid,aid,head,digest,turn,rsha,msha=pin
    a=api("/actions/artifacts/"+str(aid));j=api("/actions/jobs/"+str(jid))
    assert not a["expired"] and a["digest"]=="sha256:"+digest
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(rid,head,BRANCH)
    assert (j["run_id"],j["head_sha"],j["status"],j["conclusion"])==(rid,head,"completed","success")
    raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True);assert sha(raw)==digest
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        def take(suffix):
            names=[n for n in z.namelist() if n.endswith(suffix)]
            assert len(names)==1,(f,suffix,names)
            return z.read(names[0])
        mb=take("evidence/LMP_CO_BB-"+f+"-gto.json")
        rb=take("/"+f+"_multiboard.json")
        jb=take("/"+f+"_multiboard.job.json")
        m,r,job=map(json.loads,(mb,rb,jb))
        assert sha(mb)==msha and sha(rb)==rsha==m["file_flop_sha256"]
        assert (m["spot"],m["version"],m["flop"],m["root_pot_bb"],m["root_remaining_bb"])==("LMP_CO_BB","gto",f,2.5,99.0)
        assert m["preflop_ranges"]["source"]=="ASSUMED_EXPLICIT_169CLASS" and not m["failures"]
        assert m["flop_action_sizes"]==["33%","50%","75%","100%"]
        assert (m["selected_lines"],m["turns"])==(["b33 c"],[turn])
        assert (r["flop"],r["pot"],r["stack"],job["flop"],job["pot"],job["stack"])==(f,250,9900,f,250,9900)
        assert not job.get("locks") and not r["info"].get("lock_stats") and 0<=r["info"]["gto_expl_pct"]<=.5
    return r,dict(run=rid,job=jid,artifact=aid,archive_sha256=digest,head=head,root_sha256=rsha,manifest_sha256=msha,job_sha256=sha(jb))
def inventory():
    routes_raw=subprocess.check_output(["node","tools/hu_b718_limp_routes.cjs"]);routes=json.loads(routes_raw)
    prev=read("data/nl2_hu_b729_summary.json")
    assert prev["source_flops"]==4 and prev["observations"]["gto_joint_positive"]==0 and prev["observations"]["gto_public_boards"]==34
    assert {w["flop"] for w in prev["workers"]}==set(CASES)
    rows=[]
    for f,(turn,_,_) in CASES.items():
        root,_,source=load_root(f)
        p,=[w for w in prev["workers"] if w["flop"]==f]
        assert p["turn"]==turn and p["original_root"]==source
        assert sha((Path("data/solver_evidence")/p["archive"]).read_bytes())==p["archive_sha256"]
        r=screen(root,f,"b50",125,routes["115"],{turn});r.update(rank=115,source=source)
        rows.append(r)
    # Original b33->b50 geometry: pot 832, stack 965? use exact native integer sizing only.
    # For b33 flop 82 chips, turn pot=414 and half pot 207 -> river pot=828, remaining=9611.
    for f,p in OLD.items():
        root,source=old_root(f,p)
        # read the actual paid size, do not assume 33% rounds up or down.
        n,=[n for n in root["nodes"] if n["line"]=="b33" and len(n["board"])==6]
        paid=n["bets"][0];assert paid in (82,83)
        r=screen(root,f,"b33",paid,routes["116"],{p[5]});r.update(rank=116,source=source)
        rows.append(r)
    report=dict(rows=rows,scope="B729 four original b50 roots for rank115, B375/B391 three completed original b33 roots for rank116; only new exported turns with actual weights, class upper bounds, no solve. B423 cancelled job and missing QsJh4d excluded, not proof. No global rank exhaustion, no dispatch clearance before historical dedup and full actor/price verification.",route_sha256=sha(routes_raw),native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    (PREFIX/"rank115116-routes.json").write_bytes(routes_raw)
    dump(PREFIX/"rank115116-inventory.json",report)
    print(json.dumps([dict(rank=r["rank"],flop=r["flop"],exported=r["exported_turns"],untested=r["untested_weighted_turns"],upper_bound=len(r["gto_boundary_class_upper_bound"])) for r in rows]))
def prepare(out):
    h=guard();cov=coverage();assert not git("status","--porcelain")
    assert not PREFIX.exists();PREFIX.mkdir(parents=True)
    out.mkdir(parents=True,exist_ok=False)
    archive(cov);inventory()
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0))
def upload(out):
    h=guard();p=read(out/"prepared.json");assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==6
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"]
        assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B947 archive rank114 upper-bound screen and inventory ranks115/116 unused weighted boundaries; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
