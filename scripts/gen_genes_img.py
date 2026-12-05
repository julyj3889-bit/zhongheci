# -*- coding: utf-8 -*-
import re, os

A = r"C:\Users\Administrator\WorkBuddy\陶艺\public\pages\genes.html"

order = ['chanzhi-ju','chanzhi-mudan','chanzhi-furong','chanzhi-lian','zhezhi-huahui',
         'chanzhi-juan-ye','shu-lian','xiwen-chendi','zhenzhu-chendi','lingxing-chendi',
         'biwen-botao','haishui-youyu','haishui-mojue','haishui-xiying','panzhi-yingxi',
         'feiqin','lianchi-lusi','feiniao-huahui','jiaxi-erkannian','xuanhe-sinian']

html = open(A, 'r', encoding='utf-8').read()
idx = {'n': 0}

def repl(m):
    name = order[idx['n']]
    idx['n'] += 1
    fig = ('<figure class="gene-fig">'
           '<img class="gene-img" src="../assets/img/genes/%s.svg" alt="%s" loading="lazy">'
           '<figcaption class="gene-cap">复原示意 · 非实物照</figcaption></figure>') % (name, '纹样示意')
    return m.group(1) + fig

html, n = re.subn(r'(<div class="gene-card">)', repl, html, count=0)
print('inserted images into', n, 'cards')

# append a note to the 纹样基因目录 intro paragraph
note = '卡片纹样图为依公开资料绘制的线描复原示意，非实物照片。'
html = html.replace('每条标注出处编号（见文末「数据来源」）。',
                    '每条标注出处编号（见文末「数据来源」）。' + note)

open(A, 'w', encoding='utf-8').write(html)
print('done')
