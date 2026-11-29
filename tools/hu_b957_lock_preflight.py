#!/usr/bin/env python3
"""B957: fail closed before native dispatch on shadowed street-marginal rules.
Read only archived B954 and exact rank142 source-parent references; no solver.
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
from hu_b895_archive_r158 import coverage

ROOT = Path("data/solver_evidence/b955_b954_archive")
PIN = "abe310c3aad02dd4a7c77fb2831801fd490cf51b"
POOL = "c2d7c8a6b0dd044a5e546256207a6e46f626b083ecb598b1e6d98bb928611c4a"
REVIEW_SHA = "201c2ba8f0837cdcb070652059b6dd72c2d517b91a25a44567e2d7d9681b22a2"
BUCKETS = {"b33":"≤33%","b50":"34-55%","b75":"56-80%","b100":"81-110%"}

def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_bytes())
def git(*a): return subprocess.check_output(["git",*a],text=True).strip()
def classify(record):
    src = record.get("source", record.get("src", ""))
    m = re.fullmatch(r"NL2\.HU_facing_bet\[([123])\]\.(?:by_size\[(.+)\]|(bettor_vs_raise))", src)
    if not m: return None
    street = int(m[1])
    token = "r" if m[3] else next(k for k,v in BUCKETS.items() if v == m[2])
    return street, token

def expected(pool, street, token):
    s = pool["HU_facing_bet"][str(street)]
    x = s["bettor_vs_raise"] if token == "r" else s["by_size"][BUCKETS[token]]
    return dict(n=x["n"],fold=x["fold"]/100,raise_rate=x["raise"]/100)

def analyze(records, rules, pool):
    """Verify claimed marginal inputs and actual FIRST matching rule for each street.
    Other assumed or spot-specific first-match rules are not treated as measured.
    This is a preflight; native driver lock statistics are still mandatory afterwards.
    """
    assert len(records)==len(rules)
    assert all(a["pat"]==b["pat"] for a,b in zip(records,rules,strict=True))
    rows=[]
    for street in (1,2,3):
        for token in (*BUCKETS,"r"):
            want=expected(pool,street,token)
            target=[i for i,x in enumerate(records) if classify(x)==(street,token)]
            assert len(target)==1
            idx=target[0]; rec,rule=records[idx],rules[idx]
            assert rec["n"]==want["n"]>=500
            assert abs(rule["fold"]-want["fold"])<1e-12 and abs(rule["raise"]-want["raise_rate"])<1e-12
            # The concrete prefix encodes the actual number of street separators.
            line="x x/"*(street-1)+("b50 " if token=="r" else "")+token
            matched=[i for i,r in enumerate(rules) if re.search(r["pat"],line)]
            first=matched[0] if matched else None
            actual=classify(records[first]) if first is not None else None
            rows.append(dict(street=street,token=token,line=line,intended_rule=idx,first_rule=first,
                first_source_street=actual[0] if actual else None,matching_rule_count=len(matched),
                expected=want,actual_fold=rules[first].get("fold") if first is not None else None,
                actual_raise=rules[first].get("raise") if first is not None else None,
                correct=first==idx and actual==(street,token)))
    return rows

def assert_dispatch_safe(records,rules,pool):
    rows=analyze(records,rules,pool)
    bad=[r for r in rows if not r["correct"]]
    if bad: raise ValueError("STREET_MARGINAL_FIRST_MATCH_BLOCKED: "+str([(r["street"],r["token"]) for r in bad]))
    return rows

def main(out,solver):
    assert git("-C",str(solver),"rev-parse","HEAD")==PIN
    raw=(solver/"inputs/pool_stats.json").read_bytes();assert sha(raw)==POOL
    pool=json.loads(raw)["NL2"]
    raw=(ROOT/"rank139-review.json").read_bytes();assert sha(raw)==REVIEW_SHA
    review=json.loads(raw)
    assert review["rank"]==139 and review["shared_pair_count"]==1136 and not review["cert_eligible"]
    lock=review["policies"]["exp_oop"]["lock_provenance"]
    records,rules=lock["records"],lock["job_rules"]
    rows=analyze(records,rules,pool)
    assert len(rows)==15 and sum(not r["correct"] for r in rows)==10
    b33=next(r for r in rows if r["street"]==2 and r["token"]=="b33")
    assert b33["line"]=="x x/b33" and b33["first_source_street"]==1
    actual=lock["actual_driver_lock_stats"][rules[b33["first_rule"]]["pat"]]
    assert actual["nodes"]==1 and abs(actual["fold"]-.32)<1e-6 and abs(actual["agg"]-.132)<1e-6
    try: assert_dispatch_safe(records,rules,pool)
    except ValueError: rejected=True
    else: rejected=False
    assert rejected
    # Synthetic configuration-only regression; NOT a new native lock or strategy.
    corrected_records=[dict(x) for x in records];corrected_rules=[dict(x) for x in rules]
    for i,x in enumerate(corrected_records):
        ident=classify(x)
        if ident:
            s,t=ident
            pat=r"^(?:[^/]*/){"+str(s-1)+r"}(?:[^/]+ )?"+t+"$"
            x["pat"]=corrected_rules[i]["pat"]=pat
    assert len(assert_dispatch_safe(corrected_records,corrected_rules,pool))==15
    # Rank142: inventory exact rendered probe-parent references independently of the
    # older rank45 archive. A reference is NOT proof of matching native ancestry.
    routes=read("data/nl2_hu_b872_b866_iso_rendered_only.json")["models"]
    r142,=[r for r in routes if r["rank"]==142]
    assert r142["source_table"]=="ln-iso-iso_t_probe-1vfhv3"
    prior=read("data/solver_evidence/b953_b952_archive/report.json")
    b142=[r for r in prior["rank139_142_joint_boundary_rows"] if r["rank"]==142]
    assert len(b142)==2 and all(not r["parent_matches_original_rank45"] for r in b142)
    p=subprocess.run(["git","grep","-IlF",r142["source_table"],"--","tools","data","docs",".github/workflows"],text=True,capture_output=True)
    assert p.returncode in (0,1)
    refs=sorted(set(p.stdout.splitlines()))
    # Keep candidate references separate from authenticated raw sources.
    q=dict(rank=142,source_table=r142["source_table"],ingress=r142["primary_ingress"],
        reference_paths=refs,old_rank45_pairs=[dict(flop=r["flop"],turn=r["turn"],pairs=r["shared_arrival_pairs"]) for r in b142],
        new_authenticated_parent_count=0,dispatch_allowed=False,
        blocker="EXACT_PROBE_PARENT_REQUIRES_ORIGINAL_ROOT_AND_JOB_RECEIPTS")
    report=dict(coverage=coverage(),rank139_first_match_rows=rows,rank139_wrong_street_rows=10,
        rank139_actual_turn_b33=actual,rank139_expected_turn_b33=b33["expected"],
        old_configuration_rejected=rejected,synthetic_corrected_configuration_passed=True,
        rank142=q,native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0,
        scope="Configuration-only regression and parent-reference inventory; no native rerun; no private-card observations; no new certification.")
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("coverage","rank139_wrong_street_rows","rank139_actual_turn_b33","rank139_expected_turn_b33","old_configuration_rejected","synthetic_corrected_configuration_passed")},ensure_ascii=False))
    print("rank142 parent reference paths:",len(refs),"native dispatch: false")

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);a.add_argument("--solver",type=Path,required=True)
    x=a.parse_args();main(x.out,x.solver)
