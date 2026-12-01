"""B1003: current rank57 ancestry boundary and first unseen rank75 monotone cohort.
Static UI/range eligibility only: no solver, no registry or viewer changes."""
import argparse, itertools, json, os, subprocess, sys
from pathlib import Path
from zipfile import ZipFile
import hu_b830_rank75_new_monotone as old
import hu_b898_rank29_static_cohort as retained
from hu_b1000_frequency_priority_audit import main as audit_priority
from hu_b467_river_source_gate import sha
from hu_b886_detached_price_candidate import api, git, REPO, BRANCH

PARENT="fc7ed471931c65a4454afc1d553a760210950dbd"
REG="data/nl2_hu_multiboard_status_current.json"
FILES={"tools/hu_b1003_rank57_rank75_new_ingress.py",
       ".github/workflows/nl2-hu-b1003-rank57-rank75-ingress.yml",
       "docs/NL2_HU_B1003_R57_R75_NEW_INGRESS.md"}
APP="cf3682f6c04f8dae054010c8e4e192dbed31be56"

def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    assert git("hash-object",REG)=="d4c29b78300c8b3c41dbd13374d3ce8aa421c8a0"
    assert git("hash-object","nl2_hu_model.js")==APP
    audit_priority()
    return h

def rank57(out):
    previous=json.loads(Path("data/solver_evidence/partial/rank57_full_ancestry.json").read_bytes())
    # The model renderer changed since the previous upper-bound receipt.
    # Revalidate the actual current renderer once, not any native root or turn.
    live=json.loads(subprocess.check_output([sys.executable,"tools/hu_rank57_full_ancestry.py"]))
    assert live["renderer_sha256"]["nl2_hu_model.js"]!=previous["renderer_sha256"]["nl2_hu_model.js"]
    for k in ("view","profile","upper_bound_counts","by_flop_texture","classifier_source_git_blobs","finding"):
        assert live[k]==previous[k],k
    assert live["upper_bound_counts"]["passes_both_upper_bounds"]==0
    live["historical_receipt_sha256"]=sha(Path("data/solver_evidence/partial/rank57_full_ancestry.json").read_bytes())
    live["meaning"]="Current rendered route upper bound only; not a claim about altered future rules or a new native negative."
    (out/"rank57-current-boundary.json").write_text(json.dumps(live,indent=2,sort_keys=True)+"\n")
    return live["upper_bound_counts"]

def rank75(solver,out):
    native,checked,prior=old.native,old.checked,old.prior
    p=solver/"postflop/py"
    assert git("-C",str(solver),"rev-parse","HEAD")==native.SOLVER
    assert (sha((p/"pipeline.py").read_bytes()),sha((p/"ranges.py").read_bytes()),sha((solver/"inputs/pool_stats.json").read_bytes()))==(native.PIPELINE,native.RANGES,native.POOL)
    sys.path.insert(0,str(p))
    import ranges
    ranges.SPOTS.update(native.EXTRA_SPOTS)
    w=ranges.ranges("CO3_BTN","gto")
    assert w[1][ranges.NAMES.index("QJo")]==w[0][ranges.NAMES.index("AQs")]==1
    template,_=prior.source(prior.OLD)
    assert (template["oop"],template["ip"])==tuple(ranges.to_str(row) for row in w)
    assert (template["pot"],template["stack"],template["rake_rate"],template["rake_cap"])==(1650,9250,.05,1000)
    assert template["flop_oop"]==template["flop_ip"]=="33%,50%,75%,100%"
    route=json.loads(subprocess.check_output(["node","tools/hu_b674_threebet_call_routes.cjs"]))["75"]
    assert (route["id"],route["line"],route["seat"],route["turn_pot"],route["turn_stack"])==(native.MODEL,native.LINE,1,2740,8705)
    assert route["routes"]["mono"]==dict(parents=["DRAW","WDRAW"],decisions={"DRAW":"下注 ½","WDRAW":"過"})
    assert sha(old.B807.read_bytes())=="9086fd74f8a54cb3a27d4cb192057367e51d5fa8deb849d7cba1be2fc0db5648"
    with ZipFile(old.B807) as z:
        assert z.testzip() is None
        proof=json.loads(z.read("proof.json"))
        r,=[x for x in proof["turns"] if x["turn"]=="5d"]
        assert old.HERO in r["shared_hands"] and r["exp_ip"]["reach"]["compatible_hole_card_pairs"]>0
        for mode in ("gto","exp_ip"):
            assert sha(z.read("5d-"+mode+"/result.json"))==r[mode]["result_sha256"]
    # Freeze candidate selection by rank/texture and retained-source exclusions,
    # before examining any of their hand-class transitions.
    ranks="23456789TJQKA"
    groups={}
    for hi in "T9":
        g={}
        for lo,mid in itertools.combinations(ranks[:ranks.index(hi)],2):
            f=hi+"d"+mid+"d"+lo+"d"
            g.setdefault(retained.iso(f),f)
        groups[hi]=g
    keys=set().union(*(set(g) for g in groups.values()))
    hits,nfiles,nmembers=retained.inventory(keys)
    selected=[]
    for g in groups.values():
        selected.extend([f for k,f in g.items() if k not in hits][:4])
    assert len(selected)<=8 and len({retained.iso(f) for f in selected})==len(selected)
    historical=set(old.OLD)|set(old.CASES)
    assert not {retained.iso(f) for f in selected}&{retained.iso(f) for f in historical}
    rows=[]
    for f in selected:
        assert native.tx(f)=="mono"
        legal=[]
        for rank in ranks:
            t=rank+"d"
            if len(checked.cards(f+t+old.HERO+old.FOE))!=8:continue
            if native.tx(f+t)!="mono":continue
            if native.hcls(old.HERO,f) in route["routes"]["mono"]["parents"] and native.hcls(old.HERO,f+t)=="WDRAW":
                legal.append(t)
        rows.append(dict(flop=f,static_eligible_turns=legal,hero=old.HERO,opponent=old.FOE,
                         can_dispatch_native=False,certifiable=False))
    report=dict(schema="NL2_B1003_R75_SOURCE_BLIND_MONOTONE_INGRESS_V1",rank=75,model_id=native.MODEL,
        universe=len(keys),retained_files_scanned=nfiles,archive_members_scanned=nmembers,
        excluded=[dict(flop=f,retained_source_or_code=hits[k]) for g in groups.values() for k,f in g.items() if k in hits],
        selected_before_hand_evaluation=selected,rows=rows,
        prior_positive_source_sha256=sha(old.B807.read_bytes()),native_solves=0,cert_promotions=0,
        limits="Only an unseen bounded static cohort with the prior QJo/AQs witness; retained mentions are conservative, missing receipts not cleared. A positive still requires full historical dispatch review and independent native dual-policy proof.")
    (out/"rank75-static-ingress.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    return dict(selected=selected,static_positive=[r["flop"] for r in rows if r["static_eligible_turns"]])

def main():
    p=argparse.ArgumentParser();p.add_argument("--solver",required=True,type=Path);p.add_argument("--out",required=True,type=Path)
    a=p.parse_args();guard();a.out.mkdir(parents=True,exist_ok=False)
    bound=rank57(a.out)
    result=rank75(a.solver.resolve(),a.out)
    print(json.dumps(dict(rank57_current_bound=bound,rank75=result,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)))
if __name__=="__main__": main()
