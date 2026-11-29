"""B951: independently replay completed B950 without driver; scope the next ISO ingress.
Never rerun a native job, promote a rank, or update a branch from Actions.
"""
import argparse,base64,gzip,io,json,os,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
from tempfile import TemporaryDirectory
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b949_b948_archive import dump,read
import hu_b949_b948_archive as publish
import hu_b792_rank136_chance_turns as replay
from hu_b463_rank45_gate import validate_source,compact
from hu_b568_caller_rivers import hand_cell
from hu_sequential_cfr_reach import accepted,cardkey
from hu_b908_source_review import canonical

BASE="ba9fad3619497e785d835f74ddb90f86939b9103"
RUN=46213317769
AUDIT=46213317714
JOB=141191659306
ART=15290926902
DIGEST="5a8438bf4437178ef8afeacb8ff9be2b1e4ed84dc81174142733acb30883d01b"
PREFIX=Path("data/solver_evidence/b951_b950_archive")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
TARGETS={139:"ln-iso-iso_r_model-11rm8wu",141:"ln-iso-iso_r_model-1w63du3",142:"ln-iso-iso_r_model-szxrm3"}
def guard():
    publish.BASE=BASE;publish.PREFIX=PREFIX
    return publish.guard()

def archive(cov,solver):
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART));j=api("/actions/jobs/"+str(JOB))
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B950-R136-Ah7d4c-3s","sha256:"+DIGEST,False,1339459)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"solve","completed","success")
    assert all(s["conclusion"]=="success" for s in j["steps"])
    for p in ("tools/hu_b950_rank136_low_turn.py","tools/hu_b792_rank136_chance_turns.py",".github/workflows/nl2-hu-b950-rank136-low-turn.yml"):
        assert git("hash-object",p)==git("rev-parse",BASE+":"+p)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==DIGEST and len(raw)==a["size_in_bytes"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z, TemporaryDirectory(prefix="b951-replay-") as tmp:
        assert z.testzip() is None
        names=[n for n in z.namelist() if not n.endswith("/")]
        p,=[n for n in names if PurePosixPath(n).name=="proof.json"]
        prefix=str(PurePosixPath(p).parent)
        prefix="" if prefix=="." else prefix+"/"
        expected={"original-b652.zip","rendered-routes.json","proof.json","b950-history.json"}|{"3s-"+m+"/"+n for m in ("gto","exp_ip") for n in ("job.json","result.json")}
        d=Path(tmp)
        blobs={n:z.read(prefix+n) for n in expected}
        for n,b in blobs.items():
            q=d/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
        pf=json.loads(blobs["proof.json"]);hist=json.loads(blobs["b950-history.json"])
        assert (pf["rank"],pf["flop"],pf["actor"],pf["line"])==(136,"Ah7d4c",1,"x b75 c/x x/x")
        assert pf["selected"] is None and pf["positive_distinct_flops"]==0 and pf["original_flop_solves_repeated"]==0
        assert not pf["measured_private_hand_frequencies"]
        assert (pf["locked_public_boards"],pf["joint_halfpot_assessed"],pf["halfpot_candidates"])==(16,16,12)
        t,=pf["turns"]
        assert t["turn"]=="3s" and not t["common"] and set(t["policies"])=={"gto","exp_ip"}
        assert hist["head"]==BASE and hist["coverage"]==cov and hist["dispatch_allowed"]
        assert not hist["same_geometry_jobs"] and not hist["scan_errors"] and not hist["possible_later_native_dispatches"]
        assert hist["archive_count"]==611 and t["seat_weight_sha256"]==hist["source_weight_sha256"]
        for m,pol in t["policies"].items():
            assert pol["job_sha256"]==sha(blobs["3s-"+m+"/job.json"])
            assert pol["source_sha256"]==sha(blobs["3s-"+m+"/result.json"])
        assert t["policies"]["exp_ip"]["applied_lock"] is not None
        # Recompute from existing result arrays only. Never run pfdriver.
        replay.TURNS["Ah7d4c"]=("3s",)
        replay.run(argparse.Namespace(solver=solver,archive=d/"original-b652.zip",output=d,flop="Ah7d4c",driver=None,preflight=False))
        assert all((d/n).read_bytes()==b for n,b in blobs.items())
    (PREFIX/"b950.zip").write_bytes(raw)
    (PREFIX/"b950-proof.json").write_bytes(blobs["proof.json"])
    (PREFIX/"b950-history.json").write_bytes(blobs["b950-history.json"])
    dump(PREFIX/"b950-receipts.json",dict(runs=runs,artifact=a,job=j,member_sha256={n:sha(b) for n,b in blobs.items()},replay_byte_equal=True,classification="NO_COMMON_GTO_NL2_DISPLAYED_PHYSICAL_DEAL",locked_policy_only_halfpot_assessments=16,locked_policy_only_halfpot_candidates=12,**ZERO))
def inventory(cov):
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    pri=read("data/nl2_hu_b838_234_approx_frequency_priority.json")
    ranks=[x["rank"] for x in pri["rows"] if x["passes_min_0_2_pct_frequency"]]
    assert ranks[ranks.index(136)+1:ranks.index(136)+4]==list(TARGETS)
    routes={r["rank"]:r for r in read("data/nl2_hu_b872_b866_iso_rendered_only.json")["models"]}
    pin=read("data/nl2_hu_b463_rank45_three_board_gate.json")["pins"]
    rows=[];keys=set()
    for p in pin:
        path=Path("data/solver_evidence")/("NL2_"+p["archive_code"]+".json.gz")
        raw=path.read_bytes();assert sha(raw)==p["archive_sha256"]
        pack=json.loads(gzip.decompress(raw))
        g,e=pack["source_arrays"]
        f,t=p["flop"],p["turn"]
        assert (pack["run_id"],pack["flop"],pack["turn"])==(p["source_run_id"],f,t)
        assert validate_source(g,"gto",f,t) is not None and validate_source(e,"exp_oop",f,t) is not None
        assert (g["source_sha256"],e["source_sha256"])==(p["original_GTO_SHA256"],p["actual_NL2_SHA256"])
        root=g["root"];sub=g["subgame"];job=g["subgame_job"]
        flop_nodes={n["line"]:n for n in root["nodes"] if len(n["board"])==6}
        node,=[n for n in sub["nodes"] if n["line"]=="x x/" and n["player"]==0 and len(n["board"])==8]
        assert (node["pot"],node["bets"],sub["stack"])==(950,[0,0],9600)
        alive=[{cardkey(h) for h,w in zip(sub["hands"][i],node["w"][i],strict=True) if w>1e-4} for i in (0,1)]
        hero=alive[0]&accepted(flop_nodes[""],root["hands"],"x")
        foe=alive[1]&accepted(flop_nodes["x"],root["hands"],"x")
        public={node["board"][i:i+2] for i in range(0,8,2)}
        assert all(public.isdisjoint(h) for h in hero|foe)
        for r,mid in TARGETS.items():
            route=routes[r];model=reg[mid]
            assert (model["label"],model["frequency_rank"],model["solver_profile"])==("APPROX",r,"ISO_BTN_CO")
            assert route["assumed_root_pot_bb"]==9.5 and route["assumed_root_stack_bb"]==96
            cells={x["model_key"] for x in route["primary_ingress"]}
            pct=75 if r==141 else 33
            ingress=[h for h in sorted(hero) if hand_cell("".join(h),node["board"])[0] in cells and any(set(h).isdisjoint(v) for v in foe)]
            menu=job["turn_oop"].split(",")
            # Exact existing turn menu is only b50/b100. No proof of b33/b75 action or river.
            assert str(pct)+"%" not in menu
            if ingress:keys.add(canonical(f,t))
            rows.append(dict(rank=r,flop=f,turn=t,origin_archive=str(path),origin_sha256=p["archive_sha256"],root_sha256=g["root_sha256"],subgame_sha256=g["source_sha256"],
                turn_cells=sorted(cells),required_turn_pct=pct,existing_turn_menu=menu,exact_turn_size_available=False,
                gto_checkcheck_weighted_hero_class_upper_bound=["".join(h) for h in ingress],opponent_checkcheck_weighted_count=len(foe),
                scope="GTO check-check arrival plus turn cell only; not a specific turn bet/call, full rendered ancestry, river, or NL2 common deal",can_dispatch_native=False,cert_eligible=False))
    hits=[];errors=[];scans=0
    def inspect(raw,label,depth=0):
        nonlocal scans
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            scans+=1
            for n in z.namelist():
                if n.endswith("job.json"):
                    j=json.loads(z.read(n))
                    if not isinstance(j,dict):continue
                    if canonical(j.get("flop"),j.get("turn")) not in keys:continue
                    if (j.get("pot"),j.get("stack"),j.get("line0"))!=(950,9600,["x","x","/"]):continue
                    hits.append(dict(source=label,member=n,job_sha256=sha(z.read(n)),turn_oop=j.get("turn_oop"),hero=j.get("hero"),flop=j.get("flop"),turn=j.get("turn")))
                elif n.endswith(".zip"):
                    if depth>=3:raise ValueError("depth")
                    inspect(z.read(n),label+"!"+n,depth+1)
    if keys:
        for p in sorted(Path("data/solver_evidence").rglob("*.zip")):
            try:inspect(p.read_bytes(),str(p))
            except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as exc:errors.append(dict(path=str(p),error=str(exc)[:200]))
    q=subprocess.run(["git","grep","-ilE","rank.?139|rank.?141|rank.?142|ln-iso-iso_r_model-(11rm8wu|1w63du3|szxrm3)","--","tools","docs"],capture_output=True,text=True)
    assert q.returncode in (0,1)
    report=dict(coverage=cov,ranks=list(TARGETS),rows=rows,history_reference_paths=q.stdout.splitlines(),matching_native_job_records=hits,archive_count=scans,scan_errors=errors,
        scope="Three authenticated rank45 check-check original pairs, reuse inventory only. Rank142 different rendered parent, not inferred. ZIP inventory not complete history clearance. No native dispatch.",**ZERO)
    dump(PREFIX/"iso-ingress.json",report)
    print(json.dumps(dict(coverage=cov,rank136_common_flops=0,rank136_locked_policy_only_assessments=16,rank136_halfpot_candidates=12,iso_rows=[dict(rank=r["rank"],flop=r["flop"],turn=r["turn"],class_upper_bound=len(r["gto_checkcheck_weighted_hero_class_upper_bound"])) for r in rows],archive_count=scans,matching_native_jobs=len(hits),scan_errors=len(errors))))
def prepare(out,solver):
    h=guard();cov=coverage();assert all(line=="?? pinned-solver/" for line in git("status","--porcelain").splitlines())
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    archive(cov,solver);inventory(cov)
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},**ZERO))
if __name__=="__main__":
    mode=sys.argv[1];out=Path(sys.argv[2]).resolve()
    if mode=="prepare":prepare(out,Path(sys.argv[3]).resolve())
    else:
        assert mode=="upload"
        publish.BASE=BASE;publish.PREFIX=PREFIX
        publish.upload(out)
