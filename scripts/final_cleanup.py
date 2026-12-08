# -*- coding: utf-8 -*-
import os, subprocess
root = r'C:\Users\Administrator\WorkBuddy\陶艺'
removed, failed = [], []
for f in ['cleanup.py','cleanup_out.txt','diag_status.py','diag_dirs.py','diag_git.py','diag_push.py',
          'do_deploy.py','run_verify.py','verify_rollback.js','diag_out.txt','deploy_out.txt']:
    p = os.path.join(root, 'scripts', f)
    if os.path.exists(p):
        try:
            os.remove(p); removed.append(f)
        except Exception as e:
            failed.append((f, str(e)))
os.chdir(root)
r = subprocess.run(['git','push','origin','main'], capture_output=True)
f = open(os.path.join(root,'scripts','push_check.txt'),'w',encoding='utf-8')
f.write('removed: %s\nfailed: %s\n' % (removed, failed))
f.write('push rc=%d\n%s%s\n' % (r.returncode, r.stdout.decode('utf-8','replace'), r.stderr.decode('utf-8','replace')))
f.close()
print('done')
