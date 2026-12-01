"""B1009: authenticate completed rank76 scope; source-blind rank80 static candidates.
No solver call, no strategy promotion, no change to official price or registry."""
import argparse, itertools, json, os, subprocess, io, zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api, git, sha, REPO, BRANCH
from hu_b1000_frequency_priority_audit import main as audit_priority
import hu_b898_rank29_static_cohort as retained
from hu_b568_caller_rivers import hand_cell
from hu_b703_rank29_highcards import range_class

PARENT="f29cd371ab4df7594ad736a1beb8d4f7b226b2c8"
RUN=46685188001
AUDIT=46685187740
ART=15507513105
ZIP_SHA="42cde736d38f7376093d12f407a0582dea525cf59863ee4b7c9b1053278dbf1c"
MODEL="ln-iso-lmp_r_model-17pklmg"
TEMPLATE=Path("data/solver_evidence/NL2_B580_R27_LMP.zip")
DECK=[r+s for r in "23456789TJQKA" for s in "cdhs"]
FILES={
    "tools/hu_b1009_rank76_receipt_rank80_cohort.py",
    ".github/workflows/nl2-hu-b1009-rank80-cohort.yml",
    "docs/NL2_HU_B1009_R76_RECEIPT_R80_COHORT.md",
    "data/nl2_hu_b1009_rank76_log_receipt.json",
}
def read(p): return json.loads(Path(p).read_bytes())
def dump(p,r): p.write_text(json.dumps(r,sort_keys=True,ensure_ascii=False,indent=2)+"\n")
def cards(s): return {s[i:i+2] for i in range(0,len(s),2)}
def guard():
    h=os.environ["GITHUB_SHA"]
    assert os.environ["GITHUB_REPOSITORY"]==REPO
    assert os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==PARENT
    assert set(git("diff","--name-only",PARENT,h).splitlines())==FILES
    p=api("/pulls/2")
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    for path,blob in {
        "nl2_hu_model.js":"cf3682f6c04f8dae054010c8e4e192dbed31be56",
        "nl2.js":"15aee97e53a156fe073c96a120638a8a3679958f",
        "tools/hu_b671_rank80_routes.cjs":"8e21d8d28f3ba5107b733848d6a6776da2d43f62",
        "tools/hu_b898_rank29_static_cohort.py":"d22683714a5ab34eb7c672f88b7dbc5624f07e3a",
        "tools/hu_b568_caller_rivers.py":"e69bda7fe46c3dd18a48dee1bb97f965ab2813f7",
    }.items(): assert git("hash-object",path)==blob,path
    audit_priority()
    p=read("data/nl2_hu_b1000_233_approx_frequency_priority.json")
    assert [x["rank"] for x in p["rows"][:6]]==[29,57,75,76,80,83]
    r=p["rows"][4]
    assert r["model_id"]==MODEL and r["estimated_per_hand_frequency_pct"]==0.560271
def rank76(out):
    for rid in (RUN,AUDIT):
        r=api("/actions/runs/"+str(rid))
        assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(PARENT,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART))
    assert not a["expired"] and a["digest"]=="sha256:"+ZIP_SHA
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"])==(RUN,PARENT)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==ZIP_SHA and len(raw)==4433
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and set(z.namelist())=={"historical.json","current.json"}
        h=json.loads(z.read("historical.json"))
        c=json.loads(z.read("current.json"))
    receipt=read("data/nl2_hu_b1009_rank76_log_receipt.json")
    assert c==receipt["current_report_from_completed_job_log"]
    assert (h["zero_locked_river_nodes"],len(h["paired_turns"]))==(112,7)
    assert (c["distinct_texture_classes"],c["coverage_pct"],c["high_approx"])==(20,"84.833533",29)
    assert not c["current_four_size_fallback_has_measured_exact_history"]
    assert c["native_solves"]==c["cert_promotions"]==0
    (out/"b1008-original.zip").write_bytes(raw)
    dump(out/"rank76-artifact-receipt.json",dict(artifact=a,log_matches_original=True))
def universe():
    # Source-blind low-board families, motivated by retained low-board witnesses;
    # select before hand-class evaluation, never based on new solver outcomes.
    groups={"paired":{},"unpaired":{}}
    for cs in itertools.combinations(DECK[:32],3):
        flop="".join(cs)
        n=len({c[0] for c in cs})
        if n==1: continue
        g=groups["paired" if n==2 else "unpaired"]
        g.setdefault(retained.iso(flop),flop)
    return groups
def witness(flop,manifest,route):
    # IP=CO, OOP=BB. This is solely a UI/preflop upper-bound witness.
    weights=manifest["preflop_ranges"]
    dead=cards(flop)
    hs=[a+b for a,b in itertools.combinations(DECK,2) if dead.isdisjoint(cards(a+b))]
    ip=[h for h in hs if weights["ip_169"][range_class(h)]>0 and hand_cell(h,flop)[0] in route["flop"]]
    oop=[h for h in hs if weights["oop_169"][range_class(h)]>0]
    evaluations=0
    for hero in ip:
        hd=cards(hero)
        for turn in DECK:
            if turn in dead|hd: continue
            pub=flop+turn
            if hand_cell(hero,pub)[0] not in route["turn"]:continue
            used=cards(pub)|hd
            for river in DECK:
                if river in used:continue
                if evaluations>=25000:
                    return dict(status="BOUNDED_STATIC_SEARCH_INCOMPLETE",flop_ui_hands=len(ip),river_evaluations=evaluations)
                evaluations+=1
                k=hand_cell(hero,pub+river)[0]
                if k not in route["river"]:continue
                foe=next((v for v in oop if cards(v).isdisjoint(used|{river})),None)
                if foe:
                    assert len(cards(pub+river+hero+foe))==9
                    return dict(status="STATIC_POSITIVE_ONLY",flop_ui_hands=len(ip),river_evaluations=evaluations,
                        witness=dict(hero_co=hero,villain_bb=foe,turn=turn,river=river,river_action=route["river"][k],
                        assumed_weights=[weights["ip_169"][range_class(hero)],weights["oop_169"][range_class(foe)]]))
    return dict(status="NO_STATIC_WITNESS_IN_THIS_SEARCH",flop_ui_hands=len(ip),river_evaluations=evaluations)
def rank80(out):
    raw=TEMPLATE.read_bytes()
    assert sha(raw)=="d4b98b4351012d78aa62f3cd31b75228d4f7a35725584d86f633552fbf28369a"
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        manifest=json.loads(z.read("original-manifest.json"))
        job=json.loads(z.read("original-flop.job.json"))
    assert (job["pot"],job["stack"],job["rake_rate"],job["rake_cap"])==(250,9900,.05,1000)
    assert manifest["spot"]=="LMP_CO_BB"
    assert manifest["preflop_ranges"]["source"]=="ASSUMED_EXPLICIT_169CLASS"
    route=json.loads(subprocess.check_output(["node","tools/hu_b671_rank80_routes.cjs"]))
    assert all(route[k] for k in ("flop","turn","river"))
    groups=universe()
    keys=set().union(*(set(g) for g in groups.values()))
    hits,files,members=retained.inventory(keys)
    selected=[f for g in groups.values() for f in [f for k,f in g.items() if k not in hits][:4]]
    assert len(selected)<=8 and len({retained.iso(f) for f in selected})==len(selected)
    rows=[dict(flop=f,can_dispatch_native=False,certifiable=False,**witness(f,manifest,route)) for f in selected]
    result=dict(schema="NL2_B1009_R80_SOURCE_BLIND_STATIC_COHORT_V1",rank=80,model_id=MODEL,
        frequency_pct=.560271,source_template_sha256=sha(raw),route=route,
        universe=len(keys),retained_files_scanned=files,archive_members_scanned=members,
        excluded=[dict(flop=f,retained_mention=hits[k]) for g in groups.values() for k,f in g.items() if k in hits],
        selected_before_hand_evaluation=selected,rows=rows,
        native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
        limitations="Bounded static cohort only; conservative retained mentions across profiles. Missing historical dispatch receipts not cleared. Static assumed ranges/UI do not prove native reach or same-deal GTO+NL2. No native dispatch.")
    dump(out/"rank80-static-cohort.json",result)
    print(json.dumps(dict(rank=80,universe=len(keys),excluded=len(hits),selected=selected,
        positive=[r["flop"] for r in rows if r["status"]=="STATIC_POSITIVE_ONLY"],native_solves=0,cert_promotions=0)))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    guard()
    a.out.mkdir(parents=True,exist_ok=False)
    rank76(a.out)
    rank80(a.out)
    assert not git("status","--porcelain")
if __name__=="__main__":main()
