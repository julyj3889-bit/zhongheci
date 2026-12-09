# -*- coding: utf-8 -*-
"""下载 docx 内图片并生成 thumb/ref，追加 10 条新纹样到前后端 patterns.json"""
import urllib.request, os, json, io
from PIL import Image

PUB_DATA = r'C:\Users\Administrator\WorkBuddy\陶艺\public\pages\data\patterns'
PUB_JSON = r'C:\Users\Administrator\WorkBuddy\陶艺\public\pages\data\patterns.json'
BE_DIR   = r'C:\Users\Administrator\WorkBuddy\2026-10-07-15-46-46\agent-deploy-gene\patterns'
BE_JSON  = r'C:\Users\Administrator\WorkBuddy\2026-10-07-15-46-46\agent-deploy-gene\data\patterns.json'

BASE = 'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/'
# doc 图序号 -> 新纹样
ASSIGN = [
    ('pat_034', 186,  '婴戏海水纹', '婴戏纹', '北宋后期',
     '以中轴放射线为骨，卷草花卉环绕四周，其间填细密平行水波线，画面繁密。',
     '婴孩嬉于波涛，寓多子多福、子孙繁盛、家业兴旺。'),
    ('pat_035', 509,  '摩羯水波纹', '摩羯纹', '北宋后期 — 南宋晚期',
     '兽形主体处水波之中、鳍尾张开，水波以密集排线层叠，背景辅以网格地纹。',
     '摩羯为水中灵兽，寓镇水辟邪、护佑平安、风调雨顺。'),
    ('pat_036', 1151, '缠枝牡丹纹', '花卉纹', '北宋后期',
     '团花居中、花叶环绕成圈，花与叶均以双线勾边，构图对称均衡。',
     '牡丹与缠枝相合，寓富贵绵长、家业兴旺、荣华相继。'),
    ('pat_037', 1072, '缠枝菊花纹', '花卉纹', '南宋后期',
     '残器内壁为底，以单线为主的粗放笔调，枝叶简率，口沿作带状边缘装饰。',
     '缠枝菊寓长寿安康、福泽延续、岁月长久。'),
    ('pat_038', 922,  '菊纹', '花卉纹', '北宋后期',
     '单朵菊花居中，花叶四向展开呈开光式，叶内填平行短线表示叶脉。',
     '菊象征高洁坚贞，亦寓健康长寿、清雅不俗。'),
    ('pat_039', 996,  '牡丹纹', '花卉纹', '北宋后期 — 南宋晚期',
     '三朵花作三角散点分布，空间疏朗、大量留白，不施地纹填充。',
     '牡丹雍容盛放，寓富贵荣华、吉祥昌盛。'),
    ('pat_040', 1638, '莲池鹭鸶纹', '花卉纹', '北宋后期 — 南宋晚期',
     '开光内置莲池禽鸟，外绕宽带边饰分隔内外，勾线细腻，水波花叶层叠。',
     '莲池禽鸟相戏，寓清雅高洁、家庭和美、一路顺遂。'),
    ('pat_041', 1725, '游鱼纹', '花卉纹', '北宋后期',
     '一鱼居中，游于水波莲花之间，主体突出，线条简练，背景处理简洁。',
     '鱼游于水，寓自在顺遂、年年有余、丰足安泰。'),
    ('pat_042', 1802, '折线纹', '几何纹', '北宋后期 — 南宋晚期',
     '连续折线横向排布、波状起伏，线条流畅均匀，重复性强，多作边饰。',
     '折线回环如水波连绵，寓绵延不绝、平顺安康。'),
    ('pat_043', 1887, '鱼纹', '花卉纹', '北宋后期',
     '主体绕内底环形布列、首尾相顾，线条清晰，鱼体与鳍尾以短线交代。',
     '鱼寓富足有余、生活丰盈、吉庆不断。'),
]

IMGS = {
 10:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/5E7CDCD87D710259C5958E2D56B6E408DDADE03B.jpeg',
 186:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/5872EE3B214A30FD4EB335B54BB7FA91CE1F6ACE.jpeg',
 509:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/D66ED760C59E51A7258321855C39B56952ED6390.jpeg',
 922:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/769044B99B1252A788ECCCE56E3BBD67C3B63253.jpeg',
 996:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/1281B56AF41448AB659C152758E8EFDE517A1B4F.jpeg',
 1072:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/4999D26395C3B6878D9A1ADF6A3E18D04FE34A8B.jpeg',
 1151:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/5B33403210FAF133787C09EBE915E64D90B5D7EB.jpeg',
 1638:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/491EA29E8DC91401F4EEAD9205AA11B04EE09544.jpeg',
 1725:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/8B8E5F369065055935D613D0ECC65C50BC792925.jpeg',
 1802:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/016CFCA86D1D13FEC6BFB534358E65E3F0EC8B9C.jpeg',
 1887:'http://127.0.0.1:39099/localapi/resources/98b0cd2c348b9f6174e223f3ceb4824a/2DB91549C4CA64E5A8CF7BABD7DCCD6C124AA34C.jpeg',
}

def make_pair(pat_id, img_bytes):
    im = Image.open(io.BytesIO(img_bytes)).convert('RGB')
    # ref: 长边 1200
    ref = im.copy(); ref.thumbnail((1200,1200), Image.LANCZOS)
    ref.save(os.path.join(PUB_DATA, pat_id+'_ref.jpg'), 'JPEG', quality=90)
    # thumb: 500x500
    th = im.copy(); th.thumbnail((500,500), Image.LANCZOS)
    th.save(os.path.join(PUB_DATA, pat_id+'_thumb.jpg'), 'JPEG', quality=88)
    return ref.size, th.size

results = []
for pat_id, doc_idx, name, cat, era, feat, mean in ASSIGN:
    url = IMGS[doc_idx]
    with urllib.request.urlopen(url, timeout=30) as r:
        b = r.read()
    rs, ts = make_pair(pat_id, b)
    entry = {
        'no': 0, 'name': name, 'category': cat, 'era': era,
        'feature': feat, 'meaning': mean,
        'image': 'patterns/%s_thumb.jpg' % pat_id,
        'thumb': 'patterns/%s_thumb.jpg' % pat_id,
        'ref': 'patterns/%s_ref.jpg' % pat_id,
    }
    results.append(entry)
    # 复制到后端
    for suf in ('_thumb.jpg','_ref.jpg'):
        src = os.path.join(PUB_DATA, pat_id+suf)
        dst = os.path.join(BE_DIR, pat_id+suf)
        open(dst,'wb').write(open(src,'rb').read())
    print(pat_id, name, 'ref', rs, 'thumb', ts)

# 追加到前端 JSON
data = json.load(open(PUB_JSON, encoding='utf-8'))
pats = data if isinstance(data, list) else data.get('patterns')
next_no = max(p.get('no',0) for p in pats) + 1
for i, e in enumerate(results):
    e['no'] = next_no + i
    pats.append(e)
if isinstance(data, list):
    out = pats
else:
    data['patterns'] = pats; out = data
json.dump(out, open(PUB_JSON,'w',encoding='utf-8'), ensure_ascii=False, indent=2)
print('frontend total', len(pats))

# 后端镜像（同结构同顺序）
bdata = json.load(open(BE_JSON, encoding='utf-8'))
json.dump(out, open(BE_JSON,'w',encoding='utf-8'), ensure_ascii=False, indent=2)
print('backend mirrored')
