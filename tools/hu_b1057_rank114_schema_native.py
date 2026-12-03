"""B1057: fix B1056 result schema validation before first native Tc3h2c only.
No repeat of completed original roots; Jc4d2h remains interrupted, not a negative.
"""
import argparse, io, json, os, re, zipfile
from pathlib import Path
import hu_b1054_rank114_remaining_native as base
import hu_b1055_lmp_saved_root_ingress as recovery
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b975_rank109_positive_ingress import orbit

B1055="911c3f2c7097640dd765dfdc2a364bb589d885d7"
PARENT="4bfae13caf5a43e8bebca457c0456f62c94df971"
FAILED=15766609134
FAILED_DIGEST="fe36982a7ed926a8a8266e5480b624683ec5e1511bc5f3b97b27ad88db20f00f"
DRIVER_BLOB="815164ee87681002362bb02135e20042393b279e"
FLOP="Tc3h2c"
FILES={"tools/hu_b1057_rank114_schema_native.py",".github/workflows/nl2-hu-b1057-rank114-schema-native.yml","docs/NL2_HU_B1057_R114_SCHEMA_NATIVE.md"}
OLD=15755653292
OLD_DIGEST="6bb3d087e89d4fbe11403d56d43920f9ddd80f2f9c08a672a2ed7b71a0562fcc"
COL=14897114584
COL_DIGEST="e67bf9ca0b717bb175cfa32dd32cec75ef2398a718bc5287a3f83cac66e6b118"
COL_HEAD="4d62d03453a4316ec3377c67d7b07f78e5c0311f"
B1053=base.BASE
B1054=recovery.B1054
# Exact known changed lines; only previously authenticated static declarations,
# the preflight-only B1054 dispatch and the read-only B1055 inspection.
KNOWN={
B1053:{"tools/hu_b1053_rank114_frozen_native.py":("a3e4ca1a0e532c1db777dc1259fe2ffcfc20aa2c",[
'+    assert tuple(r["flop"] for r in good)==(*FLOPS,"Jc4d2h","Tc3h2c")'])},
B1054:{
"tools/hu_b1054_rank114_remaining_native.py":("76c47aa18c4344e15047b4dea5d17ac63dc158d6",[
'+FLOPS=("Jc4d2h","Tc3h2c")',
"""+        assert hits==['+    assert tuple(r["flop"] for r in good)==(*FLOPS,"Jc4d2h","Tc3h2c")'],hits"""]),
".github/workflows/nl2-hu-b1054-rank114-remaining-native.yml":("9fe3e4c444dafd19063443071b8f167c38e4d633",[
'+        flop: [Jc4d2h, Tc3h2c]']),
"tools/hu_b1054_rank114_archive.py":("c28f7e735bfe1eddda47dc2fb14c95437545fffb",[
'+    dump(root/"classification.json",dict(rank=114,observations=observations,positive_distinct_flops=1,remaining_frozen_candidates=["Jc4d2h","Tc3h2c"],no_claim_global_exhaustion=True,native_solves_this_archive=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))'])},
B1055:{"tools/hu_b1055_lmp_saved_root_ingress.py":("fadd8f1172ceb5778b50b40676724a8a8309a9e5",[
'+ "Tc3h2c":(15755653292,144469586269,8919662,"6bb3d087e89d4fbe11403d56d43920f9ddd80f2f9c08a672a2ed7b71a0562fcc","failure")}',
'+COHORT=["2c2d8h","2c2dJh","Jc4d2h","Tc3h2c"]',
'+                    same_suit_orbit=f.lower() in variants("Tc3h2c")))'])}}
KNOWN[PARENT]={"tools/hu_b1056_rank114_collision_native.py":["5b640a314cabbf3d51620ab06d428107d5f052b6",["+\"\"\"B1056: authenticate the B776 cross-street collision, then first native Tc3h2c only.","+FLOP=\"Tc3h2c\"","+'+    assert tuple(r[\"flop\"] for r in good)==(*FLOPS,\"Jc4d2h\",\"Tc3h2c\")'])},","+'+FLOPS=(\"Jc4d2h\",\"Tc3h2c\")',","+\"\"\"+        assert hits==['+    assert tuple(r[\"flop\"] for r in good)==(*FLOPS,\"Jc4d2h\",\"Tc3h2c\")'],hits\"\"\"]),","+'+        flop: [Jc4d2h, Tc3h2c]']),","+'+    dump(root/\"classification.json\",dict(rank=114,observations=observations,positive_distinct_flops=1,remaining_frozen_candidates=[\"Jc4d2h\",\"Tc3h2c\"],no_claim_global_exhaustion=True,native_solves_this_archive=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,CERT=159,APPROX=233,modeled_coverage_pct=84.833533))'])},","+'+ \"Tc3h2c\":(15755653292,144469586269,8919662,\"6bb3d087e89d4fbe11403d56d43920f9ddd80f2f9c08a672a2ed7b71a0562fcc\",\"failure\")}',","+'+COHORT=[\"2c2d8h\",\"2c2dJh\",\"Jc4d2h\",\"Tc3h2c\"]',","+'+                    same_suit_orbit=f.lower() in variants(\"Tc3h2c\")))'])}}","+    assert (j[\"run_id\"],j[\"head_sha\"],j[\"name\"],j[\"conclusion\"])==(47166964842,B1054,\"solve (Tc3h2c)\",\"failure\")"]],".github/workflows/nl2-hu-b1056-rank114-collision-native.yml":["37adad107476e2dc40d4f3b19224850aaeb898f3",["+        flop: [Tc3h2c]"]]}

def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"]=="1"
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for f,b in {**base.PINS,"tools/hu_b1054_rank114_remaining_native.py":"76c47aa18c4344e15047b4dea5d17ac63dc158d6","tools/hu_b1055_lmp_saved_root_ingress.py":"fadd8f1172ceb5778b50b40676724a8a8309a9e5"}.items():
        assert git("hash-object",f)==b,f
    return h

def prior_block():
    for rid in (47178262802,47178262693):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(B1055,BRANCH,"completed","success",1)
    j=api("/actions/jobs/144469586269")
    assert (j["run_id"],j["head_sha"],j["name"],j["conclusion"])==(47166964842,B1054,"solve (Tc3h2c)","failure")
    s={x["name"]:x["conclusion"] for x in j["steps"]}
    assert s["Authenticate B1052 and original ranges; clear historical dispatches"]=="failure"
    assert s["Compile pinned native driver"]==s["Solve one new original and replay saved sources without driver"]=="skipped"
    a=recovery.incomplete(FLOP)
    assert a["source_sha256"]==OLD_DIGEST and not a["inspection"]["roots"]
    assert not any(n.startswith("native/") or "/native/" in n for n in a["inspection"]["members"])
    assert a["preflight"]["blocked_reason"]=="AssertionError: ('historical artifact lead: do not solve', [{'id': 14897114584, 'name': 'B776-R150-TdTc3d-2c'}])"
    return a

def failed_preflight():
    for rid,outcome in ((47189623491,"failure"),(47189623229,"success")):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"])==(PARENT,BRANCH,"completed",outcome,1)
    j=api("/actions/jobs/144551174978")
    assert (j["run_id"],j["head_sha"],j["name"],j["conclusion"])==(47189623491,PARENT,"solve (Tc3h2c)","failure")
    s={x["name"]:x["conclusion"] for x in j["steps"]}
    assert s["Authenticate B1052 and original ranges; clear historical dispatches"]=="failure"
    assert s["Compile pinned native driver"]==s["Solve one new original and replay saved sources without driver"]=="skipped"
    a=api("/actions/artifacts/"+str(FAILED))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"],a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==("B1056-R114-Tc3h2c",8919597,"sha256:"+FAILED_DIGEST,False,47189623491,PARENT)
    raw=api("/actions/artifacts/"+str(FAILED)+"/zip",raw=True)
    assert len(raw)==8919597 and sha(raw)==FAILED_DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        recovery.valid(z)
        names=z.namelist()
        assert not any(n.startswith("native/") or "/native/" in n for n in names)
        rec=json.loads(z.read(unique(z,"preflight.json")))
        assert (rec["head"],rec["flop"],rec["can_dispatch_native"])==(PARENT,FLOP,False)
        assert rec["blocked_reason"].startswith("AssertionError:")
    return dict(id=FAILED,sha256=FAILED_DIGEST,classification="PREFLIGHT_ONLY_NO_NATIVE")

def unique(z,s):
    ns=[n for n in z.namelist() if n==s or n.endswith("/"+s)]
    assert len(ns)==1,(s,ns)
    return ns[0]

def collision():
    a=api("/actions/artifacts/"+str(COL))
    assert (a["name"],a["size_in_bytes"],a["digest"],a["expired"],a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==("B776-R150-TdTc3d-2c",2386880,"sha256:"+COL_DIGEST,False,45344964385,COL_HEAD)
    assert git("rev-parse",COL_HEAD+":tools/hu_b776_rank150_checked_broadway.py")=="d98b615c2e72b6531036b8e2419ccc522cbf94cf"
    raw=api("/actions/artifacts/"+str(COL)+"/zip",raw=True)
    assert len(raw)==2386880 and sha(raw)==COL_DIGEST
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        recovery.valid(z)
        p=json.loads(z.read(unique(z,"proof.json")))
        assert (p["schema"],p["rank"],p["flop"],p["turn"])==("NL2_B776_EXACT_GTO_TURN_MISSING_EXP_IP_V1",150,"TdTc3d","2c")
        assert p["source_worker_blob"]=="d98b615c2e72b6531036b8e2419ccc522cbf94cf"
        assert orbit(p["flop"])!=orbit(FLOP)
        checked=[]
        for stem,turn in (("flop",None),("2c-gto","2c"),("2c-exp_ip","2c")):
            for typ in ("job","result"):
                name=stem+"/"+typ+".json"; b=z.read(unique(z,name));d=json.loads(b)
                assert sha(b)==p["native_file_sha256"][name]
                assert d["flop"]=="TdTc3d" and orbit(d["flop"])!=orbit(FLOP)
                # Pinned pfdriver Job has turn; Result does not. Authenticate
                # the actual dealt cards and paired job instead of an absent key.
                if typ=="job":
                    assert d.get("turn")==turn
                    job=d
                    observed_turn=turn
                else:
                    assert (d["pot"],d["stack"])==(job["pot"],job["stack"])
                    assert "turn" not in d
                    expected_len=6 if turn is None else 8
                    nodes=d["nodes"]
                    assert nodes and len(nodes[0]["board"])==expected_len
                    for node in nodes:
                        board=node["board"]
                        cards=[board[i:i+2] for i in range(0,len(board),2)]
                        assert len(board) in (6,8,10) and len(board)>=expected_len and len(cards)==len(set(cards))
                        assert set(cards[:3])=={"Td","Tc","3d"}
                        if turn is not None:assert cards[3]==turn
                    observed_turn=nodes[0]["board"][6:8] or None
                    assert observed_turn==turn
                checked.append(dict(member=name,sha256=sha(b),flop=d["flop"],turn=observed_turn))
        assert p["source"]["root_sha256"]==next(x["sha256"] for x in checked if x["member"]=="flop/result.json")
        return dict(id=COL,sha256=COL_DIGEST,classification="AUTHENTICATED_OTHER_FLOP_AND_TURN",jobs=checked)

def adjudicated_history(flop):
    assert flop==FLOP
    old=prior_block()
    col=collision()
    failed=failed_preflight()
    vs=base.history.variants(flop);pat="|".join(vs)
    commits=set(git("log",PARENT,"--full-history","--no-renames","--format=%H","-i","-G",pat,"--","tools",".github/workflows").splitlines())
    assert commits==set(KNOWN),("unresolved historical dispatch",sorted(commits),sorted(KNOWN))
    observed={}
    for c,paths in KNOWN.items():
        actual={}
        for f in set(git("show","--format=","--name-only","--no-renames",c,"--","tools",".github/workflows").splitlines()):
            lines=git("show","--format=","--no-renames","--unified=0",c,"--",f).splitlines()
            hits=sorted(l for l in lines if re.match(r"^[+-](?![+-])",l) and re.search(pat,l,re.I))
            if hits:actual[f]=hits
        assert actual=={f:sorted(lines) for f,(_,lines) in paths.items()},(c,actual)
        for f,(blob,_) in paths.items():assert git("rev-parse",c+":"+f)==blob
        observed[c]=actual
    ids=set();hits=[];first=None
    for page in range(1,101):
        a=api("/actions/artifacts?per_page=100&page="+str(page))
        if first is None:first=a["total_count"]
        for m in a["artifacts"]:
            assert m["id"] not in ids
            ids.add(m["id"])
            if any(v in re.sub(r"[^a-z0-9]","",m["name"].lower()) for v in vs):hits.append(m)
        if len(a["artifacts"])<100:break
    else:raise RuntimeError("artifact inventory not exhausted")
    assert len(ids)>=first
    # B1054 never entered the native job; B776 is a different actual flop.
    assert {m["id"] for m in hits}<={OLD,COL,FAILED},[(m["id"],m["name"]) for m in hits]
    for m in hits:
        if m["id"]==OLD:assert (m["digest"],m["workflow_run"]["head_sha"])==("sha256:"+OLD_DIGEST,B1054)
        elif m["id"]==FAILED:assert (m["digest"],m["workflow_run"]["head_sha"])==("sha256:"+FAILED_DIGEST,PARENT)
        else:assert (m["digest"],m["workflow_run"]["head_sha"])==("sha256:"+COL_DIGEST,COL_HEAD)
    return dict(history_matches=[],artifact_name_matches=[],adjudicated_history=observed,
                artifact_adjudications=[dict(id=OLD,classification="PREFLIGHT_ONLY_NO_NATIVE",sha256=old["source_sha256"]),col,failed],
                artifact_metadata_rows=len(ids),historical_ref=PARENT,global_history_clearance=False)

def run(a):
    assert a.flop==FLOP
    assert git("-C",str(a.solver),"hash-object","postflop/pfdriver/src/main.rs")==DRIVER_BLOB
    base.guard=guard
    base.history.historical_dispatch=adjudicated_history
    base.run(a)
    if not a.preflight:
        p=a.output/"proof.json"
        d=base.read(p);r=base.read(a.receipt)
        assert d["native_flop_solves_repeated"]==0 and not d["reused_native_flop"]
        assert len(r["history"]["artifact_adjudications"])==3
        d.update(schema="NL2_B1057_R114_SCHEMA_CLEARED_NATIVE_CANDIDATE_V1",previous_preflight_only=[OLD,FAILED],
                 collision_artifact=COL,collision_sha256=COL_DIGEST,not_a_certification=True)
        base.dump(p,d)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("solver","receipts","output","receipt","ingress"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--flop",choices=[FLOP],required=True)
    p.add_argument("--driver",type=Path)
    p.add_argument("--preflight",action="store_true")
    run(p.parse_args())
