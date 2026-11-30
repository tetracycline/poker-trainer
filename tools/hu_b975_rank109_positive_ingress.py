"""B975: two new rank109 positive card/range ingress witnesses.
Freeze exact root job inputs, search recorded original identities. No native driver.
"""
import hashlib, io, itertools, json, subprocess, sys, zipfile
from pathlib import Path

from hu_b568_caller_rivers import hand_cell
from hu_b667_rank109_monotone import template_jobs
from hu_b467_river_source_gate import compact
from hu_b895_archive_r158 import coverage
from solve_hu_missing_branches import EXTRA_SPOTS

REPORT = Path("data/nl2_hu_b975_rank109_positive_ingress.json")
RANKS = "23456789TJQKA"
SUITS = "cdhs"
DECK = [r+s for r in RANKS for s in SUITS]

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def cards(s):
    return [s[i:i+2] for i in range(0,len(s),2)]

def orbit(f):
    cs=cards(f)
    assert len(cs)==3 and len(set(cs))==3 and all(c in DECK for c in cs)
    return min("".join(sorted(c[0]+dict(zip(SUITS,p))[c[1]] for c in cs))
               for p in itertools.permutations(SUITS))

def cls(h):
    a,b=sorted(h,key=lambda c:RANKS.index(c[0]),reverse=True)
    return a[0]+b[0]+("" if a[0]==b[0] else "s" if a[1]==b[1] else "o")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def candidates(report, solver, out):
    assert git("-C",str(solver),"rev-parse","HEAD")==report["solver"]
    assert git("hash-object",str(solver/"v8_build/build/pf_data.json"))==report["pf_blob"]
    assert git("hash-object","data/nl2_hu_multiboard_status_current.json")==report["registry_blob"]
    assert git("hash-object","data/nl2_hu_multiboard_prerank.json")==report["prerank_blob"]
    assert coverage()==dict(cert=158,approx=234,coverage_pct="84.700987",high_approx=30)
    route=json.loads(subprocess.check_output(["node","tools/hu_b619_utg_routes.cjs","619"]))["109"]
    old=json.loads(Path("data/nl2_hu_b973_rank109_pair_transition_upper_bound.json").read_bytes())
    assert route==old["route"] and route["id"]==report["model_id"]
    sys.path.insert(0,str(solver/"postflop/py"))
    import ranges
    ranges.SPOTS.update(EXTRA_SPOTS)
    ws=ranges.ranges("UTG_CO","gto")
    weights=[dict(zip(ranges.NAMES,w)) for w in ws]
    template=template_jobs()["root_job"]
    assert (template["oop"],template["ip"])==tuple(ranges.to_str(w) for w in ws)
    assert (template["pot"],template["stack"],template["rake_rate"],template["rake_cap"])==(650,9750,.05,1000)
    assert not template.get("locks") and template.get("hero") is None
    rows=[]
    for c in report["candidates"]:
        f,t,r=(c[k] for k in ("flop","turn","river"))
        board=f+t+r; dead=set(cards(board))
        assert len(dead)==5
        possible=list(itertools.combinations([x for x in DECK if x not in dead],2))
        hero=[h for h in possible if h[0][0]==h[1][0] and RANKS.index(h[0][0])>RANKS.index("9")
              and weights[0][cls(h)]>=.005]
        opp=[h for h in possible if weights[1][cls(h)]>=.005]
        for h in hero:
            assert [hand_cell("".join(h),board[:n])[0] for n in (6,8,10)]==c["cells"]
        assert c["cells"][0] in old["remaining_unexcluded_flop_cells"]
        assert c["cells"][0] in route["flop"] and c["cells"][1] in route["turn"]
        assert route["river"][c["cells"][2]]=="下注 ¾"
        assert (len(hero),len(opp),sum(set(h).isdisjoint(v) for h in hero for v in opp))==(
            c["hero_overpair_combos"],c["opponent_positive_combos"],c["physical_pairs"])
        h=tuple(c["witness"]["hero"]);v=tuple(c["witness"]["opponent"])
        assert h in hero and v in opp and set(h).isdisjoint(v)
        assert (weights[0][cls(h)],weights[1][cls(v)])==(1,1)
        job=dict(template,flop=f,out="result.json",extract=[dict(prefix=[],street=True),
             dict(prefix=["x","x",t],street=False,raw=True)])
        raw=compact(job)
        (out/(f+"-root-job.json")).write_bytes(raw)
        rows.append(dict(c,canonical_flop=orbit(f),job_sha256=digest(raw),
             pot=job["pot"],stack=job["stack"],actual_river_spr=9262/1626,
             native_dispatched=False,cert_eligible=False))
    assert len({c["canonical_flop"] for c in rows})==len(rows)
    return rows

def archive_inventory(rows):
    targets={c["canonical_flop"] for c in rows}
    hits=[];errors=[];counts=dict(zip=0,nested_zip=0,job=0)
    def walk(z,label,depth=0):
        for n in z.namelist():
            if n.endswith(".zip") and depth<3:
                counts["nested_zip"]+=1
                with zipfile.ZipFile(io.BytesIO(z.read(n))) as child:walk(child,label+"!"+n,depth+1)
            elif n=="job.json" or n.endswith("/job.json") or n.endswith(".job.json"):
                counts["job"]+=1
                raw=z.read(n); j=json.loads(raw)
                if not isinstance(j,dict):continue
                f=j.get("flop")
                if not isinstance(f,str) or len(f)!=6:continue
                try:k=orbit(f)
                except AssertionError:continue
                if k in targets:
                    hits.append(dict(archive=label,member=n,flop=f,turn=j.get("turn"),
                      pot=j.get("pot"),stack=j.get("stack"),hero=j.get("hero"),
                      same_root_geometry=not j.get("turn") and (j.get("pot"),j.get("stack"))==(650,9750),
                      job_sha256=digest(raw)))
    for p in sorted(Path("data/solver_evidence").rglob("*.zip")):
        try:
            with zipfile.ZipFile(p) as z:walk(z,str(p))
            counts["zip"]+=1
        except (OSError,ValueError,TypeError,RuntimeError,zipfile.BadZipFile) as e:
            errors.append(dict(path=str(p),error=str(e)[:300]))
    return dict(counts=counts,hits=hits,errors=errors,global_history_clearance=False)

def main():
    report=json.loads(REPORT.read_bytes());solver=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
    out.mkdir(parents=True,exist_ok=False)
    rows=candidates(report,solver,out)
    archive=archive_inventory(rows)
    result=dict(rank=109,rows=rows,archive_inventory=archive,coverage=coverage(),
       native_solves=0,formal_cert_promotions=0,formal_lock_additions=0,
       formal_nonpolarized_additions=0,can_dispatch_native=False,
       limitations=["Preflop support and classifier witnesses are not postflop accepted action reach.",
                    "Archived job matches are collision or reuse leads; absent matches are not global dispatch clearance."])
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(rank=109,rows=rows,archive_counts=archive["counts"],
          collision_count=len(archive["hits"]),archive_errors=len(archive["errors"]),can_dispatch_native=False)))
    assert not archive["errors"],"Archive scan incomplete; retain report and block dispatch"
if __name__=="__main__":main()
