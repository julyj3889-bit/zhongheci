# -*- coding: utf-8 -*-
import os, subprocess, sys, traceback
_out = open(r'C:\Users\Administrator\WorkBuddy\陶艺\scripts\diag_out.txt', 'w', encoding='utf-8')
sys.stdout = _out
sys.stderr = _out
try:
    root = r'C:\Users\Administrator\WorkBuddy\陶艺'
    os.chdir(root)
    img = os.path.join(root, 'public', 'assets', 'images')
    ws = sorted(os.listdir(img))
    print('workspace images count:', len(ws))
    for f in ['spec1-a.jpg','spec1-b.jpg','spec2-a.jpg','spec3-c.jpg','spec4-d.jpg','spec5-a.jpg']:
        p = os.path.join(img, f)
        print(f, 'EXISTS' if os.path.exists(p) else 'MISSING', os.path.getsize(p) if os.path.exists(p) else '')
    out = subprocess.run(['git','status','--porcelain','--','public/'], capture_output=True)
    print('git rc:', out.returncode, 'stderr:', out.stderr.decode('utf-8','replace'))
    txt = out.stdout.decode('utf-8', 'replace')
    lines = [l for l in txt.splitlines() if l.strip()]
    print('--- git status public (%d lines) ---' % len(lines))
    from collections import Counter
    print(Counter(l[:2] for l in lines))
    unstaged_del = [l[3:] for l in lines if l.startswith(' D')]
    print('unstaged deleted (%d):' % len(unstaged_del))
    for f in unstaged_del[:80]:
        print('  ', f)
except Exception:
    traceback.print_exc()
_out.flush(); _out.close()
