"""B944: archive completed B943 zero-pair screens and inventory rank109 saved exact boundaries.
Read-only source audit; no native invocation, no promotion, no branch mutation.
"""
import base64,hashlib,io,json,os,subprocess,sys,zipfile
from collections import Counter
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage

BASE="b1c03dcb75989873babf0736ca363dd3b97ab3c3"
RUN=46178446591
AUDIT=46178446569
PREFIX=Path("data/solver_evidence/b944_b943_archive")
PINS={
"7d5c4c":(15276473137,141082358687,"477e3db3212f2083fca8183e1b0b3a1e5ffc14d549dff21c84fd5e7fbc281a95"),
"5h4h3s":(15276602648,141082358875,"92069d61c9524181d113e7dcff18855f937886e4822149e5c2c86b878fd1b0c6"),
"8h7h5c":(15276687530,141082358878,"2a252ffa471baef4aaf088652349c2f8f9664d5d9cb39c1827f65e0c2fb38679"),
"6s5h4d":(15276861325,141082358970,"04e69fa24ec4755eae4c13db18199deb536890abd37e4717d8af596fa89874a2")}
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def rank109_inventory():
    # Geometry only: no inferred ranges, action frequency or positive witness.
    route=json.loads(subprocess.check_output(["node","tools/hu_b619_utg_routes.cjs","619"]))["109"]
    assert route["id"]=="ln-opfr-r_model-1txz51y" and route["turn"]==["mono:0"]
    assert route["river"]=={"mono:0":"下注 ¾"}
    spec=read("data/nl2_hu_b619_utg_inputs.json")["110"]
    prior={"8h6h2d":{"Ah","Kh"},"9c7c4d":{"Ac","Kc"},"Jh8h3d":{"Kh","Ah"}}
    prev=read("data/nl2_hu_b750_summary.json")
    assert prev["source_run"]==45334735286 and prev["distinct_positive_flops"]==0
    assert {r["flop"] for r in prev["workers"]}==set(prior)
    rows=[]
    for s in spec:
        f=s["flop"];path=Path("data/solver_evidence")/("NL2_B619_R110_"+f.upper()+".zip")
        raw=path.read_bytes();assert sha(raw)==s["archive_sha256"]
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            rb=z.read("root.json");jb=z.read("root.job.json")
        r=json.loads(rb);j=json.loads(jb)
        assert (j["flop"],j["pot"],j["stack"])==(f,650,9750)
        assert (r["pot"],r["stack"])==(650,9750) and not j.get("locks")
        assert 0<=r["info"]["gto_expl_pct"]<=.5
        nodes=[n for n in r["nodes"] if n["line"]=="x x/" and len(n["board"])==8]
        assert all(n["pot"]==650 and n["player"]==0 and n["bets"]==[0,0] for n in nodes)
        turns={n["board"][-2:] for n in nodes};assert turns==set(s["root_turns"])
        mono={n["board"][-2:] for n in nodes if max(Counter(n["board"][1::2]).values())>=3}
        used=prior.get(f,set())
        if used:
            w,=[w for w in prev["workers"] if w["flop"]==f]
            assert w["original_flop"]["root_sha256"]==sha(rb) and w["original_flop"]["root_job_sha256"]==sha(jb)
            # The raw archive is authoritative.
            p=Path("data/solver_evidence")/("NL2_B749_R109_"+f.upper()+".zip")
            assert sha(p.read_bytes())==w["archive_sha256"]
            with zipfile.ZipFile(p) as z:
                b=z.read("proof.json")
            q=json.loads(b);assert sha(b)==w["proof_sha256"]
            assert {x["turn"] for x in q["turns"]}==used and q["selected"] is None
        rows.append(dict(flop=f,archive=str(path),archive_sha256=sha(raw),root_sha256=sha(rb),job_sha256=sha(jb),
            exported_turns=sorted(turns),mono_turns=sorted(mono),already_solved_rank109_turns=sorted(used),
            untested_mono_exported_turns=sorted(mono-used)))
    # Only five B619 roots examined here; do not claim global rank109 exhaustion.
    return dict(rank=109,rows=rows,route=route,scope="Exact exported x x boundaries of five B619 rank110 roots only; mono public texture is a necessary condition, not a reach or policy proof. Untested eligible turns require full historical dedup, actor/price and native two-policy gates.",native_solves=0,cert_promotions=0,can_dispatch_native=False)
def prepare(out):
    h=guard();cov=coverage();out.mkdir(parents=True,exist_ok=False)
    assert not git("status","--porcelain")
    runs={}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
        runs[str(rid)]=r
    assert not PREFIX.exists();PREFIX.mkdir(parents=True)
    receipts={}
    for f,(aid,jid,digest) in PINS.items():
        a=api("/actions/artifacts/"+str(aid));j=api("/actions/jobs/"+str(jid))
        assert (a["name"],a["digest"],a["expired"])==("B943-b50-root-"+f,"sha256:"+digest,False)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
        assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"screen ("+f+")","completed","success")
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True);assert sha(raw)==digest
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            b=z.read("report.json");r=json.loads(b)
            assert sha(z.read("routes.json"))==r["route_sha256"]
        assert (r["head"],r["flop"],r["coverage"])==(BASE,f,cov)
        assert set(r["identities"])=={"gto","exp_ip"} and r["receipts"]
        assert all(r[k]==0 for k in ("native_solves","cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
        assert {x["rank"] for x in r["rows"]}=={104,105}
        for row in r["rows"]:
            assert row["flop"]==f and row["status"]=="NO_COMMON_FLOP_CLASS_WITNESS_IN_SCREENED_SCOPE"
            assert row["common_flop_pairs"]==0 and not row["possible_turns"]
            assert not row["cert_eligible"] and not row["can_dispatch_native"]
            assert len(row["fixed_turns_examined"])==({104:49,105:0}[row["rank"]])
        (PREFIX/(f+".zip")).write_bytes(raw);(PREFIX/(f+".json")).write_bytes(b)
        receipts[f]=dict(artifact=a,job=j)
    dump(PREFIX/"receipts.json",dict(runs=runs,sources=receipts,coverage=cov,scope="Four authenticated saved b50 roots; zero common flop physical pairs, rank105 no new eligible exported orbit; not global rank exclusion.",native_solves=0,cert_promotions=0))
    inventory=rank109_inventory()
    dump(PREFIX/"rank109_boundary_inventory.json",inventory)
    files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())}
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files=files,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0))
    print(json.dumps(dict(archived_b943_roots=4,rank109_rows=inventory["rows"],coverage=cov)))
def upload(out):
    h=guard();p=read(out/"prepared.json")
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==10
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
    c=api("/git/commits",dict(message="B944 archive four B943 screens and audit five rank109 saved boundary inventories; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
