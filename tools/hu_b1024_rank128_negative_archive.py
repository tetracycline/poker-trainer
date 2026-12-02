"""B1024: authenticate and independently replay B1023 original source bytes, without solving or moving ref."""
import base64, hashlib, io, json, os, sys, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as priority
from hu_b1006_rank75_negative_archive import valid, unique, dump
import hu_b1023_rank128_native as wrapper

BASE="94ccca1c642149779a9f74a643270ff5f29c4533"
SOLVER_PIN="abe310c3aad02dd4a7c77fb2831801fd490cf51b"
RUN=46827942951
AUDIT=46827942760
REG="data/nl2_hu_multiboard_status_current.json"
PREFIX="data/solver_evidence/b1024_rank128_negative/"
PINS={
 "Kc4d2h":(143277584488,15578693020,572499,"389737092d50395eb0171e403491eae8d0cfed06c5d09d6326fe8b98d16d80cc"),
 "Kc3h2c":(143277584842,15579013833,644299,"3f8e3132ef40653e4e88d3e649458ea577b902a283fa667b88b5c007ee8767b2"),
}
FILES={"tools/hu_b1024_rank128_negative_archive.py",
       ".github/workflows/nl2-hu-b1024-rank128-negative-archive.yml",
       "docs/NL2_HU_B1024_R128_COHORT_ARCHIVE.md"}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert set(git("diff","--name-only",BASE,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","tools/hu_b1023_rank128_native.py")=="3b08a68a86b83d0d587e5bab7d2047e763fda57e"
    assert git("hash-object","tools/hu_b1020_rank128_new_root_cohort.py")=="4ff17b3ce671d6796dff6a2be356566ca0395015"
    priority()
    return h

def files_at(dest):
    return {str(p.relative_to(dest)):sha(p.read_bytes()) for p in sorted(dest.rglob("*")) if p.is_file() and p!=dest/"proof.json"}

def prepare(out,solver):
    parent=guard()
    assert solver==Path("pinned-solver").resolve()
    assert git("-C",str(solver),"rev-parse","HEAD")==SOLVER_PIN
    assert not git("-C",str(solver),"status","--porcelain")
    assert not git("status","--porcelain","--untracked-files=no")
    assert set(git("status","--porcelain","--untracked-files=normal").splitlines()) <= {"?? pinned-solver/"}
    receipts={"runs":{},"jobs":[],"artifacts":[]}
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(BASE,BRANCH,"completed","success",1)
        receipts["runs"][str(rid)]=r
    ar=api("/actions/runs/"+str(RUN)+"/artifacts?per_page=100")
    assert ar["total_count"]==len(ar["artifacts"])==2
    assert {a["id"] for a in ar["artifacts"]}=={p[1] for p in PINS.values()}
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")
    assert jobs["total_count"]==len(jobs["jobs"])==2
    root=Path(PREFIX);root.mkdir(parents=True,exist_ok=False)
    out.mkdir(parents=True,exist_ok=False)
    observations=[]
    cohort_report=None
    for flop,(jid,aid,size,digest) in PINS.items():
        j,=[j for j in jobs["jobs"] if j["id"]==jid]
        assert (j["name"],j["head_sha"],j["conclusion"])==("solve ("+flop+")",BASE,"success")
        steps={s["name"]:s["conclusion"] for s in j["steps"]}
        for step in ("Authenticate frozen cohort and clear historical dispatches","Build pinned Rust driver","Solve one new original and replay exact sources without driver","Run actions/upload-artifact@v4"):
            assert steps[step]=="success"
        receipts["jobs"].append(j)
        a=api("/actions/artifacts/"+str(aid))
        assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"])==("B1023-R128-"+flop,size,"sha256:"+digest,False)
        assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,BASE)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert len(raw)==size and sha(raw)==digest
        receipts["artifacts"].append(a)
        (root/(flop+"-source.zip")).write_bytes(raw)
        with TemporaryDirectory() as tmp, zipfile.ZipFile(io.BytesIO(raw)) as z:
            valid(z)
            pn=unique(z,"proof.json");before=z.read(pn);pf=json.loads(before)
            pre=z.read(unique(z,"preflight.json"));rec=json.loads(pre)
            ingress=z.read(unique(z,"b1020-original.zip"))
            assert sha(pre)==pf["preflight_sha256"]
            assert sha(ingress)==wrapper.DIGEST==pf["source_sha256"]
            report,row,turns=wrapper.cohort(ingress,flop)
            if cohort_report is None:cohort_report=report
            else:assert cohort_report==report
            assert (rec["head"],rec["flop"],rec["can_dispatch_native"])==(BASE,flop,True)
            assert rec["static_row"]==row and rec["turns"]==turns
            assert not (rec["archive_inventory"]["hits"] or rec["archive_inventory"]["errors"] or rec["legacy_original_scope"]["matches"] or rec["historical_archive_paths"] or rec["parallel_other_head"])
            assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
            assert (pf["schema"],pf["spot"],pf["actor"],pf["flop"])==("NL2_B1023_R128_NATIVE_CANDIDATE_V1","SB_BB",1,flop)
            assert pf["source_artifact"]==wrapper.ART and pf["not_a_certification"] and pf["native_flop_solves"]==1
            assert pf["positive_distinct_flops_by_rank"]=={"128":0}
            assert all(pf[k]==0 for k in ("cert_promotions","formal_lock_additions","formal_nonpolarized_additions"))
            assert [t["turn"] for t in pf["turns"]]==turns
            for t in pf["turns"]:
                assert t["negative_stage"] in ("ZERO_ROOT_JOINT_UI_RIVERS","ZERO_GTO_DISPLAYED_PAIR","ZERO_COMMON_PHYSICAL_PAIR")
                assert all(c["common_displayed_pair_count"]==0 and c["physical_bb_sb_witness"] is None for rows in t["common"].values() for c in rows.values())
            prefix=pn[:-len("proof.json")]
            dest=Path(tmp)/"source";dest.mkdir()
            for name in z.namelist():
                if not name.startswith(prefix) or name.endswith("/"):continue
                rel=name[len(prefix):]
                if not rel:continue
                f=dest/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
            files=files_at(dest)
            assert files==pf["native_file_sha256"] and "flop/job.json" in files and "flop/result.json" in files
            game=json.loads((dest/"flop/result.json").read_bytes())
            assert (game["flop"],game["pot"],game["stack"])==(flop,600,9700)
            assert 0<=game["info"]["gto_expl_pct"]<=.5 and not game["info"].get("lock_stats")
            assert game["info"]["gto_expl_pct"]==pf["root_gap_pct"]
            prepath=Path(tmp)/"preflight.json";prepath.write_bytes(pre)
            inpath=Path(tmp)/"b1020-original.zip";inpath.write_bytes(ingress)
            # Only replace B1023's dispatch-head guard after authenticating the original
            # job, SHA, receipt, code and current branch independently. Driver is None.
            original_guard=wrapper.guard
            try:
                wrapper.guard=lambda:BASE
                wrapper.main(SimpleNamespace(solver=solver,output=dest,flop=flop,driver=None,receipt=prepath,ingress=inpath,preflight=False))
            finally:wrapper.guard=original_guard
            assert (dest/"proof.json").read_bytes()==before
            assert files_at(dest)==files
            assert prepath.read_bytes()==pre and inpath.read_bytes()==ingress
            observations.append(dict(flop=flop,source_sha256=digest,root_gap_pct=game["info"]["gto_expl_pct"],proof=pf,classification="BLOCKED_NO_CERT_ELIGIBLE_PAIR_ON_TESTED_BOUNDARIES",negative_stages=[t["negative_stage"] for t in pf["turns"]],no_repeat_root=True,no_claim_about_untested_turns=True))
    # Close only the frozen four-flop cohort; do not infer global impossibility.
    reg=json.loads(Path(REG).read_bytes())["records"]
    pr=json.loads(Path("data/nl2_hu_b1000_233_approx_frequency_priority.json").read_bytes())
    ranks=[128,136,139,141,142,148,152,154,157]
    rows=[r for r in pr["rows"] if r["rank"] in ranks]
    assert [r["rank"] for r in rows]==ranks and all(r["passes_min_0_2_pct_frequency"] for r in rows)
    assert all(reg[r["model_id"]]["label"]=="APPROX" for r in rows)
    assert cohort_report is not None
    prior_docs={
        "docs/NL2_HU_B865_RANK136_ORIGINALS.md":"59f4a9b2056dddcaf6b4aff4ddebef07ebc3d823",
        "docs/NL2_HU_B951_B950_ARCHIVE_ISO_INGRESS.md":"e1f114918129ef4423a2d687e9a07982a0af25f3",
        "docs/NL2_HU_B982_B981_R139_ARCHIVE.md":"15b8fe017f0dac6b9c0accc1ee4f8a2d367647b1",
        "docs/NL2_HU_B991_R142_B990_RECEIPT_AND_TRIAGE.md":"0b3763b94aee225b446fa1955b0eb8ca2232b2ed",
        "docs/NL2_HU_B962_B961_PRICE_BOUNDARIES.md":"596869440c64abd07a6d9b0186b53535a28c4711",
        "docs/NL2_HU_B954_RANK154_ORIGINAL_BOUNDARY.md":"8d7736add46c6156830aaa92e9eddb20c95ce739",
        "docs/NL2_HU_B992_UTG_NEW_INGRESS.md":"b085c64ed3e79bece07b7e4a2eb3b106e8764b97",
        "data/solver_evidence/b1022_rank128_negative/classification.json":"6d9498881a69b733cde9c4944e4bb5b08d096822",
    }
    for path,blob in prior_docs.items():
        assert git("hash-object",path)==blob
    previous=json.loads(Path("data/solver_evidence/b1022_rank128_negative/classification.json").read_bytes())
    assert previous["positive_distinct_flops_by_rank"]=={"128":0}
    previous_flops={o["flop"] for o in previous["observations"]}
    assert previous_flops=={"Qc4d2h","Qc3h2c"} and previous_flops.isdisjoint(PINS)
    assert previous_flops|set(PINS)=={r["flop"] for r in cohort_report["rows"]}
    dump(root/"next-frequency-source-triage.json",dict(rows=rows,prior_doc_blobs=prior_docs,
        completed_frozen_cohort=sorted(previous_flops|set(PINS)),frozen_cohort_untested_flops=[],
        rank136_exclude=["Ac7h3d/Ts","Ah7d4c/Js","As6c3h/Td","Ah7d4c/3s"],
        prior_scope={"136":"B865/B951 scoped negatives; one existing exact board",
        "139":"B981/B982 zero terminal check pairs; no rerun",
        "141":"B982 earlier zero class upper bounds; no rerun",
        "142":"B991 unresolved original probe-parent identity; park repeated static history scans",
        "148":"B962 geometry mismatch; no silent price changes",
        "152":"B962 geometry mismatch; no silent price changes",
        "154":"B954/B955 archived no qualifying original roots per B992; do not repeat index",
        "157":"B992/B993 and B896 prior work must be reviewed before any new dispatch"},
        next_scope_to_review=[157],scope="Scoped historical handoff only; any higher-frequency new authenticated exact positive source takes precedence; no global exhaustion claim; native dedup required",native_dispatch_allowed=False))
    dump(root/"classification.json",dict(ranks=[128],observations=observations,positive_distinct_flops_by_rank={"128":0},native_solves_this_batch=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))
    dump(root/"receipts.json",receipts)
    dump(out/"prepared.json",dict(parent=parent,files={str(p):sha(p.read_bytes()) for p in sorted(root.iterdir())},native_solves=0,cert_promotions=0))
    print(json.dumps({"ranks":[128],"verified_negative_flops":2,"positive_distinct_flops":0,"root_gaps":[o["root_gap_pct"] for o in observations],"negative_stages":[o["negative_stages"] for o in observations],"next_frequency_ranks":ranks[1:]}))

def upload(out):
    parent=guard()
    p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==parent and p["native_solves"]==p["cert_promotions"]==0
    assert not git("diff","--name-only")
    entries=[]
    for path,h in p["files"].items():
        assert path.startswith(PREFIX)
        b=Path(path).read_bytes();assert sha(b)==h
        expect=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(b).decode(),"encoding":"base64"})["sha"]
        assert expect==actual
        entries.append({"path":path,"mode":"100644","type":"blob","sha":actual})
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+parent)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B1024 archive independently replayed B1023 rank128 native negatives; no CERT promotion","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt);print(json.dumps(receipt))

if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=="upload":upload(Path(sys.argv[2]).resolve())
    else:raise ValueError("invalid mode")
