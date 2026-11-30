"""B973: rank109 structural ingress upper bound; no native work, no policy inference."""
import json
import subprocess
from collections import Counter
from itertools import combinations_with_replacement
from pathlib import Path

DATA = Path("data")
REPORT = DATA / "nl2_hu_b973_rank109_pair_transition_upper_bound.json"
RECEIPT = DATA / "solver_evidence/b973_b972_receipt.json"
RANKS = range(2, 15)
MODEL = "ln-opfr-r_model-1txz51y"


def gitblob(path):
    return subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()


def pair_label(h, b):
    """Necessary rank-only pair class, dropping flush/straight stronger-hand overrides.

    Actual TPW/MID implies this label, and actual TPG implies this label:
    vclass.fine maps pocket above board to overpair, or one matched top
    rank with J+ kicker to tp_good. Set/trips and two matched ranks
    cannot be a one-pair label. This abstraction may overcount but
    cannot exclude a real pair-to-pair transition.
    """
    u = set(b)
    top = max(b)
    m = set(h) & u
    if h[0] == h[1]:
        return "S" if m else ("TPG" if h[0] > top else "MID")
    if len(m) != 1:
        return "S" if len(m) == 2 else "OTHER"
    x, = m
    if b.count(x) >= 2:
        return "S"
    if x != top:
        return "MID"
    kicker, = (v for v in h if v != x)
    return "TPG" if kicker >= 11 else "TPW"


def compute(route):
    rows = {k: dict(rank_patterns=0, rank_combinations_checked=0,
                    flop_pair_upper_bound=0, turn_TPG_upper_bound=0)
            for k in route["flop"] if k.rsplit(":", 1)[1] in ("1", "2")}
    hands = tuple(combinations_with_replacement(RANKS, 2))
    for b in combinations_with_replacement(RANKS, 3):
        if len(set(b)) < 3:
            textures = ("paired",)
        else:
            high = max(b)
            nonmono = ("A_high" if high == 14 else "KQ_high" if high >= 12
                       else "mid_high" if high >= 10 else "low")
            textures = (nonmono, "mono")
        active = [(rows[f"{texture}:{col}"], want)
                  for texture in textures for col, want in ((1, "TPW"), (2, "MID"))
                  if f"{texture}:{col}" in rows]
        for row, _ in active:
            row["rank_patterns"] += 1
        for h in hands:
            initial = pair_label(h, b)
            pre = Counter(b + h)
            for t in RANKS:
                if max(pre.values()) > 4 or pre[t] >= 4:
                    continue
                for row, want in active:
                    row["rank_combinations_checked"] += 1
                    if initial == want:
                        row["flop_pair_upper_bound"] += 1
                        if pair_label(h, b + (t,)) == "TPG":
                            row["turn_TPG_upper_bound"] += 1
    return rows


def main():
    report = json.loads(REPORT.read_bytes())
    receipt = json.loads(RECEIPT.read_bytes())
    for path, expected in (report["source_git_blobs"] | receipt["source_git_blobs"]).items():
        assert gitblob(path) == expected, path
    assert gitblob(DATA / "nl2_hu_multiboard_status_current.json") == receipt["registry_git_blob"]
    assert gitblob(DATA / "nl2_hu_multiboard_prerank.json") == receipt["prerank_git_blob"]
    route = json.loads(subprocess.check_output(["node", "tools/hu_b619_utg_routes.cjs", "619"]))["109"]
    assert route == report["route"]
    old = json.loads((DATA / "solver_evidence/b944_b943_archive/rank109_boundary_inventory.json").read_bytes())
    assert old["route"] == route and not any(r["untested_mono_exported_turns"] for r in old["rows"])
    assert route["id"] == MODEL and route["turn"] == ["mono:0"] and route["river"] == {"mono:0": "下注 ¾"}
    rows = compute(route)
    assert rows == report["rows"]
    assert len(rows) == 11 and all(r["turn_TPG_upper_bound"] == 0 for r in rows.values())
    remaining = [k for k in route["flop"] if k not in rows]
    assert remaining == report["remaining_unexcluded_flop_cells"]
    print(json.dumps(dict(rank=109, blocked_cells=list(rows), rows=rows,
                          remaining_unexcluded=remaining, native_solves=0,
                          formal_cert_promotions=0), sort_keys=True))


if __name__ == "__main__":
    main()
