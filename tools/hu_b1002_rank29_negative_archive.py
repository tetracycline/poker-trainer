"""B1002: read-only native negative verification and audited detached archive.
No native execution, no registry edits, no ref movement.
"""
import base64, hashlib, io, json, os, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1001_rank29_next_frozen import root_bytes
from hu_b900_priority_source_diagnostics import unique
from hu_b703_rank29_highcards import MODEL, LINE, root_gate
from hu_b582_rank29_reach import cards
from hu_b467_river_source_gate import compact

BASE="89253cad9a72444df2e8a72bb2cfa2f6ea951477"
RUN=46611224369
AUDIT=46611224240
JOB=142516683066
ART=15469211938
DIGEST="5d6092b6f5e207563a7f4486c2ac98ecd9d2056b6bb118d54b9387a84840dcec"
FLOP="Ac4c2h"
PREFIX="data/solver_evidence/b1002_rank29_negative/"
REG="data/nl2_hu_multiboard_status_current.json"
def dump(p,o):
    p.write_text(json.dumps(o,sort_keys=True,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO
    assert os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    priority()
    return h
def prepare(out):
    parent=guard()
    assert not git("status","--porcelain")
    runs={}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
        runs[str(rid)]=r
    j=api("/actions/jobs/"+str(JOB))
    assert (j["run_id"],j["head_sha"],j["conclusion"])==(RUN,BASE,"success")
    steps={s["name"]:s["conclusion"] for s in j["steps"]}
    for step in ("Authenticate frozen cohort and exhaust historical dispatch leads before original","Build pinned driver","Solve unique root and matched partial lock then replay without driver","Run actions/upload-artifact@v4"):
        assert steps[step]=="success"
    a=api("/actions/artifacts/"+str(ART))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1001-R29-Ac4c2h",151551,"sha256:"+DIGEST,False)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert len(raw)==151551 and sha(raw)==DIGEST
    route_raw=subprocess.check_output(["node","tools/hu_b703_rank29_routes.cjs"])
    route=json.loads(route_raw)
    assert (route["model_id"],route["actor"],route["line"],route["spr"])==(MODEL,0,LINE,7.52)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        pn=unique(z,"proof.json"); pf=json.loads(z.read(pn))
        pre=z.read(unique(z,"b1001-preflight.json")); rec=json.loads(pre)
        assert sha(pre)==pf["historical_preflight_sha256"]
        assert (rec["head"],rec["flop"],rec["can_dispatch_native"],rec["global_history_clearance"])==(BASE,FLOP,True,False)
        assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
        assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
        assert pf["schema"]=="NL2_B1001_R29_NEXT_FROZEN_CANDIDATE_V1"
        assert (pf["rank"],pf["model_id"],pf["flop"],pf["actor"],pf["line"])==(29,MODEL,FLOP,0,LINE)
        assert pf["not_a_certification"] and pf["independent_same_two_physical_hands_gate_pending"]
        assert all(pf[k]==0 for k in ("positive_distinct_flops","gto_turn_subgames","actor_locked_turn_subgames","gto_half_pot_river_nodes","nl2_half_pot_river_nodes"))
        prefix=str(PurePosixPath(pn).parent)+"/"
        for name,h in pf["native_file_sha256"].items():
            assert sha(z.read(prefix+name))==h,(name,h)
        assert sha(route_raw)==pf["rendered_routes_sha256"]
        native_raw=z.read(prefix+"flop/result.json"); native=json.loads(native_raw)
        job_raw=z.read(prefix+"flop/job.json"); job=json.loads(job_raw)
        assert sha(native_raw)==pf["root_sha256"]
        assert sha(compact(job))==pf["root_job_sha256"]==rec["root_job_sha256"]==sha(root_bytes(rec["turns"]))
        assert cards(native["flop"])==cards(FLOP) and cards(job["flop"])==cards(FLOP)
        assert (native["pot"],native["stack"],job["pot"],job["stack"])==(250,9900,250,9900)
        assert 0<=native["info"]["gto_expl_pct"]<=.5 and not native["info"].get("lock_stats")
        assert not job.get("locks") and job.get("hero") is None
        assert len(rec["turns"])==len(set(rec["turns"]))==4
        assert rec["turns"]==[t["turn"] for t in pf["turns"]]
        rows=[]
        for t in pf["turns"]:
            _,legal,diag=root_gate(native,t["turn"],route)
            assert diag==t["root_gate"] and not legal
            assert t["negative_stage"]=="ROOT_TWO_SEAT_UI_INTERSECTION_ZERO"
            assert not t["gto_solved"] and not t["actor_locked"] and not t["checks"]
            rows.append(dict(turn=t["turn"],stage=t["negative_stage"],diagnostic=diag))
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    (root/"b1001-Ac4c2h.zip").write_bytes(raw)
    dump(root/"classification.json",dict(rank=29,flop=FLOP,root_sha256=pf["root_sha256"],root_job_sha256=pf["root_job_sha256"],root_gap_pct=native["info"]["gto_expl_pct"],classification="BLOCKED_NATIVE_ROOT_TWO_SEAT_UI_INTERSECTION_ZERO",turns=rows,source_archive_sha256=DIGEST,no_repeat_root=True,no_claim_about_untested_turns=True,native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",dict(runs=runs,job=j,artifact=a))
    files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())}
    dump(out/"prepared.json",dict(parent=parent,files=files,native_solves=0,cert_promotions=0))
    print(json.dumps(dict(rank=29,verified_negative_flops=1,fixed_turns=rows,root_gap_pct=native["info"]["gto_expl_pct"])))
def upload(out):
    parent=guard()
    p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==parent and p["native_solves"]==p["cert_promotions"]==0
    assert not git("diff","--name-only")
    entries=[]
    for path,h in p["files"].items():
        assert path.startswith(PREFIX)
        b=Path(path).read_bytes(); assert sha(b)==h
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(b).decode(),"encoding":"base64"})["sha"]
        assert actual==expected
        entries.append({"path":path,"mode":"100644","type":"blob","sha":actual})
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+parent)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B1002 archive independently verified B1001 rank29 native negative; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt,indent=2))
if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
