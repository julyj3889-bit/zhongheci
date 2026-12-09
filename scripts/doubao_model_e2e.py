# -*- coding: utf-8 -*-
"""E2E：经公网后端验证豆包 Seedream 出图（含 model 参数）"""
import urllib.request, urllib.parse, http.cookiejar, json, time, os

for k in list(os.environ):
    if 'proxy' in k.lower(): os.environ.pop(k)

API = 'https://zhonghe-agent-api.app.workbuddy.host'
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# 1. 预热 sharecode 种 cookie
r = op.open(urllib.request.Request(API + '/?sharecode=IXEM2Z62DO', headers={'User-Agent':'Mozilla/5.0'}), timeout=30)
print('warmup', r.status)

# 2. 下发生成任务（带 model 参数）
body = json.dumps({'patternNo': 1, 'keywords': '生成一个青绿色的陶瓷茶盏，纹样环绕杯身',
                   'product': 'auto', 'mode': 'raw', 'styles': ['实物图'],
                   'refType': '茶盏', 'model': 'doubao-seedream-5-5-261028'}).encode()
req = urllib.request.Request(API + '/api/generate', data=body,
                             headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
resp = json.load(op.open(req, timeout=60))
print('create task:', resp)
tid = resp.get('taskId')

# 3. 轮询
for i in range(100):
    time.sleep(3)
    t = json.load(op.open(urllib.request.Request(API + '/api/task/' + tid, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30))
    if t.get('status') in ('done', 'refused', 'triage', 'error'):
        print('final status:', t.get('status'), 'mode:', t.get('mode'), 'image:', t.get('image'))
        break
    if i % 10 == 0: print('waiting...', t.get('status'))
else:
    print('timeout')

# 4. 下载成品图
if t.get('image'):
    img = op.open(urllib.request.Request(API + t['image'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    out = r'C:\Users\Administrator\WorkBuddy\陶艺\scripts\doubao_model_e2e.png'
    open(out, 'wb').write(img)
    print('saved', out, len(img), 'bytes')
