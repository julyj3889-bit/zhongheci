# -*- coding: utf-8 -*-
"""按用户确认：删除 9 条重复纹样及其图片，剩余条目从 1 重新编号（前后端同步）"""
import json, io, os, glob

DEL_NOS = [7, 8, 21, 22, 23, 24, 26, 27, 29]
PUB_JSON = r'C:\Users\Administrator\WorkBuddy\陶艺\public\pages\data\patterns.json'
PUB_PAT  = r'C:\Users\Administrator\WorkBuddy\陶艺\public\pages\data\patterns'
BE_JSON  = r'C:\Users\Administrator\WorkBuddy\2026-10-07-15-46-46\agent-deploy-gene\data\patterns.json'
BE_PAT   = r'C:\Users\Administrator\WorkBuddy\2026-10-07-15-46-46\agent-deploy-gene\patterns'

for path in (PUB_JSON, BE_JSON):
    d = json.load(io.open(path, encoding='utf-8'))
    pats = d['patterns']
    removed = [p for p in pats if p['no'] in DEL_NOS]
    keep = [p for p in pats if p['no'] not in DEL_NOS]
    # 从 1 重新编号
    for i, p in enumerate(keep):
        p['no'] = i + 1
    d['patterns'] = keep
    json.dump(d, io.open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(path, 'deleted', [p['name'] for p in removed], '-> total', len(keep))

# 删除被删条目的图片文件（thumb+ref，前端+后端）
stale = set()
d = json.load(io.open(PUB_JSON, encoding='utf-8'))
live = set()
for p in d['patterns']:
    for k in ('thumb', 'ref'):
        live.add(os.path.basename(p[k]))
for f in glob.glob(os.path.join(PUB_PAT, 'pat_*')):
    if os.path.basename(f) not in live:
        stale.add(os.path.basename(f))
for name in stale:
    for base in (PUB_PAT, BE_PAT):
        fp = os.path.join(base, name)
        if os.path.exists(fp):
            os.remove(fp)
print('removed image files:', sorted(stale))

# 校验：剩余条目引用的文件必须齐全
missing = []
for p in d['patterns']:
    for k in ('thumb', 'ref'):
        if not os.path.exists(os.path.join(PUB_PAT, os.path.basename(p[k]))):
            missing.append((p['no'], p[k]))
print('missing after cleanup:', missing if missing else 'NONE')
print('final count:', len(d['patterns']))
