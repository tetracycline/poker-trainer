"""B1072: preserve the authenticated original B1069 ZIP (including B1068).
No native solve, no registry mutation, no ref movement by this workflow."""
import base64, hashlib, io, json, os, subprocess, sys, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1071_lmp_shared_root_gate import replay

BASE = "8efdb0492c94b1947629c033207f2cfa614d35f2"
FILES = ["tools/hu_b1072_rank114_raw_archive.py",".github/workflows/nl2-hu-b1072-rank114-raw-archive.yml","docs/NL2_HU_B1072_R114_R116_R118_RAW_ARCHIVE.md"]
PREFIX = Path("data/solver_evidence/b1072_r114_r116_r118_original")
PINS = {
    "tools/hu_b886_detached_price_candidate.py": "dfea6631a774f977af6cfb199593734a5801a9ef",
    "tools/hu_b1070_rank114_negative_replay.py": "b3740b714a4bb33ceecaee8a5b83329c00c75c82",
    "tools/hu_b1071_lmp_shared_root_gate.py": "2d50dcab254c3f3a273470d38cf61b1860e8763b",
    "data/solver_evidence/b1070_rank114_b1069_negative/classification.json": "8c95828834ba9813c3ea7b6c4d57ad0da6090506",
    "data/solver_evidence/b1071_r116_r118_shared_root/classification.json": "d204706dae845025b4121c1c00b3ed1190bded46",
}
ROOT = (15946076935, 47550230139, "81a868e097248098abce33f9a07575e44ca67010", 9217647, "8a2cbb6d1c734e197d13020cf563fecb10d8febc8ff788ba0ceed2b3a55d9dd9")
TURN = (15948316513, 47556374117, "7f58eb64d2a9166bdcc19e7a38f8ccad9d6d6b55", 19008414, "65f9f894951779b3bbfd9e2700d9de93fdbf5e7081ce3de9bd3c580556f08adf")
def read(p): return json.loads(Path(p).read_bytes())
def dump(p, d): Path(p).write_text(json.dumps(d, indent=2, sort_keys=True) + "\n")
def guard():
    h = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == REPO and os.environ["GITHUB_REF"] == "refs/heads/" + BRANCH
    assert os.environ["GITHUB_RUN_ATTEMPT"] == "1"
    assert git("rev-parse","HEAD") == h and git("rev-parse","HEAD^") == BASE
    assert set(git("diff","--name-only",BASE,h).splitlines()) == set(FILES)
    p = api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"]) == ("open",True,False,REPO,BRANCH,h)
    for f,b in PINS.items(): assert git("hash-object",f) == b, f
    for status in ("queued","in_progress"):
        q = api("/actions/runs?branch=fix%2Fnl2-hu-lines-audit-20261118&status="+status+"&per_page=100")
        assert q["total_count"] == len(q["workflow_runs"])
        assert not [r for r in q["workflow_runs"] if r["head_sha"] != h]
    return h
def metadata(pin):
    art,rid,head,size,digest = pin
    r = api("/actions/runs/"+str(rid))
    assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"],r["run_attempt"]) == (head,BRANCH,"completed","success",1)
    a = api("/actions/artifacts/"+str(art))
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["size_in_bytes"],a["digest"],a["expired"]) == (rid,head,size,"sha256:"+digest,False)
    return {"run":r,"artifact":a}
def prepare(out):
    h=guard()
    assert not git("status","--porcelain") and not PREFIX.exists()
    out.mkdir(parents=True,exist_ok=False)
    receipts={"root":metadata(ROOT),"turn":metadata(TURN),"audits":{}}
    for rid,head in [(47550230062,ROOT[2]),(47556374033,TURN[2]),(47562230949,"876e65227acd76127b614e9db6bbe99170f0bc37"),(47567969881,BASE)]:
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["status"],r["conclusion"])==(head,"completed","success")
        receipts["audits"][str(rid)]=r
    raw=api("/actions/artifacts/"+str(TURN[0])+"/zip",raw=True)
    assert len(raw)==TURN[3] and sha(raw)==TURN[4]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
        root=z.read("b1068.zip")
    assert len(root)==ROOT[3] and sha(root)==ROOT[4]
    # Reuse exact original receipts and independent strict-policy replayers. No driver.
    p=out/"root.zip"; p.write_bytes(root)
    assert replay(p)==read("data/solver_evidence/b1071_r116_r118_shared_root/classification.json")
    p.unlink()
    PREFIX.mkdir(parents=True,exist_ok=False)
    archive=PREFIX/"B1069-original-with-B1068.zip"; archive.write_bytes(raw)
    result=json.loads(subprocess.check_output([sys.executable,"tools/hu_b1070_rank114_negative_replay.py",str(archive)],text=True))
    assert result["status"]=="BLOCKED_ZERO_STRICT_JOINT_GTO_REACH" and result["strict_villain_prior"]==0 and len(result["rows"])==16
    dump(PREFIX/"receipts.json",receipts)
    dump(PREFIX/"archive-index.json",dict(schema="NL2_B1072_ORIGINAL_ARCHIVE_V1",source_zip_sha256=TURN[4],nested_root_sha256=ROOT[4],source_runs=[ROOT[1],TURN[1]],affected_ranks=[114,116,118],turn_replay=result,root_replay_path="data/solver_evidence/b1071_r116_r118_shared_root/classification.json",native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,scope="Exact tested root and turn only; no global exhaustion or new positive source. Original B1068 bytes retained inside B1069 archive."))
    dump(out/"prepared.json",dict(parent=h,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},native_solves=0,cert_promotions=0))
def upload(out):
    parent=guard(); p=read(out/"prepared.json")
    assert p["parent"]==parent and p["native_solves"]==p["cert_promotions"]==0
    assert not git("diff","--name-only")
    assert set(p["files"])=={str(x) for x in PREFIX.iterdir()}
    entries=[]
    for path,d in p["files"].items():
        b=Path(path).read_bytes(); assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",{"content":base64.b64encode(b).decode(),"encoding":"base64"})["sha"]
        assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",{"base_tree":api("/git/commits/"+parent)["tree"]["sha"],"tree":entries})["sha"]
    c=api("/git/commits",{"message":"B1072 retain original B1069 ZIP with embedded B1068 root after full audit","tree":tree,"parents":[parent]})
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[parent]
    receipt=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=parent,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",receipt); print(json.dumps(receipt))
if __name__=="__main__":
    mode=sys.argv[1]; out=Path(sys.argv[2]).resolve()
    if mode=="prepare": prepare(out)
    elif mode=="upload": upload(out)
    else: raise ValueError(mode)
