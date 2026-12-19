"""Levels 16-30 for Ring Twist: 'challenge' levels with a twist limit (par + 1).
Kept only if a naive one-colour-at-a-time player needs at least par + 3 twists,
so the limit forces planning. python3 -I hardgen.py  (appends to levels.json)"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from levelgen import make, ok_start, clear, groups
import subprocess
def csolve(lv):
    us=groups(lv); inp=f"{lv['S']} {len(lv['rings'])} {len(us)}\n"+"\n".join(" ".join(map(str,r)) for r in lv['rings'])+"\n"+"\n".join(f"{len(u)} "+" ".join(map(str,u)) for u in us)
    p=int(subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)),'fastsolve')],input=inp,capture_output=True,text=True,timeout=60).stdout.strip())
    return (None,None) if p<0 else (p,None)

def naive(lv):
    S = lv['S']; R = len(lv['rings']); rings = [r[:] for r in lv['rings']]; offs = [0]*R
    units = groups(lv); locked = lv.get('locked', [])
    ref = locked[0] if locked else units[0][0]
    n = 0
    for _ in range(64):
        if all(c < 0 for row in rings for c in row): return n
        # pick the colour still on the reference ring with fewest moves needed
        best = None
        for i, c in enumerate(rings[ref]):
            if c < 0: continue
            spoke = (i + offs[ref]) % S
            moves = []; okc = True
            for u in units:
                if ref in u: continue
                r0 = u[0]
                pos = [j for j, x in enumerate(rings[r0]) if x == c]
                if not pos: okc = False; break
                k = (spoke - pos[0] - offs[r0]) % S
                moves.append((u, k))
            if not okc: continue
            cost = sum(1 for _, k in moves if k)
            if best is None or cost < best[0]: best = (cost, moves)
        if best is None: return 99
        for u, k in best[1]:
            if not k: continue
            for r in u: offs[r] = (offs[r] + k) % S
            n += 1
            rings, _ = clear(rings, offs, S)
    return 99

SPECS = [  # R, S, colours, locked, links, dup, par range
 (3, 8, 5, (), (), 0, (5, 8)),
 (3, 8, 6, (), (), 0, (6, 9)),
 (4, 6, 4, (), (), 0, (6, 9)),
 (3, 8, 6, (), (), 1, (6, 9)),
 (4, 8, 5, (1,), (), 0, (6, 9)),
 (4, 8, 5, (), ((0, 2),), 0, (6, 9)),
 (3, 8, 7, (), (), 0, (7, 10)),
 (4, 8, 6, (), (), 0, (7, 10)),
 (4, 8, 5, (3,), ((0, 1),), 0, (6, 10)),
 (4, 8, 6, (), (), 1, (7, 11)),
 (4, 8, 7, (), (), 0, (8, 11)),
 (4, 8, 6, (0,), ((1, 2),), 0, (7, 11)),
 (4, 8, 7, (), (), 1, (8, 12)),
 (4, 8, 7, (2,), ((0, 3),), 0, (8, 12)),
 (4, 8, 8, (), (), 0, (8, 12)),
]
here = os.path.dirname(os.path.abspath(__file__))
base = [l for l in json.load(open(os.path.join(here, 'levels.json'))) if l['n'] <= 15]
out = []
for idx, (R, S, c, lk, ln, dup, (lo, hi)) in enumerate(SPECS):
    n = 16 + idx; t0 = time.time(); got = None
    cands = []
    for seed in range(1, 1500):
        if time.time() - t0 > 35: break
        lv = make(R, S, c, lk, ln, dup, seed=n*10000+seed)
        if not ok_start(lv): continue
        par, path = csolve(lv)
        if par is None or not (lo <= par <= hi + 4): continue
        nv = naive(lv)
        if nv < par + 1: continue
        cands.append((nv - par, par, seed, lv, nv))
        if nv >= par + 3 and lo <= par <= hi: break
    if cands:
        cands.sort(key=lambda x: (-x[0], -x[1]))
        _, par, seed, lv, nv = cands[0]
        lv.update(n=n, par=par, limit=par+1, naive=nv, tip='limit' if n == 16 else '', seed=n*10000+seed)
        got = lv
    if not got: sys.exit(f'no level for {n}')
    print(f'level {n}: R{R} S{S} c{c} par {got["par"]} limit {got["limit"]} naive {got["naive"]} ({time.time()-t0:.0f}s)', file=sys.stderr)
    out.append(got)
json.dump(base + out, open(os.path.join(here, 'levels.json'), 'w'))
