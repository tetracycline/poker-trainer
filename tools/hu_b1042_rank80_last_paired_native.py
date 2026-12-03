"""B1042: last paired stratum of the authenticated B1009 cohort; candidates only.
No registry updates. Any historical collision or incomplete dedup blocks native execution.
"""
import argparse, io, json, os, re, zipfile
from pathlib import Path
import hu_b671_rank80 as native
import hu_b899_rank29_cohort_native as history
from hu_b975_rank109_positive_ingress import orbit, archive_inventory
from hu_b976_rank109_native import old_records, literal_pattern
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as audit_priority
from hu_b568_caller_rivers import hand_cell

PARENT="76fb51dfa670d92d762bbfafc4b8f8c0334afeee"
COHORT_PARENT="78970d89db8eeae3ebde5df4d47f025b19b33301"
PREVIOUS_NATIVE="2e07a02142a45f7744bc29c4d48798d1206e239f"
PRIOR_CLASS="data/solver_evidence/b1011_rank80_negative/classification.json"
SECOND_CLASS="data/solver_evidence/b1041_rank80_negative/classification.json"
SCOPE="data/solver_evidence/b1041_rank80_negative/cohort_scope.json"
STATIC_COMMITS={
    PREVIOUS_NATIVE: ("tools/hu_b1010_rank80_frozen_native.py", ("SELECTED=", "POSITIVE="), 2),
    "e5c2f6af7b35f5820660c1c4bac9950db65e8f16": ("tools/hu_b1040_rank80_unpaired_native.py", ("SELECTED=", "POSITIVE="), 2),
    "5a41b4cf1c99640afb67f68d5fa15a662f063275": ("tools/hu_b1041_rank80_negative_archive.py", ("dump(root/\"cohort_scope.json\"",), 1),
}
RUN=46695857579
AUDIT=46695856927
ART=15513472739
DIGEST="0cf7888faa758976f553865988ae58d2717ad530976610bfed026e738dfba086"
FLOPS=("2c2d6c","2c2d6h")
SELECTED=["2c2d3c","2c2d5h","2c2d6c","2c2d6h","2c3c4c","2c3c4d","2c3c5c","2c3c5d"]
POSITIVE=["2c2d3c","2c2d5h","2c2d6c","2c2d6h","2c3c4c","2c3c5c"]
REG="data/nl2_hu_multiboard_status_current.json"
WORKER="tools/hu_b1042_rank80_last_paired_native.py"
FILES={WORKER,".github/workflows/nl2-hu-b1042-rank80-last-paired-native.yml","docs/NL2_HU_B1042_R80_LAST_PAIRED_FROZEN.md"}
def read(p): return json.loads(Path(p).read_bytes())
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,ensure_ascii=False,indent=2)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1", "Do not rerun previously attempted native jobs"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for path,blob in {
        REG:"d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0",
        PRIOR_CLASS:"ee57d585e1c569a0188796a6bb40f66161ffae36",
        SECOND_CLASS:"5863b8ed727898a1bd7d4524492e7831ccb8fe88",
        SCOPE:"1143fcf822e6e8bf47ea8def9f8b8701a1dc3d1f",
        "tools/hu_b1040_rank80_unpaired_native.py":"0d5c758c13e8f2036b49de3fcfb52a4fbb8dbab6",
        "tools/hu_b1010_rank80_frozen_native.py":"bc2f1b20980d24c1b7f3b6fd39a75932e0e5094a",
        ".github/workflows/nl2-hu-b1010-rank80-frozen-native.yml":"75a0afc2e0b819e13c0d83ee7c8bb5d49c59a893",
        "tools/hu_b671_rank80.py":"56de6ba8eb6a6891c29229cdeaeac7bf410d4fc9",
        "tools/hu_b671_rank80_routes.cjs":"8e21d8d28f3ba5107b733848d6a6776da2d43f62",
        "nl2_hu_model.js":"cf3682f6c04f8dae054010c8e4e192dbed31be56",
        "nl2.js":"15aee97e53a156fe073c96a120638a8a3679958f",
        "tools/hu_b1009_rank76_receipt_rank80_cohort.py":"ccd8e7f38227eaff075b1de15c50a9d59f7ad601",
    }.items(): assert git("hash-object",path)==blob,path
    r=read(REG)["records"][native.MODEL]
    assert (r["frequency_rank"],r["label"],r["solver_profile"])==(80,"APPROX","LMP_CO_BB")
    assert r["estimated_nl2_occurrence_opportunity_frac"]>=.002
    return h

def cohort(raw,flop):
    assert len(raw)==9307 and sha(raw)==DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        n,=[n for n in z.namelist() if n.endswith("rank80-static-cohort.json")]
        r=json.loads(z.read(n))
        m,=[n for n in z.namelist() if n.endswith("b1008-original.zip")]
        original=z.read(m)
        assert len(original)==4433 and sha(original)=="42cde736d38f7376093d12f407a0582dea525cf59863ee4b7c9b1053278dbf1c"
    assert r["schema"]=="NL2_B1009_R80_SOURCE_BLIND_STATIC_COHORT_V1"
    assert (r["rank"],r["model_id"],r["frequency_pct"])==(80,native.MODEL,.560271)
    assert r["native_solves"]==r["cert_promotions"]==0
    assert r["selected_before_hand_evaluation"]==SELECTED
    assert [x["flop"] for x in r["rows"]]==SELECTED
    assert [x["flop"] for x in r["rows"] if x["status"]=="STATIC_POSITIVE_ONLY"]==POSITIVE
    assert tuple(POSITIVE[:2])==("2c2d3c","2c2d5h")
    assert tuple(POSITIVE[2:4])==FLOPS
    assert len({orbit(f) for f in FLOPS})==2
    assert flop in FLOPS
    row,=[x for x in r["rows"] if x["flop"]==flop]
    assert row["status"]=="STATIC_POSITIVE_ONLY" and not row["can_dispatch_native"] and not row["certifiable"]
    w=row["witness"]; hero=w["hero_co"]; foe=w["villain_bb"]
    dead=native.cards(flop+hero+foe)
    assert len(dead)==7 and w["turn"] not in dead and w["river"] not in dead|{w["turn"]}
    assert min(w["assumed_weights"])>0
    route=r["route"]
    assert hand_cell(hero,flop)[0] in route["flop"]
    assert hand_cell(hero,flop+w["turn"])[0] in route["turn"]
    assert route["river"][hand_cell(hero,flop+w["turn"]+w["river"])[0]]==w["river_action"]
    # Freeze witness turn plus at most two more static-eligible turns in deck order.
    turns=[w["turn"]]
    for t in native.DECK:
        if t in dead or t in turns or hand_cell(hero,flop+t)[0] not in route["turn"]:continue
        if any(v not in dead|{t} and hand_cell(hero,flop+t+v)[0] in route["river"] for v in native.DECK):
            turns.append(t)
        if len(turns)==3:break
    return row,turns

def preflight(a,h):
    audit_priority()
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(COHORT_PARENT,BRANCH,"completed","success")
    meta=api("/actions/artifacts/"+str(ART))
    assert (meta["name"],meta["size_in_bytes"],meta["digest"],meta["expired"])==("B1009-rank76-receipt-rank80-static-cohort",9307,"sha256:"+DIGEST,False)
    assert (meta["workflow_run"]["id"],meta["workflow_run"]["head_sha"])==(RUN,COHORT_PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    row,turns=cohort(raw,a.flop)
    a.ingress.write_bytes(raw)
    inv=archive_inventory([dict(canonical_flop=orbit(a.flop))])
    legacy=old_records(a.flop)
    pat=literal_pattern(a.flop)
    names=git("log",PARENT,"--full-history","--format=","--name-only","--","data/solver_evidence").splitlines()
    paths=sorted({p for p in names if re.search(pat,p,re.I)})
    receipt=dict(head=h,flop=a.flop,turns=turns,static_row=row,source_artifact=ART,
                 source_sha256=DIGEST,archive_inventory=inv,legacy_original_scope=legacy,
                 historical_archive_paths=paths,can_dispatch_native=False)
    dump(a.receipt,receipt)
    assert not (inv["hits"] or inv["errors"] or legacy["matches"] or paths),"Historical collision or incomplete inventory"
    # Only the exact static SELECTED/POSITIVE declarations of the earlier
    # paired dispatch are non-native mentions. All other historical hits block.
    prior=read(PRIOR_CLASS)
    assert prior["rank"]==80 and prior["positive_distinct_flops"]==0
    assert [x["flop"] for x in prior["observations"]]==["2c2d3c","2c2d5h"]
    assert all(x["no_repeat_root"] and x["proof"]["eligible_exact_candidate_boards"]==0 for x in prior["observations"])
    assert "flop: [2c2d3c, 2c2d5h]" in Path(".github/workflows/nl2-hu-b1010-rank80-frozen-native.yml").read_text()
    assert git("merge-base","--is-ancestor",PREVIOUS_NATIVE,PARENT)==""
    post=git("log","--full-history","--no-renames","--format=%H","-i","-G",pat,COHORT_PARENT+".."+PARENT,"--","tools",".github/workflows").splitlines()
    receipt["post_cohort_literal_commits"]=post
    dump(a.receipt,receipt)
    assert set(post)<=set(STATIC_COMMITS),"Unadjudicated historical source lead"
    second=read(SECOND_CLASS); scope=read(SCOPE)
    assert second["rank"]==80 and second["positive_distinct_flops"]==0
    assert [o["flop"] for o in second["observations"]]==["2c3c4c","2c3c5c"]
    assert all(o["no_repeat_root"] and o["proof"]["eligible_exact_candidate_boards"]==0 for o in second["observations"])
    assert scope["archived_negative_flops"]==["2c2d3c","2c2d5h","2c3c4c","2c3c5c"]
    assert tuple(scope["deferred_static_positive_flops"])==FLOPS
    assert a.flop not in scope["archived_negative_flops"]
    adjudicated={}
    for c in post:
        path,prefixes,count=STATIC_COMMITS[c]
        allowed={"+"+line for line in Path(path).read_text().splitlines()
                 if line.strip().startswith(prefixes) and re.search(pat,line,re.I)}
        assert len(allowed)==count,(c,allowed)
        changed=git("show","--format=","--unified=0",c,"--","tools",".github/workflows").splitlines()
        matching=[line for line in changed if line.startswith(("+","-")) and re.search(pat,line,re.I)]
        assert len(matching)==count and set(matching)==allowed,(c,matching)
        adjudicated[c]=sorted(allowed)
    receipt["adjudicated_static_only_lines"]=adjudicated
    receipt["second_negative_classification_sha256"]=sha(Path(SECOND_CLASS).read_bytes())
    receipt["cohort_scope_sha256"]=sha(Path(SCOPE).read_bytes())
    receipt["prior_negative_classification_sha256"]=sha(Path(PRIOR_CLASS).read_bytes())
    receipt["global_history_clearance"]=False
    dump(a.receipt,receipt)
    history.PARENT=COHORT_PARENT
    dedup=history.historical_dispatch(a.flop)
    active=[]
    for status in ("queued","in_progress"):
        q=api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"]==len(q["workflow_runs"])
        active.extend(dict(id=w["id"],head=w["head_sha"],name=w["name"]) for w in q["workflow_runs"] if w["head_sha"]!=h)
    receipt.update(dedup=dedup,parallel_other_head=active)
    dump(a.receipt,receipt)
    assert not active,"Concurrent other-head candidate; block native"
    receipt.update(can_dispatch_native=True)
    dump(a.receipt,receipt)
    print(json.dumps(dict(flop=a.flop,turns=turns,archive_counts=inv["counts"],dedup=dedup,can_dispatch_native=True)))

def run(a):
    h=guard()
    if a.preflight:
        preflight(a,h)
        return
    rec=read(a.receipt)
    row,turns=cohort(a.ingress.read_bytes(),a.flop)
    assert (rec["head"],rec["flop"],rec["source_artifact"],rec["source_sha256"],rec["can_dispatch_native"])==(h,a.flop,ART,DIGEST,True)
    assert rec["turns"]==turns and rec["static_row"]==row and not rec["parallel_other_head"]
    assert not rec["dedup"]["history_matches"] and not rec["dedup"]["artifact_name_matches"]
    assert rec["prior_negative_classification_sha256"]==sha(Path(PRIOR_CLASS).read_bytes())
    assert not rec["global_history_clearance"]
    assert set(rec["post_cohort_literal_commits"])<=set(STATIC_COMMITS)
    assert rec["second_negative_classification_sha256"]==sha(Path(SECOND_CLASS).read_bytes())
    assert rec["cohort_scope_sha256"]==sha(Path(SCOPE).read_bytes())
    if a.driver:
        assert not a.output.exists(),"Do not repeat native work"
    else:
        assert a.output.is_dir()
    native.CASES={a.flop:turns}
    native.run(a)
    p=a.output/"proof.json"; proof=read(p)
    assert (proof["rank"],proof["model_id"],proof["flop"],proof["line"])==(80,native.MODEL,a.flop,native.LINE)
    assert [t["turn"] for t in proof["turns"]]==turns[:len(proof["turns"])]
    raw_files={str(x.relative_to(a.output)):sha(x.read_bytes()) for x in sorted(a.output.rglob("*.json")) if x.name in ("job.json","result.json")}
    assert "flop/job.json" in raw_files and "flop/result.json" in raw_files
    proof.update(schema="NL2_B1042_R80_LAST_PAIRED_NATIVE_CANDIDATE_V1",source_artifact=ART,source_sha256=DIGEST,
                 historical_preflight_sha256=sha(a.receipt.read_bytes()),raw_source_sha256=raw_files,
                 eligible_exact_candidate_boards=sum(len(t["checks"]) for t in proof["turns"]),
                 independent_same_two_physical_hands_gate_pending=True,not_a_certification=True)
    dump(p,proof)
    print(json.dumps(dict(rank=80,flop=a.flop,candidate_boards=proof["eligible_exact_candidate_boards"],cert_promotions=0)))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("solver","output","receipt","ingress"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--flop",choices=FLOPS,required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
