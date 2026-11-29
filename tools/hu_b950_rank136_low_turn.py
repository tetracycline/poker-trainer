"""B950: one distinct low-turn rank136 continuation, gated by immutable source/history.
Do not rerun the B652 root, B864 Js continuation, any previous native job, or a blocked plan.
"""
import argparse,io,json,os,re,subprocess,zipfile
from pathlib import Path
import hu_b792_rank136_chance_turns as old
from hu_b864_originals import authenticated,PINS
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b908_source_review import canonical
from hu_b467_river_source_gate import json_bytes

BASE="c9a88e8777ecd680c404c092cc73c9c658f1a270"
FLOP="Ah7d4c"
TURN="3s"
ORIGINAL=14865802214
KEY=canonical(FLOP,TURN)
ZERO=dict(cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)

def guard():
    head=os.environ["GITHUB_SHA"]
    p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==head and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,head)
    return head

def check(a):
    head=guard();cov=coverage()
    # Do not repeat the original 4bb SB-vs-CO blocker or the archived rank128 boundary screen.
    sb=json.loads(Path("data/solver_evidence/partial/sb_iso_co_range_sources.json").read_bytes())
    assert sb["ranks"]==[122,123] and sb["eligible_native_source_boards"]==0 and sb["missing_inputs"]
    r128=json.loads(Path("data/solver_evidence/partial/b862_rank128_report.json").read_bytes())
    assert r128["rank"]==128 and len(r128["source_flops"])==6
    assert all(x["status"] in ("NO_DISPLAYED_BOUNDARY_WITNESS","EXCLUDED_PREVIOUS_B735_BOUNDARY") for f in r128["source_flops"] for x in f["rows"])
    source,files,_=authenticated(PINS[1])
    archived=Path("data/solver_evidence/partial/b863_rank136_report.json").read_bytes()
    assert files["report.json"]==archived
    report=json.loads(archived)
    f,=[f for f in report["flops"] if f["flop"]==FLOP]
    assert f["artifact"]==ORIGINAL and sha(a.archive.read_bytes())==f["origin"]["artifact_sha256"]
    row,=[r for r in f["rows"] if r["turn"]==TURN]
    assert TURN not in f["excluded_original_turns"] and len(row["river_boundary_witnesses"])==24
    assert sum(len(v) for v in row["river_boundary_witnesses"].values())==176
    b865=json.loads(Path("data/solver_evidence/partial/b865_rank136_observations.json").read_bytes())
    previous=[(p["flop"],p["turn"]) for p in b865["observations"]]
    assert (FLOP,"Js") in previous and all(canonical(f,t)!=KEY for f,t in previous)
    # No later rank136 native dispatch may be silently overlooked. B865 archival commit is the boundary.
    last=git("log","-1","--format=%H",BASE,"--","data/solver_evidence/partial/b865_rank136_observations.json")
    assert last and re.fullmatch(r"[0-9a-f]{40}",last)
    later=git("log","--format=%H%x09%s","--regexp-ignore-case","-G","rank136|R136|Ah7d4c",last+".."+BASE,"--",".github/workflows","tools").splitlines()
    # Review post-B865 change paths: if there is any subsequent possible native dispatch, fail closed.
    possible=[]
    for line in later:
        commit=line.split("\t",1)[0]
        changed=git("show","--format=","--name-only",commit,"--",".github/workflows","tools").splitlines()
        if any("rank136" in x.lower() or "r136" in x.lower() for x in changed):possible.append(dict(commit=commit,paths=changed))
    # Scan permanent native job records and nested source ZIPs (including the B652 original).
    hits=[];errors=[];scanned=0
    def inspect(raw,label,depth=0):
        nonlocal scanned
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            scanned+=1
            for n in z.namelist():
                if n.endswith("job.json"):
                    j=json.loads(z.read(n))
                    if isinstance(j,dict) and canonical(j.get("flop"),j.get("turn"))==KEY:
                        if (j.get("pot"),j.get("stack"),j.get("line0"))==(1376,9337,["x","b75","c","/"]):
                            hits.append(dict(source=label,member=n,job_sha256=sha(z.read(n))))
                elif n.endswith(".zip"):
                    if depth>=3:raise ValueError("nested archive exceeds depth limit")
                    inspect(z.read(n),label+"!"+n,depth+1)
    for p in sorted(Path("data/solver_evidence").rglob("*.zip")):
        try:inspect(p.read_bytes(),str(p))
        except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as exc:
            errors.append(dict(path=str(p),error=str(exc)[:200]))
    inspect(a.archive.read_bytes(),"original:B652")
    result=dict(head=head,coverage=cov,flop=FLOP,turn=TURN,canonical=KEY,source_screen_sha256=sha(archived),
        source_original_sha256=f["origin"]["original_root_sha256"],prior_B864_turn="Js",new_low_turn=True,
        source_weight_sha256=row["seat_weight_sha256"],upper_bound_rivers=24,upper_bound_hero_river_count=176,
        post_b865_history=later,possible_later_native_dispatches=possible,archive_count=scanned,
        same_geometry_jobs=hits,scan_errors=errors,**ZERO)
    result["dispatch_allowed"]=not (possible or hits or errors)
    a.receipt.parent.mkdir(parents=True,exist_ok=True);a.receipt.write_bytes(json_bytes(result))
    print(json.dumps(result),flush=True)
    assert result["dispatch_allowed"],"BLOCKED: unresolved history or archive collision; no native dispatch"
    return row

def main(a):
    row=check(a)
    assert FLOP not in old.TURNS
    old.TURNS[FLOP]=(TURN,)
    a.flop=FLOP;a.original_id=ORIGINAL
    old.run(a)
    if not a.preflight:
        proof=json.loads((a.output/"proof.json").read_bytes())
        assert len(proof["turns"])==1 and proof["turns"][0]["turn"]==TURN
        assert proof["turns"][0]["seat_weight_sha256"]==row["seat_weight_sha256"]
        assert set(proof["turns"][0]["river_gate"])<=set(row["river_boundary_witnesses"])
        assert proof["original_flop_solves_repeated"]==0
        p=a.output/"b950-history.json";b=a.receipt.read_bytes()
        if a.driver:p.write_bytes(b)
        else:assert p.read_bytes()==b

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("archive","solver","output","receipt"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--driver",type=Path);p.add_argument("--preflight",action="store_true")
    main(p.parse_args())
