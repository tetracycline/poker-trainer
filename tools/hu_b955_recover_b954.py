"""B955: recover completed B954 native outputs, with no solver execution."""
import base64,gzip,hashlib,io,json,os,re,sys,zipfile
from pathlib import Path
from hu_b886_detached_price_candidate import api,git,sha,REPO,BRANCH
from hu_b895_archive_r158 import coverage
import hu_b954_rank139_third as prior
from hu_b470_rank73_new_rivers import audit_patterns
from hu_b483_locked_medium import proof,POOL,PIPELINE,RANGES
from hu_sequential_cfr_reach import accepted,cardkey,game_reach
from hu_b568_caller_rivers import hand_cell
from hu_trainer_route_gate import compatible,missing_visible_rows
BASE="90f55a7515f0346f75f1a07f5ea4533fabe6811d"
P=Path("data/solver_evidence/b955_b954_archive")
SOURCES={
 "rank139":(46231124622,141246924189,15298002009,"c34600d6cb5de454f04ae22bbeb24c98cab1fa6fa4c6e4d22902203fe34fad2d","failure"),
 "rank154":(46231124533,141246924139,15298450560,"5eced0e32f5ad2e4fa27f5d0f0722e7a71e2ca5fd92fcc81c2de76746e19da5f","success")}
ZERO=dict(native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,obj):p.write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+"\n")
def guard():
 h=os.environ["GITHUB_SHA"];p=api("/pulls/2")
 assert os.environ["GITHUB_REPOSITORY"]==REPO and os.environ["GITHUB_REF"]=="refs/heads/"+BRANCH
 assert git("rev-parse","HEAD")==h and git("rev-parse","HEAD^")=="8f3c1e080dd2df2c24c40822819894820b67a428"
 assert git("rev-parse",h+"^^")==BASE
 assert (p["state"],p["draft"],p["merged"],p["head"]["repo"]["full_name"],p["head"]["ref"],p["head"]["sha"])==("open",True,False,REPO,BRANCH,h)
 return h
def fetch(out):
 receipts={}
 for name,(rid,jid,aid,digest,conclusion) in SOURCES.items():
  r=api("/actions/runs/"+str(rid));j=api("/actions/jobs/"+str(jid));a=api("/actions/artifacts/"+str(aid))
  assert (r["head_sha"],r["head_branch"],r["status"],r["conclusion"])==(BASE,BRANCH,"completed",conclusion)
  assert (j["head_sha"],j["run_id"],j["status"],j["conclusion"])==(BASE,rid,"completed",conclusion)
  assert (a["workflow_run"]["id"],a["workflow_run"]["head_sha"],a["digest"],a["expired"])==(rid,BASE,"sha256:"+digest,False)
  if name=="rank139":
   steps={s["number"]:s["conclusion"] for s in j["steps"]}
   assert [steps[n] for n in (7,8,9,10)]==["success","success","failure","success"]
  raw=api("/actions/artifacts/"+str(aid)+"/zip",raw=True)
  assert sha(raw)==digest and len(raw)==a["size_in_bytes"]
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   assert z.testzip() is None
  (P/(name+".zip")).write_bytes(raw)
  receipts[name]=dict(run=r,job=j,artifact=a)
 a=api("/actions/runs/46231124459")
 assert (a["head_sha"],a["status"],a["conclusion"])==(BASE,"completed","success")
 receipts["full_audit"]=a
 dump(P/"receipts.json",receipts)
def review(solver):
 cov=coverage()
 with zipfile.ZipFile(P/"rank154.zip") as z:
  b=z.read("report.json")
 r=json.loads(b)
 assert r["head"]==BASE and r["coverage"]==cov and r["rank"]==154
 assert r["archive_count"]==613 and r["prior_indexed_price_mismatches"]==49
 assert not r["archive_scan_errors"] and not r["unduplicated_canonical_upper_bounds"]
 assert all(r[k]==v for k,v in ZERO.items())
 (P/"rank154-report.json").write_bytes(b)
 assert git("-C",str(solver),"rev-parse","HEAD")==prior.SOLVER
 raw=(solver/"inputs/pool_stats.json").read_bytes()
 assert sha(raw)==POOL
 assert sha((solver/"postflop/py/pipeline.py").read_bytes())==PIPELINE
 assert sha((solver/"postflop/py/ranges.py").read_bytes())==RANGES
 pool=json.loads(raw)["NL2"]
 packraw=prior.ARCHIVE.read_bytes();assert sha(packraw)==prior.ARCHIVE_SHA
 pack=json.loads(gzip.decompress(packraw))
 contract=read("data/nl2_hu_verified_extensions.json")["trainer_route_contract"]["routes"][prior.MODEL]
 policies={};rows={}
 with zipfile.ZipFile(P/"rank139.zip") as z:
  pre=json.loads(z.read("preflight.json"))
  assert pre["head"]==BASE and pre["coverage"]==cov and pre["dispatch_allowed"]
  assert (pre["expected_pot"],pre["expected_stack"])==(1584,9283)
  assert pre["history"]["dispatch_history_clear"]
  for s in pack["source_arrays"]:
   mode=s["version"];pin=pre["original_sources"][mode]
   aid,jid,digest=prior.PINS[mode]
   assert (pin["artifact_id"],pin["job_id"],pin["archive_sha256"])==(aid,jid,digest)
   orig=z.read(mode+"-original.zip");assert sha(orig)==digest
   with zipfile.ZipFile(io.BytesIO(orig)) as oz:
    f,=[n for n in oz.namelist() if n.endswith(prior.FLOP+"_multiboard.json")]
    t,=[n for n in oz.namelist() if n.endswith(prior.FLOP+"_xx_"+prior.TURN+".json")]
    fr,tr=oz.read(f),oz.read(t)
    assert sha(fr)==s["root_sha256"]==pin["root_sha256"]
    assert sha(tr)==s["source_sha256"]==pin["old_turn_sha256"]
    assert json.loads(fr)==s["root"] and json.loads(tr)==s["subgame"]
    old=json.loads(oz.read(t[:-5]+".job.json"))
    assert old==s["subgame_job"]
   planned=z.read(mode+"/planned.job.json");jb=z.read(mode+"/job.json");rb=z.read(mode+"/result.json")
   assert sha(planned)==pin["planned_job_sha256"]
   job=json.loads(jb);g=json.loads(rb)
   assert job==json.loads(planned)
   assert (job["pot"],job["stack"],job["flop"],job["turn"],job["line0"])==(950,9600,prior.FLOP,prior.TURN,["x","x","/"])
   assert (job["turn_oop"],job["turn_ip"],job["rake_rate"],job["rake_cap"])==(prior.MENU,old["turn_ip"],.05,1000)
   assert job.get("locks",[])==old.get("locks",[]) and job.get("hero")==old.get("hero")
   assert (g["pot"],g["stack"],g["flop"])==(950,9600,prior.FLOP)
   assert 0<=g["info"]["gto_expl_pct"]<=.5
   lock=None;block=[]
   if mode=="exp_oop":
    assert job["hero"]==0 and 0<=g["info"]["hero_gap_pct"]<=.5
    records=s["manifest"]["locks"];rules=job["locks"]
    assert [x["pat"] for x in records]==[x["pat"] for x in rules]
    assert set(g["info"]["lock_stats"])<={x["pat"] for x in rules}
    try:lock=audit_patterns(g,job,s["manifest"],pool,0)
    except (AssertionError,KeyError,ValueError) as exc:
     block.append("ORIGINAL_FULL_STREET_MARGINAL_GATE_FAILED:"+type(exc).__name__)
    # A legacy global lock must not be relabeled a measured turn-specific lock.
    matched=next((x for x in rules if re.search(x["pat"],"x x/b33")),None)
    if not (matched and lock and lock["marginal_targets"].get(matched["pat"],{}).get("street")==2 and lock["driver_tree_nodes"].get(matched["pat"],0)>0):
     block.append("NO_AUTHENTIC_MEASURED_TURN_B33_RESPONSE")
    provenance=dict(records=records,job_rules=rules,actual_driver_lock_stats=g["info"]["lock_stats"],matched_turn_rule=matched,verified_marginal_audit=lock)
   else:
    assert job.get("hero") is None and not job.get("locks") and not g["info"].get("lock_stats")
    provenance=None
   root=s["root"];sub=dict(g,line0="x x",turn=prior.TURN,rivers=list(prior.RIVERS))
   masks=game_reach(root,sub)[0];hands=sub["hands"]
   turn,=[n for n in sub["nodes"] if n["line"]=="x x/" and n["player"]==0]
   resp,=[n for n in sub["nodes"] if n["line"]=="x x/b33" and n["player"]==1]
   assert (resp["pot"],resp["bets"])==(1267,[317,0])
   fn={n["line"]:n for n in root["nodes"] if len(n["board"])==6}
   hh=accepted(fn[""],root["hands"],"x") & accepted(turn,hands,"b33")
   vv=accepted(fn["x"],root["hands"],"x") & accepted(resp,hands,"c")
   target={n["board"]:n for n in sub["nodes"] if n["line"]==prior.LINE and n["player"]==0}
   assert {b[-2:] for b in target}==set(prior.RIVERS)
   deals={};boardrows={}
   for pub,n in sorted(target.items()):
    assert (n["pot"],n["bets"])==(1584,[317,317])
    assert sub["stack"]-max(n["bets"])==9283
    route=dict(public_board=pub,actual_exact_action_line=prior.LINE,acting_seat=0)
    assert compatible(contract,route) and not missing_visible_rows(contract,route)
    pr=proof(root,sub,n,masks)
    legal={cardkey(x) for x,v in zip(hands[0],base64.b64decode(pr["compatible_action_mask_b64"],validate=True),strict=True) if v}&hh
    opp=vv & {cardkey(x) for x,w in zip(hands[1],n["w"][1],strict=True) if w>1e-4}
    public={pub[i:i+2] for i in range(0,len(pub),2)};filtered={}
    for hero in sorted(legal):
     if not public.isdisjoint(hero) or hand_cell("".join(hero),turn["board"])[0]!="low:1" or hand_cell("".join(hero),pub)[0]!="low:1":continue
     foes=["".join(v) for v in sorted(opp) if public.isdisjoint(v) and set(hero).isdisjoint(v)]
     if foes:filtered["".join(hero)]=foes
    deals[pub]=filtered;boardrows[pub]=pr
   policies[mode]=deals
   rows[mode]=dict(job_sha256=sha(jb),raw_result_sha256=sha(rb),gto_gap=g["info"]["gto_expl_pct"],hero_gap=g["info"].get("hero_gap_pct"),lock_provenance=provenance,blockers=block,board_proofs=boardrows,physical_deals=deals)
 joint={}
 for pub,heroes in policies["gto"].items():
  other=policies["exp_oop"].get(pub,{})
  joint[pub]={h:sorted(set(v)&set(other.get(h,[]))) for h,v in heroes.items() if set(v)&set(other.get(h,[]))}
 report=dict(rank=139,flop=prior.FLOP,turn=prior.TURN,coverage=cov,source_head=BASE,recovered_completed_native_outputs=2,policies=rows,joint_physical_deals=joint,shared_pair_count=sum(len(v) for m in joint.values() for v in m.values()),measured_turn_lock_verified=not rows["exp_oop"]["blockers"],terminal_displayed_action_independently_verified=False,cert_eligible=False,rank154_no_new_upper_bound=True,scope="Read-only arrival and half-pot evaluation; legacy lock provenance failures remain blockers; no inferred empirical private-card rates.",**ZERO)
 dump(P/"rank139-review.json",report)
 return report
def prepare(out,solver):
 h=guard();assert not git("status","--porcelain")
 P.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 fetch(out);r=review(solver)
 # Deterministic replay of both native outputs, never invoke the driver.
 first=(P/"rank139-review.json").read_bytes();review(solver);assert first==(P/"rank139-review.json").read_bytes()
 dump(out/"prepared.json",dict(parent=h,coverage=coverage(),files={str(p):sha(p.read_bytes()) for p in sorted(P.iterdir())},**ZERO))
 print(json.dumps({k:r[k] for k in ("rank","recovered_completed_native_outputs","shared_pair_count","measured_turn_lock_verified","cert_eligible","rank154_no_new_upper_bound")}))
def upload(out):
 h=guard();p=read(out/"prepared.json");assert p["parent"]==h and p["coverage"]==coverage()
 entries=[]
 for path,d in p["files"].items():
  assert Path(path).parent==P
  b=Path(path).read_bytes();assert sha(b)==d
  expected=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
  actual=api("/git/blobs",dict(content=base64.b64encode(b).decode(),encoding="base64"))["sha"];assert actual==expected
  entries.append(dict(path=path,mode="100644",type="blob",sha=actual))
 tree=api("/git/trees",dict(base_tree=api("/git/commits/"+h)["tree"]["sha"],tree=entries))["sha"]
 c=api("/git/commits",dict(message="B955 archive B954 native outputs and rank154 boundary with read-only provenance replay; no promotion",tree=tree,parents=[h]))
 assert c["tree"]["sha"]==tree and [x["sha"] for x in c["parents"]]==[h]
 rec=dict(p,candidate_commit=c["sha"],candidate_tree=tree,expected_sha=h,ref_updated=False,candidate_only=True,full_audit_completed=True,blobs=entries)
 dump(out/"detached-candidate.json",rec);print(json.dumps(rec))
if __name__=="__main__":
 if sys.argv[1]=="prepare":prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
 else:upload(Path(sys.argv[2]).resolve())
