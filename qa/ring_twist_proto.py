# Lena QA for the Ring Twist prototype (headless Chromium, touch-size viewports).
# Usage: python3 -I qa/ring_twist_proto.py prototypes/ring-twist /tmp/shots
# Plays all 15 levels to the win card with real pointer drags following the solver's route,
# checks par = solver par, tap-to-turn, locked-ring refusal, undo, no JS errors, no overflow.
import sys, os, json, math
from playwright.sync_api import sync_playwright
D = os.path.abspath(sys.argv[1]); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LV = json.load(open(os.path.join(D, 'levels.json')))
URL = 'file://' + D + '/index.html'
res = []
def rec(n, ok, info=''):
    res.append(ok); print('PASS' if ok else 'FAIL', n, info, flush=True)

def drag(pg, g, ring, k):
    S = g['S']
    if k > S // 2: k -= S
    mid = g['R0'] + (ring + 0.5) * g['RW']
    a0 = -math.pi / 2 + math.pi / S          # start between two tiles' centres is fine; ring found by radius
    steps = max(6, abs(k) * 6)
    a1 = a0 + k * 2 * math.pi / S
    pg.mouse.move(g['x'] + mid * math.cos(a0), g['y'] + mid * math.sin(a0)); pg.mouse.down()
    for i in range(1, steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pg.mouse.move(g['x'] + mid * math.cos(a), g['y'] + mid * math.sin(a))
    pg.mouse.up(); pg.wait_for_timeout(60)

with sync_playwright() as p:
    b = p.chromium.launch()
    for (w, h) in [(360, 740), (412, 915)]:
        tag = f'{w}x{h}'
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=True)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        pg.goto(URL); pg.wait_for_timeout(500)
        rec(f'{tag} opens on level 1 with tutorial tip', pg.evaluate('RT.level') == 1 and 'Drag a ring' in pg.inner_text('#tip'))
        pg.screenshot(path=f'{OUT}/rt_{tag}_L1.png')
        # tap-to-turn: a plain tap turns one step and counts one twist, then undo restores
        g = pg.evaluate('RT.geom()'); mid = g['R0'] + 0.5 * g['RW']
        before = pg.evaluate('RT.offs()')
        pg.mouse.click(g['x'], g['y'] - mid); pg.wait_for_timeout(60)
        after = pg.evaluate('RT.offs()')
        ok_tap = after[0] == (before[0] + 1) % g['S'] and pg.evaluate('RT.twists') == 1
        pg.click('#bUndo'); pg.wait_for_timeout(60)
        rec(f'{tag} tap turns one step; Undo restores', ok_tap and pg.evaluate('RT.offs()') == before and pg.evaluate('RT.twists') == 0)
        for lv in LV:
            n = lv['n']
            pg.evaluate(f'RT.load({n})'); pg.wait_for_timeout(80)
            g = pg.evaluate('RT.geom()')
            ok = True
            if lv['locked']:
                r = lv['locked'][0]; m = g['R0'] + (r + 0.5) * g['RW']
                o0 = pg.evaluate('RT.offs()')
                drag(pg, g, r, 1)
                ok = pg.evaluate('RT.offs()') == o0 and pg.evaluate('RT.twists') == 0
                rec(f'{tag} L{n} locked ring refuses to turn', ok)
            for ring, k in lv['solution']:
                drag(pg, g, ring, k)
            pg.wait_for_timeout(700)
            won = pg.is_visible('#win') and not pg.eval_on_selector('#win', 'e=>e.classList.contains("hidden")')
            stars = pg.eval_on_selector_all('#winStars span:not(.off)', 'e=>e.length') if won else 0
            tw = pg.evaluate('RT.twists')
            ov = pg.evaluate('document.documentElement.scrollWidth > innerWidth || document.documentElement.scrollHeight > innerHeight')
            if n in (1, 7, 9, 13, 15) or not won:
                pg.screenshot(path=f'{OUT}/rt_{tag}_L{n}_win.png')
            rec(f'{tag} L{n} cleared in par {lv["par"]} with drags -> 3 stars', won and tw == lv['par'] and stars == 3 and not ov,
                f'twists {tw} stars {stars} overflow {ov}')
            pg.click('#bNext' if n < len(LV) else '#bReplay'); pg.wait_for_timeout(80)
        # a mid-level screenshot of a 4-ring level with lock + link for the design doc
        pg.evaluate('RT.load(15)'); pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/rt_{tag}_L15_start.png')
        pg.evaluate('RT.load(9)'); pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/rt_{tag}_L9_start.png')
        ads = pg.evaluate("[...document.scripts].some(s=>/levelplay|admob|interstitial|unityads/i.test(s.src+s.textContent))")
        rec(f'{tag} no ad code in the prototype', not ads)
        rec(f'{tag} no JS errors', not errs, '; '.join(errs[:3]))
        ctx.close()
    b.close()
print('SUMMARY', sum(res), '/', len(res))
