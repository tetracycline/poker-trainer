"""B979: corrected B978 replay; reuse the authenticated B532 7h6d4s/8c GTO source for rank115.
No native driver, no registry edits, no inferred river strategy or NL2 certification.
"""
import collections
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b895_archive_r158 import coverage
from hu_b532_limp_barrels import authenticate
from hu_b568_caller_rivers import hand_cell
from hu_sequential_cfr_reach import accepted, cardkey
from hu_trainer_route_gate import compatible

BASE = "9e02d8132d8c1e7d514996b8f0efa9d37c6fa8f3"
SOURCE = "e490aeaf41c36e054a6f8790dbd66cf26e35dbb2"
RUN, JOB, AID = 45119248711, 137508986016, 14793354999
DIGEST = "624c4a7bcc4e8d90d347473c6927076a1e5e6a9d2c0c20b7709ec67684af57b8"
JOB_SHA = "a2f7e7f94b9aa279224d370095b3e0e4995203e511568a006112957248554901"
FLOP, TURN, MID = "7h6d4s", "8c", "ln-iso-lmp_r_model-17dzvwx"
MEMBER = "solver/postflop/out/LMP_CO_BB/gto/7h6d4s_b50c_8c.job.json"
LINE = "b50 c/x b33 c/x"
B948 = Path("data/solver_evidence/b949_b948_archive/b948-report.json")

def cards(s):
    return {s[i:i+2] for i in range(0, len(s), 2)}

def read(p):
    return json.loads(Path(p).read_bytes())

def guard():
    h = os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"] == REPO and os.environ["GITHUB_REF"] == "refs/heads/" + BRANCH
    assert git("rev-parse", "HEAD") == h and git("rev-parse", "HEAD^") == BASE
    p = api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"]) == ("open",True,False,REPO,BRANCH,h)
    return h

def weighted(game, n, seat, public):
    return {cardkey(h) for h,w in zip(game["hands"][seat],n["w"][seat],strict=True)
            if w > 1e-4 and cards(public).isdisjoint(cardkey(h))}

def pairs(hs, vs):
    counts = collections.Counter(c for v in vs for c in v)
    count = sum(len(vs)-counts[h[0]]-counts[h[1]]+int(h in vs) for h in hs)
    witness = None
    if count:
        for h in sorted(hs):
            v = next((v for v in sorted(vs) if set(h).isdisjoint(v)),None)
            if v:
                witness = ["".join(h),"".join(v)]
                break
        assert witness is not None
    return count,witness

def node_index(game):
    d = {(n["board"],n["line"]):n for n in game["nodes"]}
    assert len(d)==len(game["nodes"])
    return d

def selected(game,n,seat,action,public):
    assert n["player"] == seat
    if action not in n["acts"]:
        return set()
    return accepted(n,game["hands"],action) & weighted(game,n,seat,public)

def evaluate(src, route, contract):
    root, game = src["root"], src["subgame"]
    assert game is not None
    assert not root["info"].get("lock_stats") and not game["info"].get("lock_stats")
    assert 0 <= root["info"]["gto_expl_pct"] <= .5 and 0 <= game["info"]["gto_expl_pct"] <= .5
    assert (game["pot"],game["stack"],game["line0"],game["turn"]) == (500,9775,"b50 c",TURN)
    rootnodes = node_index(root)
    public = next(n["board"] for n in root["nodes"] if n["line"] == "b50 c/" and n["board"].endswith(TURN))
    f = public[:6]
    assert cards(f)==cards(FLOP) and cards(public)==cards(FLOP+TURN)
    n0,n1 = rootnodes[f,""],rootnodes[f,"b50"]
    assert (n0["player"],n0["pot"],n1["player"],n1["pot"],n1["bets"]) == (0,250,1,375,[125,0])
    base_v = selected(root,n0,0,"b50",public)
    base_h = selected(root,n1,1,"c",public)
    base_h = {h for h in base_h if hand_cell("".join(h),f)[0] in route["flop"] and hand_cell("".join(h),public)[0] in route["turn"]}
    idx = node_index(game)
    prefixes = [("b50 c/",0,"x",500,[0,0]),("b50 c/x",1,"b33",500,[0,0]),("b50 c/x b33",0,"c",665,[0,165])]
    steps = []
    h,v = base_h,base_v
    for line,seat,action,pot,bets in prefixes:
        n = idx.get((public,line))
        if n is None:
            return dict(status="TURN_NODE_NOT_EXPORTED",missing_line=line,steps=steps,base_hero=len(base_h),base_villain=len(base_v),rows=[])
        assert (n["player"],n["pot"],n["bets"])==(seat,pot,bets), (line,n["pot"],n["bets"])
        h &= weighted(game,n,1,public)
        v &= weighted(game,n,0,public)
        if action not in n["acts"]:
            return dict(status="TARGET_ACTION_NOT_IN_ORIGINAL_NODE_MENU",missing_action=action,missing_line=line,steps=steps,rows=[])
        valid = selected(game,n,seat,action,public)
        if seat == 1: h &= valid
        else: v &= valid
        n_pairs,witness = pairs(h,v)
        steps.append(dict(line=line,actor=seat,action=action,hero_combos=len(h),villain_combos=len(v),compatible_pairs=n_pairs,witness=witness))
    rows = []
    for river in (r+s for r in "23456789TJQKA" for s in "cdhs"):
        if river in cards(public): continue
        board = public+river
        rh = {z for z in h if river not in z and hand_cell("".join(z),board)[0] in route["river"]}
        rv = {z for z in v if river not in z}
        match = compatible(contract,dict(public_board=board,actual_exact_action_line=LINE,acting_seat=1))
        if not match: rh=set()
        upper,wit = pairs(rh,rv)
        bb,co = idx.get((board,"b50 c/x b33 c/")),idx.get((board,LINE))
        row = dict(board=board,route_match=match,turn_reach_upper_bound_pairs=upper,turn_reach_witness=wit,river_exported=bb is not None and co is not None)
        if not row["river_exported"]:
            row["river_gto_pairs"]=None
        else:
            assert (bb["player"],co["player"],bb["pot"],co["pot"],bb["bets"],co["bets"])==(0,1,830,830,[165,165],[165,165])
            assert abs((9610/830)/route["model_spr"]-1)<=.05
            if "x" not in bb["acts"] or "x" not in co["acts"]:
                row["river_gto_pairs"]=0
                row["river_status"]="CHECK_ACTION_ABSENT"
            else:
                rh &= weighted(game,bb,1,board) & selected(game,co,1,"x",board)
                rv &= weighted(game,co,0,board) & selected(game,bb,0,"x",board)
                n,witness=pairs(rh,rv)
                row.update(river_gto_pairs=n,river_gto_witness=witness,river_status="ACTUAL_ORIGINAL_GTO")
        rows.append(row)
    return dict(status="TURN_POLICY_REPLAYED",base_hero=len(base_h),base_villain=len(base_v),steps=steps,rows=rows)

def main(out):
    head=guard()
    cov=coverage()
    assert git("hash-object",str(B948))=="c03dcbfc532ffc23a64ab0cbb4596c5484d82458"
    prior=read(B948)
    hit=[x for c in prior["candidates"] if (c["flop"],c["turn"])==(FLOP,TURN) for x in c["existing_same_geometry_jobs"] if x["archive"]=="artifact:"+str(AID)]
    assert len(hit)==1 and hit[0]["member"]==MEMBER and hit[0]["job_sha256"]==JOB_SHA
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"][MID]
    assert (reg["frequency_rank"],reg["label"],reg["proven_exact_board_count"])==(115,"APPROX",0)
    route=json.loads(subprocess.check_output(["node","tools/hu_b718_limp_routes.cjs"]))["115"]
    assert (route["id"],route["turn_pct"],route["turn"],route["river"])==(MID,33,{"low:1":"下注 ⅓"},{"low:1":"過"})
    contract=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][MID]
    assert contract["seat"]==1
    r=api("/actions/runs/"+str(RUN))
    j=api("/actions/jobs/"+str(JOB))
    a=api("/actions/artifacts/"+str(AID))
    assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(SOURCE,BRANCH,"completed","success")
    assert (j["run_id"],j["name"],j["status"],j["conclusion"])==(RUN,"solve (7h6d4s, gto)","completed","success")
    assert (a["name"],a["expired"],a["digest"],a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==("NL2-B532-7h6d4s-gto",False,"sha256:"+DIGEST,RUN,SOURCE)
    raw=api("/actions/artifacts/"+str(AID)+"/zip",raw=True)
    assert sha(raw)==DIGEST
    with tempfile.TemporaryDirectory() as d:
        rootdir=Path(d)
        target=rootdir/a["name"]
        target.mkdir()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            assert sha(z.read(MEMBER))==JOB_SHA
            for entry in z.infolist():
                assert (target/entry.filename).resolve().is_relative_to(target.resolve())
                z.extract(entry,target)
        runouts=read("data/nl2_hu_b532_flops.json")["27"][FLOP]
        src=authenticate(rootdir,FLOP,TURN,runouts,"gto")
        assert src["subgame_job"] is not None
        # Native GTO job schema omits hero and locks; explicit null is equivalent.
        # original()/authenticate() already independently validate the same convention.
        job = src["subgame_job"]
        assert job.get("hero") is None and not job.get("locks")
        assert src["root_job"].get("hero") is None and not src["root_job"].get("locks")
        assert src["version"] == "gto"
        assert "33%" in src["subgame_job"]["turn_ip"].split(",")
        result=evaluate(src,route,contract)
        source=dict(gto_job_hero_key_present="hero" in job, gto_job_hero=job.get("hero"), gto_job_locks_present=bool(job.get("locks")), root_sha256=src["root_sha256"],subgame_sha256=src["source_sha256"],job_sha256=JOB_SHA,
                    original_turn_menu=src["subgame_job"]["turn_ip"],root_gap=src["root"]["info"]["gto_expl_pct"],subgame_gap=src["subgame"]["info"]["gto_expl_pct"])
    out.mkdir(parents=True,exist_ok=False)
    report=dict(head=head,rank=115,model=MID,coverage=cov,source=source,source_run=RUN,source_job=JOB,source_artifact=AID,source_zip_sha256=DIGEST,
        scope="Existing B532 exact GTO strategy only; missing extraction is unknown, not zero. B532 exp_oop is the wrong hero for CO-IP. No NL2 inference, no new solve, no CERT. Turn-reach upper bounds are not actual river action support.",
        result=result,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
    (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
    (out/"receipts.json").write_text(json.dumps(dict(run=r,job=j,artifact=a),sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],steps=result.get("steps"),exported_rivers=sum(x["river_exported"] for x in result["rows"]),positive_turn_bounds=sum(x["turn_reach_upper_bound_pairs"]>0 for x in result["rows"]),positive_actual_gto=sum((x["river_gto_pairs"] or 0)>0 for x in result["rows"])),ensure_ascii=False))

if __name__=="__main__":
    main(Path(sys.argv[1]))
