"""B962: archive already audited B961 artifact and independently distinguish note prices; never solve or move a ref."""
import base64,hashlib,io,json,os,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
BASE="70be4809e55e14235d3d42f0bb6136d0eb62c48a"
RUN=46264401145
AUDIT=46264401024
JOB=141351008034
ART=15311159299
DIGEST="f510345e98e997a8829213e48b822b11a5fc287e87d8c9932503806819159816"
PREFIX=Path("data/solver_evidence/b962_b961_archive")
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
def guard():
    h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
    assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
    assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")==BASE
    assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
    return h
def prepare(out):
    h=guard();cov=coverage();assert not git("status","--porcelain")
    runs={str(i):api("/actions/runs/"+str(i)) for i in (RUN,AUDIT)}
    for r in runs.values():assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed","success")
    a=api("/actions/artifacts/"+str(ART));j=api("/actions/jobs/"+str(JOB))
    assert (a["name"],a["digest"],a["expired"],a["size_in_bytes"])==("B961-chip-accounting","sha256:"+DIGEST,False,2854)
    assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["workflow_run"]["head_branch"])==(RUN,BASE,BRANCH)
    assert (j["run_id"],j["head_sha"],j["name"],j["status"],j["conclusion"])==(RUN,BASE,"review","completed","success")
    assert all(x["conclusion"]=="success" for x in j["steps"])
    for p in ("tools/hu_b961_chip_accounting.cjs",".github/workflows/nl2-hu-b961-exact-chip-diagnosis.yml"):
        assert git("hash-object",p)==git("rev-parse",BASE+":"+p)
    raw=api("/actions/artifacts/"+str(ART)+"/zip",raw=True)
    assert sha(raw)==DIGEST and len(raw)==a["size_in_bytes"]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and z.namelist()==["b961-chip-accounting.json"]
        rb=z.read("b961-chip-accounting.json")
    r=json.loads(rb)
    assert all(r[k]==v for k,v in ZERO.items())
    from decimal import Decimal as D
    rows={x["rank"]:x for x in r["rows"]}
    assert set(rows)=={148,152}
    for rank,drift,root,pot,stack in [(148,-9.8955,[9.5,96],35.625,73.042),(152,-1,[6,97],32,83)]:
        x=rows[rank];f=x["live_facts"]
        assert [f["root"]["pot"],f["root"]["stack"]]==root
        assert [f["pot"],f["stack"]]==[pot,stack]
        assert abs(x["stack_drift"]-drift)<1e-8
        assert not x["cert_eligible"] and not x["can_dispatch_native"] and not x["exact_source_size_authenticated"]
    # The actual note is an illustrative rounded example, not a native source receipt.
    note148=" ".join(rows[148]["source"]["notes"])
    assert all(t in note148 for t in ("33%","3.1bb","66%","10.4bb","26.1bb"))
    note152=" ".join(rows[152]["source"]["notes"])
    assert all(t in note152 for t in ("33%","2bb","8bb"))
    def settled(root,stack,*paid):
        q=sum(map(D,paid),D(0))
        return {"pot_bb":str(D(root)+2*q),"stack_bb":str(D(stack)-q)}
    # Do not choose between rounded note, exact literal percentages or fractions.
    f=D("9.5")*D(".33");t=(D("9.5")+2*f)*D(".66")
    old=json.loads(Path("data/nl2_hu_b874_b873_rank152_report.json").read_bytes())
    assert old["rank"]==152 and old["positive_distinct_flops"]==0 and old["native_solves"]==0
    for x in old["rows"]:
        assert x["gto"]["line"]=="b75 r c/x" and x["gto"]["actual_pot_stack"]==[33,83.5]
        assert x["status"]=="BLOCKED_NO_DUAL_EXACT_SOURCE"
    scenarios={"rank148":{"displayed_rounded_note":settled("9.5","96","3.1","10.4"),
        "literal_33_66_percent_no_chip_rounding":settled("9.5","96",str(f),str(t)),
        "generic_one_third_one_half":rows[148]["hypothetical_conserved_scenarios"][0],
        "disposition":"BLOCKED_NATIVE_SIZE_NOT_AUTHENTICATED"},
      "rank152":{"note_first_bet_bb":2,"historical_first_bet_bb":4.5,
        "historical_b75_flops":[x["flop"] for x in old["rows"]],
        "note_raise_to_amount":"UNKNOWN","disposition":"BLOCKED_DIFFERENT_FIRST_BET_AND_UNKNOWN_RAISE_TO"},
      "coverage":cov,**ZERO}
    PREFIX.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    (PREFIX/"b961.zip").write_bytes(raw);(PREFIX/"report.json").write_bytes(rb)
    dump(PREFIX/"price-boundaries.json",scenarios)
    dump(PREFIX/"receipts.json",dict(runs=runs,artifact=a,job=j,coverage=cov,scope="Verified B961 diagnostic ZIP; illustrative note and native size remain distinct; no new native or CERT",**ZERO))
    dump(out/"prepared.json",dict(parent=h,coverage=cov,files={str(p):sha(p.read_bytes()) for p in sorted(PREFIX.iterdir())},**ZERO))
def upload(out):
    h=guard();p=json.loads((out/"prepared.json").read_bytes())
    assert p["parent"]==h and p["coverage"]==coverage() and len(p["files"])==4
    assert not git("diff","--name-only")
    entries=[]
    for path,d in p["files"].items():
        assert Path(path).parent==PREFIX
        b=Path(path).read_bytes();assert sha(b)==d
        expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
        actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"];assert actual==expected
        entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
    tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
    c=api("/git/commits",dict(message="B962 archive audited B961 chip diagnosis and note/native boundary; no promotions",tree=tree,parents=[h]))
    assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
    rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
    dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":{"prepare":prepare,"upload":upload}[sys.argv[1]](Path(sys.argv[2]).resolve())
