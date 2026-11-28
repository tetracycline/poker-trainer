"""B945: rank114 held-out check/check ingress on five archived paired LMP roots.
No native invocation. Restricted flop menu, only upper bound; not dispatch clearance.
"""
import json,os,subprocess,sys
from pathlib import Path
from zipfile import ZipFile
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
from hu_b481_rank27_limp_rivers import check_limp_source
from hu_b568_caller_rivers import hand_cell
from hu_sequential_cfr_reach import accepted,cardkey
from hu_b580_rank27_rivers import suit_isomorphism_class

BASE="d62e2e79ab01e8d9b24ce1fdef0a2d09937baa69"
PINS={
"3s3h2d":("B492","7d","049d12c638375c34d99d9d9763f487a98aa515e5","25c0ce8e7912b5797ec58c7de525c477cb932dbe"),
"4s4h2d":("B492","8s","d6636f05545b7e33b63b9fafd8e1c67260406285","8df24484142f7b164c90d91769d4c3034ab4723a"),
"2c2d4h":("B500","4c","89ac123a64a6cd7b4e93b6f67eb59d45a7b5d87d","0228c5f588bd16af947d5af6fc58605587e12596"),
"3c3d4h":("B500","7h","1ce045a2dfdd4920de1d1f795a5c4f27611c22cb","c1901befb1ad55f44ccc46f29a387e29db048dd7"),
"5c5d2h":("B500","Kc","4803c7b483e1320addb1dc8a3d03984bc972984e","3e017a51cd0c27083c9c233ef799171b12c6c0d8")}
DECK=[r+s for r in "23456789TJQKA" for s in "cdhs"]
def cards(b):return set(b[i:i+2] for i in range(0,len(b),2))
def read(p):return json.loads(Path(p).read_bytes())
def guard():
    h=os.environ["GITHUB_SHA"]; p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    failed=api("/actions/runs/46188532034")
    assert (failed["head_sha"],failed["status"],failed["conclusion"])==(BASE,"completed","failure")
    a=read("data/solver_evidence/b944_b943_archive/rank109_boundary_inventory.json")
    assert len(a["rows"])==5 and not any(r["untested_mono_exported_turns"] for r in a["rows"])
    return h
def load(f,mode):
    b,t,g,e=PINS[f]; blob=g if mode=="gto" else e
    path=Path("data/solver_evidence")/("NL2_"+b+"_LMP_CO_BB_"+f.upper()+"_"+t.upper()+"_"+mode.upper()+".zip")
    assert git("hash-object",str(path))==blob
    group=read("data/nl2_hu_"+b.lower()+"_lead_inputs.json")["groups"]["LMP_CO_BB_"+f+"_"+t]
    pin=group[mode]
    with ZipFile(path) as z:
        assert z.testzip() is None
        rb=z.read("original-flop.json"); jb=z.read("original-flop.job.json"); mb=z.read("original-manifest.json")
    root,j,m=map(json.loads,(rb,jb,mb))
    assert sha(rb)==pin["root_sha256"]
    assert (m["spot"],m["version"],root["flop"],j["flop"],root["pot"],root["stack"])==("LMP_CO_BB",mode,f,f,250,9900)
    assert not m["failures"] and j.get("hero")==({"gto":None,"exp_oop":0}[mode])
    check_limp_source(dict(manifest=m,root_job=j,subgame_job=None))
    assert (root["pot"],root["stack"])==(j["pot"],j["stack"])
    if mode=="gto":
        assert not j.get("locks") and not root["info"].get("lock_stats") and 0<=root["info"]["gto_expl_pct"]<=.5
    else:
        assert j["locks"] and root["info"]["lock_stats"]
    return root,dict(archive=str(path),archive_git_blob=blob,archive_sha256=sha(path.read_bytes()),root_sha256=sha(rb),job_sha256=sha(jb),manifest_sha256=sha(mb),original_artifact=pin["id"],original_run=pin["run"],original_zip_sha256=pin["zip_sha256"],flop_oop_menu=j["flop_oop"],flop_ip_menu=j["flop_ip"])
def masks(root,f,route):
    a,=[n for n in root["nodes"] if n["line"]=="" and len(n["board"])==6]
    b,=[n for n in root["nodes"] if n["line"]=="x" and n["board"]==a["board"]]
    assert cards(a["board"])==cards(f) and (a["player"],b["player"],a["pot"],b["pot"],a["bets"],b["bets"])==(0,1,250,250,[0,0],[0,0])
    h=accepted(a,root["hands"],"x");v=accepted(b,root["hands"],"x")
    h={p for p in h if cards(f).isdisjoint(p) and hand_cell("".join(p),f)[0] in route["flop"]}
    v={p for p in v if cards(f).isdisjoint(p)}
    exported={}
    for n in root["nodes"]:
        if n["line"]!="x x/" or len(n["board"])!=8:continue
        assert cards(n["board"][:6])==cards(f) and (n["pot"],n["player"],n["bets"])==(250,0,[0,0])
        t=n["board"][-2:]; assert t not in exported
        if "wr" in n:
            assert all(len(n["wr"][i])==len(root["hands"][i]) for i in (0,1))
            exported[t]=[{cardkey(p) for p,w in zip(root["hands"][i],n["wr"][i],strict=True) if w>1e-4} for i in (0,1)]
        else:exported[t]=None
    return [h,v],exported
def possible(f,live,route,turns,export=None):
    rows={}
    for t in turns:
        known=cards(f+t)
        h,v=live
        if export is not None:
            if export.get(t) is None:continue
            h=h & export[t][0];v=v & export[t][1]
        hs=[p for p in sorted(h) if known.isdisjoint(p) and hand_cell("".join(p),f+t)[0] in route["turn"]]
        vs=[p for p in sorted(v) if known.isdisjoint(p)]
        witness=None
        for hero in hs:
            opp=[p for p in vs if set(hero).isdisjoint(p)]
            if not opp:continue
            for r in DECK:
                if r in known or r in hero or hand_cell("".join(hero),f+t+r)[0] not in route["river"]:continue
                villain=next((p for p in opp if r not in p),None)
                if villain:
                    assert len(known|set(hero)|set(villain)|{r})==9
                    witness=dict(hero=hero,villain=villain,river=r);break
            if witness:break
        if witness:rows[t]=witness
    return rows
def main(out):
    h=guard();cov=coverage();out.mkdir(parents=True,exist_ok=False)
    raw=subprocess.check_output(["node","tools/hu_b733_rank114_routes.cjs"]); view=json.loads(raw);route=view["routes"]
    assert (view["id"],view["turn_pct"])==("ln-iso-lmp_r_model-asilzt",66)
    assert abs(9735/580/view["model_spr"]-1)<.05
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    assert reg[view["id"]]["label"]=="APPROX"
    prev=read("data/nl2_hu_b736_results.json")
    assert prev["positive_distinct_flops"]==0 and {r["flop"] for r in prev["workers"]}=={"8s8h3d","7s7h4d","JcJh5d"}
    excluded=set(r["flop"] for r in prev["workers"])|{"Th5d2c","Jh8d6c","Th4d3c","Jh6d3c","Jh9d5c","Ts8d4c"}
    assert not {suit_isomorphism_class(f) for f in PINS}&{suit_isomorphism_class(f) for f in excluded}
    assert len({suit_isomorphism_class(f) for f in PINS})==5
    rows=[]
    for f in PINS:
        g,gpin=load(f,"gto");e,epin=load(f,"exp_oop")
        gm,ge=masks(g,f,route);em,ee=masks(e,f,route)
        shared=[gm[i]&em[i] for i in (0,1)]
        turns=[t for t in DECK if t not in cards(f)]
        gpossible=possible(f,gm,route,turns);joint=possible(f,shared,route,turns)
        gexact=possible(f,gm,route,sorted(ge),ge)
        both={t:[ge[t][i]&ee[t][i] for i in (0,1)] for t in ge.keys()&ee.keys() if ge[t] is not None and ee[t] is not None}
        jexact=possible(f,shared,route,sorted(both),both)
        rows.append(dict(flop=f,source={"gto":gpin,"historical_exp_oop":epin},gto_flop_class_counts=list(map(len,gm)),old_dual_policy_flop_class_counts=list(map(len,shared)),gto_class_upper_bound=gpossible,historical_dual_policy_class_upper_bound=joint,gto_exported_xx_turns=sorted(ge),old_exp_exported_xx_turns=sorted(ee),gto_weighted_boundary_witnesses=gexact,historical_dual_weighted_boundary_witnesses=jexact,cert_eligible=False,can_dispatch_native=False))
    report=dict(head=h,coverage=cov,rank=114,rows=rows,route_sha256=sha(raw),native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,scope="Five archived restricted-menu paired LMP originals from B492/B500; no prior B733/B856 rank114 roots rerun. Static 40/70 flop and class upper bounds, original exported weights only when present; historical dual-policy diagnostic is not a new frozen-flop partial lock. No b66 turn policy, exact river policy, or complete history clearance. Never infer weights for unexported turns.")
    (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    (out/"routes.json").write_bytes(raw)
    print(json.dumps(dict(coverage=cov,rows=[dict(flop=r["flop"],gto_possible=len(r["gto_class_upper_bound"]),old_dual_possible=len(r["historical_dual_policy_class_upper_bound"]),gto_exports=len(r["gto_exported_xx_turns"]),gto_exact=len(r["gto_weighted_boundary_witnesses"]),dual_exact=len(r["historical_dual_weighted_boundary_witnesses"])) for r in rows])))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
