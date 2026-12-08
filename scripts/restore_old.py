# -*- coding: utf-8 -*-
import os, shutil, subprocess
_out = open(r'C:\Users\Administrator\WorkBuddy\陶艺\scripts\diag_out.txt', 'w', encoding='utf-8')
root = r'C:\Users\Administrator\WorkBuddy\陶艺'
img = os.path.join(root, 'public', 'assets', 'images')
bak = os.path.join(root, '.workbuddy', 'backup', 'specimens-original')
# copy 16 old specimen images over
n = 0
for f in os.listdir(bak):
    if f.endswith('.jpg'):
        shutil.copy2(os.path.join(bak, f), os.path.join(img, f)); n += 1
_out.write('copied %d old specimen images\n' % n)
# verify
for f in ['spec1-a.jpg','spec4-d.jpg','hero-bg.jpg','qrcode-zhongheci.png']:
    p = os.path.join(img, f)
    _out.write('%s exists=%s size=%s\n' % (f, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-'))
os.chdir(root)
r = subprocess.run(['git','status','--porcelain','--','public/'], capture_output=True)
lines = [l for l in r.stdout.decode('utf-8','replace').splitlines() if l.strip()]
from collections import Counter
_out.write('status counts: %s\n' % dict(Counter(l[:2] for l in lines)))
for l in lines:
    _out.write(l + '\n')
_out.flush(); _out.close()
print('done')
