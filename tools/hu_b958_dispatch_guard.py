"""B958: pre-dispatch street marginal guard for new multiboard jobs.
Existing spot-specific rules retain their precedence; only exact-street
fallbacks may be represented as the pooled street-by-size marginals.
No native solve, registry write or empirical per-private-card claim.
"""
import json
from pathlib import Path
from hu_b957_lock_preflight import classify, assert_dispatch_safe, PIN, POOL, sha, git

def validate_dispatch_locks(records, rules, pool, *, assumed):
    if len(records) != len(rules) or any(a["pat"] != b["pat"] for a,b in zip(records,rules,strict=True)):
        raise ValueError("B958: lock manifest/job mismatch")
    selected = [(a,b) for a,b in zip(records,rules,strict=True) if classify(a) is not None]
    if len(selected) != 15:
        raise ValueError("B958: expected 15 measured street/size marginals")
    # Assumed ISO/LMP has no specific history overrides. For other families
    # retain the existing explicitly sourced spot rules, but require every
    # generic fallback to match the correct street before any native dispatch.
    a,b = zip(*selected)
    rows = assert_dispatch_safe(list(a),list(b),pool)
    if assumed:
        assert_dispatch_safe(records,rules,pool)
    return rows

def regression(solver):
    from solve_hu_multiboard_100bb import make_fallbacks
    assert git("-C",str(solver),"rev-parse","HEAD") == PIN
    raw=(solver/"inputs/pool_stats.json").read_bytes()
    assert sha(raw)==POOL
    pool=json.loads(raw)["NL2"]
    outcomes=[]
    def no_base(*args):
        return [],[]
    for spot,assumed in (("ISO_BTN_CO",True),("LMP_CO_BB",True),("BTN_BB",False)):
        for ver in ("exp_oop","exp_ip"):
            rules,meta=make_fallbacks(spot,ver,pool,no_base,"8s8h3d",False)
            try:
                validate_dispatch_locks(meta,rules,pool,assumed=assumed)
            except (ValueError,AssertionError):
                rejected=True
            else:
                rejected=False
            assert rejected
            rules,meta=make_fallbacks(spot,ver,pool,no_base,"8s8h3d",True)
            rows=validate_dispatch_locks(meta,rules,pool,assumed=assumed)
            assert len(rows)==15 and all(r["correct"] for r in rows)
            outcomes.append(dict(spot=spot,version=ver,legacy_rejected=True,validated_marginals=15,
                scope="configuration only; BTN_BB base stubbed, real spot-specific precedence not certified"))
    # An unrelated manifest/rule mismatch must also fail closed.
    bad=[dict(x) for x in rules];bad[0]["pat"]="^incorrect$"
    try:
        validate_dispatch_locks(meta,bad,pool,assumed=False)
    except ValueError:
        pass
    else:
        raise AssertionError("manifest mismatch accepted")
    return outcomes

if __name__=="__main__":
    import sys
    print(json.dumps(regression(Path(sys.argv[1])),ensure_ascii=False))
