#!/usr/bin/env python3
"""B985: immutable B984 artifact replay + historical literal-source dedup screen.
No native solves or ref writes. Only inspect ancestors of the authorized parent.
A missing literal match is not clearance of dynamic or unretained work.
"""
import hashlib, io, json, re, subprocess, sys, zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from hu_b984_rank142_saved_jobs import key, TARGET

BASE = "08cf871d63022131c8000f81e2f449ec9f2d4edf"
DIR = Path("data/solver_evidence/b985_b984_rank142")
def git(*args):
    return subprocess.check_output(["git", *args])
def sha(b):
    return hashlib.sha256(b).hexdigest()
def read(p):
    return json.loads(Path(p).read_bytes())

def main(out):
    rec=read(DIR/"receipt.json")
    raw=(DIR/"b984.zip").read_bytes()
    assert rec["head_sha"]==BASE and len(raw)==rec["zip_bytes"] and sha(raw)==rec["zip_sha256"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["b984-report.json"]
        r=json.loads(z.read("b984-report.json"))
    assert r["counts"]==rec["counts"] and r["rank"]==142
    assert not r["errors"] and r["one_third_saved_job_leads"]==0
    assert len(r["hits"])==2 and all(not x["includes_one_third_oop"] for x in r["hits"])
    assert {x["hero"] for x in r["hits"]}=={None,0}
    assert all(x["flop"]=="8s8h3d" and x["turn"]=="5s" and x["turn_oop"]==x["turn_ip"]=="50%,100%" for x in r["hits"])
    assert not r["can_dispatch_native"] and not r["cert_eligible"]
    reg=read("data/nl2_hu_multiboard_status_current.json")["records"]
    cert=[x for x in reg.values() if x["label"]=="CERT-MULTIBOARD"]
    approx=[x for x in reg.values() if x["label"]=="APPROX"]
    w=lambda rows:sum(Decimal(str(x["estimated_nl2_occurrence_opportunity_frac"])) for x in rows)
    cov=str((100*w(cert)/w(reg.values())).quantize(Decimal(".000001")))
    assert (len(cert),len(approx),cov,sum(x["estimated_nl2_occurrence_opportunity_frac"]>=.002 for x in approx))==(158,234,"84.700987",30)
    assert git("rev-parse", "HEAD^").decode().strip()==BASE
    # Enumerate both sides of raw diffs, including removed/replaced source versions,
    # along this exact ancestor chain. No branch substitution.
    scopes=[".github/workflows","tools","scripts"]
    rawlog=git("log","--format=%H","--raw","--no-abbrev","--no-renames","-m",BASE,"--",*scopes).decode()
    blobs=defaultdict(set); commit=None
    for line in rawlog.splitlines():
        if re.fullmatch("[0-9a-f]{40}",line):
            commit=line
        elif line.startswith(":") and "\t" in line:
            hdr,path=line.split("\t",1); parts=hdr.split()
            if len(parts)!=5 or not path.endswith((".py",".yml",".yaml",".js",".cjs",".sh",".json",".rs",".ps1")):continue
            for blob in parts[2:4]:
                if blob!="0"*40:blobs[blob].add((path,commit))
    assert len(blobs)>100
    # Tokenized literal flop, including separated cards or filename spellings.
    flop_re=re.compile(r"(?<![A-Za-z0-9])([83][cdhs])(?:[ _,-]{0,3})([83][cdhs])(?:[ _,-]{0,3})([83][cdhs])(?![cdhs])",re.I)
    turn_re=re.compile(r"(?<![A-Za-z0-9])5[cdhs](?![A-Za-z0-9])",re.I)
    size_re=re.compile(r"b33|33(?:\.3+)?\s*%|one.third|turn.oop|turn.sizes",re.I)
    call_re=re.compile(r"solve_hu_multiboard_100bb|pfdriver|workflow_dispatch|subgame_job",re.I)
    def norm(c):return c[0]+c[1].lower()
    hits=[];dynamic=[];unreadable=[]
    for blob,locations in sorted(blobs.items()):
        try:
            body=git("cat-file","blob",blob).decode("utf-8")
        except (UnicodeError,subprocess.CalledProcessError):
            unreadable.append(blob);continue
        lines=body.splitlines()
        positions=[]
        for i,line in enumerate(lines):
            for m in flop_re.finditer(line):
                cards=[norm(c) for c in m.groups()]
                if sorted(c[0] for c in cards)!=["3","8","8"] or len(set(c[1] for c in cards))!=3:continue
                f="".join(cards)
                # Include adjacent lines and separated turn literals, as leads only.
                context="\n".join(lines[max(0,i-8):i+9])
                turns=sorted({norm(t.group()) for t in turn_re.finditer(context) if key(f,norm(t.group()))==TARGET})
                positions.append(dict(line=i+1,flop=f,compatible_turn_literals=turns,
                    size_tokens=sorted(set(size_re.findall(context))),context=context[:1800]))
        paths=sorted({p for p,c in locations})
        refs=sorted({(p,c) for p,c in locations if c})
        if positions:
            hits.append(dict(blob_sha=blob,paths=paths,commits=refs,positions=positions))
        elif call_re.search(body) and re.search(r"ISO_BTN_CO|ISO_CO_BTN|--spot",body):
            dynamic.append(dict(blob_sha=blob,paths=paths))
    assert any(any("b458" in p.lower() for p in x["paths"]) for x in hits)
    report=dict(rank=142,base=BASE,scope=scopes,historical_text_blobs=len(blobs),
        literal_flop_leads=hits,dynamic_entrypoint_leads=dynamic,unreadable_blobs=unreadable,
        coverage_pct=cov,archived_b984_sha256=sha(raw),
        limitations=["Literal source leads do not establish actual job identity, run status or terminal policy.",
          "Historical workflow dispatch inputs and external or unretained artifacts are not exhausted.",
          "No native input cleared, no formal certification."],
        dispatch_allowed=False,cert_eligible=False,native_solves=0,formal_cert_promotions=0)
    Path(out).write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(dict(historical_text_blobs=len(blobs),literal_flop_lead_blobs=len(hits),
        literal_turn_lead_blobs=sum(any(p["compatible_turn_literals"] for p in h["positions"]) for h in hits),
        dynamic_entrypoint_lead_blobs=len(dynamic),unreadable_blobs=len(unreadable),coverage_pct=cov,
        native_solves=0,formal_cert_promotions=0)))
    assert not unreadable,"Incomplete history screen"
if __name__=="__main__":main(sys.argv[1])
