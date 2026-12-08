# -*- coding: utf-8 -*-
import os, subprocess
root = r'C:\Users\Administrator\WorkBuddy\陶艺'
for f in ['check_remote.py','final_cleanup.py','push_check.txt','push_out.txt']:
    p = os.path.join(root, 'scripts', f)
    if os.path.exists(p):
        os.remove(p)
os.chdir(root)
subprocess.run(['git','add','-A','scripts/'], capture_output=True)
r = subprocess.run(['git','commit','-q','-m','删除残留临时文件'], capture_output=True)
r2 = subprocess.run(['git','push','origin','main'], capture_output=True)
# report via file if push fails, else trust bash next time
print('rc', r.returncode, r2.returncode)
