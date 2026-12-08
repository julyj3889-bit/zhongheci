# -*- coding: utf-8 -*-
import subprocess, os
root = r'C:\Users\Administrator\WorkBuddy\陶艺'
os.chdir(root)
r = subprocess.run(['git','push','origin','main'], capture_output=True, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
f = open(os.path.join(root,'scripts','push_check.txt'),'w',encoding='utf-8')
f.write('push rc=%d\noutput:\n%s\n' % (r.returncode, r.stdout or ''))
f.close()
print('done')
