"""B972: read-only necessary-condition gate on B524 6s5h4d b33 flop.
No solver call, no b50 boundary substitution, no CERT or dispatch authorization.
"""
import hashlib, json
from pathlib import Path
from zipfile import ZipFile
from hu_sequential_cfr_reach import accepted

FLOP = "6s5h4d"
PINS = {
    "gto": ("GTO", "df887d5566b9f99505a5310b3e236205c6bfbd55b19013266fbf3e91071a442b",
            "de17031e55f77b1120a1dbf5ccf2666c941eecddc14d1dded1c50a60e138f8be",
            "1ac6d7bd850b2388d9b0a366ef807571e0ea6078d949b6fa6a0b8e50d27293c2"),
    "exp_ip": ("EXP_IP", "5725c811a63ba90be177b3c40ef3a7f240248f6cfa1ccf2096d05c18da8292e7",
               "e048449d94687e923ed86d50d520b621ebfb360b006a38141cf72522b0f09122",
               "59f838c634f0ca7f28157224b4e58e651aedf1f45fd5d8701bba2790137227a8")
}
def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def cards(s):
    return {s[i:i+2] for i in range(0,len(s),2)}

def replay(mode):
    suffix, archive_hash, job_hash, result_hash = PINS[mode]
    p = Path("data/solver_evidence") / ("NL2_B524_R8_6S5H4D_" + suffix + ".zip")
    assert sha(p.read_bytes()) == archive_hash
    prefix = "solver/postflop/out/BTN_BB/" + mode + "/" + FLOP + "_multiboard"
    with ZipFile(p) as z:
        assert z.testzip() is None
        job_raw, root_raw = z.read(prefix + ".job.json"), z.read(prefix + ".json")
    assert (sha(job_raw),sha(root_raw)) == (job_hash,result_hash)
    job, root = json.loads(job_raw),json.loads(root_raw)
    assert (job["flop"],job["pot"],job["stack"]) == (FLOP,550,9750)
    assert job["flop_oop"] == "33%,50%,75%,100%"
    assert (root["pot"],root["stack"]) == (550,9750)
    assert 0 <= root["info"]["gto_expl_pct"] <= .5
    if mode == "exp_ip":
        assert job["hero"] == 1 and job["locks"] and root["info"]["lock_stats"]
        assert 0 <= root["info"]["hero_gap_pct"] <= .5
    else:
        assert not job.get("locks") and not root["info"].get("lock_stats")
    a, = [n for n in root["nodes"] if n["line"] == "" and n["player"] == 0 and cards(n["board"]) == cards(FLOP)]
    b, = [n for n in root["nodes"] if n["line"] == "b33" and n["player"] == 1 and n["board"] == a["board"]]
    assert (a["pot"],a["bets"],b["pot"],b["bets"]) == (550,[0,0],732,[182,0])
    assert "b33" in a["acts"] and "c" in b["acts"]
    masks = [accepted(a,root["hands"],"b33"),accepted(b,root["hands"],"c")]
    masks = [{h for h in s if cards(FLOP).isdisjoint(h)} for s in masks]
    assert not any(n["line"] == "b33 c/" for n in root["nodes"])
    return masks

def main():
    g, e = replay("gto"),replay("exp_ip")
    both = [g[i] & e[i] for i in (0,1)]
    pairs = sum(set(h).isdisjoint(v) for h in both[1] for v in both[0])
    assert ([len(s) for s in g],[len(s) for s in e],[len(s) for s in both],pairs) == ([7,125],[0,101],[0,11],0)
    print(json.dumps(dict(ranks=[106,107],flop=FLOP,gto=[len(s) for s in g],nl2_partial=[len(s) for s in e],common=[len(s) for s in both],common_physical_pairs=pairs,scope="B524 exact original flop only; unfiltered necessary upper bound before texture/turn/river. No b33 boundary export.",native_reruns=0,formal_cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0),sort_keys=True))
if __name__ == "__main__":
    main()
