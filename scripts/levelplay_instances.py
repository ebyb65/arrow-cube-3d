"""LevelPlay instances: list (read-only) or create, per ops/instances.json.
mode "list": prints every Android app's ad network instances. Changes nothing.
mode "create": POSTs the instances listed under "create" for one appKey, then lists again."""
import json, os, sys, urllib.request, urllib.error
BASE = 'https://platform.ironsrc.com'
cfg = json.load(open('ops/instances.json'))
SECRET = os.environ['LEVELPLAY_SECRET_KEY'].strip(); REFRESH = os.environ['LEVELPLAY_REFRESH_TOKEN'].strip()
def call(method, path, body=None, token=None, headers=None, fatal=True):
    h = {'Accept': 'application/json'}
    if token: h['Authorization'] = 'Bearer ' + token
    if body is not None: h['Content-Type'] = 'application/json'
    h.update(headers or {})
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: raw = r.read().decode()
    except urllib.error.HTTPError as e:
        msg = f'{method} {path} -> HTTP {e.code}: {e.read().decode()[:1500]}'
        if fatal: sys.exit('::error::' + msg)
        print(msg); return None
    try: return json.loads(raw)
    except ValueError: return raw
token = str(call('GET', '/partners/publisher/auth', headers={'secretkey': SECRET, 'refreshToken': REFRESH})).strip().strip('"')
apps = call('GET', '/partners/publisher/applications/v6?platform=Android', token=token) or []
out = []
def show():
    for a in apps:
        key = a.get('appKey'); name = a.get('appName'); out.append(f"\n## {name} ({key}) status={a.get('appStatus')} bundle={a.get('bundleId')}")
        inst = call('GET', f'/levelPlay/network/instances/v4/{key}/', token=token, fatal=False) or []
        for i in inst if isinstance(inst, list) else []:
            out.append(f"- {i.get('networkName')} | {i.get('adFormat') or i.get('adUnit')} | bidder={i.get('isBidder')} | live={i.get('isLive')} | app1={i.get('appConfig1')} | inst1={i.get('instanceConfig1')} | name={i.get('instanceName')} | id={i.get('instanceId')}")
if cfg.get('mode') == 'create':
    key = cfg['appKey']; body = cfg['create']
    res = call('POST', f'/levelPlay/network/instances/v4/{key}/', body=body, token=token, fatal=False)
    out.append(f"CREATE result for {key}: {json.dumps(res)[:1500]}")
show()
text = '\n'.join(out); print(text)
with open(os.environ.get('GITHUB_STEP_SUMMARY', '/dev/null'), 'a') as f: f.write('```\n' + text + '\n```\n')
