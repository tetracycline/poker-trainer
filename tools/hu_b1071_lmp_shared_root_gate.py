"""Replay the B1068 original root only; no solver or registry mutation."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

SHA = '8a2cbb6d1c734e197d13020cf563fecb10d8febc8ff788ba0ceed2b3a55d9dd9'
PINS = {
    'native/flop/job.json': '86f050772590039e6ba3226c9efed558ec7cb234e06b07523dad3d8ae3f8aff1',
    'native/flop/result.json': 'f0f61a2adea77fc0fc5e713e424d1348629f19351b01347f26230a676aab9100',
    'native/root-checkpoint.json': '81efe281d520cfe4ae0432cc843d8b684d1a77ad295a61b799e79abbd89e8e5b',
    'preflight.json': 'a8198eb6e1ad762f900951e20eb90bb40e35c137443a4178f14a57ec06c65a0b',
}
def sha(b):
    return hashlib.sha256(b).hexdigest()

def replay(path):
    raw = Path(path).read_bytes()
    assert len(raw) == 9217647 and sha(raw) == SHA
    with ZipFile(path) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
        for name, digest in PINS.items():
            assert sha(z.read(name)) == digest, name
        j, g, c, p = [json.loads(z.read(n)) for n in PINS]
    assert (j['flop'],g['flop'],j['pot'],g['pot'],j['stack'],g['stack']) == ('Jc3h2c','Jc3h2c',250,250,9900,9900)
    assert c['head'] == p['head'] == '81a868e097248098abce33f9a07575e44ca67010'
    assert c['rank'] == 114 and p['can_dispatch_native'] and c['root_job_sha256'] == PINS['native/flop/job.json'] and c['root_result_sha256'] == PINS['native/flop/result.json']
    assert j['flop_oop'] == j['flop_ip'] == '33%,50%,75%,100%'
    assert not j.get('locks') and j.get('hero') is None and not g['info'].get('lock_stats')
    assert 0 <= g['info']['gto_expl_pct'] <= .5
    def node(line):
        n, = [n for n in g['nodes'] if n['line'] == line and n['board'] == '2c3hJc']
        return n
    def accepted(n, action):
        seat = n['player']; hands = g['hands'][seat]; N = len(hands); i = n['acts'].index(action)
        assert len(n['strat']) == N*len(n['acts']) and len(n['w'][seat]) == N
        out = set()
        for k,h in enumerate(hands):
            if n['w'][seat][k] <= 1e-4:
                continue
            v = [max(0.,float(n['strat'][a*N+k])) for a in range(len(n['acts']))]
            total = sum(v)
            if total <= 0:
                continue
            v = [x/total for x in v]; best = max(range(len(v)),key=lambda a:v[a])
            if best == i or (v[i]>=.4-1e-7 and v[i]>=.7*v[best]-1e-7):
                key = tuple(sorted((h[:2],h[2:4])))
                assert len(set(key)) == 2 and set(key).isdisjoint({'2c','3h','Jc'})
                out.add(key)
        return out
    a,b = node(''),node('b33')
    assert (a['player'],a['pot'],a['bets'],b['player'],b['pot'],b['bets']) == (0,250,[0,0],1,333,[83,0])
    oop,ip = accepted(a,'b33'),accepted(b,'c')
    pairs = sum(set(h).isdisjoint(v) for h in oop for v in ip)
    bounds = sorted([n['line']+' '+n['board'] for n in g['nodes'] if len(n['board'])==8])
    assert (len(oop),len(ip),pairs,bounds)==(0,2,0,['x x/ 2c3hJc3d'])
    return dict(schema='NL2_B1071_R116_R118_SHARED_ROOT_REPLAY_V1',source_run=47550230139,source_artifact=15946076935,source_zip_sha256=SHA,source_zip_bytes=len(raw),native_members=PINS,flop='Jc3h2c',root_pot_chips=250,root_stack_chips=9900,flop_bet_chips=83,flop_call_pot_chips=416,root_exploitability_pct=g['info']['gto_expl_pct'],strict_oop_b33=len(oop),strict_ip_call=len(ip),strict_ip_call_hands=sorted(''.join(h) for h in ip),disjoint_physical_pairs=pairs,exported_turn_boundaries=bounds,affected_ranks=[116,118],status='BLOCKED_ZERO_STRICT_FLOP_JOINT_GTO_REACH',rank115='PREEXISTING_RENDERED_GEOMETRY_BLOCK_NOT_RECLASSIFIED',scope='This exact original LMP root and strict b33-call path only; downstream turn/river policy not exported or evaluated; no global rank exhaustion or mixed-frequency impossibility.',native_solves=0,cert_promotions=0,formal_lock_additions=0,formal_nonpolarized_additions=0)

if __name__ == '__main__':
    print(json.dumps(replay(sys.argv[1]),indent=2,sort_keys=True))
