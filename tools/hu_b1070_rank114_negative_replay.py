"""Independently replay B1069 from its original ZIP, never run a native solver.
Usage: python tools/hu_b1070_rank114_negative_replay.py /path/to/B1069.zip
"""
import collections
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

receipt = json.loads(Path("data/solver_evidence/b1070_rank114_b1069_negative/classification.json").read_text())
sha = lambda x: hashlib.sha256(x).hexdigest()
raw = Path(sys.argv[1]).read_bytes()
assert sha(raw) == receipt["artifact"]["sha256"] and len(raw) == receipt["artifact"]["size_bytes"]
z = zipfile.ZipFile(io.BytesIO(raw))
assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
for n,h in receipt["native_files"].items():
    assert sha(z.read("native/"+n)) == h, n
read = lambda n: json.loads(z.read("native/"+n))
f,g,j,q = map(read, ("flop/result.json","3d-gto/result.json","3d-gto/job.json","proof.json"))
root_raw = z.read("b1068.zip")
assert sha(root_raw) == receipt["root_archive_sha256"]
root = zipfile.ZipFile(io.BytesIO(root_raw))
assert root.testzip() is None
for n in ("flop/job.json","flop/result.json","root-checkpoint.json"):
    assert z.read("native/"+n) == root.read("native/"+n)
assert (q["rank"],q["model"],q["spot"],q["actor"],q["line"],q["flop"]) == (114,"ln-iso-lmp_r_model-asilzt","LMP_CO_BB",0,"x x/x b66 c/","Jc3h2c")
assert (j["flop"],j["turn"],j["pot"],j["stack"],j["line0"],j["turn_ip"]) == ("Jc3h2c","3d",250,9900,["x","x","/"],"33%,66%,100%")
for x,expected in ((f,receipt["root_exploitability_pct"]),(g,receipt["turn_exploitability_pct"])):
    assert (x["flop"],x["pot"],x["stack"]) == ("Jc3h2c",250,9900)
    assert x["info"]["gto_expl_pct"] == expected and 0 <= expected <= .5 and not x["info"].get("lock_stats")
assert abs(9735/580/17.044-1)<.05
def key(h):
    return tuple(sorted((h[:2],h[2:4])))
def node(game,line,board):
    a=[n for n in game["nodes"] if n["line"]==line and n["board"]==board]
    assert len(a)==1
    return a[0]
def accepted(game,n,act):
    seat=n["player"]; hands=game["hands"][seat]; N=len(hands); i=n["acts"].index(act)
    assert len(n["strat"])==N*len(n["acts"]) and len(n["w"][seat])==N
    out=set()
    for k,h in enumerate(hands):
        if n["w"][seat][k]<=1e-4: continue
        v=[max(0.,float(n["strat"][a*N+k])) for a in range(len(n["acts"]))]
        s=sum(v)
        if s<=0: continue
        v=[p/s for p in v]; best=max(range(len(v)),key=lambda a:v[a])
        if best==i or (v[i]>=.4-1e-7 and v[i]>=.7*v[best]-1e-7): out.add(key(h))
    return out
fb="2c3hJc"; tb=fb+"3d"
f0=node(f,"",fb); f1=node(f,"x",fb); parent=node(f,"x x/",tb)
t0=node(g,"x x/",tb); t1=node(g,"x x/x",tb); t2=node(g,"x x/x b66",tb)
assert [(n["player"],n["pot"],n["bets"]) for n in (f0,f1,parent,t0,t1,t2)] == [(0,250,[0,0]),(1,250,[0,0]),(0,250,[0,0]),(0,250,[0,0]),(1,250,[0,0]),(0,415,[0,165])]
for seat,k in enumerate(("oop_w","ip_w")):
    assert j[k]==[[h,w] for h,w in zip(f["hands"][seat],parent["wr"][seat]) if w>1e-4]
hero=accepted(f,f0,"x") & accepted(g,t0,"x") & accepted(g,t2,"c")
vill=accepted(f,f1,"x") & accepted(g,t1,"b66")
assert (len(hero),len(vill))==(receipt["strict_hero_prior"],receipt["strict_villain_prior"])
rows=[]; t=q["turns"][0]
assert t["turn"]=="3d" and not t["nl2"] and not t["common"]
for b,v in t["gto"].items():
    n=node(g,q["line"],b)
    assert (n["player"],n["pot"],n["bets"])==(0,580,[165,165]) and b[:8]==tb
    dead={b[i:i+2] for i in range(0,len(b),2)}
    live=[{key(h) for h,w in zip(g["hands"][s],n["w"][s]) if w>1e-4 and dead.isdisjoint(key(h))} & prior for s,prior in enumerate((hero,vill))]
    assert live[0]=={tuple(h) for h in v["prior_hero"]} and live[1]=={tuple(h) for h in v["prior_villain"]}
    # All river actions included: zero disjoint physical pairs even before hand-cell/action filtering.
    pairs=sum(set(h).isdisjoint(o) for h in live[0] for o in live[1])
    assert pairs==v["reach"]["compatible_hole_card_pairs"]==0
    assert v["reach"]["strict_legal_combos"]==0 and v["reach"]["status"]=="ZERO_JOINT_REACH"
    rows.append(dict(board=b,hero_prior=len(live[0]),villain_prior=len(live[1]),physical_pairs=pairs))
assert len(rows)==16 and rows==receipt["rows"]
assert set(t["gto"])=={n["board"] for n in g["nodes"] if n["line"]==q["line"]}
assert q["selected"] is None and q["native_calls"]==["root-replay","3d-gto"]
assert not any("exp_oop" in n for n in z.namelist())
print(json.dumps(dict(status=receipt["status"],strict_hero_prior=len(hero),strict_villain_prior=len(vill),rows=rows),indent=2))
