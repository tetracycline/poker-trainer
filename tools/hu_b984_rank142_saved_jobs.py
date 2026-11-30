#!/usr/bin/env python3
"""B984: archived B983 and targeted saved-native-job inventory, never dispatch."""
import gzip, hashlib, io, itertools, json, re, sys, zipfile
from decimal import Decimal
from pathlib import Path

ROOT=Path("data/solver_evidence")
DIR=ROOT/"b984_b983_rank142"
def sha(b): return hashlib.sha256(b).hexdigest()
def compact(x): return json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()
def cards(s): return [s[i:i+2] for i in range(0,len(s),2)]
def key(f,t):
    if not isinstance(f,str) or not isinstance(t,str) or len(f)!=6 or len(t)!=2: return None
    c=cards(f+t)
    if len(set(c))!=4 or any(x[0] not in "23456789TJQKA" or x[1] not in "cdhs" for x in c): return None
    return min(("".join(sorted(x[0]+m[x[1]] for x in c[:3])),c[3][0]+m[c[3][1]])
               for p in itertools.permutations("cdhs") for m in [dict(zip("cdhs",p))])
TARGET=key("8s8h3d","5s")
def third(menu):
    if not isinstance(menu,str): return False
    return any(abs(float(v)-100/3)<.5 for v in re.findall(r"(\d+(?:\.\d+)?)\s*%",menu))
def main(out):
    rec=json.loads((DIR/"receipt.json").read_bytes())
    raw=(DIR/"b983.zip").read_bytes()
    assert len(raw)==rec["zip_bytes"] and sha(raw)==rec["zip_sha256"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and set(z.namelist())=={"route.json","report.json"}
        r=json.loads(z.read("report.json"))
        assert r["exact_primary_ingress_pairs"]==r["prior_joint_arrival_pairs"]==4544
        assert len(r["candidate_rivers"])==37 and not r["dispatch_allowed"] and not r["cert_eligible"]
        assert sum(x["pairs"] for x in r["route_cells"])==4544
    raw=Path(rec["source_pack"]).read_bytes()
    assert sha(raw)==rec["source_pack_sha256"]
    pack=json.loads(gzip.decompress(raw))
    assert (pack["flop"],pack["turn"],pack["source_run_id"])==("8s8h3d","5s",rec["source_run_original"])
    for s in pack["source_arrays"]:
        p=rec["original_artifacts"][s["version"]]
        assert sha(compact(s["root"]))==s["root_sha256"]==p["root_sha256"]
        assert sha(compact(s["subgame"]))==s["source_sha256"]==p["subgame_sha256"]
        j=s["subgame_job"];root=s["root"]
        assert (j["pot"],j["stack"],j["line0"],j["turn_oop"],j["turn_ip"])==(950,9600,["x","x","/"],"50%,100%","50%,100%")
        n,=[n for n in root["nodes"] if n["line"]=="x x/" and n["board"].endswith("5s")]
        for i,k in enumerate(("oop_w","ip_w")):
            assert j[k]==[[h,w] for h,w in zip(root["hands"][i],n["wr"][i],strict=True) if w>1e-4]
    reg=json.loads(Path("data/nl2_hu_multiboard_status_current.json").read_bytes())["records"]
    rows=list(reg.values());cert=[x for x in rows if x["label"]=="CERT-MULTIBOARD"];approx=[x for x in rows if x["label"]=="APPROX"]
    weight=lambda seq:sum(Decimal(str(x["estimated_nl2_occurrence_opportunity_frac"])) for x in seq)
    cov=str((100*weight(cert)/weight(rows)).quantize(Decimal(".000001")))
    assert (len(cert),len(approx),cov,sum(x["estimated_nl2_occurrence_opportunity_frac"]>=.002 for x in approx))==(158,234,"84.700987",30)
    hits=[];errors=[];counts=dict(zip=0,nested_zip=0,job=0,source_pack=0,plain_job=0)
    def inspect(j,label,raw):
        counts["job"]+=1
        if not isinstance(j,dict) or key(j.get("flop"),j.get("turn"))!=TARGET:return
        if (j.get("pot"),j.get("stack"),j.get("line0"))!=(950,9600,["x","x","/"]):return
        hits.append(dict(path=label,sha256=sha(raw),flop=j["flop"],turn=j["turn"],hero=j.get("hero"),
                         turn_oop=j.get("turn_oop"),turn_ip=j.get("turn_ip"),includes_one_third_oop=third(j.get("turn_oop"))))
    def walk(z,label,depth=0):
        for n in z.namelist():
            if n.endswith(".zip"):
                if depth>=4:raise ValueError("nested ZIP depth limit")
                counts["nested_zip"]+=1
                with zipfile.ZipFile(io.BytesIO(z.read(n))) as child:walk(child,label+"!"+n,depth+1)
            elif n.endswith("job.json"):
                b=z.read(n);inspect(json.loads(b),label+"!"+n,b)
    for p in sorted(ROOT.rglob("*.zip")):
        try:
            with zipfile.ZipFile(p) as z:walk(z,str(p))
            counts["zip"]+=1
        except (OSError,ValueError,TypeError,RuntimeError,zipfile.BadZipFile) as e:errors.append([str(p),str(e)[:300]])
    for p in sorted(ROOT.rglob("*job.json")):
        try:
            b=p.read_bytes();inspect(json.loads(b),str(p),b);counts["plain_job"]+=1
        except (OSError,ValueError,TypeError) as e:errors.append([str(p),str(e)[:300]])
    # Named board source packs only, not a claim that every gzip has been exhausted.
    for p in sorted(ROOT.rglob("*.json.gz")):
        if not re.search(r"8[CDHS]_?8[CDHS]_?3[CDHS]|8[CDHS]_?3[CDHS]_?8[CDHS]|3[CDHS]_?8[CDHS]_?8[CDHS]",p.name,re.I):continue
        try:
            obj=json.loads(gzip.decompress(p.read_bytes()))
            if isinstance(obj,dict):
                for s in obj.get("source_arrays",[]):
                    j=s.get("subgame_job")
                    if isinstance(j,dict):inspect(j,str(p)+"!"+str(s.get("version")),compact(j))
            counts["source_pack"]+=1
        except (OSError,ValueError,TypeError) as e:errors.append([str(p),str(e)[:300]])
    assert any(x["path"].startswith(rec["source_pack"]+"!") for x in hits)
    result=dict(rank=142,coverage_pct=cov,counts=counts,hits=hits,errors=errors,
                one_third_saved_job_leads=sum(x["includes_one_third_oop"] for x in hits),
                limitations=["Only saved ZIP job JSON, plain job JSON and named board gzip packs; historical workflow and unretained artifact clearance not established.",
                             "A matching job is a reuse lead, not necessarily completed or validated. No terminal policy or corrected lock provenance is inferred."],
                can_dispatch_native=False,cert_eligible=False,native_solves=0,formal_cert_promotions=0)
    Path(out).write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="hits"}))
    assert not errors,"Incomplete inventory; no dispatch"
if __name__=="__main__":main(sys.argv[1])
