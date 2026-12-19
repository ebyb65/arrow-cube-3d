"""Inline levels.json into game.html -> index.html (one self-contained page). python3 -I build.py"""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
lv = json.load(open(os.path.join(here, 'levels.json')))
slim = [{k: l[k] for k in ('n', 'S', 'rings', 'locked', 'links', 'par', 'tip', 'limit') if k in l} for l in lv]
html = open(os.path.join(here, 'game.html')).read().replace('/*LEVELS*/[]', json.dumps(slim, separators=(',', ':')))
open(os.path.join(here, 'index.html'), 'w').write(html)
print('index.html', len(html), 'bytes,', len(slim), 'levels')
