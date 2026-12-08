# -*- coding: utf-8 -*-
import os, subprocess
_out = open(r'C:\Users\Administrator\WorkBuddy\陶艺\scripts\diag_out.txt', 'w', encoding='utf-8')
root = r'C:\Users\Administrator\WorkBuddy\陶艺'
os.chdir(root)
img = os.path.join(root, 'public', 'assets', 'img')
items = sorted(os.listdir(img))
_out.write('public/assets/img (%d):\n  %s\n' % (len(items), ', '.join(items)))
# git tracked files under public/assets/images
r = subprocess.run(['git','ls-files','public/assets/images'], capture_output=True)
tracked = r.stdout.decode('utf-8','replace').splitlines()
_out.write('tracked under images/ (%d):\n  %s\n' % (len(tracked), ', '.join(tracked[:70])))
r2 = subprocess.run(['git','ls-files','public/assets/img'], capture_output=True)
tracked2 = r2.stdout.decode('utf-8','replace').splitlines()
_out.write('tracked under img/ (%d)\n' % len(tracked2))
# specimen.html src references
html = open(os.path.join(root,'public','pages','specimen.html'), encoding='utf-8', errors='replace').read()
import re
srcs = re.findall(r'src="([^"]+)"', html) + re.findall(r'href="([^"]+\.css[^"]*)"', html) + re.findall(r'src="([^"]+\.js[^"]*)"', html)
_out.write('specimen.html refs:\n' + '\n'.join('  '+s for s in srcs) + '\n')
# check existence of relative refs
base = os.path.join(root,'public')
for s in srcs:
    rel = s.split('?')[0].replace('../','')
    p = os.path.join(base, rel)
    _out.write('  %s -> %s\n' % (s, 'OK' if os.path.exists(p) else 'MISSING'))
_out.flush(); _out.close()
print('done')
