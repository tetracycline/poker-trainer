#!/usr/bin/env python3
"""B970: independent read-only replay and archive of B969 native negatives.
No driver invocation, no new root/subgame solves, no ref update."""
import base64, collections, hashlib, io, json, os, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
import hu_b711_bb_lead_rivers as n
from hu_sequential_cfr_reach import accepted
BASE="0c579b75b0e55be75c7832e8abf5700e413fbe47"  # native producer, immutable
PARENT="595324f8ceb9519dd835417ec56fa01c5c3bb494"  # failed replay, not native producer
RUN=46314431613
AUDIT=46314431549
PREFIX=Path("data/solver_evidence/b970_b969_archive")
# Artifact, archive digest, frozen job digest, original source, raw
# b33/c and b50/c local-action counts (not full-line reach).
TARGETS={
 ("7h6h2c","Ac"):(15331615539,"b62d9039945e5d17fbef69400b56952c89bf82d9d8a15802c8f7cde1abd0b33a","042338dede1ef3a7a513e7f267081bdffa2eb2209a790fd93aaa730897297b2b",(103,197,0,149)),
 ("7h6h2c","Ad"):(15331421031,"4bf490ca86d2170176f509edf7fc5f5bdfa91b8132c45b845636686b5bf0dad2","418b2b6af4630bc23152ee3cdf7c9c30d6d4e1404ac09c19c3febee6210781cf",(138,189,0,109)),
 ("8h7h3c","Ac"):(15330953855,"e2e4b14819a1fea1e6a25b17b6e20eafd4d9c88af6915dcfaafb76a72543b152","8c38361b3a40795a1939edea86f6e31e1e5db9b80ad80fbf64a3a30a45f5b62f",(69,214,0,170)),
 ("8h7h3c","Ad"):(15331082983,"4f3dc90a80be8b16b213c7950c296edf3cb0c5a777b0ba45b1e7573f4051a630","e61780912ba88ff90259c0e89cb0654dc068bc6ccec38d662b941a636e99361e",(148,202,0,140)),
}
ROOTS={
 "7h6h2c":("NL2_B844_CO_BB_7H6H2C.zip","790ef957e607ee6b5e78a770a58a1d98b4b15e5ce7d9a7acd918565be601b129","15b4a2606e359d7ba0321741109026263ccb626b"),
 "8h7h3c":("NL2_B844_CO_BB_8H7H3C.zip","026c6b4de189a1c29c56d3edc8a51bd6121850c8c62991af4cb41a55b33aeb34","9b558de3d20ec9840129a8f4a8a782ae95ca9726"),
}
def dump(p,obj):
    p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"]; p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def source_runs():
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    jobs=api("/actions/runs/"+str(RUN)+"/jobs?per_page=100")["jobs"]
    assert len(jobs)==5 and all(j["conclusion"]=="success" for j in jobs)
    assert {j["name"] for j in jobs}=={"full-audit"}|{f"solve ({f}, {t})" for f,t in TARGETS}
    return runs,jobs
def review(f,t,raw,jhash,expected_counts,cov):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and set(z.namelist())=={"b969-source/gto/job.json","b969-source/gto/result.json","b969-source/proof.json","b969-preflight.json"}
        proof=json.loads(z.read("b969-source/proof.json"))
        rec=json.loads(z.read("b969-preflight.json")); assert rec==proof["receipt"]
        jb=z.read("b969-source/gto/job.json"); rb=z.read("b969-source/gto/result.json")
    assert (rec["head"],rec["flop"],rec["turn"],rec["coverage"],rec["original_root_reused"])==(BASE,f,t,cov,True)
    assert sha(jb)==jhash==proof["gto_job_sha256"]==rec["job_sha256"] and sha(rb)==proof["gto_result_sha256"]
    job=json.loads(jb); sub=json.loads(rb)
    assert (job["flop"],job["turn"],job["pot"],job["stack"],job["line0"])==(f,t,1100,9475,["x","b50","c","/"])
    assert not job.get("locks") and job.get("hero") is None
    assert (sub["flop"],sub["pot"],sub["stack"])==(f,1100,9475)
    assert 0<=sub["info"]["gto_expl_pct"]<=.5 and sub["info"]["gto_expl_pct"]==proof["gto_gap_pct"] and not sub["info"].get("lock_stats")
    # B969 used the original B844 native archive, not the later plan ZIP.
    archive,expected_digest,manifest_blob=ROOTS[f]
    evidence=Path("data/solver_evidence")
    manifest_path=evidence/"b964_b963_archive"/(f+".json")
    assert git("hash-object",str(manifest_path))==manifest_blob
    manifest=json.loads(manifest_path.read_bytes()); deny=manifest["original_native_denylist"]
    assert (deny["archive"],deny["archive_sha256"],manifest["source_archive_sha256"])==(archive,expected_digest,expected_digest)
    original_run=api("/actions/runs/"+str(deny["original_source_run"]))
    assert (original_run["head_sha"],original_run["head_branch"],original_run["status"],original_run["conclusion"])==("3adcd4ccbf81e2f7946f7ddbb9ea88436ecd2a4f",BRANCH,"completed","success")
    root_bytes=(evidence/archive).read_bytes()
    assert sha(root_bytes)==rec["root_archive_sha256"]==expected_digest
    with zipfile.ZipFile(io.BytesIO(root_bytes)) as z:
        assert z.testzip() is None
        rp=json.loads(z.read("proof.json")); rr=z.read("flop/result.json")
        assert sha(rr)==rp["root_source_sha256"]==rec["root_sha256"]
        assert sha(z.read("flop/job.json"))==rp["root_job_sha256"]==rec["root_job_sha256"]
        assert all(sha(z.read(k))==v for k,v in rp["native_file_sha256"].items())
        assert {k:sha(z.read(k)) for k in z.namelist() if k.endswith("/job.json")}==deny["native_job_sha256"]
        routes_raw=z.read("rendered-routes.json")
    root=json.loads(rr)
    assert (rp["flop"],rp["spot"],rp["actor"],rp["flop_line"])==(f,"CO_BB",0,"x b50 c")
    assert (root["flop"],root["pot"],root["stack"])==(f,550,9750)
    assert 0<=root["info"]["gto_expl_pct"]<=.5 and not root["info"].get("lock_stats")
    assert routes_raw==subprocess.check_output(["node","tools/hu_b711_bb_lead_routes.cjs"])
    routes=json.loads(routes_raw)
    picks={k:v["preregistered_extract_rivers"] for k,v in proof["root_gate"]["by_rank"].items()}
    assert set(picks)=={"92","93","94"}
    # Independently reconstruct the full path using the raw original flop and
    # native turn/river output, not the producer's declared ZERO count.
    replay=n.decisions(root,sub,t,picks,routes)
    assert replay==proof["gto"]
    assert {k:len(v) for k,v in replay.items()}=={"92":12,"93":12,"94":0}
    for rows in replay.values():
        for x in rows.values():
            r=x["reach"]
            assert r["acting_seat"]==0 and r["status"]=="ZERO_JOINT_REACH" and r["strict_legal_combos"]==r["compatible_hole_card_pairs"]==r["compatible_opponent_combos"]==0
            assert not x["displayed_hands"] and not any(base64.b64decode(r["compatible_action_mask_b64"],validate=True)) and r["b50"] is None
    turn_nodes={x["line"]:x for x in sub["nodes"] if len(x["board"])==8}
    counts=tuple(len(accepted(turn_nodes[line],sub["hands"],act)) for line,act in
      [("x b50 c/","b33"),("x b50 c/b33","c"),("x b50 c/","b50"),("x b50 c/b50","c")])
    assert counts==expected_counts
    assert proof["negative_stage"]=="ZERO_GTO_RENDERED_ACTION_WITNESSES" and proof["not_a_certification"]
    assert proof["native_flop_solves"]==proof["actor_locked_turn_subgames"]==proof["formal_cert_promotions"]==proof["formal_lock_additions"]==proof["formal_nonpolarized_additions"]==0
    assert proof["gto_turn_subgames"]==1 and all(not v for v in proof["common_by_rank"].values())
    assert proof["positive_distinct_flops_by_rank"]=={"92":0,"93":0,"94":0}
    return dict(flop=f,turn=t,job_sha256=jhash,result_sha256=sha(rb),root_sha256=sha(rr),root_archive=archive,root_archive_sha256=expected_digest,root_manifest_git_blob_sha=manifest_blob,gap_pct=proof["gto_gap_pct"],river_rows={k:len(v) for k,v in replay.items()},rank92_turn_b33_local=counts[0],rank92_ip_call_local=counts[1],rank93_turn_b50_local=counts[2],rank93_ip_call_local=counts[3],rank94_not_extracted=True,full_line_positive_rows=0,classification="BLOCKED_ZERO_JOINT_GTO_REACH",native_reruns=0)
def prepare(out):
    h=guard(); cov=coverage(); assert not git("status","--porcelain")
    runs,jobs=source_runs()
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for (f,t),(aid,digest,jhash,counts) in TARGETS.items():
        meta=api("/actions/artifacts/"+str(aid)); w=meta["workflow_run"]
        name=f"B969-R92-{f}-{t}"
        assert (meta["name"],meta["digest"],meta["expired"])==(name,"sha256:"+digest,False)
        assert (w["id"],w["head_sha"],w["head_branch"])==(RUN,BASE,BRANCH)
        raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
        assert sha(raw)==digest and len(raw)==meta["size_in_bytes"]
        row=review(f,t,raw,jhash,counts,cov);row.update(artifact=meta,archive_sha256=digest)
        rows.append(row);(PREFIX/(name+".zip")).write_bytes(raw)
    assert sum(x["river_rows"]["92"] for x in rows)==48 and sum(x["river_rows"]["93"] for x in rows)==48
    receipt=dict(parent=h,source_head=BASE,coverage=cov,rows=rows,runs=runs,jobs=jobs,distinct_flops=2,verified_gto_subgames=4,rank92_negative_rows=48,rank93_negative_rows=48,rank94_extracted_rows=0,native_reruns=0,formal_cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,scope="Exact B969 frozen jobs only. Rank94 has no extracted target river; not a negative reach test. Rank92 local turn action counts do not prove joint reach; no repeated high-turn search without distinct evidence.")
    dump(PREFIX/"receipts.json",receipt)
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},verified_gto_subgames=4,rank92_negative_rows=48,rank93_negative_rows=48,rank94_extracted_rows=0,native_reruns=0,formal_cert_promotions=0))
    print(json.dumps({k:v for k,v in receipt.items() if k not in ("runs","jobs","rows")}))
    assert coverage()==cov
def upload(out):
    h=guard(); p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==5 and p["native_reruns"]==p["formal_cert_promotions"]==0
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
    c=api("/git/commits",dict(message="B971 archive independently replayed B969 zero-joint-reach native sources; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    result=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",result);print(json.dumps(result))
if __name__=="__main__":
    {"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
