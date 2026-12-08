# -*- coding: utf-8 -*-
import os, sys
_out = open(r'C:\Users\Administrator\WorkBuddy\陶艺\scripts\diag_out.txt', 'w', encoding='utf-8')
def show(path, label):
    p = path
    if os.path.isdir(p):
        items = sorted(os.listdir(p))
        _out.write('DIR %s (%d):\n' % (label, len(items)))
        _out.write('  ' + ', '.join(items[:60]) + '\n')
    else:
        _out.write('%s : NOT A DIR / missing (%s)\n' % (label, p))
root = r'C:\Users\Administrator\WorkBuddy\陶艺'
show(root, 'root')
show(os.path.join(root,'public'), 'public')
show(os.path.join(root,'public','assets'), 'public/assets')
show(os.path.join(root,'public','assets','images'), 'public/assets/images')
show(os.path.join(root,'public','pages'), 'public/pages')
show(os.path.join(root,'.workbuddy','backup','specimens-original'), 'backup/original')
_out.flush(); _out.close()
print('done')
