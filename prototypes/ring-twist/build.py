"""Inline levels.json into game.html -> index.html (one self-contained page). python3 -I build.py"""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
lv_all = json.load(open(os.path.join(here, 'levels.json')))
# v2 (CEO 25 Dec): short tutorial (one level per rule), then the 15 twist-limited challenge levels
ORDER = [1, 4, 7, 9, 11] + list(range(16, 31))
lv = [dict(lv_all[i - 1], n=k + 1) for k, i in enumerate(ORDER)]
slim = [{k: l[k] for k in ('n', 'S', 'rings', 'locked', 'links', 'par', 'tip', 'limit') if k in l} for l in lv]
ncol = open(os.path.join(here, 'game.html')).read().split('const COLS = [')[1].split(']')[0].count('#')
assert max(c for l in lv for r in l['rings'] for c in r) < ncol, 'a level uses more colours than the game defines'
html = open(os.path.join(here, 'game.html')).read().replace('/*LEVELS*/[]', json.dumps(slim, separators=(',', ':')))
open(os.path.join(here, 'index.html'), 'w').write(html)
print('index.html', len(html), 'bytes,', len(slim), 'levels')
